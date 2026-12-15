"""Authenticate safely and optionally execute one bounded private CV notebook."""
from __future__ import annotations
import argparse
import contextlib
import hashlib
import importlib.metadata
import io
import json
import logging
import os
from pathlib import Path
import platform
import re
import signal
import tempfile
import time

HERE = Path(__file__).resolve().parent
EXPECTED_KAGGLE_VERSION = "2.2.5"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def alarm_handler(signum, frame):
    raise TimeoutError("Kaggle API call exceeded bounded network wait")


def private_call(function, *args, **kwargs):
    # Kaggle import/authentication can print help on failure. Capture and discard
    # that output; only explicitly selected sanitized fields reach the artifact.
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        signal.alarm(90)
        try:
            return function(*args, **kwargs)
        finally:
            signal.alarm(0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    request = json.loads(args.request.read_text())
    if request.get("authorized") is not True or request.get("schema") != "gravity-kaggle-probe-request/1":
        raise ValueError("An explicitly authorized bounded Kaggle request is required")
    mode = request["mode"]
    if mode not in {"auth_only", "private_gpu_notebook"}:
        raise ValueError("Unsupported Kaggle probe mode")
    if request.get("max_notebook_runtime_seconds") != 180:
        raise ValueError("The private probe must keep the 180-second session cap")
    for name, expected in request["source_pins"].items():
        if Path(name).name != name or digest((HERE / name).read_bytes()) != expected:
            raise ValueError("Probe source closure changed")
    started = time.monotonic()
    report = {"schema": "gravity-kaggle-integration-report/1", "request_id": request["request_id"],
              "mode": mode, "github_repository": os.environ.get("GITHUB_REPOSITORY"),
              "github_run_id": os.environ.get("GITHUB_RUN_ID"),
              "github_sha": os.environ.get("GITHUB_SHA"), "python": platform.python_version(),
              "source_pins": request["source_pins"], "secret_present": bool(os.environ.get("KAGGLE_API_TOKEN")),
              "authentication_verified": False, "gpu_verified": False,
              "source_pixels_uploaded": False, "blender_execution": False,
              "status": "STARTED", "phase": "preflight", "events": []}
    token = os.environ.get("KAGGLE_API_TOKEN", "")

    def sanitize(value):
        value = str(value)
        if token:
            value = value.replace(token, "[REDACTED]")
        value = re.sub(r"KG(?:AT|RT)_[A-Za-z0-9_-]+", "[REDACTED]", value)
        value = re.sub(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", "[REDACTED]", value)
        value = re.sub(r"(?i)(authorization|api[_ -]?token|api[_ -]?key)\s*[:=]\s*\S+", r"\1=[REDACTED]", value)
        return value[:1500]

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        encoded = json.dumps(report, indent=2) + "\n"
        if token and token in encoded:
            raise RuntimeError("Secret-safety assertion rejected report serialization")
        (args.out / "integration_report.json").write_text(encoded)

    def event(name, **fields):
        row = {"event": name, "elapsed_seconds": round(time.monotonic() - started, 3), **fields}
        report["events"].append(row)
        persist()
        print(json.dumps(row, sort_keys=True), flush=True)

    signal.signal(signal.SIGALRM, alarm_handler)
    logging.disable(logging.CRITICAL)
    try:
        if not token:
            report["status"] = "BLOCKED_SECRET_UNAVAILABLE"
            return 2
        report["secret_format_compatible_with_pinned_cli"] = bool(re.fullmatch(r"KGAT_[0-9a-fA-F]{32}", token))
        report["installed_versions"] = {name: importlib.metadata.version(name)
                                         for name in ("kaggle", "kagglesdk", "requests", "certifi", "six")}
        if report["installed_versions"]["kaggle"] != EXPECTED_KAGGLE_VERSION:
            raise ValueError("Unexpected installed Kaggle version")
        # An empty temporary config forces real token introspection instead of
        # accepting a cached username or credentials from any other user session.
        with tempfile.TemporaryDirectory(prefix="gravity-kaggle-private-") as temporary:
            private = Path(temporary)
            config = private / "config"
            config.mkdir(mode=0o700)
            os.environ["KAGGLE_CONFIG_DIR"] = str(config)
            os.environ.pop("KAGGLE_USERNAME", None)
            os.environ.pop("KAGGLE_KEY", None)

            def authenticate():
                import kaggle
                api = kaggle.api
                if not getattr(api, "_authenticated", False):
                    api.authenticate()
                return api

            report["phase"] = "fresh_token_authentication"
            api = private_call(authenticate)
            method = str(api.config_values.get("auth_method", ""))
            username = str(api.config_values.get("username", ""))
            if "access" not in method.lower() or not re.fullmatch(r"[A-Za-z0-9_-]+", username):
                raise RuntimeError("Modern access-token authentication was not established")
            report["phase"] = "authenticated_own_notebook_list"
            response = private_call(api.kernels_list_with_response, mine=True, page_size=1)
            if response is None:
                raise RuntimeError("Authenticated own-notebook listing returned no response")
            report["authentication_verified"] = True
            report["authentication_method"] = "KAGGLE_API_TOKEN"
            report["fresh_config_forced_introspection"] = True
            report["account_fingerprint_sha256"] = digest(username.lower().encode())
            report["authenticated_own_kernel_list_count"] = len(response.kernels or [])
            event("authenticated_own_notebook_list_verified")
            if mode == "auth_only":
                report["status"] = "PASS_AUTH_ONLY"
                report["gpu_submission_count"] = 0
                return 0

            # The notebook identity and output nonce remain stable across
            # runner retries. An existing matching execution is observed and
            # reused; it is never silently submitted as another GPU run.
            nonce = request["probe_nonce"]
            slug = request["notebook_slug"]
            if not re.fullmatch(r"[0-9a-f]{24}", nonce) or not re.fullmatch(r"gravity-cv-[a-z0-9-]{8,70}", slug):
                raise ValueError("Stable synthetic notebook identity is required")
            kernel = username + "/" + slug
            submit = private / "submission"
            submit.mkdir()
            code = (HERE / "notebook_probe.py").read_text().replace("__GRAVITY_PROBE_NONCE__", nonce)
            if token in code:
                raise RuntimeError("Notebook source must never contain credentials")
            notebook = {"cells": [{"cell_type": "code", "id": "synthetic-cv-probe", "metadata": {}, "source": code.splitlines(True),
                                    "outputs": [], "execution_count": None}],
                        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
                        "nbformat": 4, "nbformat_minor": 5}
            (submit / "probe.ipynb").write_text(json.dumps(notebook))
            metadata = {"id": kernel, "title": slug, "code_file": "probe.ipynb", "language": "python",
                        "kernel_type": "notebook", "is_private": True, "enable_gpu": True,
                        "enable_tpu": False, "machine_shape": "NvidiaTeslaT4", "enable_internet": False,
                        "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}
            (submit / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2))
            report["kernel_id"] = kernel
            report["kernel_url"] = "https://www.kaggle.com/code/" + kernel
            report["notebook_nonce"] = nonce
            report["submitted_code_sha256"] = digest(code.encode())
            report["requested_accelerator"] = "NvidiaTeslaT4"
            report["max_notebook_runtime_seconds"] = 180
            report["gpu_submission_count"] = 0
            report["phase"] = "idempotent_existing_notebook_check"
            own = private_call(api.kernels_list_with_response, mine=True, search=slug, page_size=100)
            if own is None:
                raise RuntimeError("Existing-notebook check returned no response")
            existing = [x for x in (own.kernels or []) if str(getattr(x, "ref", "")).lower() == kernel.lower()]
            report["existing_matching_notebook"] = bool(existing)
            remote = private / "server_metadata"
            if existing:
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
                old_meta = json.loads((remote / "kernel-metadata.json").read_text())
                old_notebook = json.loads((remote / Path(old_meta["code_file"]).name).read_text())
                old_code = "".join("".join(cell.get("source", [])) for cell in old_notebook["cells"] if cell.get("cell_type") == "code")
                if digest(old_code.encode()) != digest(code.encode()):
                    raise RuntimeError("Existing notebook source differs; no overwrite or GPU resubmission allowed")
                event("existing_matching_notebook_reused_without_submission")
            else:
                report["phase"] = "private_gpu_notebook_submission"
                result = private_call(api.kernels_push, str(submit), timeout="180", acc="NvidiaTeslaT4")
                if result is None or getattr(result, "error", None):
                    raise RuntimeError(sanitize(getattr(result, "error", "No submission response")))
                report["gpu_submission_count"] = 1
                report["kernel_version"] = getattr(result, "versionNumber", None)
                event("private_gpu_notebook_submitted", runtime_limit_seconds=180)
                report["phase"] = "server_privacy_verification"
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
            confirmed = json.loads((remote / "kernel-metadata.json").read_text())
            report["server_metadata"] = {name: confirmed.get(name) for name in
                                          ("id", "is_private", "enable_gpu", "enable_tpu", "enable_internet", "machine_shape")}
            if confirmed.get("is_private") is not True or confirmed.get("enable_internet") is not False:
                raise RuntimeError("Server metadata did not confirm private, offline notebook execution")
            event("private_offline_server_metadata_verified")
            poll_started = time.monotonic()
            previous = None
            completed = False
            report["phase"] = "notebook_execution_status"
            while time.monotonic() - poll_started < 720:
                state = private_call(api.kernels_status, kernel)
                status_value = getattr(state, "status", "unknown")
                status = str(getattr(status_value, "name", status_value)).lower()
                if status != previous:
                    event("notebook_status", status=sanitize(status))
                    previous = status
                report["kernel_status"] = sanitize(status)
                if "complete" in status:
                    completed = True
                    break
                if any(x in status for x in ("error", "fail", "cancel")):
                    report["kernel_failure_message"] = sanitize(getattr(state, "failure_message", ""))
                    report["status"] = "NOTEBOOK_EXECUTION_FAILED"
                    return 3
                time.sleep(20)
            if not completed:
                report["status"] = "PENDING_NOTEBOOK_QUEUE_OR_EXECUTION"
                return 4
            output = private / "result"
            output.mkdir()
            report["phase"] = "actual_output_retrieval"
            private_call(api.kernels_output, kernel, str(output), file_pattern=r"^probe_result\.json$", force=True, quiet=True)
            result_path = output / "probe_result.json"
            actual = json.loads(result_path.read_text())
            if actual.get("schema") != "gravity-kaggle-synthetic-cv/1" or actual.get("nonce") != nonce:
                raise RuntimeError("Returned output does not match this submitted probe")
            if actual.get("source_pixels_loaded") is not False or actual.get("blender_executed") is not False:
                raise RuntimeError("Returned workload is outside the approved synthetic CV scope")
            report["probe_output_sha256"] = digest(result_path.read_bytes())
            report["actual_notebook_result"] = actual
            report["gpu_verified"] = (actual.get("gpu_verified") is True and actual.get("status") == "PASS"
                                      and actual.get("cuda_available") is True
                                      and str(actual.get("gpu_output_device", "")).startswith("cuda"))
            report["status"] = "PASS_AUTH_PRIVATE_NOTEBOOK_GPU" if report["gpu_verified"] else "GPU_NOT_VERIFIED"
            (args.out / "probe_result.json").write_text(json.dumps(actual, indent=2) + "\n")
            event("notebook_output_verified", gpu_verified=report["gpu_verified"])
            report["phase"] = "complete"
            return 0 if report["gpu_verified"] else 5
    except BaseException as exc:
        report["status"] = "BLOCKED_OR_FAILED"
        report["error_type"] = type(exc).__name__
        report["sanitized_error"] = sanitize(exc)
        response = getattr(exc, "response", None)
        if response is not None:
            report["http_status"] = getattr(response, "status_code", None)
        return 1
    finally:
        signal.alarm(0)
        persist()
        print(json.dumps({"status": report["status"], "authentication_verified": report["authentication_verified"],
                          "gpu_verified": report["gpu_verified"], "elapsed_seconds": report["elapsed_seconds"]}), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
