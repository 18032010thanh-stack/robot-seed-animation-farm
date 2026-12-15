"""Synthetic CV/ML probe executed inside one private Kaggle notebook.

No credentials, project images, Blender code or network inputs are used here.
The workflow substitutes only the public request nonce before submission.
"""
import json
import math
from pathlib import Path
import platform
import signal
import time

NONCE = "__GRAVITY_PROBE_NONCE__"
started = time.monotonic()
result = {"schema": "gravity-kaggle-synthetic-cv/1", "nonce": NONCE,
          "purpose": "synthetic_cv_ml_only", "source_pixels_loaded": False,
          "blender_executed": False, "python": platform.python_version(),
          "status": "STARTED", "gpu_verified": False}


def deadline(signum, frame):
    raise TimeoutError("Synthetic probe exceeded its 150-second local budget")


try:
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(150)
    import torch
    torch.set_num_threads(2)
    torch.manual_seed(20261215)
    result["torch_version"] = str(torch.__version__)
    result["cuda_runtime_version"] = torch.version.cuda
    result["cudnn_version"] = torch.backends.cudnn.version()
    result["cuda_available"] = bool(torch.cuda.is_available())
    result["cuda_device_count"] = int(torch.cuda.device_count())
    result["cuda_device_names"] = [torch.cuda.get_device_name(i)
                                    for i in range(torch.cuda.device_count())]
    # A generated RGB image batch and an actual convolutional vision operation.
    cpu_input = torch.randn(8, 3, 96, 96)
    model = torch.nn.Sequential(torch.nn.Conv2d(3, 16, 3, padding=1),
                                torch.nn.ReLU(),
                                torch.nn.Conv2d(16, 8, 3, padding=1)).eval()
    with torch.inference_mode():
        cpu_tick = time.monotonic()
        cpu_output = model(cpu_input)
        result["cpu_convolution_seconds"] = time.monotonic() - cpu_tick
        result["cpu_output_shape"] = list(cpu_output.shape)
        result["cpu_output_finite"] = bool(torch.isfinite(cpu_output).all())
        if not result["cuda_available"]:
            result["status"] = "GPU_NOT_AVAILABLE"
        else:
            device = torch.device("cuda:0")
            gpu_model = model.to(device)
            gpu_input = cpu_input.to(device)
            for _ in range(3):
                gpu_output = gpu_model(gpu_input)
            torch.cuda.synchronize()
            tick = time.monotonic()
            for _ in range(20):
                gpu_output = gpu_model(gpu_input)
            torch.cuda.synchronize()
            result["gpu_convolution_20_iterations_seconds"] = time.monotonic() - tick
            result["gpu_output_shape"] = list(gpu_output.shape)
            result["gpu_output_device"] = str(gpu_output.device)
            result["gpu_output_finite"] = bool(torch.isfinite(gpu_output).all().item())
            result["gpu_output_checksum"] = float(gpu_output.sum().item())
            result["gpu_peak_allocated_bytes"] = int(torch.cuda.max_memory_allocated())
            result["gpu_cpu_max_abs_difference"] = float(
                (gpu_output.cpu() - cpu_output).abs().max().item())
            result["gpu_verified"] = (result["gpu_output_finite"]
                                      and result["gpu_output_device"].startswith("cuda")
                                      and math.isfinite(result["gpu_output_checksum"]))
            result["status"] = "PASS" if result["gpu_verified"] else "GPU_COMPUTE_FAILED"
except BaseException as exc:
    result["status"] = "ERROR"
    result["error_type"] = type(exc).__name__
finally:
    signal.alarm(0)
    result["elapsed_seconds"] = time.monotonic() - started
    destination = Path("/kaggle/working/probe_result.json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
