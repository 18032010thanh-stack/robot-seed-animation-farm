"""Five-key CUP native layer repair; actual rendering remains GitHub-only.

Reuse the strictly bound frozen CUP41 runner cache, rebuild only camera art
support, verify actual regression rays and protected construction, then
save/reopen native risk states. This is deliberately not a full-motion entry.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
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

VERSION = 'GRAVITY_V1_CUP_R12_NATIVE_SUPPORT_LAYER_RISK_KEYS_1'
CACHE_SCHEMA = 'gravity-cup-layer-risk-cache/1'
CACHE_ADAPTER_SOURCE = '3b5a6c3904b25ab476a0c7f4a88290cc40d89ead79d99651f0d1e51260eb204f'
KEYS = (7962, 7969, 7975, 7990, 7994)
SCENE_FILE = 'cup_r12_layers_five_native_risk_keys.blend'
ACTUAL_BASELINE = {'frame': 7975, 'run_id': '49229227503', 'artifact_id': '16724682208',
    'png_sha256': 'd37fdc495c466bc7d5aae03c55418ab339e9cd4859b0a451bcca5160d7037a66',
    'blend_sha256': 'a4dca7769f80e00d7af531167fb67bc2e4ad244237c57e85770abe03cb5912ac',
    'queried_pixels': 47, 'inverted_pixels': 15}


def source_identity():
    from research.cup_r11_cached import entry as cached
    cached_sid, cached_files, base_files = cached.source_identity()
    if cached_sid != CACHE_ADAPTER_SOURCE:
        raise RuntimeError('Frozen native preparation adapter changed')
    paths = set(cached_files)
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest = hashlib.sha256()
    files = {}
    for relative in sorted(paths):
        path = GRAVITY/relative
        digest.update(relative.encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
        files[relative] = cached.sha(path)
    return digest.hexdigest(), files, base_files


@contextlib.contextmanager
def candidate_lock(root, sid):
    with (root/(sid+'.lock')).open('a+b') as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def open_candidate(path, sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), use_scripts=False)
    scenes = [s for s in bpy.data.scenes if s.get('pipeline') == VERSION]
    if len(scenes) != 1:
        raise RuntimeError('R12 native candidate main scene is ambiguous or missing')
    scene = scenes[0]
    bpy.context.window.scene = scene
    if (scene.get('gravity_r12_source_sha256') != sid
        or list(scene.get('gravity_r12_authored_art_frames', [])) != list(KEYS)):
        raise RuntimeError('R12 native saved source or sparse art scope differs')
    if (scene.render.engine != 'CYCLES' or scene.cycles.device != 'CPU' or scene.cycles.samples != 16
        or (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage)
        != (1920, 1080, 100) or scene.render.fps != 30 or scene.render.fps_base != 1.):
        raise RuntimeError('Protected picture or renderer settings changed')
    if any(im.source in {'FILE', 'MOVIE', 'SEQUENCE'} for im in bpy.data.images):
        raise RuntimeError('External/reference raster-backed inputs are prohibited')
    for component in bpy.data.scenes:
        if (component.frame_start, component.frame_end) != (7954, 7994):
            raise RuntimeError('Protected native component timeline changed')
    return scene


def identity_for(scene, layers):
    art = sorted(o.name for o in scene.objects if o.get('gravity_r12_owner') == layers.VERSION)
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    if len(art) != 56 or len(rigs) != 1 or len(rigs[0].data.bones) != 58:
        raise RuntimeError('R12 art/rig object inventory differs')
    return {'objects': art+['GravityHeadVolume', 'GravityGoldBowlClosedShell',
                           'GravityArmHand.L', 'GravityArmHand.R'],
            'rig': rigs[0].name, 'camera': scene.camera.name, 'scene': scene.name}


def prepare(root, destination, base_cache, base_manifest, sid, sources, runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base, surface as old_surface
    from research.cup_7975_canary_r10e import entry as frozen
    from research.cup_r12_layers import layers, diagnostic

    started = time.monotonic()
    work = Path(tempfile.mkdtemp(prefix='preparing-cup-layers-', dir=root))
    scene = cached.scene_open(base_cache/cached.SCENE_FILE, base)
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    head = bpy.data.objects['GravityHeadVolume']
    actor = {'rig': rig, 'head': head}
    bowl = {'body': bpy.data.objects['GravityGoldBowlClosedShell']}
    protected = {}
    for frame in KEYS:
        base.scene_frame(frame)
        protected[frame] = frozen.capture(scene, actor, bowl)
    base.scene_frame(7975)
    before = diagnostic.inspect(scene, [o for o in scene.objects
        if o.get('gravity_r11_owner') == old_surface.VERSION])
    state = layers.install(scene, rig, head, scene.camera)
    for frame in KEYS:
        base.scene_frame(frame)
        layers.set_frame(state, frame)
        print('CUP_R12_ART_FRAME', frame, flush=True)

    preservation = []
    for frame in KEYS:
        base.scene_frame(frame)
        preservation.append({'frame': frame,
            **frozen.compare(protected[frame], frozen.capture(scene, actor, bowl))})
    base.scene_frame(7975)
    after = diagnostic.inspect(scene, state['objects'])
    layer_regression = diagnostic.require_fixed(before, after)

    scene['pipeline'] = VERSION
    scene['gravity_r12_source_sha256'] = sid
    scene['gravity_r12_authored_art_frames'] = list(KEYS)
    scene['candidate_status'] = 'FIVE_SPARSE_ART_RISK_KEYS_REQUIRES_ACTUAL_GITHUB_REVIEW'
    scene['reference_pixels'] = 0
    identity = identity_for(scene, layers)
    snapshots = {str(frame): cached.native_capture(base, identity, frame) for frame in KEYS}
    base.scene_frame(7975)
    bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()), compress=True)
    saved_sha = cached.sha(work/SCENE_FILE)
    scene = open_candidate(work/SCENE_FILE, sid)
    replay = cached.verify_native(base, identity, snapshots)
    base.scene_frame(7975)
    reopened = diagnostic.inspect(scene, [bpy.data.objects[n] for n in identity['objects']
        if bpy.data.objects[n].get('gravity_r12_owner') == layers.VERSION])
    reopened_regression = diagnostic.require_fixed(before, reopened)
    if after != reopened:
        raise RuntimeError('Native ray results changed after saved-scene reopen')

    art_receipt = dict(state['receipt'], authored_source_frames=list(KEYS),
                       complete_source_shot_animation=False)
    report = {'version': VERSION, 'source_sha256': sid,
        'native_art': art_receipt, 'art_frames': state['frames'],
        'actual_failure_evidence': ACTUAL_BASELINE,
        'layer_depth_diagnostic': {'before': before, 'after': after,
                                   'regression': layer_regression,
                                   'saved_reopen_regression': reopened_regression},
        'protected_native_construction': preservation, 'saved_replay': replay,
        'authored_art_frames': list(KEYS), 'full_scene_animation_complete': False,
        'saved_scene_sha256': saved_sha, 'prepare_seconds': time.monotonic()-started,
        'native_art_build_invocations': 1, 'base_native_build_invocations': 0,
        'source_image_inputs': 0, 'external_reference_images': 0,
        'local_render_calls': 0, 'G1': False, 'G2': False, 'G3': False}
    cached.write_json(work/'build_receipt.json', report)
    cached.write_json(work/'replay_keys.json', snapshots)
    payloads = {p: cached.sha(work/p) for p in (SCENE_FILE, 'build_receipt.json', 'replay_keys.json')}
    manifest = {'schema': CACHE_SCHEMA, 'version': VERSION, 'source_sha256': sid,
        'source_closure': sources, 'cache_adapter_source_sha256': CACHE_ADAPTER_SOURCE,
        'base_source_sha256': cached.BASE_SOURCE, 'runtime': runtime,
        'base_saved_scene_sha256': base_manifest['saved_scene_sha256'],
        'preparation_data_sha256': cached.PREPARATION_DATA,
        'saved_scene_sha256': saved_sha, 'payload_sha256': payloads,
        'authored_art_frames': list(KEYS), 'object_identity': identity,
        'native_art_build_invocations': 1, 'external_reference_images': 0}
    cached.write_json(work/'cache_manifest.json', manifest)
    work.rename(destination)
    return manifest


def validate_cache(path, sid, sources, runtime, base_manifest):
    from research.cup_r11_cached import entry as cached
    manifest = cached.read_json(cached.regular(path/'cache_manifest.json'))
    expected = {'schema': CACHE_SCHEMA, 'version': VERSION, 'source_sha256': sid,
        'source_closure': sources, 'runtime': runtime,
        'base_source_sha256': cached.BASE_SOURCE,
        'cache_adapter_source_sha256': CACHE_ADAPTER_SOURCE,
        'base_saved_scene_sha256': base_manifest['saved_scene_sha256'],
        'preparation_data_sha256': cached.PREPARATION_DATA,
        'authored_art_frames': list(KEYS), 'native_art_build_invocations': 1,
        'external_reference_images': 0}
    if any(manifest.get(k) != value for k, value in expected.items()):
        raise RuntimeError('CUP R12 source/runtime/base-scene cache binding differs')
    if set(manifest['payload_sha256']) != {SCENE_FILE, 'build_receipt.json', 'replay_keys.json'}:
        raise RuntimeError('CUP R12 cache payload inventory differs')
    for relative, expected_sha in manifest['payload_sha256'].items():
        if cached.sha(cached.regular(path/relative)) != expected_sha:
            raise RuntimeError('CUP R12 saved native payload SHA256 differs: '+relative)
    if manifest['saved_scene_sha256'] != manifest['payload_sha256'][SCENE_FILE]:
        raise RuntimeError('CUP R12 saved native scene SHA256 binding differs')
    report = cached.read_json(path/'build_receipt.json')
    if (report['source_sha256'] != sid or report['authored_art_frames'] != list(KEYS)
        or report['full_scene_animation_complete'] is not False
        or report['saved_scene_sha256'] != manifest['saved_scene_sha256']
        or not report['layer_depth_diagnostic']['regression']['pass']
        or not report['layer_depth_diagnostic']['saved_reopen_regression']['pass']
        or not all(row['pass'] for row in report['protected_native_construction'])
        or not all(row['pass'] for row in report['saved_replay'])):
        raise RuntimeError('CUP R12 native build receipt or verification differs')
    return manifest


def publish_scene(cache, durable, expected):
    from research.cup_r11_cached import entry as cached
    target = durable/SCENE_FILE
    if target.exists():
        if target.is_symlink() or cached.sha(target) != expected:
            raise RuntimeError('Existing R12 native artifact SHA256 differs')
    else:
        temporary = durable/(SCENE_FILE+'.partial')
        shutil.copyfile(cache/SCENE_FILE, temporary)
        if cached.sha(temporary) != expected:
            raise RuntimeError('R12 native artifact changed during copy')
        temporary.replace(target)
    return target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=7975)
    parser.add_argument('--end', type=int, default=7975)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--cache-root', type=Path)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--source-id', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid, sources, base_files = source_identity()
    if args.source_id:
        print(sid)
        return
    if args.start > args.end or any(f not in KEYS for f in range(args.start, args.end+1)):
        raise ValueError('CUP R12 layer candidate accepts only five sparse keys: 7962, 7969, 7975, 7990, 7994')
    if args.out is None:
        raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('User requires actual Blender rendering on GitHub Actions')

    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import layers
    started = time.monotonic()
    runtime = cached.runtime_identity()
    root = cached.cache_root(args.cache_root)
    base_cache = root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    with cached.cache_lock(root):
        base_hit = base_cache.exists()
        if not base_hit:
            cached.prepare(root, base_cache, base, base_files, runtime)
        base_manifest = cached.validate_cache(base_cache, base_files, runtime)
    cache = root/(sid+'-layers-blender-'+cached.BLENDER_VERSION)
    with candidate_lock(root, sid):
        hit = cache.exists()
        if not hit:
            prepare(root, cache, base_cache, base_manifest, sid, sources, runtime)
        manifest = validate_cache(cache, sid, sources, runtime, base_manifest)
    scene = open_candidate(cache/SCENE_FILE, sid)
    identity = identity_for(scene, layers)
    if identity != manifest['object_identity']:
        raise RuntimeError('R12 native cache object identity differs')
    replay = cached.verify_native(base, identity, cached.read_json(cache/'replay_keys.json'))
    report = cached.read_json(cache/'build_receipt.json')
    durable = GRAVITY/'outputs'/('volume-'+sid[:16])
    durable.mkdir(parents=True, exist_ok=True)
    artifact = publish_scene(cache, durable, manifest['saved_scene_sha256'])
    args.out.mkdir(parents=True, exist_ok=True)
    startup = time.monotonic()-started
    for frame in range(args.start, args.end+1):
        base.scene_frame(frame)
        original = cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
        receipt = dict(original, **report)
        receipt.update(version=VERSION, frame=frame, source_seconds=frame/30.,
            source_sha256=sid, source_closure=sources,
            base_source_sha256=cached.BASE_SOURCE, base_source_closure=base_files,
            cache_adapter_source_sha256=CACHE_ADAPTER_SOURCE,
            preparation_data_sha256=cached.PREPARATION_DATA,
            base_saved_scene_sha256=base_manifest['saved_scene_sha256'],
            commit=os.environ.get('GITHUB_SHA', 'local-build-only'), run_id=os.environ.get('GITHUB_RUN_ID'),
            saved_scene=str(artifact.relative_to(GRAVITY)), saved_scene_source_sha256=sid,
            cache_runtime_binding=runtime, cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'),
            cache_schema=CACHE_SCHEMA, cache_hit=hit, base_cache_hit=base_hit,
            cache_replay=replay, native_art_build_invocations_this_command=0 if hit else 1,
            base_native_build_invocations_this_command=0 if base_hit else 1,
            build_seconds=startup, source_image_inputs=0, reference_image_inputs=0,
            external_reference_images=0, local_render_calls=0,
            full_scene_animation_complete=False, G1=False, G2=False, G3=False,
            limitations=original['limitations']+[
                'Only five sparse artwork keys are authored in this candidate; intermediate art states are invalid and rejected by the entry.',
                'The fixed evaluated layer-order regression is not a visual approval or a contact-solver pass.',
                'Retained mitten shape, wrist closure, head band, palette, prop and environment differences still require actual visual revision.',
                'The native physical actor/FX retain their full41 baked source timeline; new art is limited to the listed risk frames.'])
        if not args.build_only:
            scene.render.filepath = str(args.out.resolve()/f'frame_{frame:06d}.png')
            render_start = time.monotonic()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            png = Path(scene.render.filepath)
            if not png.is_file():
                raise RuntimeError('No actual GitHub Blender output')
            receipt.update(render_seconds=time.monotonic()-render_start,
                           png_sha256=cached.sha(png), bytes=png.stat().st_size)
        cached.write_json(durable/f'F{frame:06d}.json', receipt)
    print('CUP_R12_LAYERS_RECEIPT', json.dumps({'source_sha256': sid, 'cache_hit': hit,
        'base_cache_hit': base_hit, 'startup_seconds': startup,
        'native_art_builds': 0 if hit else 1, 'base_native_builds': 0 if base_hit else 1,
        'saved_scene_sha256': manifest['saved_scene_sha256'], 'verified_frames': list(KEYS),
        'actual_layer_regression': report['layer_depth_diagnostic']['regression'],
        'rendered': not args.build_only, 'G1': False, 'G2': False}), flush=True)


if __name__ == '__main__':
    main()
