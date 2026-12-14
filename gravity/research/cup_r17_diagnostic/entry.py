"""NON_APPROVED image diagnostic of the unchanged, strictly failed R17 scene.

The normal entry remains closed. This adapter is separately authorized to
inspect only F7975 and F7969 with their native sliver failures still recorded.
It neither remeshes nor resaves the native scene. Actual rendering is GitHub-only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(GRAVITY), str(GRAVITY/'legacy_contours')]
VERSION = 'GRAVITY_V1_CUP_R17_NON_APPROVED_HAND_CHART_DIAGNOSTIC_1'
R17_SOURCE = '021f405f1650f0d580abaad4a66c8b090a25fd323e48e263f827bff9fd7a1a9a'
RENDER_KEYS = (7975, 7969)
ARTIFACT_FILE = 'cup_r17_NON_APPROVED_unchanged_native_hand_chart.blend'


def source_identity():
    from research.cup_r11_cached import entry as cached
    from research.cup_r17_hand_chart import entry as rejected
    sid, files, r12_files, base_files = rejected.source_identity()
    if sid != R17_SOURCE:
        raise RuntimeError('Frozen rejected R17 source changed')
    declared = GRAVITY/'research/cup_r17_hand_chart/source_closure.json'
    if cached.read_json(declared) != {'source_sha256': sid, 'files': files}:
        raise RuntimeError('Frozen rejected R17 published closure differs')
    contract = cached.read_json(HERE/'diagnostic_contract.json')
    if (contract['frozen_normal_source_sha256'] != sid
        or contract['render_keys'] != list(RENDER_KEYS)
        or contract['normal_entry_strict_gate_pass'] is not False
        or contract['normal_entry_structurally_eligible_keys'] != []):
        raise RuntimeError('NON_APPROVED diagnostic contract differs')
    paths = set(files) | {declared.relative_to(GRAVITY).as_posix(),
        (HERE/'diagnostic_contract.json').relative_to(GRAVITY).as_posix()}
    for relative, expected in contract['frozen_evidence'].items():
        if cached.sha(GRAVITY/relative) != expected:
            raise RuntimeError('Frozen failure evidence changed: '+relative)
        paths.add(relative)
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest, closed = hashlib.sha256(), {}
    for relative in sorted(paths):
        path = GRAVITY/relative
        digest.update(relative.encode()); digest.update(b'\0'); digest.update(path.read_bytes())
        closed[relative] = cached.sha(path)
    return digest.hexdigest(), closed, files, r12_files, base_files


def diagnostic_checks(report):
    """Require the frozen failure classes; this never returns a quality pass."""
    from research.cup_r11_cached import entry as cached
    contract = cached.read_json(HERE/'diagnostic_contract.json')
    chart = report['coherent_chart_diagnostic']
    summary = chart['summary']
    if (report['source_sha256'] != R17_SOURCE
        or summary['structurally_eligible_diagnostic_keys'] != []
        or summary['rows'] != contract['known_five_key_rows']
        or not chart['saved_reopen_identical']
        or any(report[g] is not False for g in ('G1', 'G2', 'G3'))):
        raise RuntimeError('Strict R17 failure status differs from the fixed diagnostic scope')
    for row in chart['five_key_features']:
        key = str(row['frame'])
        if (row['flipped_fill_triangles'] != contract['known_viewport_fill_flips'][key]
            or row['uncovered_skin_closure_vertices']
            or row['uncovered_outer_outline_end_vertices']
            or row['maximum_crease_edge_error_px'] > .03
            or row['independent_visual_or_physical_contact_pass'] is not False):
            raise RuntimeError('A native chart, closure or crease diagnostic changed at '+key)
    for key, row in chart['after_R17_crossings'].items():
        if row['opaque_opaque_domain_pairs'] != contract['known_opaque_opaque_domain_pairs'][key]:
            raise RuntimeError('Native ownership/crossing classes changed at '+key)
    for row in summary['rows']:
        if row['frame'] in RENDER_KEYS and (
            row['blockers'] != ['native chart triangles fold in projection']
            or row['opaque_opposing_hand_crossings']
            or any(row['head_bowl_crossing_change'].values())):
            raise RuntimeError('Unreviewed diagnostic blocker at requested key')
    if (report['current_layer_depth_diagnostic']['after_r17']
        ['pixels_with_native_same_domain_painter_order_inversion']):
        raise RuntimeError('Inherited R12 layer repair regressed')
    return {'status': 'NON_APPROVED_DIAGNOSTIC_ONLY',
        'render_scope': list(RENDER_KEYS), 'visual_inspection_authorized': True,
        'normal_entry_strict_gate_pass': False, 'strict_chart_orientation_pass': False,
        'physical_construction_gate_pass': False,
        'original_strict_R17_gate': summary,
        'historical_precision_summary': contract['historical_precision_summary'],
        'historical_precision_scope': contract['historical_precision_scope'],
        'frozen_local_native_scene_sha256': contract['frozen_local_native_scene_sha256'],
        'frozen_failure_evidence_sha256': contract['frozen_evidence'],
        'G1': False, 'G2': False, 'G3': False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=7975)
    parser.add_argument('--end', type=int, default=7975)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--cache-root', type=Path)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--require-cache', action='store_true')
    parser.add_argument('--source-id', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid, sources, r17_sources, r12_sources, base_files = source_identity()
    if args.source_id:
        print(sid); return
    if args.start != args.end or args.start not in RENDER_KEYS:
        raise ValueError('NON_APPROVED diagnostic accepts only single7975 or single7969')
    if args.out is None:
        raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Actual rendering requires GitHub Actions')

    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    from research.cup_r17_hand_chart import entry as rejected
    started = time.monotonic()
    runtime = cached.runtime_identity(); root = cached.cache_root(args.cache_root)
    base_cache = root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    r12_cache = root/(rejected.R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    r17_cache = root/(R17_SOURCE+'-hands-blender-'+cached.BLENDER_VERSION)
    if args.require_cache and not all(p.is_dir() for p in (base_cache, r12_cache, r17_cache)):
        raise RuntimeError('--require-cache prohibits any native preparation')
    with cached.cache_lock(root):
        base_hit = base_cache.exists()
        if not base_hit:
            cached.prepare(root, base_cache, base, base_files, runtime)
        base_manifest = cached.validate_cache(base_cache, base_files, runtime)
    with r12.candidate_lock(root, rejected.R12_SOURCE):
        r12_hit = r12_cache.exists()
        if not r12_hit:
            r12.prepare(root, r12_cache, base_cache, base_manifest, rejected.R12_SOURCE, r12_sources, runtime)
        r12_manifest = r12.validate_cache(r12_cache, rejected.R12_SOURCE, r12_sources, runtime, base_manifest)
    with r12.candidate_lock(root, R17_SOURCE):
        r17_hit = r17_cache.exists()
        if not r17_hit:
            rejected.prepare(root, r17_cache, r12_cache, r12_manifest, R17_SOURCE, r17_sources, runtime)
        manifest = rejected.validate_cache(r17_cache, R17_SOURCE, r17_sources, runtime, r12_manifest)
    report = cached.read_json(r17_cache/'build_receipt.json')
    status = diagnostic_checks(report)
    scene = rejected.open_scene(r17_cache/rejected.SCENE_FILE, R17_SOURCE)
    names = rejected.identity(scene)
    if names != manifest['object_identity']:
        raise RuntimeError('Frozen R17 native object identity differs')
    replay = cached.verify_native(base, names, cached.read_json(r17_cache/'replay_keys.json'))
    durable = GRAVITY/'outputs'/('volume-'+sid[:16]); durable.mkdir(parents=True, exist_ok=True)
    artifact = durable/ARTIFACT_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact) != manifest['saved_scene_sha256']:
            raise RuntimeError('Existing unchanged R17 artifact SHA differs')
    else:
        temporary = durable/(ARTIFACT_FILE+'.partial')
        shutil.copyfile(r17_cache/rejected.SCENE_FILE, temporary)
        if cached.sha(temporary) != manifest['saved_scene_sha256']:
            raise RuntimeError('Unchanged R17 scene copy SHA differs')
        temporary.replace(artifact)
    frame = args.start; base.scene_frame(frame); args.out.mkdir(parents=True, exist_ok=True)
    original = cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
    receipt = dict(original, **report)
    receipt.update(version=VERSION, frame=frame, source_seconds=frame/30., source_sha256=sid,
        source_closure=sources, r17_source_sha256=R17_SOURCE, base_source_sha256=cached.BASE_SOURCE,
        r12_source_sha256=rejected.R12_SOURCE, r12_saved_scene_sha256=r12_manifest['saved_scene_sha256'],
        saved_scene=str(artifact.relative_to(GRAVITY)), saved_scene_source_sha256=R17_SOURCE,
        saved_scene_sha256=manifest['saved_scene_sha256'],
        diagnostic_status=status, normal_entry_strict_gate_pass=False,
        strict_chart_orientation_pass=False, physical_construction_gate_pass=False,
        visual_status='NON_APPROVED_DIAGNOSTIC_ONLY', motion_status='UNAPPROVED_SPARSE_KEYS',
        diagnostic_only=True, full_scene_animation_complete=False, G1=False, G2=False, G3=False,
        commit=os.environ.get('GITHUB_SHA', 'local-build-only'), run_id=os.environ.get('GITHUB_RUN_ID'),
        cache_runtime_binding=runtime, cache_manifest_sha256=cached.sha(r17_cache/'cache_manifest.json'),
        cache_schema=rejected.CACHE_SCHEMA, r17_cache_hit=r17_hit, r12_cache_hit=r12_hit,
        base_cache_hit=base_hit, cache_replay=replay,
        native_hand_build_invocations_this_command=0 if r17_hit else 1,
        native_r12_build_invocations_this_command=0 if r12_hit else 1,
        base_native_build_invocations_this_command=0 if base_hit else 1,
        native_scene_edits_this_command=0, native_scene_saves_this_command=0,
        build_seconds=time.monotonic()-started, external_reference_images=0,
        source_image_inputs=0, reference_image_inputs=0, local_render_calls=0,
        limitations=original['limitations']+[
            'NON_APPROVED diagnostic of7975/7969 only. The normal R17 entry remains unchanged and refuses all failed keys.',
            'Strict native chart orientation remains FAIL. Historical double-precision geometry diagnostics are retained verbatim and separately bound to their exact saved scene.',
            'Frame7962 is explicitly excluded for73 opaque opposing arm/hand crossing pairs. No hidden-seam exemption or source-owner pass is asserted.',
            'The native .blend is an unchanged byte copy of the strictly rejected R17 scene; the diagnostic adapter and frame receipt have separate source identities.',
            'Physical construction, head/bowl contact, full motion and G1/G2/G3 remain unapproved. Actual imagery is needed to assess the visible hand-chart repair.'])
    if not args.build_only:
        scene.render.filepath = str(args.out.resolve()/f'frame_{frame:06d}.png')
        render_start = time.monotonic()
        bpy.ops.render.render(write_still=True, scene=scene.name)
        png = Path(scene.render.filepath)
        if not png.is_file():
            raise RuntimeError('No actual GitHub diagnostic PNG produced')
        receipt.update(render_seconds=time.monotonic()-render_start,
                       png_sha256=cached.sha(png), bytes=png.stat().st_size)
    cached.write_json(durable/f'F{frame:06d}.json', receipt)
    if args.build_only:
        cached.write_json(HERE/'native_adapter_receipt.json', receipt)
    print('CUP_R17_NON_APPROVED_DIAGNOSTIC', json.dumps({'source_sha256':sid,
        'saved_scene_sha256':manifest['saved_scene_sha256'], 'r17_cache_hit':r17_hit,
        'build_seconds':receipt['build_seconds'], 'normal_entry_strict_gate_pass':False,
        'strict_chart_orientation_pass':False, 'physical_construction_gate_pass':False,
        'G1':False, 'G2':False, 'G3':False, 'rendered':not args.build_only}), flush=True)


if __name__ == '__main__':
    main()
