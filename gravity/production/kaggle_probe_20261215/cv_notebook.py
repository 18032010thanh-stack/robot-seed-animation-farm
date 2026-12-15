"""Private bounded CV analysis. Decrypted pixels never become public output."""
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import signal
import tempfile
import time
import zipfile

CIPHERTEXT_B64 = "__CIPHERTEXT_B64__"
ENVELOPE_B64 = "__ENVELOPE_B64__"
RUN_NONCE = "__RUN_NONCE__"
KEY_SOURCE_SLUG = "gravity-cv-private-key-20261215"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def deadline(signum, frame):
    raise TimeoutError("Private CV analysis exceeded its 150-second local budget")


def safe_failure(exc):
    """Return types and code locations; never messages, locals or input arrays."""
    text = str(exc).lower()
    categories = [("cuda_allocator_not_initialized", "invalid device argument"),
        ("out_of_memory", "out of memory"), ("tensor_dtype_mismatch", "same dtype"),
        ("tensor_dtype_mismatch", "expected scalar type"), ("cuda_kernel_unavailable", "no kernel image"),
        ("cudnn_execution", "cudnn"), ("tensor_shape", "size of tensor")]
    sites, trace = [], exc.__traceback__
    while trace is not None:
        sites.append({"function": trace.tb_frame.f_code.co_name[:80], "line": trace.tb_lineno})
        trace = trace.tb_next
    return {"error_type": type(exc).__name__, "error_category": next((name for name, pattern in categories if pattern in text), "unclassified"),
        "call_sites": sites[-6:]}


def analyze_archive(archive_bytes, device_override=None, progress=None):
    outcome = progress if progress is not None else {}
    outcome["active_phase"] = "library_import"
    import numpy as np
    import cv2
    import torch
    import torch.nn.functional as F
    cv2.setNumThreads(2)
    torch.set_num_threads(2)
    device = torch.device(device_override or ("cuda:0" if torch.cuda.is_available() else "cpu"))
    outcome.update({"input_archive_sha256": digest(archive_bytes), "device": str(device),
        "gpu_operations_executed": False, "versions": {"torch": str(torch.__version__),
        "cuda_runtime": torch.version.cuda, "opencv": cv2.__version__, "numpy": np.__version__},
        "cuda_available": bool(torch.cuda.is_available()), "cuda_device_count": int(torch.cuda.device_count()),
        "cuda_device_names": [], "tasks": {}, "task_wall_seconds": {}, "task_execution_status": {},
        "gpu_completed_tasks": [], "automatic_visual_approval": False})
    outcome["active_phase"] = "private_input_verification"
    archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    if sum(info.file_size for info in archive.infolist()) > 20_000_000:
        raise ValueError("Private archive exceeds the approved decompressed budget")
    if any(Path(info.filename).is_absolute() or ".." in Path(info.filename).parts for info in archive.infolist()):
        raise ValueError("Unsafe private archive path")
    manifest = json.loads(archive.read("PRIVATE_MANIFEST.json"))
    if manifest.get("schema") != "gravity-private-real-cv-batch/1" or manifest.get("private") is not True:
        raise ValueError("Unexpected private analysis manifest")
    for row in manifest["files"]:
        content = archive.read(row["path"])
        if len(content) != row["bytes"] or digest(content) != row["sha256"]:
            raise ValueError("Private input digest mismatch")
    outcome["verified_input_file_count"] = len(manifest["files"])
    outcome["manifest_sha256"] = digest(archive.read("PRIVATE_MANIFEST.json"))
    outcome["fps"] = manifest["fps"]

    def image(name):
        value = cv2.imdecode(np.frombuffer(archive.read(name), dtype=np.uint8), cv2.IMREAD_COLOR)
        if value is None:
            raise ValueError("A declared private image could not be decoded")
        return cv2.cvtColor(value, cv2.COLOR_BGR2RGB)

    def tensor(rgb, target_size=None):
        value = torch.from_numpy(np.ascontiguousarray(rgb)).permute(2, 0, 1).unsqueeze(0).to(device=device, dtype=torch.float32) / 255
        if target_size and tuple(value.shape[-2:]) != tuple(target_size):
            value = F.interpolate(value, size=target_size, mode="bilinear", align_corners=False)
        return value

    weights = kx = ky = None

    def luminance(rgb):
        return (rgb * weights).sum(1, keepdim=True)

    def edges(gray):
        gx, gy = F.conv2d(gray, kx, padding=1), F.conv2d(gray, ky, padding=1)
        return torch.sqrt(gx * gx + gy * gy + 1e-12)

    def stats(rgb):
        gray = luminance(rgb)
        edge = edges(gray)
        quantiles = torch.quantile(gray.flatten(), torch.tensor([.05, .5, .95], device=device, dtype=gray.dtype))
        return {"mean_luminance_srgb": float(gray.mean()), "std_luminance_srgb": float(gray.std(unbiased=False)),
            "p05_luminance": float(quantiles[0]), "p50_luminance": float(quantiles[1]), "p95_luminance": float(quantiles[2]),
            "fraction_luminance_ge_0_8": float((gray >= .8).float().mean()),
            "fraction_luminance_ge_0_9": float((gray >= .9).float().mean()),
            "fraction_luminance_ge_0_97": float((gray >= .97).float().mean()),
            "fraction_any_channel_ge_0_99": float((rgb.amax(1) >= .99).float().mean()),
            "mean_rgb": [float(v) for v in rgb.mean((0, 2, 3))],
            "std_rgb": [float(v) for v in rgb.std((0, 2, 3), unbiased=False)],
            "mean_chroma_range": float((rgb.amax(1) - rgb.amin(1)).mean()),
            "mean_sobel_magnitude": float(edge.mean()),
            "fraction_sobel_gt_0_08": float((edge > .08).float().mean())}

    def compare(reference, candidate):
        a, b = luminance(reference), luminance(candidate)
        ea, eb = edges(a), edges(b)
        mu_a, mu_b = F.avg_pool2d(a, 11, 1), F.avg_pool2d(b, 11, 1)
        va = F.avg_pool2d(a * a, 11, 1) - mu_a * mu_a
        vb = F.avg_pool2d(b * b, 11, 1) - mu_b * mu_b
        cov = F.avg_pool2d(a * b, 11, 1) - mu_a * mu_b
        ssim = ((2 * mu_a * mu_b + .01 ** 2) * (2 * cov + .03 ** 2) /
                ((mu_a ** 2 + mu_b ** 2 + .01 ** 2) * (va + vb + .03 ** 2)))
        ha = torch.histc(a, bins=32, min=0, max=1); ha = ha / ha.sum()
        hb = torch.histc(b, bins=32, min=0, max=1); hb = hb / hb.sum()
        middle = (ha + hb) / 2
        js = .5 * ((ha * ((ha + 1e-12) / (middle + 1e-12)).log()).sum() +
                   (hb * ((hb + 1e-12) / (middle + 1e-12)).log()).sum())
        denominator = torch.linalg.vector_norm(ea) * torch.linalg.vector_norm(eb)
        return {"luminance_mae": float((a - b).abs().mean()), "rgb_mae": float((reference - candidate).abs().mean()),
            "sobel_magnitude_mae": float((ea - eb).abs().mean()),
            "sobel_spatial_cosine": float((ea * eb).sum() / denominator) if float(denominator) > 0 else None,
            "luminance_histogram_js_divergence_nats": float(js), "ssim_luminance_uniform_11x11": float(ssim.mean())}

    def timed(name, function, use_gpu=False):
        outcome["active_phase"] = name
        tick = time.monotonic()
        try:
            if use_gpu and device.type == "cuda": torch.cuda.synchronize(device)
            value = function()
            if use_gpu and device.type == "cuda": torch.cuda.synchronize(device)
            outcome["tasks"][name] = value
            outcome["task_execution_status"][name] = "COMPLETE_METRICS"
            if use_gpu and device.type == "cuda": outcome["gpu_completed_tasks"].append(name)
        except Exception as exc:
            outcome["tasks"][name] = {"status": "TASK_ERROR", **safe_failure(exc)}
            outcome["task_execution_status"][name] = "ERROR"
            if isinstance(exc, TimeoutError): raise
        finally:
            outcome["task_wall_seconds"][name] = time.monotonic() - tick

    def lighting():
        task = manifest["tasks"]["lighting"]
        source = image(task["source"]); h, w = source.shape[:2]
        x0, y0, x1, y1 = task["roi_normalized"]
        crop = (slice(round(y0 * h), round(y1 * h)), slice(round(x0 * w), round(x1 * w)))
        ref = tensor(source)[:, :, crop[0], crop[1]]
        rows = []
        for number, name in enumerate(task["candidates"]):
            raw = image(name); candidate = tensor(raw, (h, w))[:, :, crop[0], crop[1]]
            rows.append({"candidate_number": number, "candidate_role": "known_bright_pool_R01" if number == 0 else "relief_candidate_R03",
                "original_size_wh": [raw.shape[1], raw.shape[0]], "stats": stats(candidate), "comparison_to_source": compare(ref, candidate)})
        return {"device": str(device), "source_size_wh": [w, h], "roi_normalized_xyxy": task["roi_normalized"],
            "luminance_definition": "Rec709 coefficients applied to normalized encoded sRGB; not linear radiance",
            "registration": "None; candidate dimensions normalized to source using bilinear sampling",
            "source_stats": stats(ref), "candidates": rows,
            "interpretation": "Descriptive lighting/edge differences only. Camera, anatomy and geometry differences confound spatial similarity; no approval or automatic winner."}

    def face():
        task = manifest["tasks"]["face"]
        raw_source, raw_candidate = image(task["source"]), image(task["candidate"])
        ref = tensor(raw_source); cand = tensor(raw_candidate, raw_source.shape[:2])
        return {"device": str(device), "source_size_wh": [raw_source.shape[1], raw_source.shape[0]],
            "candidate_original_size_wh": [raw_candidate.shape[1], raw_candidate.shape[0]],
            "registration": "Only size normalization; no landmark alignment or identity model",
            "source_stats": stats(ref), "candidate_stats": stats(cand), "comparison": compare(ref, cand),
            "automatic_identity_or_visual_approval": False}

    def eye_features(rgb, roi):
        x0, y0, x1, y1 = roi
        if not (0 <= x0 < x1 <= rgb.shape[1] and 0 <= y0 < y1 <= rgb.shape[0]):
            raise ValueError("Eye ROI lies outside the supplied crop")
        patch = rgb[y0:y1, x0:x1].astype(np.float32) / 255
        gray = patch @ np.array([.2126, .7152, .0722], dtype=np.float32)
        dark = gray < .25
        ys = np.nonzero(dark)[0]
        contrast = float(np.quantile(gray, .9) - np.quantile(gray, .1))
        return {"dark_fraction_luma_lt_0_25": float(dark.mean()), "dark_fraction_luma_lt_0_35": float((gray < .35).mean()),
            "bright_fraction_luma_gt_0_7": float((gray > .7).mean()), "vertical_dark_spread_px": float(np.std(ys)) if len(ys) else 0.0,
            "contrast_p90_minus_p10": contrast, "dark_pixel_count": int(dark.sum()),
            "signal_quality_heuristic": float(min(1, contrast / .3) * min(1, len(ys) / 100))}

    def blink():
        task = manifest["tasks"]["blink"]; first, last = task["source_frames"]
        rows = []
        for frame in range(first, last + 1):
            rgb = image(f"source_eyes/F{frame:06d}.png")
            rows.append({"frame": frame, **{side: eye_features(rgb, task[side + "_roi_xyxy"]) for side in ["left", "right"]}})
        changes = []
        for before, after in zip(rows, rows[1:]):
            scores = []
            for side in ["left", "right"]:
                area_delta = abs(after[side]["dark_fraction_luma_lt_0_25"] - before[side]["dark_fraction_luma_lt_0_25"])
                spread_delta = abs(after[side]["vertical_dark_spread_px"] - before[side]["vertical_dark_spread_px"])
                scores.append(area_delta + spread_delta / 76)
            changes.append({"from_frame": before["frame"], "to_frame": after["frame"], "left_change_score": scores[0],
                "right_change_score": scores[1], "bilateral_change_score": min(scores),
                "signal_quality_heuristic": min(after["left"]["signal_quality_heuristic"], after["right"]["signal_quality_heuristic"])})
        values = np.array([r["bilateral_change_score"] for r in changes])
        threshold = float(np.quantile(values, .9)) if len(values) else 0
        candidates = [r for r in changes if r["bilateral_change_score"] >= max(.008, threshold)]
        native_rows = []
        for frame in task["native_samples"]:
            rgb = image(f"native_F{frame:06d}_eyes.png")
            native_rows.append({"frame": frame, **{side: eye_features(rgb, task[side + "_roi_xyxy"]) for side in ["left", "right"]}})
        return {"device": "cpu/numpy", "source_rows": rows, "native_rows": native_rows, "changes": changes,
            "candidate_transition_pairs_for_manual_review": candidates,
            "method": "Fixed-ROI dark area and vertical ink spread, with bilateral temporal change ranking; no eyelid or semantic model",
            "confidence_kind": "Heuristic contrast/support score, not a calibrated probability",
            "limitations": "Eyebrows, moving crops, compression, highlights and pupils can alter these scalars. Candidate transitions are not classified blinks or closed frames.",
            "closed_frame_labels_forced": False, "manual_validation_required": True}

    def motion():
        task = manifest["tasks"]["motion"]; first, last = task["source_frames"]
        decoded = []
        # The source clip exists only in temporary private scratch, never output.
        with tempfile.TemporaryDirectory(prefix="gravity-cv-private-video-", dir="/tmp") as temporary:
            video = Path(temporary) / "private_input.mp4"; video.write_bytes(archive.read(task["clip"]))
            capture = cv2.VideoCapture(str(video)); reported_fps = capture.get(cv2.CAP_PROP_FPS)
            while len(decoded) <= last - first + 1:
                ok, frame = capture.read()
                if not ok: break
                decoded.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
            capture.release()
        if len(decoded) != last - first + 1:
            return {"status": "TRACKING_NOT_RUN", "failure_reason": "unexpected_decoded_frame_count", "decoded_frames": len(decoded)}
        initial = np.array(task["approximate_initial_head_center_xy"], dtype=np.float32)
        radius = int(task["initial_head_radius"])
        mask = np.zeros_like(decoded[0]); cv2.circle(mask, tuple(np.rint(initial).astype(int)), radius, 255, -1)
        points = cv2.goodFeaturesToTrack(decoded[0], maxCorners=80, qualityLevel=.01, minDistance=3, mask=mask, blockSize=5)
        count = 0 if points is None else len(points)
        center = initial.copy(); rows = [{"frame": first, "center_xy": [float(v) for v in center], "status": "APPROXIMATE_MANUAL_SEED", "features": count}]
        failed = count < 6; failure_frame = first if failed else None
        failure_reason = "insufficient_initial_features" if failed else None
        for index in range(1, len(decoded)):
            frame_id = first + index
            if failed:
                rows.append({"frame": frame_id, "status": "UNAVAILABLE_AFTER_TRACKING_FAILURE", "center_xy": None})
                continue
            forward, status, errors = cv2.calcOpticalFlowPyrLK(decoded[index - 1], decoded[index], points, None,
                winSize=(21, 21), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, .01))
            reason = None
            if forward is None or status is None:
                reason = "forward_optical_flow_failed"
            else:
                backward, back_status, _ = cv2.calcOpticalFlowPyrLK(decoded[index], decoded[index - 1], forward, None,
                    winSize=(21, 21), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, .01))
                if backward is None or back_status is None:
                    reason = "backward_optical_flow_failed"
                else:
                    fb = np.linalg.norm(points.reshape(-1, 2) - backward.reshape(-1, 2), axis=1)
                    xy = forward.reshape(-1, 2); h, w = decoded[index].shape
                    valid = ((status.ravel() == 1) & (back_status.ravel() == 1) & np.isfinite(xy).all(1)
                        & (fb < 1.5) & (errors.ravel() < 25) & (xy[:, 0] >= 0) & (xy[:, 0] < w) & (xy[:, 1] >= 0) & (xy[:, 1] < h))
                    if int(valid.sum()) < 6:
                        reason = "insufficient_bidirectionally_valid_tracks"
                    else:
                        old, new = points.reshape(-1, 2)[valid], xy[valid]
                        matrix, inliers = cv2.estimateAffinePartial2D(old, new, method=cv2.RANSAC,
                            ransacReprojThreshold=2.0, maxIters=1000, confidence=.99)
                        if matrix is None or inliers is None or int(inliers.sum()) < 6:
                            reason = "insufficient_ransac_inliers"
                        else:
                            inside = inliers.ravel().astype(bool); ratio = float(inside.mean())
                            predicted = matrix[:, :2] @ center + matrix[:, 2]
                            scale = float(math.hypot(matrix[0, 0], matrix[1, 0]))
                            if ratio < .5 or not .5 <= scale <= 2 or not (0 <= predicted[0] < w and 0 <= predicted[1] < h):
                                reason = "unstable_or_out_of_frame_transform"
                            else:
                                median_fb = float(np.median(fb[valid][inside])); delta = predicted - center
                                center = predicted.astype(np.float32); points = new[inside].astype(np.float32).reshape(-1, 1, 2)
                                rows.append({"frame": frame_id, "status": "TRACKED_FEATURE_REGION_NOT_SEMANTICALLY_VERIFIED",
                                    "center_xy": [float(v) for v in center], "translation_xy": [float(v) for v in delta],
                                    "valid_tracks": int(valid.sum()), "ransac_inliers": int(inside.sum()), "inlier_fraction": ratio,
                                    "scale_per_frame": scale, "median_forward_backward_error_px": median_fb,
                                    "confidence_heuristic": float(min(1, int(inside.sum()) / 20) * ratio * math.exp(-median_fb / 1.5))})
            if reason:
                failed, failure_frame, failure_reason = True, frame_id, reason
                rows.append({"frame": frame_id, "status": "TRACKING_FAILED", "failure_reason": reason, "center_xy": None})
        return {"device": "cpu/opencv", "method": "KLT forward/backward tracking plus partial-affine RANSAC; no reseeding or interpolated positions after failure",
            "decoded_frames": len(decoded), "decoded_fps": reported_fps, "initial_feature_count": count,
            "status": "TRACKING_FAILED" if failed else "ALL_FEATURE_STEPS_TRACKED",
            "failure_frame": failure_frame, "failure_reason": failure_reason, "rows": rows,
            "limitations": "Initial head seed is approximate. Features can follow nearby background; coordinates are not verified anatomical landmarks.",
            "manual_validation_required": True}

    # Independent CPU tasks survive an unrelated GPU metric failure.
    timed("blink", blink)
    timed("motion", motion)
    outcome["active_phase"] = "gpu_initialization"
    try:
        if device.type == "cuda":
            # is_available() does not initialize the CUDA caching allocator.
            # Allocate before resetting statistics; otherwise reset can reject
            # even a valid cuda:0 device before the first CUDA allocation.
            torch.cuda.init()
            warmup = torch.empty(1, device=device)
            torch.cuda.synchronize(device)
            del warmup
            torch.cuda.reset_peak_memory_stats(device)
            outcome["cuda_device_names"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
        weights = torch.tensor([.2126, .7152, .0722], device=device, dtype=torch.float32).view(1, 3, 1, 1)
        kx = torch.tensor([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], device=device, dtype=torch.float32).view(1, 1, 3, 3) / 8
        ky = kx.transpose(2, 3).contiguous()
        timed("lighting", lighting, use_gpu=True)
        timed("face", face, use_gpu=True)
        if device.type == "cuda": outcome["gpu_peak_allocated_bytes"] = int(torch.cuda.max_memory_allocated(device))
    except Exception as exc:
        outcome["gpu_initialization_error"] = safe_failure(exc)
        for name in ("lighting", "face"):
            if name not in outcome["tasks"]:
                outcome["tasks"][name] = {"status": "NOT_RUN_GPU_INITIALIZATION_FAILED", **safe_failure(exc)}
                outcome["task_execution_status"][name] = "ERROR"
        if isinstance(exc, TimeoutError): raise
    outcome["gpu_operations_executed"] = bool(outcome["gpu_completed_tasks"])
    outcome["active_phase"] = "complete"
    archive.close()
    return outcome


def main():
    started = time.monotonic()
    result = {"schema": "gravity-private-real-cv-result/1", "nonce": RUN_NONCE, "status": "STARTED",
        "source_pixels_processed_only_inside_private_kaggle": True, "source_pixels_exported": False,
        "private_key_exported": False, "blender_executed": False, "automatic_visual_approval": False}
    signal.signal(signal.SIGALRM, deadline); signal.alarm(150)
    try:
        result["phase"] = "cryptography_import"
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        result["phase"] = "ciphertext_identity"
        envelope = json.loads(base64.b64decode(ENVELOPE_B64))
        ciphertext = base64.b64decode(CIPHERTEXT_B64, validate=True)
        if digest(ciphertext) != envelope["ciphertext_sha256"]:
            raise ValueError("Ciphertext digest mismatch")
        # Kaggle can nest attached notebook outputs under notebooks/owner/slug.
        # This notebook has exactly one approved kernel_source and no datasets.
        result["phase"] = "private_key_mount"
        keys = [p for p in Path("/kaggle/input").rglob("private_key.pem") if p.is_file()]
        result["private_key_mount_match_count"] = len(keys)
        if len(keys) != 1:
            raise ValueError("Expected exactly one private key source mount")
        result["private_key_mount_depth"] = len(keys[0].relative_to("/kaggle/input").parts)
        if keys[0].stat().st_size > 16384:
            raise ValueError("Unexpected private key file size")
        result["phase"] = "private_key_identity"
        private = serialization.load_pem_private_key(keys[0].read_bytes(), password=None)
        public_der = private.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
        if digest(public_der) != envelope["key_id_sha256"]:
            raise ValueError("Private source key does not match the public handoff identity")
        result["phase"] = "key_unwrap"
        key = private.decrypt(base64.b64decode(envelope["wrapped_key_b64"]),
            padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
        result["phase"] = "authenticated_archive_decryption"
        plaintext = AESGCM(key).decrypt(base64.b64decode(envelope["nonce_b64"]), ciphertext, base64.b64decode(envelope["aad_b64"]))
        if digest(plaintext) != envelope["plaintext_sha256"]:
            raise ValueError("Decrypted archive digest mismatch")
        result["decrypt_and_verify_seconds"] = time.monotonic() - started
        result["ciphertext_sha256"] = envelope["ciphertext_sha256"]
        result["key_id_sha256"] = envelope["key_id_sha256"]
        result["phase"] = "private_cv_analysis"
        result["analysis"] = {}
        tick = time.monotonic(); analyze_archive(plaintext, progress=result["analysis"])
        result["analysis_seconds"] = time.monotonic() - tick
        complete = all(result["analysis"]["task_execution_status"].get(n) == "COMPLETE_METRICS" for n in ("blink", "motion", "lighting", "face"))
        result["status"] = "COMPLETE_ANALYSIS_CANDIDATE_ONLY" if complete else "PARTIAL_ANALYSIS_CANDIDATE_ONLY"
        result["phase"] = "complete"
    except BaseException as exc:
        result["status"] = "ANALYSIS_ERROR"
        result.update(safe_failure(exc))
        # No exception message, traceback, arrays or input bytes enter public output.
    finally:
        signal.alarm(0)
        result["notebook_elapsed_seconds"] = time.monotonic() - started
        destination = Path("/kaggle/working/cv_metrics.json")
        destination.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(json.dumps({"status": result["status"], "elapsed_seconds": result["notebook_elapsed_seconds"],
                          "source_pixels_exported": False, "private_key_exported": False}))


if __name__ == "__main__":
    main()
