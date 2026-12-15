"""Build once and render the native F8568..8743 hand, cleaner and sign sequence."""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('renewal_reveal8568_art', HERE / 'art.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    freeze = json.loads((HERE / 'SOURCE_FREEZE.json').read_text())
    result = []
    for name, expected in freeze['source_pins'].items():
        actual = sha(ROOT / name)
        if actual != expected:
            raise RuntimeError('Native source freeze mismatch: ' + name)
        result.append({'path': name, 'sha256': actual})
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--frames', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--width', type=int, default=1920)
    p.add_argument('--height', type=int, default=1080)
    p.add_argument('--samples', type=int, default=16)
    p.add_argument('--threads', type=int, default=3)
    p.add_argument('--save-native', action='store_true')
    p.add_argument('--no-denoise', action='store_true')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    frames = list(map(int, args.frames.split(',')))
    if not frames or frames != sorted(set(frames)) or not set(frames) <= set(range(8568, 8590)):
        raise ValueError('R07 permits hand-only frames8568..8589')
    if not 1 <= args.threads <= 8:
        raise ValueError('Threads must be in1..8')
    if args.width * 9 != args.height * 16:
        raise ValueError('The exact16:9 camera must be preserved')
    sources = source_hashes()
    args.out.mkdir(parents=True, exist_ok=True)
    evidence = args.out / 'native_evidence'
    evidence.mkdir(exist_ok=True)
    print('RENEWAL_REVEAL8568_BUILD_START', flush=True)
    started = time.perf_counter()
    scene = A.E.lib.init_scene('RENEWAL_REVEAL8568_NATIVE', args, A.FIRST, A.LAST)
    scene.cycles.use_denoising = not args.no_denoise
    scene.cycles.transparent_max_bounces = 96
    rig = A.build()
    build_seconds = time.perf_counter() - started
    if any(image.source == 'FILE' and image.filepath for image in bpy.data.images):
        raise RuntimeError('File-based raster production inputs are forbidden')
    scene['quality_status'] = 'HOLD_NATIVE_CANDIDATE_NOT_FINAL'
    scene['reference_comparison_scope'] = 'Five source editorial shots; private sparse action, typography and camera inspection'
    scene['native_source_freeze_sha256'] = sha(HERE / 'SOURCE_FREEZE.json')
    receipt = {
        'schema': 'gravity-renewal-reveal8568-native/1',
        'backend': 'github' if os.getenv('GITHUB_ACTIONS') else 'cloud',
        'source_scope': [8568, 8589], 'inherited_scene_scope': [A.FIRST, A.LAST], 'requested_frames': frames,
        'source_files': sources, 'source_pixels_loaded': False, 'ai_images': False,
        'scene_build_count': 1, 'build_seconds': build_seconds,
        'native_object_count': rig['objects'], 'native_mesh_vertices': rig['mesh_vertices'],
        'native_control_key_counts': {'room': len(A.ROOM_KEYS), 'shots': len(A.SHOTS), 'child_finger_chains': 3, 'cleaner_arm_chains': 2},
        'authored_shots': A.SHOTS, 'native_geometry_rebuilt_per_frame': False,
        'render': {'size': [args.width, args.height], 'fps': '30/1', 'samples': args.samples,
                   'engine': 'CYCLES', 'threads': args.threads, 'denoise': not args.no_denoise},
        'visual_status': 'HOLD', 'final_approved_frames': 0, 'frames': [],
    }
    if args.save_native:
        checkpoint = evidence / 'RENEWAL_REVEAL8568_F008568_F008743_NATIVE.blend'
        scene.frame_set(A.FIRST)
        bpy.ops.wm.save_as_mainfile(filepath=str(checkpoint), compress=True)
        receipt['native_checkpoint'] = {'path': checkpoint.name, 'bytes': checkpoint.stat().st_size,
                                        'sha256': sha(checkpoint), 'saved_before_first_render': True}
    (evidence / 'render_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print('RENEWAL_REVEAL8568_BUILD_COMPLETE', json.dumps({'seconds': build_seconds, 'objects': rig['objects'], 'vertices': rig['mesh_vertices']}), flush=True)
    for frame in frames:
        path = args.out / f'F{frame:06d}.png'
        if path.exists():
            raise RuntimeError('Refusing to overwrite native evidence: ' + path.name)
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        scene.render.filepath = str(path)
        began = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        receipt['frames'].append({'frame': frame, 'path': path.name, 'bytes': path.stat().st_size,
                                  'sha256': sha(path), 'render_seconds': time.perf_counter() - began})
        (evidence / 'render_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        print('RENEWAL_REVEAL8568_FRAME_COMPLETE', frame, flush=True)
    print('RENEWAL_REVEAL8568_COMPLETE', frames, flush=True)


if __name__ == '__main__':
    main()
