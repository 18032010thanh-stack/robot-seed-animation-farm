"""Native Blender insert continuation, exact source frames8118--8143.

Run build-only locally.  Actual picture output is produced on GitHub Actions.
The retained procedural drawing is evaluated independently at each source
frame; a saved single-frame scene is never called a baked animated scene.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def source_identity():
    manifest = Path(__file__).with_name("source_closure.json")
    closure = json.loads(manifest.read_text())
    digest = hashlib.sha256()
    for name, expected in sorted(closure["files"].items()):
        raw = (ROOT / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise RuntimeError("Insert source changed after freeze: " + name)
        digest.update(name.encode())
        digest.update(raw)
    return digest.hexdigest()


def main():
    if "--build-only" not in sys.argv and os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Render this candidate on GitHub; use --build-only locally")
    identity = source_identity()
    spec = importlib.util.spec_from_file_location(
        "gravity_insert_floor_r09_art", Path(__file__).with_name("art.py"))
    art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    sys.modules["closeup_native"] = art
    import build_closeup as driver
    original_build = driver.build

    def build(frame, cfg):
        scene, receipt = original_build(frame, cfg)
        receipt.update(revision="GRAVITY_V1_INSERT_FLOOR_R09_NATIVE_FLOOR_OWNERSHIP",
                       retained_baseline="research/insert_r07/art.py",
                       source_global_frame=frame,
                       representation="native_authored_procedural_geometry",
                       saved_scene_is_single_frame=True,
                       G1=False, G2=False, G3=False)
        return scene, receipt

    driver.build = build
    driver.source_id = lambda: identity
    driver.main()


if __name__ == "__main__":
    main()
