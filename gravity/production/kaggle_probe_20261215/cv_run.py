"""Submit one private bounded real-data CV notebook; return numerical JSON only.

The repository contains ciphertext and public wrapping metadata. The matching
private key is mounted exclusively by Kaggle from a private CPU notebook.
"""
import argparse
import base64
import hashlib
import importlib.metadata
import json
import logging
import os
from pathlib import Path
import re
import shutil
import signal
import tempfile
import time

from probe import private_call, alarm_handler
from allowlisted_output import download_allowlisted

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTPUT_ALLOWLIST = {"cv_metrics.json"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_submission(request):
    if request.get("schema") != "gravity-private-real-cv-request/1" or request.get("authorized") is not True:
        raise ValueError("A specific authorized private CV request is required")
    if request.get("max_notebook_runtime_seconds") != 180 or request.get("source_size_cap_bytes") != 950000:
        raise ValueError("The authorized runtime and notebook size caps changed")
    for name, expected in request["source_pins"].items():
        if Path(name).name != name or digest((HERE / name).read_bytes()) != expected:
            raise ValueError("Private CV source closure changed")
    if request.get("export_allowlist") != sorted(OUTPUT_ALLOWLIST):
        raise ValueError("Only the numerical CV JSON may leave the private notebook")
    pieces = []
    for item in request["ciphertext_parts"]:
        path = (ROOT / item["path"]).resolve()
        if not path.is_relative_to(ROOT) or path.suffix != ".enc":
            raise ValueError("Ciphertext part path is outside the approved repository")
        data = path.read_bytes()
        if len(data) != item["bytes"] or digest(data) != item["sha256"]:
            raise ValueError("Ciphertext part identity mismatch")
        pieces.append(data)
    ciphertext = b"".join(pieces)
    if digest(ciphertext) != request["ciphertext_sha256"] or len(ciphertext) != request["ciphertext_bytes"]:
        raise ValueError("Reassembled ciphertext identity mismatch")
    envelope_path = (ROOT / request["envelope_path"]).resolve()
    if not envelope_path.is_relative_to(ROOT):
        raise ValueError("Envelope path is outside the repository")
    envelope_bytes = envelope_path.read_bytes()
    if digest(envelope_bytes) != request["envelope_sha256"]:
        raise ValueError("Envelope identity mismatch")
    envelope = json.loads(envelope_bytes)
    if (envelope["ciphertext_sha256"] != request["ciphertext_sha256"]
            or envelope["key_id_sha256"] != request["key_id_sha256"]
            or envelope["plaintext_sha256"] != request["plaintext_sha256"]):
        raise ValueError("Cryptographic input identities disagree")
    nonce = request["run_nonce"]
    if not re.fullmatch(r"[0-9a-f]{24}", nonce):
        raise ValueError("A stable run identity is required")
    code = (HERE / "cv_notebook.py").read_text()
    code = code.replace("__CIPHERTEXT_B64__", base64.b64encode(ciphertext).decode("ascii"))
    code = code.replace("__ENVELOPE_B64__", base64.b64encode(envelope_bytes).decode("ascii"))
    code = code.replace("__RUN_NONCE__", nonce)
    notebook = {"cells": [{"cell_type": "code", "id": "private-real-cv", "metadata": {},
        "source": code.splitlines(True), "outputs": [], "execution_count": None}],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
        "nbformat": 4, "nbformat_minor": 5}
    serialized = json.dumps(notebook, separators=(",", ":")).encode("utf-8")
    if len(serialized) > request["source_size_cap_bytes"]:
        raise ValueError("Encrypted notebook exceeds the conservative serialized-size budget")
    return code, serialized


def safe_metrics(value):
    """Reject large/raster-shaped values or credential/key material before export."""
    if isinstance(value, dict):
        for key, child in value.items():
            if any(s in str(key).lower() for s in ("base64", "private_key_pem", "image_bytes", "pixel_array")):
                raise ValueError("Unexpected raw-data field in numerical output")
            safe_metrics(child)
    elif isinstance(value, list):
        if len(value) > 2000:
            raise ValueError("Numerical output contains an unexpectedly large array")
        for child in value:
            safe_metrics(child)
    elif isinstance(value, str):
        if len(value) > 2000 or "PRIVATE KEY" in value or re.search(r"KG(?:AT|RT)_", value):
            raise ValueError("Numerical output contains prohibited text")
    elif value is not None and not isinstance(value, (bool, int, float)):
        raise ValueError("Unexpected numerical output value")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    request = json.loads(args.request.read_text())
    code, serialized = load_submission(request)
    if args.preflight_only:
        print(json.dumps({"source_pins_verified": True, "ciphertext_verified": True,
            "serialized_notebook_bytes": len(serialized), "source_size_cap_bytes": request["source_size_cap_bytes"],
            "notebook_code_sha256": digest(code.encode()), "plaintext_loaded": False}))
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    token = os.environ.get("KAGGLE_API_TOKEN", "")
    report = {"schema": "gravity-private-real-cv-execution/1", "request_id": request["request_id"],
        "github_repository": os.environ.get("GITHUB_REPOSITORY"), "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_sha": os.environ.get("GITHUB_SHA"), "source_pins": request["source_pins"],
        "ciphertext_sha256": request["ciphertext_sha256"], "plaintext_sha256": request["plaintext_sha256"],
        "key_id_sha256": request["key_id_sha256"], "authentication_verified": False,
        "serialized_notebook_bytes": len(serialized), "submitted_code_sha256": digest(code.encode()),
        "status": "STARTED", "phase": "authentication", "gpu_notebook_submissions": 0,
        "private_key_downloaded": False, "reference_pixels_in_github": False,
        "export_allowlist": sorted(OUTPUT_ALLOWLIST), "events": []}

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        text = json.dumps(report, indent=2, allow_nan=False) + "\n"
        if token and token in text:
            raise RuntimeError("Credential appeared in a report")
        (args.out / "cv_execution_report.json").write_text(text)

    def event(name, **fields):
        report["events"].append({"event": name, "elapsed_seconds": time.monotonic() - started, **fields})
        persist()
        print(json.dumps(report["events"][-1]), flush=True)

    logging.disable(logging.CRITICAL)
    signal.signal(signal.SIGALRM, alarm_handler)
    try:
        if not token or token in code:
            raise RuntimeError("A runner-only credential is required")
        if importlib.metadata.version("kaggle") != "2.2.5":
            raise RuntimeError("Unexpected Kaggle client version")
        with tempfile.TemporaryDirectory(prefix="gravity-private-cv-client-") as temporary:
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
                raise RuntimeError("Live access-token authentication was not verified")
            report["authentication_verified"] = True
            report["account_fingerprint"] = digest(username.encode())
            slug = request["notebook_slug"]
            if not re.fullmatch(r"gravity-cv-batch01-[a-z0-9-]+", slug):
                raise ValueError("Expected a stable, dedicated private CV notebook name")
            kernel = username + "/" + slug
            key_source = username + "/" + request["key_source_slug"]
            report.update(kernel_id=kernel, kernel_url="https://www.kaggle.com/code/" + kernel,
                run_nonce=request["run_nonce"], key_source=key_source,
                key_source_expected_version=request["key_source_version"], max_notebook_runtime_seconds=180)
            report["phase"] = "private_key_source_metadata"
            key_meta_dir = private / "key_metadata"
            private_call(api.kernels_pull, key_source, str(key_meta_dir), metadata=True, quiet=True)
            key_meta = json.loads((key_meta_dir / "kernel-metadata.json").read_text())
            if key_meta.get("is_private") is not True:
                raise RuntimeError("The existing key notebook is not confirmed private")
            key_book = json.loads((key_meta_dir / Path(key_meta["code_file"]).name).read_text())
            key_code = "".join("".join(c.get("source", [])) for c in key_book["cells"] if c.get("cell_type") == "code")
            if digest(key_code.encode()) != request["key_source_code_sha256"]:
                raise RuntimeError("The source key notebook changed")
            report["private_key_source_confirmed"] = True
            event("private_key_source_verified_without_output_download")
            own = private_call(api.kernels_list_with_response, mine=True, search=slug, page_size=100)
            if own is None:
                raise RuntimeError("Notebook identity search returned no response")
            existing = [i for i in own.kernels or [] if str(getattr(i, "ref", "")).lower() == kernel.lower()]
            report["existing_matching_notebook"] = bool(existing)
            remote = private / "metadata"
            if existing:
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
                old_meta = json.loads((remote / "kernel-metadata.json").read_text())
                old_book = json.loads((remote / Path(old_meta["code_file"]).name).read_text())
                old_code = "".join("".join(c.get("source", [])) for c in old_book["cells"] if c.get("cell_type") == "code")
                if digest(old_code.encode()) != digest(code.encode()):
                    raise RuntimeError("Existing private CV notebook differs; no overwrite performed")
                event("existing_private_cv_notebook_reused")
            else:
                if request.get("require_existing_kernel") is True:
                    raise RuntimeError("This retrieval request cannot submit another notebook")
                submit = private / "submission"
                submit.mkdir()
                (submit / "analysis.ipynb").write_bytes(serialized)
                metadata = {"id": kernel, "title": slug, "code_file": "analysis.ipynb", "language": "python",
                    "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
                    "enable_internet": False, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [],
                    "competition_sources": [], "kernel_sources": [key_source], "model_sources": []}
                (submit / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2))
                report["phase"] = "private_gpu_cv_submission"
                response = private_call(api.kernels_push, str(submit), timeout="180", acc="NvidiaTeslaT4")
                if response is None or getattr(response, "error", None):
                    raise RuntimeError(str(getattr(response, "error", "Missing submission response")))
                report["gpu_notebook_submissions"] = 1
                report["kernel_version"] = getattr(response, "versionNumber", None)
                event("private_gpu_cv_notebook_submitted")
                private_call(api.kernels_pull, kernel, str(remote), metadata=True, quiet=True)
            confirmed = json.loads((remote / "kernel-metadata.json").read_text())
            remote_book = json.loads((remote / Path(confirmed["code_file"]).name).read_text())
            remote_code = "".join("".join(c.get("source", [])) for c in remote_book["cells"] if c.get("cell_type") == "code")
            report["server_notebook_code_sha256"] = digest(remote_code.encode())
            if digest(remote_code.encode()) != digest(code.encode()):
                raise RuntimeError("The server notebook source differs from the authorized encrypted submission")
            report["server_metadata"] = {n: confirmed.get(n) for n in
                ("id", "is_private", "enable_gpu", "enable_tpu", "enable_internet", "machine_shape", "kernel_sources")}
            if any(confirmed.get(n) is not expected for n, expected in
                [("is_private", True), ("enable_gpu", True), ("enable_tpu", False), ("enable_internet", False)]):
                raise RuntimeError("Private offline GPU execution metadata was not confirmed")
            if confirmed.get("kernel_sources") != [key_source] or confirmed.get("dataset_sources") or confirmed.get("competition_sources"):
                raise RuntimeError("The private key source mount was not confirmed")
            event("private_offline_gpu_and_key_source_metadata_verified")
            report["phase"] = "private_cv_execution"
            poll_start = time.monotonic()
            previous = None
            while time.monotonic() - poll_start < 600:
                state = private_call(api.kernels_status, kernel)
                raw = getattr(state, "status", "unknown")
                status = str(getattr(raw, "name", raw)).lower()
                report["kernel_status"] = status
                if status != previous:
                    event("notebook_status", status=status)
                    previous = status
                if "complete" in status:
                    break
                if any(x in status for x in ("error", "fail", "cancel")):
                    raise RuntimeError("Private CV notebook did not complete successfully")
                time.sleep(15)
            else:
                report["status"] = "PENDING_PRIVATE_CV_EXECUTION"
                return 4
            report["phase"] = "allowlisted_numerical_output"
            output = private / "numbers_only"
            for attempt in range(4):
                found = private_call(download_allowlisted, api, kernel, output, OUTPUT_ALLOWLIST, maximum_file_bytes=200000)
                if set(found) == OUTPUT_ALLOWLIST:
                    break
                if attempt < 3:
                    time.sleep(3)
            if set(found) != OUTPUT_ALLOWLIST:
                raise RuntimeError("The exact numerical output allowlist was not returned")
            raw = (output / "cv_metrics.json").read_bytes()
            result = json.loads(raw)
            safe_metrics(result)
            if token.encode() in raw:
                raise RuntimeError("Credential appeared in numerical output")
            if result.get("schema") != "gravity-private-real-cv-result/1" or result.get("nonce") != request["run_nonce"]:
                raise RuntimeError("CV result identity mismatch")
            if any(result.get(n) is not expected for n, expected in
                [("source_pixels_processed_only_inside_private_kaggle", True), ("source_pixels_exported", False),
                 ("private_key_exported", False), ("blender_executed", False), ("automatic_visual_approval", False)]):
                raise RuntimeError("CV privacy or interpretation contract mismatch")
            shutil.copyfile(output / "cv_metrics.json", args.out / "cv_metrics.json")
            report["output_sha256"] = digest(raw)
            report["output_bytes"] = len(raw)
            report["exported_files"] = sorted(OUTPUT_ALLOWLIST)
            report["analysis_status"] = result.get("status")
            report["notebook_elapsed_seconds"] = result.get("notebook_elapsed_seconds")
            if result.get("status") not in {"COMPLETE_ANALYSIS_CANDIDATE_ONLY", "PARTIAL_ANALYSIS_CANDIDATE_ONLY"}:
                report["notebook_error_type"] = result.get("error_type")
                raise RuntimeError("Private analysis returned an explicit error result")
            if result.get("ciphertext_sha256") != request["ciphertext_sha256"] or result.get("key_id_sha256") != request["key_id_sha256"]:
                raise RuntimeError("Returned cryptographic provenance mismatch")
            analysis = result["analysis"]
            if analysis.get("input_archive_sha256") != request["plaintext_sha256"]:
                raise RuntimeError("The private analysis input does not match the authorized archive")
            report["actual_device"] = analysis.get("device")
            report["gpu_operations_executed"] = analysis.get("gpu_operations_executed")
            report["analysis_seconds"] = result["analysis_seconds"]
            report["task_execution_status"] = analysis.get("task_execution_status")
            report["gpu_completed_tasks"] = analysis.get("gpu_completed_tasks")
            report["gpu_metric_status"] = "PASS" if set(analysis.get("gpu_completed_tasks", [])) == {"lighting", "face"} else "NOT_VERIFIED_ALL_GPU_METRICS"
            if result.get("status") == "PARTIAL_ANALYSIS_CANDIDATE_ONLY":
                report["status"] = "PARTIAL_PRIVATE_REAL_DATA_CV_NUMERICAL_RETURN"
                report["phase"] = "complete_with_task_errors"
                event("partial_numerical_metrics_verified_and_exported")
                return 3
            report["status"] = "PASS_PRIVATE_REAL_DATA_CV_NUMERICAL_RETURN"
            report["phase"] = "complete"
            event("numerical_metrics_verified_and_exported")
            return 0
    except BaseException as exc:
        report["status"] = "PRIVATE_CV_BLOCKED_OR_FAILED"
        report["error_type"] = type(exc).__name__
        message = str(exc).lower()
        report["platform_requirement_detected"] = next((name for name, phrase in
            (("phone_verification", "phone"), ("quota", "quota"), ("permission", "permission")) if phrase in message), None)
        # No traceback, response body, signed URL, source code, key or input data.
        return 1
    finally:
        signal.alarm(0)
        persist()
        print(json.dumps({"status": report["status"], "gpu_notebook_submissions": report["gpu_notebook_submissions"],
            "private_key_downloaded": False, "reference_pixels_in_github": False}), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
