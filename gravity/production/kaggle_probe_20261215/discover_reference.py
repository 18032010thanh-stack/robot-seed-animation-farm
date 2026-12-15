"""One bounded read-only search of this account's Gravity data metadata."""
import argparse
import hashlib
import importlib.metadata
import json
import logging
import os
from pathlib import Path
import re
import signal
import tempfile
import time

from probe import private_call, alarm_handler

HERE = Path(__file__).resolve().parent


def field(obj, *names):
    for name in names:
        value = getattr(obj, name, None)
        if value is not None:
            return value
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    request = json.loads(args.request.read_text())
    if request.get("authorized") is not True or request.get("query") != "Gravity":
        raise ValueError("Only the explicitly scoped Gravity metadata search is authorized")
    for name, expected in request["source_pins"].items():
        if Path(name).name != name or hashlib.sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Discovery code changed")
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    token = os.environ.get("KAGGLE_API_TOKEN", "")
    report = {"schema": "gravity-kaggle-private-reference-discovery/1", "request_id": request["request_id"],
              "github_repository": os.environ.get("GITHUB_REPOSITORY"), "github_run_id": os.environ.get("GITHUB_RUN_ID"),
              "github_sha": os.environ.get("GITHUB_SHA"), "query": "Gravity", "mine_only": True,
              "maximum_items_per_resource_type": 20, "pagination_performed": False,
              "source_pixels_downloaded_or_uploaded": False, "notebook_source_code_exported": False,
              "gpu_submissions": 0, "status": "STARTED", "authentication_verified": False,
              "matching_datasets": [], "matching_reference_notebooks": [], "excluded_synthetic_probe_count": 0}
    logging.disable(logging.CRITICAL)
    signal.signal(signal.SIGALRM, alarm_handler)
    try:
        if not token:
            raise RuntimeError("KAGGLE_API_TOKEN is unavailable in this workflow")
        if importlib.metadata.version("kaggle") != "2.2.5":
            raise RuntimeError("Unexpected Kaggle CLI version")
        with tempfile.TemporaryDirectory(prefix="gravity-discovery-private-") as temporary:
            config = Path(temporary) / "config"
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
                raise RuntimeError("Modern access-token authentication was not verified")
            report["authentication_verified"] = True
            report["account_fingerprint_sha256"] = hashlib.sha256(username.lower().encode()).hexdigest()
            datasets = private_call(api.dataset_list_with_response, mine=True, search="Gravity", page_size=20)
            notebooks = private_call(api.kernels_list_with_response, mine=True, search="Gravity", page_size=20)
            if datasets is None or notebooks is None:
                raise RuntimeError("The scoped discovery did not return both resource responses")
            report["dataset_search_returned_count"] = len(datasets.datasets or [])
            report["notebook_search_returned_count"] = len(notebooks.kernels or [])
            for item in datasets.datasets or []:
                ref = str(field(item, "ref") or "")
                title = str(field(item, "title") or "")
                if "gravity" not in (ref + " " + title).lower():
                    continue
                report["matching_datasets"].append({"ref": ref, "title": title,
                    "is_private": field(item, "is_private", "isPrivate"),
                    "total_bytes": field(item, "total_bytes", "totalBytes")})
            for item in notebooks.kernels or []:
                ref = str(field(item, "ref") or "")
                title = str(field(item, "title") or "")
                if "gravity" not in (ref + " " + title).lower():
                    continue
                if ref.endswith("/gravity-cv-infrastructure-probe-20261215"):
                    report["excluded_synthetic_probe_count"] += 1
                    continue
                # Query metadata only for this explicitly matching own notebook.
                # The server response's code blob is neither logged nor saved.
                def get_metadata():
                    from kaggle.api.kaggle_api_extended import ApiGetKernelRequest
                    owner, slug = ref.split("/", 1)
                    query = ApiGetKernelRequest()
                    query.user_name, query.kernel_slug = owner, slug
                    with api.build_kaggle_client() as client:
                        return client.kernels.kernels_api_client.get_kernel(query).metadata
                meta = private_call(get_metadata)
                report["matching_reference_notebooks"].append({"ref": ref, "title": title,
                    "is_private": field(meta, "is_private"),
                    "dataset_sources": field(meta, "dataset_data_sources") or [],
                    "kernel_sources": field(meta, "kernel_data_sources") or []})
            matches = len(report["matching_datasets"]) + len(report["matching_reference_notebooks"])
            report["status"] = "MATCHES_REQUIRE_PRIVATE_INPUT_REVIEW" if matches else "NO_MATCH_IN_BOUNDED_ACCOUNT_SEARCH"
            return 0
    except BaseException as exc:
        report["status"] = "DISCOVERY_BLOCKED_OR_FAILED"
        report["error_type"] = type(exc).__name__
        message = str(exc).replace(token, "[REDACTED]") if token else str(exc)
        report["sanitized_error"] = re.sub(r"KG(?:AT|RT)_[A-Za-z0-9_-]+", "[REDACTED]", message)[:1000]
        return 1
    finally:
        signal.alarm(0)
        report["elapsed_seconds"] = time.monotonic() - started
        text = json.dumps(report, indent=2) + "\n"
        if token and token in text:
            raise RuntimeError("Credential appeared in discovery output")
        (args.out / "reference_discovery.json").write_text(text)
        print(json.dumps({"status": report["status"], "datasets": len(report["matching_datasets"]),
                          "reference_notebooks": len(report["matching_reference_notebooks"])}))


if __name__ == "__main__":
    raise SystemExit(main())
