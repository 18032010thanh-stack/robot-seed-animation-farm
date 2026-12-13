"""Build the isolated V1 hybrid candidate in the actual volumetric chamber.

All image rendering is guarded to GitHub Actions. Local --build-only is
limited to native scene construction, rig/depth proofs and .blend saving.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.path.insert(0, str(GRAVITY)); sys.path.insert(0, str(GRAVITY/'legacy_contours'))
sys.path.insert(0, str(HERE))

import bpy
from mathutils import Matrix, Vector
import native_canvas
sys.modules['ink'] = native_canvas
from build_volume import build_scene, source_id
from volumetric.character import set_pose, _rise_targets
from volumetric.camera import set_camera
from rise_hybrid import build_frame, hide_support_from_camera, visibility_keys, source_identity


def _linear(owner):
    if owner.animation_data and owner.animation_data.action:
        for curve in owner.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'LINEAR'


def _root_key_before_pose(rig, frame):
    # RISE has a stationary root object. Insert its keys before set_pose's
    # depsgraph update, so a previous action cannot restore stale staging.
    rig.location = (0., 0., 0.); rig.rotation_mode = 'XYZ'
    rig.rotation_euler = (0., 0., 0.); rig.scale = (1., 1., 1.)
    for path in ('location', 'rotation_euler', 'scale'):
        rig.keyframe_insert(data_path=path, frame=frame)


def _verify_native(scene, frame, expected, actor_name, active_names):
    # No pose setter or staging callback here: test native animation alone.
    scene.frame_set(frame); bpy.context.view_layer.update()
    rig = bpy.data.objects[actor_name]
    root_error = max(abs(rig.matrix_world[r][c]-expected['root'][r][c]) for r in range(4) for c in range(4))
    head = rig.matrix_world@rig.pose.bones['head'].head
    head_error = (head-Vector(expected['head'])).length
    if root_error > 1.e-6 or head_error > 1.e-5:
        raise RuntimeError(f'Native animation root/world-head mismatch F{frame}: {root_error}, {head_error}')
    objects = [bpy.data.objects[name] for name in active_names]
    if not objects or any(obj.hide_render for obj in objects):
        raise RuntimeError(f'Expected native art state is not visible at F{frame}')
    foreign = [obj.name for obj in scene.objects if obj.get('gravity_hybrid_version')
               and obj.get('gravity_source_frame') != frame and not obj.hide_render]
    if foreign:
        raise RuntimeError('Mixed frame art states: '+','.join(foreign[:5]))
    return {'frame': frame, 'root_matrix_max_error': root_error,
            'world_head_max_error_m': head_error, 'visible_art_objects': len(objects)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=8058); parser.add_argument('--end', type=int, default=8117)
    parser.add_argument('--frames', help='Optional comma-separated keys within the baked interval')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--build-only', action='store_true'); parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--samples', type=int, default=16); parser.add_argument('--threads', type=int, default=2)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not 8058 <= args.start <= args.end <= 8117:
        raise ValueError('RISE hybrid candidate must stay within F8058–8117')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Actual image render is authorized only on GitHub Actions')
    frames = list(range(args.start, args.end+1))
    render_frames = [int(q) for q in args.frames.split(',')] if args.frames else frames
    if any(frame not in frames for frame in render_frames):
        raise ValueError('Requested key is outside native bake interval')
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    scene, camera, room, actor, face = build_scene('rise', (args.start, args.end))
    scene.cycles.samples = args.samples
    scene.render.threads_mode = 'FIXED'; scene.render.threads = args.threads
    scene.frame_start = args.start; scene.frame_end = args.end
    expected = {}; per_frame = {}; active_names = {}; design_camera = None
    for frame in frames:
        scene.frame_set(frame)
        _root_key_before_pose(actor['rig'], frame)
        set_pose(actor, frame, 'rise', keyframe=True)
        set_camera(camera, frame, 'rise')
        for path in ('location', 'rotation_euler', 'scale'):
            camera.keyframe_insert(data_path=path, frame=frame)
        for path in ('lens', 'shift_x', 'shift_y'):
            camera.data.keyframe_insert(data_path=path, frame=frame)
        bpy.context.view_layer.update()
        root = actor['rig'].matrix_world.copy()
        head = root@actor['rig'].pose.bones['head'].head
        target_head = Vector(_rise_targets(frame)['head'])
        if (head-target_head).length > 1.e-5:
            raise RuntimeError('Actual RISE world head is not at its source pose')
        expected[frame] = {'root': [list(row) for row in root], 'head': list(head)}
        state = build_frame(scene, actor, frame, design_camera=design_camera)
        design_camera = state['design_camera']
        visibility_keys(state['objects'], frame, args.start, args.end)
        per_frame[frame] = state['receipt']; active_names[frame] = [obj.name for obj in state['objects']]
        print('HYBRID_NATIVE_STATE_BUILT', frame, state['receipt']['native_art_triangles_after'], flush=True)
    hidden = hide_support_from_camera(scene, actor)
    scene.camera = camera
    _linear(actor['rig']); _linear(camera); _linear(camera.data)
    checks = [_verify_native(scene, frame, expected[frame], actor['rig'].name, active_names[frame]) for frame in frames]
    if any(image.source in ('FILE', 'MOVIE', 'SEQUENCE') for image in bpy.data.images):
        raise RuntimeError('Hybrid candidate cannot contain reference/image-backed inputs')
    identity = source_identity()
    identity['research/rise_hybrid_r10/build_candidate.py'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    receipt = {'version': 'rise_hybrid_actual_chamber_driver_1', 'source_commit': os.environ.get('GITHUB_SHA', 'local-native-build'),
               'volumetric_dependency_sha256': source_id(), 'candidate_source_identity': identity,
               'frame_range': [args.start, args.end], 'render_frames': render_frames, 'fps': 30,
               'resolution': [1920, 1080], 'reference_pixels': 0, 'native_animation_checks': checks,
               'construction_support': hidden, 'frames': per_frame,
               'build_seconds': time.monotonic()-started, 'renders_performed': 0,
               'status': 'NATIVE_BUILD_NOT_VISUAL_PASS',
               'source_sha256': 'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'}
    actor_name = actor['rig'].name
    if args.save_scene:
        scene.frame_set(args.start)
        blend = args.out/f'rise_hybrid_{args.start}_{args.end}_animated.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
        # This checks the actual handoff artifact, with no Python callbacks.
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        scene = bpy.context.scene
        receipt['saved_scene_native_checks'] = [_verify_native(scene, frame, expected[frame], actor_name, active_names[frame]) for frame in render_frames]
    (args.out/'hybrid_build_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    if not args.build_only:
        for frame in render_frames:
            scene.frame_set(frame)
            scene.render.filepath = str(args.out/f'frame_{frame:06d}.png')
            bpy.ops.render.render(write_still=True)
            receipt['renders_performed'] += 1
            print('HYBRID_GITHUB_FRAME_RENDERED', frame, flush=True)
        receipt['status'] = 'GITHUB_NATIVE_FRAMES_RENDERED_AWAITING_SOURCE_AND_MOTION_REVIEW'
        (args.out/'hybrid_build_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
