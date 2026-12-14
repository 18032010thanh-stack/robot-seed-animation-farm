"""Independent R11 CUP art proof in the preserved native F7975 scene.

No frozen file or scope guard is changed. The retained entry constructs and
verifies F7975 with --build-only; only afterwards does this revision install
new camera artwork and the head-normal interpolation correction. Rendering
requires the actual GitHub Actions environment. There is no local render.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(GRAVITY), str(GRAVITY/'legacy_contours')]
FRAME = 7975
VERSION = 'GRAVITY_V1_CUP_R11_ART_SMOOTH_NORMAL_F7975_1'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    contract = json.loads((GRAVITY/'research/cup_7975_canary_r10e/source_closure.json').read_text())
    paths = set(contract['files'])
    paths.add('research/cup_7975_canary_r10e/source_closure.json')
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    h = hashlib.sha256(); hashes = {}
    for relative in sorted(paths):
        path = GRAVITY/relative
        digest = sha(path)
        if relative in contract['files'] and digest != contract['files'][relative]:
            raise RuntimeError('Preserved CUP base source changed: '+relative)
        h.update(relative.encode()); h.update(b'\0'); h.update(path.read_bytes())
        hashes[relative] = digest
    return h.hexdigest(), hashes


def capture_art(scene, names):
    import bpy
    deps = bpy.context.evaluated_depsgraph_get(); output = {}
    for name in names:
        obj = bpy.data.objects[name]; evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        output[name] = [tuple(evaluated.matrix_world@v.co) for v in mesh.vertices]
        evaluated.to_mesh_clear()
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=FRAME)
    parser.add_argument('--end', type=int, default=FRAME)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--source-id', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid, sources = source_identity()
    if args.source_id:
        print(sid); return
    if (args.start, args.end) != (FRAME, FRAME):
        raise ValueError('Initial R11 camera-art comparison accepts F7975 only')
    if args.out is None:
        raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('User requires actual Blender render on GitHub Actions')
    import bpy
    import math
    from research.cup_7975_canary_r10e import entry as seed
    from research.cup_r11_art import art
    started = time.monotonic()
    durable = GRAVITY/'outputs'/('volume-'+sid[:16]); durable.mkdir(parents=True, exist_ok=True)
    original_argv = sys.argv[:]
    try:
        sys.argv = [__file__, '--', '--start', str(FRAME), '--end', str(FRAME),
                    '--out', str(durable/'baseline_build_only'), '--build-only', '--save-scene']
        seed.main()
    finally:
        sys.argv = original_argv
    # The seed is a newly generated construction intermediate, not a
    # rendered payload for this revision's source identity. Keep its old
    # receipt/scene intact but outside outputs, which the workflow uploads.
    # No source file or already archived checkpoint is removed.
    baseline_sid = seed.source_identity()[0]
    baseline_dir = GRAVITY/'outputs'/('volume-'+baseline_sid[:16])
    baseline_work = Path(tempfile.mkdtemp(prefix='gravity-cup-r11-seed-'))
    for basename in ('cup_7975_7975_animated.blend', 'cup_7975_7975_animated.blend1',
                     f'F{FRAME:06d}.json'):
        item = baseline_dir/basename
        if item.is_file():
            shutil.move(str(item), str(baseline_work/basename))
    scene = next(s for s in bpy.data.scenes if s.camera and s.get('pipeline') == seed.VERSION)
    bpy.context.window.scene = scene
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    head = bpy.data.objects['GravityHeadVolume']
    bowl = {'body': bpy.data.objects.get('GravityGoldBowlClosedShell'),
            'root': bpy.data.objects.get('GravityGoldBowlRoot')}
    if bowl['body'] is None or bowl['root'] is None:
        raise RuntimeError('Expected preserved bowl objects')
    actor = {'rig': rig, 'head': head}
    protected = seed.capture(scene, actor, bowl)
    result = art.install(scene, rig, head, scene.camera, FRAME)
    geometry_match = seed.compare(protected, seed.capture(scene, actor, bowl))
    names = [o.name for o in result['objects']]
    expected = capture_art(scene, names)
    image_inputs = [im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if image_inputs:
        raise RuntimeError('Image-backed scene inputs prohibited: '+str(image_inputs))
    scene['pipeline'] = VERSION
    scene['candidate_status'] = 'ONE_FRAME_ART_PROOF_NOT_FINAL'
    scene['gravity_r11_source_sha256'] = sid
    for subscene in bpy.data.scenes:
        subscene.frame_set(FRAME)
        if subscene.render.engine == 'CYCLES':
            subscene.cycles.samples = 16
    path = durable/'cup_r11_7975_7975_animated.blend'
    scene_name = scene.name
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()), compress=True)
    saved_sha = sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    scene = bpy.data.scenes[scene_name]
    bpy.context.window.scene = scene
    for subscene in bpy.data.scenes:
        subscene.frame_set(FRAME)
    bpy.context.view_layer.update()
    actual = capture_art(scene, names)
    replay = max(math.dist(a,b) for name in names for a,b in zip(expected[name], actual[name]))
    if replay > 1.e-5:
        raise RuntimeError(f'Native art replay changed by {replay}m')
    receipt = {'version': VERSION, 'source_sha256': sid, 'source_closure': sources,
               'commit': os.environ.get('GITHUB_SHA','local-build-only'),
               'run_id': os.environ.get('GITHUB_RUN_ID'), 'frame': FRAME,
               'size': [1920,1080], 'picture_fps': 30, 'runtime': bpy.app.version_string,
               'renderer': 'CYCLES', 'samples': 16, 'device': 'CPU',
               'source_image_inputs': 0, 'reference_image_inputs': 0,
               'external_reference_images': 0,
               'preserved_construction_geometry': geometry_match,
               'native_art': result['receipt'], 'saved_art_replay_error_m': replay,
               'saved_scene_sha256': saved_sha, 'saved_scene': str(path.relative_to(GRAVITY)),
               'build_seconds': time.monotonic()-started,
               'actor_animation_scope': [FRAME,FRAME], 'full_scene_animation_complete': False,
               'G1': False, 'G2': False, 'G3': False,
               'limitations': ['Initial F7975 art comparison only; no full41 motion approval.',
                   'Frozen construction contacts remain unchanged; added camera art needs occlusion/contact review.',
                   'F7962/F7969 construction remains unresolved by this one-frame route.',
                   'Normal interpolation is a shading correction, not a geometry or recovered-source claim.']}
    args.out.mkdir(parents=True, exist_ok=True)
    if not args.build_only:
        scene.render.filepath = str(args.out.resolve()/f'frame_{FRAME:06d}.png')
        render_start = time.monotonic()
        bpy.ops.render.render(write_still=True, scene=scene.name)
        image = Path(scene.render.filepath)
        if not image.is_file():
            raise RuntimeError('No actual Blender render output')
        receipt.update(render_seconds=time.monotonic()-render_start,
                       png_sha256=sha(image), bytes=image.stat().st_size)
    (durable/f'F{FRAME:06d}.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('CUP_R11_RECEIPT', json.dumps({'source_sha256':sid,
        'protected_geometry_unchanged':geometry_match['pass'],
        'replay_error_m':replay, 'build_seconds':receipt['build_seconds'],
        'rendered':not args.build_only, 'saved_scene':str(path), 'G1':False,'G2':False}), flush=True)


if __name__ == '__main__':
    main()
