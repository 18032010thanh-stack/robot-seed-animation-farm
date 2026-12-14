"""Bounded five-key shared arm support on frozen R12; GitHub render only."""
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
VERSION = 'GRAVITY_V1_CUP_R14_SHARED_ARM_SUPPORT_RISK_KEYS_1'
R12_SOURCE = '04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4'
CACHE_SCHEMA = 'gravity-cup-shared-arm-cache/1'
KEYS = (7962, 7969, 7975, 7990, 7994)
SCENE_FILE = 'cup_r14_shared_arm_support_five_native_risk_keys.blend'


def source_identity():
    from research.cup_r12_layers import entry as r12
    from research.cup_r11_cached import entry as cached
    sid, inherited, base_files = r12.source_identity()
    if sid != R12_SOURCE:
        raise RuntimeError('Frozen R12 source changed')
    closure = GRAVITY/'research/cup_r12_layers/source_closure.json'
    if cached.read_json(closure) != {'source_sha256': sid, 'files': inherited}:
        raise RuntimeError('Frozen R12 published closure differs')
    paths = set(inherited)
    paths.update(('research/cup_r12_layers/source_closure.json',
                  'research/cup_r14_support/ownership_regression.json',
                  'research/cup_shared_support_r14_proposal/source_ownership.json'))
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest, files = hashlib.sha256(), {}
    for relative in sorted(paths):
        path = GRAVITY/relative
        digest.update(relative.encode()); digest.update(b'\0'); digest.update(path.read_bytes())
        files[relative] = cached.sha(path)
    return digest.hexdigest(), files, inherited, base_files


def open_scene(path, sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), use_scripts=False)
    scenes = [s for s in bpy.data.scenes if s.get('pipeline') == VERSION]
    if len(scenes) != 1:
        raise RuntimeError('R14 saved main scene is missing or ambiguous')
    scene = scenes[0]; bpy.context.window.scene = scene
    if scene.get('gravity_r14_source_sha256') != sid or list(scene.get('gravity_r14_authored_art_frames', [])) != list(KEYS):
        raise RuntimeError('R14 saved source or sparse frame scope differs')
    if (scene.render.engine != 'CYCLES' or scene.cycles.device != 'CPU' or scene.cycles.samples != 16
        or (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage) != (1920, 1080, 100)
        or scene.render.fps != 30 or scene.render.fps_base != 1.):
        raise RuntimeError('Protected picture/renderer settings changed')
    if any(im.source in {'FILE', 'MOVIE', 'SEQUENCE'} for im in bpy.data.images):
        raise RuntimeError('Image-backed native inputs prohibited')
    if any((s.frame_start, s.frame_end) != (7954, 7994) for s in bpy.data.scenes):
        raise RuntimeError('Protected component timeline changed')
    return scene


def art_objects(scene):
    from research.cup_r12_layers.layers import VERSION as inherited
    return [o for o in scene.objects if o.get('gravity_r12_owner') == inherited]


def identity(scene):
    objects = art_objects(scene)
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    if len(objects) != 56 or len(rigs) != 1 or len(rigs[0].data.bones) != 58:
        raise RuntimeError('R14 native art/rig inventory differs')
    return {'objects': sorted(o.name for o in objects)+['GravityHeadVolume', 'GravityGoldBowlClosedShell',
            'GravityArmHand.L', 'GravityArmHand.R'], 'rig': rigs[0].name,
            'camera': scene.camera.name, 'scene': scene.name}


def retained_geometry_signature(names):
    import bpy
    import numpy as np
    digest = hashlib.sha256()
    deps = bpy.context.evaluated_depsgraph_get()
    for name in names:
        evaluated = bpy.data.objects[name].evaluated_get(deps)
        mesh = evaluated.to_mesh()
        values = np.empty(len(mesh.vertices)*3, dtype=np.float32)
        mesh.vertices.foreach_get('co', values)
        digest.update(name.encode()); digest.update(values.tobytes())
        digest.update(np.array(evaluated.matrix_world, dtype=np.float32).tobytes())
        evaluated.to_mesh_clear()
    return digest.hexdigest()


def prepare(root, destination, r12_cache, r12_manifest, sid, sources, runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12, diagnostic as old_diagnostic
    from research.cup_7975_canary_r10e import entry as frozen
    from research.cup_r14_support import support, validation
    started = time.monotonic()
    work = Path(tempfile.mkdtemp(prefix='preparing-cup-support-', dir=root))
    scene = r12.open_candidate(r12_cache/r12.SCENE_FILE, R12_SOURCE)
    names = identity(scene)
    rig = bpy.data.objects[names['rig']]
    actor = {'rig': rig, 'head': bpy.data.objects['GravityHeadVolume']}
    bowl = {'body': bpy.data.objects['GravityGoldBowlClosedShell']}
    corrected = [o.name for o in support.owned(scene)]
    retained = sorted(o.name for o in art_objects(scene) if o.name not in corrected)
    protected, retained_hashes, ray_flags = {}, {}, {}
    before_contacts, before_owners = [], []
    for frame in KEYS:
        base.scene_frame(frame)
        protected[frame] = frozen.capture(scene, actor, bowl)
        retained_hashes[frame] = retained_geometry_signature(retained)
        ray_flags[frame] = validation.flags()
        before_contacts.append(validation.contacts(scene))
        before_owners.append(validation.ownership(scene, frame))
    # One deterministic fit and one global separation calculation. All
    # displacement/centroid guards run before any native mesh key is edited.
    computed = support.plan(scene)
    print('CUP_R14_COMPUTED_BOUND', json.dumps(computed['separation']), flush=True)
    applied = []
    for frame in KEYS:
        applied.append(support.apply(scene, computed, frame))
        print('CUP_R14_NATIVE_SUPPORT_FRAME', frame, flush=True)
    preservation, after_contacts, after_owners, obstacle_order = [], [], [], []
    for frame in KEYS:
        base.scene_frame(frame)
        preservation.append({'frame': frame,
            **frozen.compare(protected[frame], frozen.capture(scene, actor, bowl))})
        if retained_geometry_signature(retained) != retained_hashes[frame]:
            raise RuntimeError('Retained hand/hook/body native geometry changed')
        if validation.flags() != ray_flags[frame]:
            raise RuntimeError('Native render/viewport/ray visibility flags changed')
        after_contacts.append(validation.contacts(scene))
        after_owners.append(validation.ownership(scene, frame))
        obstacle_order.append(validation.obstacle_order(scene, computed['frames'][frame]))
    gate = validation.require(before_contacts, after_contacts, before_owners, after_owners, obstacle_order)
    base.scene_frame(7975)
    layer_check = old_diagnostic.inspect(scene, art_objects(scene))
    if layer_check['pixels_with_native_same_domain_painter_order_inversion']:
        raise RuntimeError('The actual F7975 intra-domain layer regression reappeared')
    scene['pipeline'] = VERSION
    scene['gravity_r14_source_sha256'] = sid
    scene['gravity_r14_authored_art_frames'] = list(KEYS)
    scene['candidate_status'] = 'FIVE_SPARSE_SHARED_ARM_KEYS_NO_VISUAL_OR_CONTACT_APPROVAL'
    snapshots = {str(f): cached.native_capture(base, names, f) for f in KEYS}
    base.scene_frame(7962)
    bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()), compress=True)
    saved_sha = cached.sha(work/SCENE_FILE)
    scene = open_scene(work/SCENE_FILE, sid)
    replay = cached.verify_native(base, names, snapshots)
    reopened_owners = []
    for frame in KEYS:
        base.scene_frame(frame)
        reopened_owners.append(validation.ownership(scene, frame))
        if retained_geometry_signature(retained) != retained_hashes[frame] or validation.flags() != ray_flags[frame]:
            raise RuntimeError('Native retained geometry or flags differ after reopen')
    if reopened_owners != after_owners:
        raise RuntimeError('Computed source ownership differs after native reopen')
    native_art = {'version': VERSION+'/composite', 'persistent_mesh_objects': 56,
        'modified_arm_objects': 12, 'unchanged_hand_hook_body_objects': 44,
        'authored_source_frames': list(KEYS), 'complete_source_shot_animation': False,
        'reference_image_inputs': 0, 'G1': False, 'G2': False, 'G3': False}
    report = {'version': VERSION, 'source_sha256': sid, 'native_art': native_art,
        'computed_support_separation': computed['separation'], 'support_frames': computed['summaries'],
        'native_support_application': applied,
        'arm_support_gate': gate, 'arm_contacts_before': before_contacts, 'arm_contacts_after': after_contacts,
        'arm_source_ownership_before': before_owners, 'arm_source_ownership_after': after_owners,
        'head_bowl_precedence': obstacle_order, 'inherited_F7975_layer_regression': layer_check,
        'protected_native_construction': preservation, 'retained_native_art_hashes': retained_hashes,
        'all_native_ray_visibility_flags_unchanged': True, 'ray_flags_by_frame_sha256': ray_flags,
        'saved_replay': replay, 'saved_ownership_identical': True,
        'authored_art_frames': list(KEYS), 'full_scene_animation_complete': False,
        'saved_scene_sha256': saved_sha, 'prepare_seconds': time.monotonic()-started,
        'native_support_build_invocations': 1, 'depth_push_iterations': 0,
        'source_image_inputs': 0, 'external_reference_images': 0, 'local_render_calls': 0,
        'G1': False, 'G2': False, 'G3': False}
    cached.write_json(work/'build_receipt.json', report)
    cached.write_json(work/'replay_keys.json', snapshots)
    manifest = {'schema': CACHE_SCHEMA, 'source_sha256': sid, 'source_closure': sources,
        'runtime': runtime, 'r12_source_sha256': R12_SOURCE,
        'r12_saved_scene_sha256': r12_manifest['saved_scene_sha256'], 'saved_scene_sha256': saved_sha,
        'authored_art_frames': list(KEYS), 'object_identity': names, 'external_reference_images': 0,
        'payload_sha256': {p: cached.sha(work/p) for p in (SCENE_FILE, 'build_receipt.json', 'replay_keys.json')}}
    cached.write_json(work/'cache_manifest.json', manifest)
    work.rename(destination)
    return manifest


def validate_cache(path, sid, sources, runtime, r12_manifest):
    from research.cup_r11_cached import entry as cached
    manifest = cached.read_json(cached.regular(path/'cache_manifest.json'))
    expected = {'schema': CACHE_SCHEMA, 'source_sha256': sid, 'source_closure': sources,
        'runtime': runtime, 'r12_source_sha256': R12_SOURCE,
        'r12_saved_scene_sha256': r12_manifest['saved_scene_sha256'],
        'authored_art_frames': list(KEYS), 'external_reference_images': 0}
    if any(manifest.get(k) != v for k, v in expected.items()):
        raise RuntimeError('R14 native source/runtime/parent-scene cache binding differs')
    if set(manifest['payload_sha256']) != {SCENE_FILE, 'build_receipt.json', 'replay_keys.json'}:
        raise RuntimeError('R14 native cache payload inventory differs')
    for relative, expected_sha in manifest['payload_sha256'].items():
        if cached.sha(cached.regular(path/relative)) != expected_sha:
            raise RuntimeError('R14 native cache payload SHA256 differs: '+relative)
    if manifest['saved_scene_sha256'] != manifest['payload_sha256'][SCENE_FILE]:
        raise RuntimeError('R14 native scene SHA256 binding differs')
    report = cached.read_json(path/'build_receipt.json')
    if (report['source_sha256'] != sid or not report['arm_support_gate']['pass']
        or report['full_scene_animation_complete'] is not False
        or not report['all_native_ray_visibility_flags_unchanged']
        or not report['saved_ownership_identical'] or not all(r['pass'] for r in report['saved_replay'])):
        raise RuntimeError('R14 native report or verification differs')
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=7962); parser.add_argument('--end', type=int, default=7962)
    parser.add_argument('--out', type=Path); parser.add_argument('--cache-root', type=Path)
    parser.add_argument('--save-scene', action='store_true'); parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--source-id', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid, sources, r12_sources, base_files = source_identity()
    if args.source_id:
        print(sid); return
    if args.start > args.end or any(f not in KEYS for f in range(args.start, args.end+1)):
        raise ValueError('R14 accepts only sparse keys 7962, 7969, 7975, 7990, 7994')
    if args.out is None:
        raise ValueError('--out required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('User requires actual rendering on GitHub Actions')
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    started = time.monotonic(); runtime = cached.runtime_identity(); root = cached.cache_root(args.cache_root)
    base_cache = root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    with cached.cache_lock(root):
        base_hit = base_cache.exists()
        if not base_hit: cached.prepare(root, base_cache, base, base_files, runtime)
        base_manifest = cached.validate_cache(base_cache, base_files, runtime)
    r12_cache = root/(R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root, R12_SOURCE):
        r12_hit = r12_cache.exists()
        if not r12_hit: r12.prepare(root, r12_cache, base_cache, base_manifest, R12_SOURCE, r12_sources, runtime)
        parent_manifest = r12.validate_cache(r12_cache, R12_SOURCE, r12_sources, runtime, base_manifest)
    cache = root/(sid+'-arm-support-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root, sid):
        hit = cache.exists()
        if not hit: prepare(root, cache, r12_cache, parent_manifest, sid, sources, runtime)
        manifest = validate_cache(cache, sid, sources, runtime, parent_manifest)
    scene = open_scene(cache/SCENE_FILE, sid); names = identity(scene)
    if names != manifest['object_identity']: raise RuntimeError('R14 cached native identity differs')
    replay = cached.verify_native(base, names, cached.read_json(cache/'replay_keys.json'))
    report = cached.read_json(cache/'build_receipt.json')
    durable = GRAVITY/'outputs'/('volume-'+sid[:16]); durable.mkdir(parents=True, exist_ok=True)
    artifact = durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact) != manifest['saved_scene_sha256']:
            raise RuntimeError('Existing R14 native artifact differs')
    else:
        partial = durable/(SCENE_FILE+'.partial'); shutil.copyfile(cache/SCENE_FILE, partial)
        if cached.sha(partial) != manifest['saved_scene_sha256']: raise RuntimeError('R14 artifact copy differs')
        partial.replace(artifact)
    args.out.mkdir(parents=True, exist_ok=True); startup = time.monotonic()-started
    for frame in range(args.start, args.end+1):
        base.scene_frame(frame)
        original = cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
        receipt = dict(original, **report)
        receipt.update(version=VERSION, frame=frame, source_seconds=frame/30., source_sha256=sid,
            source_closure=sources, base_source_sha256=cached.BASE_SOURCE, r12_source_sha256=R12_SOURCE,
            r12_saved_scene_sha256=parent_manifest['saved_scene_sha256'],
            preparation_data_sha256=cached.PREPARATION_DATA,
            commit=os.environ.get('GITHUB_SHA', 'local-build-only'), run_id=os.environ.get('GITHUB_RUN_ID'),
            saved_scene=str(artifact.relative_to(GRAVITY)), saved_scene_source_sha256=sid,
            cache_schema=CACHE_SCHEMA, cache_runtime_binding=runtime,
            cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'), cache_replay=replay,
            cache_hit=hit, r12_cache_hit=r12_hit, base_cache_hit=base_hit,
            build_seconds=startup, native_support_build_invocations_this_command=0 if hit else 1,
            r12_build_invocations_this_command=0 if r12_hit else 1,
            base_build_invocations_this_command=0 if base_hit else 1,
            full_scene_animation_complete=False, source_image_inputs=0, reference_image_inputs=0,
            external_reference_images=0, local_render_calls=0, G1=False, G2=False, G3=False,
            limitations=original['limitations']+[
                'Only five sparse art states are valid; intermediate frames are rejected.',
                'Only the two arm-sheet supports are coupled. All frontal-hand/hook artwork is unchanged.',
                'The inherited F7969 semitransparent nail/opposite-outline intersections and all physical-contact failures remain recorded and unapproved.',
                'Source ownership and native clearance checks are not actual image or motion approval.',
                'All native ray flags remain unchanged; no production shadow proxy has been installed.'])
        if not args.build_only:
            scene.render.filepath = str(args.out.resolve()/f'frame_{frame:06d}.png'); t = time.monotonic()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            png = Path(scene.render.filepath)
            if not png.is_file(): raise RuntimeError('No actual GitHub Blender output')
            receipt.update(render_seconds=time.monotonic()-t, png_sha256=cached.sha(png), bytes=png.stat().st_size)
        cached.write_json(durable/f'F{frame:06d}.json', receipt)
    print('CUP_R14_SUPPORT_RECEIPT', json.dumps({'source_sha256': sid, 'startup_seconds': startup,
        'cache_hit': hit, 'r12_cache_hit': r12_hit, 'base_cache_hit': base_hit,
        'saved_scene_sha256': manifest['saved_scene_sha256'], 'arm_support_gate': report['arm_support_gate'],
        'rendered': not args.build_only, 'G1': False, 'G2': False}), flush=True)


if __name__ == '__main__':
    main()
