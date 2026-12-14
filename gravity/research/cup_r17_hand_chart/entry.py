"""Sparse native CUP hand/wrist design candidate on the frozen R12 repair."""
from __future__ import annotations

import argparse
import hashlib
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
VERSION = 'GRAVITY_V1_CUP_R17_COHERENT_NATIVE_HAND_CHART_RISK_KEYS_1'
R12_SOURCE = '04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4'
CACHE_SCHEMA = 'gravity-cup-hand-risk-cache/1'
KEYS = (7962, 7969, 7975, 7990, 7994)
SCENE_FILE = 'cup_r17_coherent_hand_chart_five_native_risk_keys.blend'


def source_identity():
    from research.cup_r12_layers import entry as r12
    from research.cup_r11_cached import entry as cached
    sid, inherited, base_files = r12.source_identity()
    if sid != R12_SOURCE:
        raise RuntimeError('Frozen R12 native support/layer source changed')
    declared = GRAVITY/'research/cup_r12_layers/source_closure.json'
    if cached.read_json(declared) != {'source_sha256': sid, 'files': inherited}:
        raise RuntimeError('Frozen R12 published closure differs')
    paths = set(inherited)
    paths.add(declared.relative_to(GRAVITY).as_posix())
    paths.add((HERE/'source_view_observations.json').relative_to(GRAVITY).as_posix())
    paths.add((HERE/'chart_observations.json').relative_to(GRAVITY).as_posix())
    paths.add('research/cup_construction_r13_review/inspect_saved.py')
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest, files = hashlib.sha256(), {}
    for relative in sorted(paths):
        path = GRAVITY/relative
        digest.update(relative.encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
        files[relative] = cached.sha(path)
    return digest.hexdigest(), files, inherited, base_files


def open_scene(path, sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), use_scripts=False)
    scenes = [s for s in bpy.data.scenes if s.get('pipeline') == VERSION]
    if len(scenes) != 1:
        raise RuntimeError('R17 saved main scene is missing or ambiguous')
    scene = scenes[0]
    bpy.context.window.scene = scene
    if (scene.get('gravity_r17_source_sha256') != sid
        or list(scene.get('gravity_r17_authored_art_frames', [])) != list(KEYS)):
        raise RuntimeError('R17 saved source or sparse art scope differs')
    if (scene.render.engine != 'CYCLES' or scene.cycles.device != 'CPU' or scene.cycles.samples != 16
        or (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage)
        != (1920, 1080, 100) or scene.render.fps != 30 or scene.render.fps_base != 1.):
        raise RuntimeError('Protected rendering/picture settings changed')
    if any(im.source in {'FILE', 'MOVIE', 'SEQUENCE'} for im in bpy.data.images):
        raise RuntimeError('External/reference image-backed inputs are prohibited')
    if any((s.frame_start, s.frame_end) != (7954, 7994) for s in bpy.data.scenes):
        raise RuntimeError('Protected native component timeline changed')
    return scene


def artwork(scene):
    from research.cup_r12_layers import layers
    from research.cup_r17_hand_chart import hands
    return [o for o in scene.objects if o.get('gravity_r12_owner') == layers.VERSION
            or o.get('gravity_r17_owner') == hands.VERSION]


def identity(scene):
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    objects = artwork(scene)
    if len(objects) != 56 or len(rigs) != 1 or len(rigs[0].data.bones) != 58:
        raise RuntimeError('CUP R17 native art/rig inventory differs')
    return {'objects': sorted(o.name for o in objects)+['GravityHeadVolume',
        'GravityGoldBowlClosedShell', 'GravityArmHand.L', 'GravityArmHand.R'],
        'rig': rigs[0].name, 'camera': scene.camera.name, 'scene': scene.name}


def prepare(root, destination, r12_cache, r12_manifest, sid, sources, runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12, layers, diagnostic as layer_diagnostic
    from research.cup_7975_canary_r10e import entry as frozen
    from research.cup_r17_hand_chart import hands, diagnostic, chart_diagnostic

    started = time.monotonic()
    work = Path(tempfile.mkdtemp(prefix='preparing-cup-hands-', dir=root))
    scene = r12.open_candidate(r12_cache/r12.SCENE_FILE, R12_SOURCE)
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    head = bpy.data.objects['GravityHeadVolume']
    actor = {'rig': rig, 'head': head}
    bowl = {'body': bpy.data.objects['GravityGoldBowlClosedShell']}
    retained = sorted(o.name for o in scene.objects if o.get('gravity_r12_owner') == layers.VERSION
                      and o.get('gravity_art_domain') not in {'hand_l', 'hand_r'})
    if len(retained) != 32:
        raise RuntimeError('Expected 32 retained body/arm/hooked-view artwork objects')
    old_caps, old_outlines = diagnostic.old_identity(scene)
    protected, retained_before = {}, {}
    before_caps, before_wrists = [], [];before_crossings={}
    for frame in KEYS:
        base.scene_frame(frame)
        protected[frame] = frozen.capture(scene, actor, bowl)
        retained_before[frame] = base.capture(retained, rig.name, scene.camera.name)
        before_caps.extend(diagnostic.caps(scene, old_caps, frame))
        before_wrists.extend(diagnostic.wrists(scene, old_outlines, frame))
        before_crossings[str(frame)]=chart_diagnostic.crossing_diagnostic(scene)
    base.scene_frame(7975)
    before_layers = layer_diagnostic.inspect(scene, artwork(scene))
    state = hands.install(scene, rig, head, scene.camera)
    for frame in KEYS:
        base.scene_frame(frame)
        hands.set_frame(state, frame)
        print('CUP_R17_NATIVE_HAND_FRAME', frame, flush=True)
    new_outlines = {o['gravity_art_domain'][-1]: o.name for o in state['objects']
                    if o['gravity_r17_part'] == 'open_outer_outline'}
    after_caps, after_wrists, preservation, retained_preservation = [], [], [], []
    chart_features=[];after_crossings={}
    for frame in KEYS:
        base.scene_frame(frame)
        preservation.append({'frame': frame,
            **frozen.compare(protected[frame], frozen.capture(scene, actor, bowl))})
        retained_preservation.append({'frame': frame,
            **base.compare(retained_before[frame], base.capture(retained, rig.name, scene.camera.name))})
        after_caps.extend(diagnostic.caps(scene, state['cap_vertices'], frame))
        after_wrists.extend(diagnostic.wrists(scene, new_outlines, frame))
        chart_features.append(chart_diagnostic.features(scene,state,frame))
        after_crossings[str(frame)]=chart_diagnostic.crossing_diagnostic(scene)
    features = diagnostic.summarize(before_caps, after_caps, before_wrists, after_wrists)
    chart_summary=chart_diagnostic.summary(chart_features,before_crossings,after_crossings)
    base.scene_frame(7975)
    after_layers = layer_diagnostic.inspect(scene, artwork(scene))
    if before_layers['pixels_with_native_same_domain_painter_order_inversion'] \
       or after_layers['pixels_with_native_same_domain_painter_order_inversion']:
        raise RuntimeError('R12 actual ray layer regression reappeared in the hand candidate')
    scene['pipeline'] = VERSION
    scene['gravity_r17_source_sha256'] = sid
    scene['gravity_r17_authored_art_frames'] = list(KEYS)
    scene['candidate_status'] = 'FIVE_SPARSE_NATIVE_HAND_RISK_KEYS_NO_VISUAL_APPROVAL'
    scene['reference_pixels'] = 0
    names = identity(scene)
    snapshots = {str(f): cached.native_capture(base, names, f) for f in KEYS}
    base.scene_frame(7975)
    bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()), compress=True)
    saved_sha = cached.sha(work/SCENE_FILE)
    scene = open_scene(work/SCENE_FILE, sid)
    replay = cached.verify_native(base, names, snapshots)
    reopened_caps, reopened_wrists = [], [];reopened_chart=[];reopened_crossings={}
    for frame in KEYS:
        base.scene_frame(frame)
        reopened_caps.extend(diagnostic.caps(scene, state['cap_vertices'], frame))
        reopened_wrists.extend(diagnostic.wrists(scene, new_outlines, frame))
        reopened_chart.append(chart_diagnostic.features(scene,state,frame))
        reopened_crossings[str(frame)]=chart_diagnostic.crossing_diagnostic(scene)
    if reopened_caps != after_caps or reopened_wrists != after_wrists:
        raise RuntimeError('Native hand contour features changed after save/reopen')
    if reopened_chart!=chart_features or reopened_crossings!=after_crossings:
        raise RuntimeError('Saved native chart/closure/crossing diagnostics changed after reopen')
    base.scene_frame(7975)
    if layer_diagnostic.inspect(scene, artwork(scene)) != after_layers:
        raise RuntimeError('Native layer ray results changed after save/reopen')

    native_art = {'version': VERSION+'/composite', 'persistent_mesh_objects': 56,
        'retained_r12_objects': 32, 'replaced_frontal_hand_objects': 24,
        'vertices': sum(len(o.data.vertices) for o in artwork(scene)),
        'authored_source_frames': list(KEYS), 'complete_source_shot_animation': False,
        'reference_image_inputs': 0, 'G1': False, 'G2': False, 'G3': False}
    report = {'version': VERSION, 'source_sha256': sid, 'native_art': native_art,
        'native_hand_art': state['receipt'], 'hand_art_frames': state['frames'],
        'coherent_chart_diagnostic':{'summary':chart_summary,'five_key_features':chart_features,
            'before_R12_crossings':before_crossings,'after_R17_crossings':after_crossings,
            'saved_reopen_identical':True},
        'native_contour_feature_diagnostic': {'summary': features,
            'before_caps': before_caps, 'after_caps': after_caps,
            'before_wrists': before_wrists, 'after_wrists': after_wrists,
            'saved_reopen_features_identical': True},
        'current_layer_depth_diagnostic': {'before_r12_base': before_layers,
            'after_r17': after_layers, 'saved_reopen_identical': True,
            'scope': 'Actual 47-ray F7975 same-domain ordering; changed hand coverage is not asserted equal.'},
        'protected_native_construction': preservation,
        'retained_body_arm_hook_replay': retained_preservation,
        'saved_replay': replay, 'authored_art_frames': list(KEYS),
        'full_scene_animation_complete': False, 'saved_scene_sha256': saved_sha,
        'prepare_seconds': time.monotonic()-started, 'native_hand_build_invocations': 1,
        'source_image_inputs': 0, 'external_reference_images': 0, 'local_render_calls': 0,
        'G1': False, 'G2': False, 'G3': False}
    cached.write_json(work/'build_receipt.json', report)
    cached.write_json(work/'replay_keys.json', snapshots)
    manifest = {'schema': CACHE_SCHEMA, 'source_sha256': sid, 'source_closure': sources,
        'runtime': runtime, 'r12_source_sha256': R12_SOURCE,
        'r12_saved_scene_sha256': r12_manifest['saved_scene_sha256'],
        'saved_scene_sha256': saved_sha, 'authored_art_frames': list(KEYS),
        'object_identity': names, 'external_reference_images': 0,
        'payload_sha256': {p: cached.sha(work/p) for p in
            (SCENE_FILE, 'build_receipt.json', 'replay_keys.json')}}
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
        raise RuntimeError('R17 native source/runtime/base-scene cache binding differs')
    if set(manifest['payload_sha256']) != {SCENE_FILE, 'build_receipt.json', 'replay_keys.json'}:
        raise RuntimeError('R17 native cache inventory differs')
    for relative, expected_sha in manifest['payload_sha256'].items():
        if cached.sha(cached.regular(path/relative)) != expected_sha:
            raise RuntimeError('R17 native payload SHA256 differs: '+relative)
    if manifest['saved_scene_sha256'] != manifest['payload_sha256'][SCENE_FILE]:
        raise RuntimeError('R17 saved scene SHA256 binding differs')
    report = cached.read_json(path/'build_receipt.json')
    if (report['source_sha256'] != sid or report['authored_art_frames'] != list(KEYS)
        or report['full_scene_animation_complete'] is not False
        or not report['native_contour_feature_diagnostic']['summary']['native_cap_controls_pass']
        or not report['coherent_chart_diagnostic']['saved_reopen_identical']
        or not report['native_contour_feature_diagnostic']['saved_reopen_features_identical']
        or not all(r['pass'] for r in report['protected_native_construction'])
        or not all(r['pass'] for r in report['retained_body_arm_hook_replay'])
        or not all(r['pass'] for r in report['saved_replay'])):
        raise RuntimeError('R17 native feature or preservation receipt differs')
    return manifest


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
    sid, sources, r12_sources, base_files = source_identity()
    if args.source_id:
        print(sid)
        return
    if args.start > args.end or any(f not in KEYS for f in range(args.start, args.end+1)):
        raise ValueError('R17 accepts only sparse source keys 7962, 7969, 7975, 7990, 7994')
    if args.out is None:
        raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('User requires actual rendering on GitHub Actions')

    import bpy
    import json
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    started = time.monotonic()
    runtime = cached.runtime_identity()
    root = cached.cache_root(args.cache_root)
    base_cache = root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    with cached.cache_lock(root):
        base_hit = base_cache.exists()
        if not base_hit:
            cached.prepare(root, base_cache, base, base_files, runtime)
        base_manifest = cached.validate_cache(base_cache, base_files, runtime)
    r12_cache = root/(R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root, R12_SOURCE):
        r12_hit = r12_cache.exists()
        if not r12_hit:
            r12.prepare(root, r12_cache, base_cache, base_manifest, R12_SOURCE, r12_sources, runtime)
        r12_manifest = r12.validate_cache(r12_cache, R12_SOURCE, r12_sources, runtime, base_manifest)
    cache = root/(sid+'-hands-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root, sid):
        hit = cache.exists()
        if not hit:
            prepare(root, cache, r12_cache, r12_manifest, sid, sources, runtime)
        manifest = validate_cache(cache, sid, sources, runtime, r12_manifest)
    scene = open_scene(cache/SCENE_FILE, sid)
    names = identity(scene)
    if names != manifest['object_identity']:
        raise RuntimeError('R17 cached native object identity differs')
    replay = cached.verify_native(base, names, cached.read_json(cache/'replay_keys.json'))
    report = cached.read_json(cache/'build_receipt.json')
    durable = GRAVITY/'outputs'/('volume-'+sid[:16])
    durable.mkdir(parents=True, exist_ok=True)
    artifact = durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact) != manifest['saved_scene_sha256']:
            raise RuntimeError('Existing R17 artifact SHA256 differs')
    else:
        temporary = durable/(SCENE_FILE+'.partial')
        shutil.copyfile(cache/SCENE_FILE, temporary)
        if cached.sha(temporary) != manifest['saved_scene_sha256']:
            raise RuntimeError('R17 scene changed during artifact copy')
        temporary.replace(artifact)
    args.out.mkdir(parents=True, exist_ok=True)
    startup = time.monotonic()-started
    for frame in range(args.start, args.end+1):
        if not args.build_only and frame not in report['coherent_chart_diagnostic']['summary']['structurally_eligible_diagnostic_keys']:
            raise RuntimeError('Requested R17 key has a known new native chart/closure/crossing blocker; no blind image render')
        base.scene_frame(frame)
        original = cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
        receipt = dict(original, **report)
        receipt.update(version=VERSION, frame=frame, source_seconds=frame/30.,
            source_sha256=sid, source_closure=sources, base_source_sha256=cached.BASE_SOURCE,
            r12_source_sha256=R12_SOURCE, r12_saved_scene_sha256=r12_manifest['saved_scene_sha256'],
            cache_adapter_source_sha256=r12.CACHE_ADAPTER_SOURCE,
            preparation_data_sha256=cached.PREPARATION_DATA,
            commit=os.environ.get('GITHUB_SHA', 'local-build-only'), run_id=os.environ.get('GITHUB_RUN_ID'),
            saved_scene=str(artifact.relative_to(GRAVITY)), saved_scene_source_sha256=sid,
            cache_runtime_binding=runtime, cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'),
            cache_schema=CACHE_SCHEMA, cache_hit=hit, r12_cache_hit=r12_hit, base_cache_hit=base_hit,
            cache_replay=replay, native_hand_build_invocations_this_command=0 if hit else 1,
            native_r12_build_invocations_this_command=0 if r12_hit else 1,
            base_native_build_invocations_this_command=0 if base_hit else 1,
            build_seconds=startup, source_image_inputs=0, reference_image_inputs=0,
            external_reference_images=0, local_render_calls=0,
            full_scene_animation_complete=False, G1=False, G2=False, G3=False,
            limitations=original['limitations']+[
                'Only five sparse artwork keys are valid; the entry rejects all intermediate frames.',
                'Cap and visible crease agreement are authoring checks. The new finite skin closure and outline endpoints are tested against actual opaque sleeve geometry, not only isolated ink-ray absence.',
                'A declared local wrist-tail support transition tucks under retained sleeve art; cap/palm depth, physical rig/contact/head/bowl/camera are preserved. This is not a construction-contact pass.',
                'Visible cap order does not establish hidden anatomical digit identity; palm/wrist/hidden thumb geometry is not recovered.',
                'The early far hooked-cap view, physical contact failures, head, bowl, camera, room and lighting remain inherited.',
                'Current artwork palette and the final wrist-to-sleeve appearance still require actual GitHub image review.'])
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
    if args.build_only:
        cached.write_json(HERE/'native_build_receipt.json',receipt)
    print('CUP_R17_HANDS_RECEIPT', json.dumps({'source_sha256': sid, 'cache_hit': hit,
        'r12_cache_hit': r12_hit, 'base_cache_hit': base_hit, 'startup_seconds': startup,
        'saved_scene_sha256': manifest['saved_scene_sha256'],
        'native_features': report['native_contour_feature_diagnostic']['summary'],
        'rendered': not args.build_only, 'G1': False, 'G2': False}), flush=True)


if __name__ == '__main__':
    main()
