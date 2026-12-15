"""Generate a private key inside private Kaggle output; print public metadata only."""
import hashlib
import json
import os
from pathlib import Path
import signal
import time

NONCE = "__GRAVITY_KEY_NONCE__"
started = time.monotonic()
metadata = {"schema": "gravity-private-key-handoff/1", "nonce": NONCE,
            "status": "STARTED", "gpu_computation_performed": False,
            "reference_pixels_loaded": False, "private_key_exported_to_github": False}


def deadline(signum, frame):
    raise TimeoutError("Private CPU key generation exceeded the local budget")


try:
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(120)
    import cryptography
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    output = Path("/kaggle/working")
    output.mkdir(parents=True, exist_ok=True)
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    private_bytes = private_key.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    # This file is deliberately retained ONLY in private Kaggle kernel outputs.
    descriptor = os.open(str(output / "private_key.pem"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as destination:
        destination.write(private_bytes)
    public_key = private_key.public_key()
    public_bytes = public_key.public_bytes(serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo)
    public_der = public_key.public_bytes(serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo)
    (output / "public_key.pem").write_bytes(public_bytes)
    metadata.update(status="PASS", algorithm="RSA", key_size_bits=3072,
        public_exponent=65537, public_key_pem_sha256=hashlib.sha256(public_bytes).hexdigest(),
        key_id_sha256=hashlib.sha256(public_der).hexdigest(),
        cryptography_version=cryptography.__version__,
        wrapped_key_algorithm="RSA-OAEP-SHA256", payload_algorithm="AES-256-GCM",
        future_private_kernel_source_file="private_key.pem")
except BaseException as exc:
    metadata["status"] = "ERROR"
    metadata["error_type"] = type(exc).__name__
finally:
    signal.alarm(0)
    metadata["elapsed_seconds"] = time.monotonic() - started
    Path("/kaggle/working/public_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata, sort_keys=True))
