"""Runtime-only continuation of the unchanged ceremony54 native scene.

Use an explicit bounded CPU allocation and retain the native scene before
rendering, so partial jobs can be resumed without losing their scene checkpoint.
No art, animation, sample count, resolution or shading change is introduced.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
args_after = sys.argv[sys.argv.index('--') + 1:]
runtime_parser = argparse.ArgumentParser(add_help=False)
runtime_parser.add_argument('--threads', type=int, default=3)
runtime, remaining = runtime_parser.parse_known_args(args_after)
if not 1 <= runtime.threads <= 8:
    raise ValueError('Explicit CPU allocation must remain within1..8 threads')
sys.argv = sys.argv[:sys.argv.index('--') + 1] + remaining
original = ROOT / 'chamber_ceremony_tv_6687_r01/entry.py'
spec = importlib.util.spec_from_file_location('ceremony54_original_source', original)
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
configure_original = native.D.configure
build_original = native.build


def configure(args):
    scene = configure_original(args)
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = runtime.threads
    return scene


def build(args):
    scene = build_original(args)
    if any(image.source == 'FILE' and image.filepath for image in bpy.data.images):
        raise RuntimeError('Raster production input forbidden')
    if args.save_native:
        scene.frame_set(6687)
        path = args.out / 'CEREMONY54_NATIVE.blend'
        if path.exists():
            raise RuntimeError('Preserve prior native checkpoint; choose new output')
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
        data = {
            'schema': 'gravity-ceremony54-runtime-checkpoint/1',
            'native_path': path.name,
            'native_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'native_bytes': path.stat().st_size,
            'authored_frames': [6687, 6740],
            'resolution': [scene.render.resolution_x, scene.render.resolution_y],
            'samples': scene.cycles.samples,
            'threads_mode': scene.render.threads_mode,
            'threads': scene.render.threads,
            'original_entry_sha256': hashlib.sha256(original.read_bytes()).hexdigest(),
            'runtime_entry_sha256': hashlib.sha256(HERE.read_bytes()).hexdigest(),
            'reference_image_inputs': 0,
            'quality_status': 'HOLD',
            'native_scene_saved_before_render': True,
        }
        (args.out / 'NATIVE_RUNTIME_CHECKPOINT.json').write_text(json.dumps(data, indent=2) + '\n')
        args.save_native = False
    return scene


native.D.configure = configure
native.build = build
native.main()
