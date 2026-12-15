"""Run/reuse one private CPU key notebook and export only its public-key files."""
import argparse
import hashlib
import importlib.metadata
import json
import logging
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time

from probe import private_call, alarm_handler

HERE = Path(__file__).resolve().parent
PUBLIC_FILENAMES = {"public_key.pem", "public_metadata.json"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    request = json.loads(args.request.read_text())
    if request.get("authorized") is not True or request.get("schema") != "gravity-private-cpu-key-request/1":
        raise ValueError("Explicit private CPU key generation authorization is required")
    for name, expected in request["source_pins"].items():
        if Path(name).name != name or sha((HERE / name).read_bytes()) != expected:
            raise ValueError("Key-handoff source closure changed")
    if request["export_allowlist"] != sorted(PUBLIC_FILENAMES):
        raise ValueError("Only the public key and public metadata may be exported")
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    token = os.environ.get("KAGGLE_API_TOKEN", "")
    report = {"schema": "gravity-private-cpu-key-execution/1", "request_id": request["request_id"],
        "github_repository": os.environ.get("GITHUB_REPOSITORY"), "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_sha": os.environ.get("GITHUB_SHA"), "source_pins": request["source_pins"],
        "authentication_verified": False, "status": "STARTED", "phase": "authentication",
        "cpu_notebook_submissions": 0, "gpu_notebook_submissions": 0,
        "private_key_downloaded": False, "reference_pixels_transferred": False,
        "export_allowlist": sorted(PUBLIC_FILENAMES), "events": []}

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        value = json.dumps(report, indent=2) + "\n"
        if token and token in value:
            raise RuntimeError("Credential appeared in key-handoff report")
        (args.out / "key_handoff_report.json").write_text(value)

    def event(name, **fields):
        report["events"].append({"event": name, "elapsed_seconds": time.monotonic() - started, **fields})
        persist()
        print(json.dumps(report["events"][-1]), flush=True)

    logging.disable(logging.CRITICAL)
    signal.signal(signal.SIGALRM, alarm_handler)
    try:
        if not token:
            raise RuntimeError("KAGGLE_API_TOKEN is unavailable")
        if importlib.metadata.version("kaggle") != "2.2.5":
            raise RuntimeError("Unexpected Kaggle client version")
        with tempfile.TemporaryDirectory(prefix="gravity-key-client-private-") as temporary:
            private = Path(temporary)
            config = private / "config"
            config.mkdir(mode=0o700)
            os.environ["KAGGLE_CONFIG_DIR"] = str(config)
            os.environ.pop("KAGGLE_USERNAME", None)
            os.environ.pop("KAGGLE_KEY", None)

            def authenticate():
                import kaggle
                if not getattr(kaggle.api, "_authenticated", False):
                    kaggle.api.authenticate()
                return kaggle.api

            api = private_call(authenticate)
            username = str(api.config_values.get("username", ""))
            if "access" not in str(api.config_values.get("auth_method", "")).lower():
                raise RuntimeError("Access-token authentication not verified")
            report["authentication_verified"] = True
            slug, nonce = request["notebook_slug"], request["key_nonce"]
            if not re.fullmatch(r"gravity-cv-private-key-[a-z0-9-]+", slug) or not re.fullmatch(r"[0-9a-f]{24}", nonce):
                raise ValueError("Stable private key notebook identity is required")
            kernel = username + "/" + slug
            code = (HERE / "key_notebook.py").read_text().replace("__GRAVITY_KEY_NONCE__", nonce)
            if token in code:
                raise RuntimeError("Credentials must never be present in notebook source")
            report.update(kernel_id=kernel, kernel_url="https://www.kaggle.com/code/" + kernel,
                key_nonce=nonce, submitted_code_sha256=sha(code.encode()), max_notebook_runtime_seconds=180)
            own = private_call(api.kernels_list_with_response, mine=True, search=slug, page_size=100)
            if own is None:
                raise RuntimeError("Existing key-notebook search returned no response")
            existing = [item for item in own.kernels or [] if str(getattr(item, "ref", "")).lower() == kernel.lower()]
            report["existing_matching_notebook"] = bool(existing)
            if request.get("require_existing_kernel") is True and not existing:
                raise RuntimeError("This retrieval-only request must find the existing private key notebook")
            remote = private / "metadata"
            if existing:
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
                old_meta = json.loads((remote / "kernel-metadata.json").read_text())
                old_book = json.loads((remote / Path(old_meta["code_file"]).name).read_text())
                old_code = "".join("".join(c.get("source", [])) for c in old_book["cells"] if c.get("cell_type") == "code")
                if sha(old_code.encode()) != sha(code.encode()):
                    raise RuntimeError("Existing key notebook differs; no overwrite or regeneration performed")
                event("existing_private_key_notebook_reused")
            else:
                submit = private / "submission"
                submit.mkdir()
                notebook = {"cells": [{"cell_type": "code", "id": "private-cpu-key", "metadata": {},
                    "source": code.splitlines(True), "outputs": [], "execution_count": None}],
                    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
                    "nbformat": 4, "nbformat_minor": 5}
                (submit / "key.ipynb").write_text(json.dumps(notebook))
                metadata = {"id": kernel, "title": slug, "code_file": "key.ipynb", "language": "python",
                    "kernel_type": "notebook", "is_private": True, "enable_gpu": False, "enable_tpu": False,
                    "enable_internet": False, "dataset_sources": [], "competition_sources": [],
                    "kernel_sources": [], "model_sources": []}
                (submit / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2))
                report["phase"] = "private_cpu_key_submission"
                response = private_call(api.kernels_push, str(submit), timeout="180")
                if response is None or getattr(response, "error", None):
                    raise RuntimeError(str(getattr(response, "error", "Missing submission response")))
                report["cpu_notebook_submissions"] = 1
                report["kernel_version"] = getattr(response, "versionNumber", None)
                event("private_cpu_key_notebook_submitted")
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
            confirmed = json.loads((remote / "kernel-metadata.json").read_text())
            report["server_metadata"] = {n: confirmed.get(n) for n in
                ("id", "is_private", "enable_gpu", "enable_tpu", "enable_internet", "machine_shape")}
            if any(confirmed.get(n) is not expected for n, expected in
                [("is_private", True), ("enable_gpu", False), ("enable_tpu", False), ("enable_internet", False)]):
                raise RuntimeError("Private offline CPU notebook metadata was not confirmed")
            event("private_offline_cpu_metadata_verified")
            report["phase"] = "private_cpu_execution"
            poll_start = time.monotonic()
            previous = None
            while time.monotonic() - poll_start < 600:
                state = private_call(api.kernels_status, kernel)
                value = getattr(state, "status", "unknown")
                status = str(getattr(value, "name", value)).lower()
                if status != previous:
                    event("notebook_status", status=status)
                    previous = status
                report["kernel_status"] = status
                if "complete" in status:
                    break
                if any(x in status for x in ["error", "fail", "cancel"]):
                    raise RuntimeError("Private CPU key notebook did not complete successfully")
                time.sleep(15)
            else:
                report["status"] = "PENDING_PRIVATE_CPU_EXECUTION"
                return 4
            # CRITICAL: the private key is excluded before any output download.
            output = private / "public_only"
            output.mkdir()
            report["phase"] = "allowlisted_public_output_retrieval"
            for attempt in range(4):
                private_call(api.kernels_output, kernel, str(output),
                    file_pattern=r"^(?:public_key\.pem|public_metadata\.json)$", force=True, quiet=True)
                actual_files = {p.name for p in output.iterdir() if p.is_file()}
                report["retrieved_public_filenames"] = sorted(actual_files)
                if "public_metadata.json" in actual_files:
                    observed = json.loads((output / "public_metadata.json").read_text())
                    report["observed_public_metadata"] = observed
                    if observed.get("status") == "ERROR":
                        raise RuntimeError("Private CPU notebook reported: " + str(observed.get("error_type", "unknown error")))
                if actual_files == PUBLIC_FILENAMES:
                    break
                if attempt < 3:
                    time.sleep(3)
            if actual_files != PUBLIC_FILENAMES:
                raise RuntimeError("Output retrieval did not match the exact public-only allowlist")
            public = (output / "public_key.pem").read_bytes()
            metadata = json.loads((output / "public_metadata.json").read_text())
            if b"PRIVATE KEY" in public or not public.startswith(b"-----BEGIN PUBLIC KEY-----"):
                raise RuntimeError("Returned file is not a public-key PEM")
            if metadata.get("status") != "PASS" or metadata.get("nonce") != nonce or metadata.get("public_key_pem_sha256") != sha(public):
                raise RuntimeError("Public-key metadata verification failed")
            checked = subprocess.run(["openssl", "pkey", "-pubin", "-in", str(output / "public_key.pem"),
                "-text", "-noout"], capture_output=True, text=True, check=False)
            if checked.returncode != 0 or "3072 bit" not in checked.stdout:
                raise RuntimeError("Independent public RSA3072 verification failed")
            for name in PUBLIC_FILENAMES:
                shutil.copyfile(output / name, args.out / name)
            report["public_key_sha256"] = sha(public)
            report["key_id_sha256"] = metadata["key_id_sha256"]
            report["exported_files"] = sorted(actual_files)
            report["actual_key_generation_metadata"] = metadata
            report["status"] = "PASS_PRIVATE_CPU_KEY_PUBLIC_EXPORT_ONLY"
            report["phase"] = "complete"
            event("public_key_verified_and_exported_without_private_key")
            return 0
    except BaseException as exc:
        report["status"] = "KEY_HANDOFF_BLOCKED_OR_FAILED"
        report["error_type"] = type(exc).__name__
        message = str(exc).replace(token, "[REDACTED]") if token else str(exc)
        report["sanitized_error"] = re.sub(r"KG(?:AT|RT)_[A-Za-z0-9_-]+", "[REDACTED]", message)[:1000]
        return 1
    finally:
        signal.alarm(0)
        persist()
        print(json.dumps({"status": report["status"], "private_key_downloaded": False,
                          "gpu_notebook_submissions": 0}), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
