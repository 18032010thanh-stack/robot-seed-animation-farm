"""Explicitly NON_APPROVED R14 fixed-target diagnostic. GitHub render only.

The original R14 entry and strict failed head/precedence gate remain intact.
This separate adapter records that failure and permits only source-reviewed
visibility diagnostics; it cannot publish a construction or visual pass.
"""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
VERSION='GRAVITY_V1_CUP_R14_NON_APPROVED_DIAGNOSTIC_1'
R14_SOURCE='9521aa08121b6c8fd9e4bc8e04ff8a6447621d7a34469a9a946194ce4f6cceb0'
COMPARISON_SOURCE='aeab7babb4886804a45aa3894f6049a009249790ccdfe272209ce0c886905fb4'
KEYS=(7962,7969,7975,7990,7994)
RENDER_KEYS=(7962,7969)
SCENE_FILE='cup_r14_NON_APPROVED_two_key_diagnostic.blend'
CACHE_SCHEMA='gravity-cup-r14-non-approved-diagnostic/1'


def source_identity():
    from research.cup_r11_cached import entry as cached
    from research.cup_r14_support import entry as rejected
    sid,files,r12_files,base_files=rejected.source_identity()
    if sid!=R14_SOURCE:raise RuntimeError('Rejected R14 source changed')
    if cached.read_json(GRAVITY/'research/cup_r14_support/source_closure.json')!={'source_sha256':sid,'files':files}:
        raise RuntimeError('Rejected R14 published closure differs')
    comparison=cached.read_json(GRAVITY/'research/cup_r14_comparison/source_closure.json')
    if comparison['source_sha256']!=COMPARISON_SOURCE:raise RuntimeError('Fixed comparison identity changed')
    digest=hashlib.sha256()
    for relative in sorted(comparison['files']):
        path=GRAVITY/relative
        if cached.sha(path)!=comparison['files'][relative]:raise RuntimeError('Comparison dependency changed: '+relative)
        digest.update(relative.encode());digest.update(b'\0');digest.update(path.read_bytes())
    if digest.hexdigest()!=COMPARISON_SOURCE:raise RuntimeError('Comparison closure identity differs')
    paths=set(comparison['files'])|{'research/cup_r14_comparison/source_closure.json',
        'research/cup_r14_diagnostic/source_owner_observations.json'}
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest=hashlib.sha256();closed={}
    for relative in sorted(paths):
        path=GRAVITY/relative;digest.update(relative.encode());digest.update(b'\0');digest.update(path.read_bytes())
        closed[relative]=cached.sha(path)
    return digest.hexdigest(),closed,r12_files,base_files


def diagnostic_checks(report):
    from research.cup_r11_cached import entry as cached
    from research.cup_r14_support import validation
    observations=cached.read_json(HERE/'source_owner_observations.json')
    before_contacts=[];after_contacts=[];before_owners=[];after_owners=[];obstacles=[]
    transitions=0;near_coincident=0
    for row in report['frames']:
        frame=row['frame'];before=row['before_contacts'];after=row['after_contacts']
        before_contacts.append(before);after_contacts.append(after)
        before_owners.append(row['before_arm_owners']);after_owners.append(row['after_arm_owners'])
        obstacles.append(row['head_bowl_vertex_precedence'])
        if after['arm_l/arm_r']['proper_crossing_pairs']:
            raise RuntimeError('Original mutual arm crossing remains')
        for pair in ('arm_l/head','arm_r/head','arm_l/bowl','arm_r/bowl'):
            old=before[pair]['proper_crossing_pairs'];new=after[pair]['proper_crossing_pairs']
            if new>old or (new and (frame!=7962 or pair!='arm_l/head')):
                raise RuntimeError('New or increased arm obstacle defect in diagnostic')
        if (row['before_hand_head_bowl_clearance']['proper_crossing_pairs'] or
            row['after_hand_head_bowl_clearance']['proper_crossing_pairs']):
            raise RuntimeError('Visible hand/head/bowl clearance differs')
        old=row['before_arm_owners'];new=row['after_arm_owners']
        if old is not None and (old['both_arm_hits']!=new['both_arm_hits'] or
            new['near_arm_in_front']!=new['both_arm_hits'] or new['far_arm_in_front'] or
            new['within_5um'] or new['minimum_near_before_far_gap_m']<.0005):
            raise RuntimeError('Near-arm source ownership or projection coverage failed')
        allowed=observations['allowed_first_hit_changes'].get(str(frame),[])
        for category in ('unambiguous_domain_changes','near_coincident_domain_changes'):
            for change in row['first_hit_comparison'][category]:
                front=change['before'][0]['domain'] if change['before'] else None
                back=change['after'][0]['domain'] if change['after'] else None
                x,y=change['pixel']
                if not any(r['from']==front and r['to']==back and r['bounds_px'][0]<=x<=r['bounds_px'][2]
                    and r['bounds_px'][1]<=y<=r['bounds_px'][3] for r in allowed):
                    raise RuntimeError('Unreviewed source-owner change in fixed diagnostic')
            if category=='unambiguous_domain_changes':transitions+=len(row['first_hit_comparison'][category])
            else:near_coincident+=len(row['first_hit_comparison'][category])
        protected=row['protected_native']
        if (any(v!=0. for v in protected['evaluated_mesh_max_distance_m'].values()) or
            any(protected[k]!=0. for k in ('pose_bone_matrix_max_error','rig_world_matrix_max_error',
                'camera_world_matrix_max_error','camera_lens_error'))):
            raise RuntimeError('Protected native construction changed')
    if report['inherited_47_point_layer_regression']['pixels_with_native_same_domain_painter_order_inversion']:
        raise RuntimeError('Retained R12 layer repair regressed')
    try:
        original_gate=validation.require(before_contacts,after_contacts,before_owners,after_owners,obstacles)
    except RuntimeError as failure:
        original_gate={'pass':False,'failure':str(failure)}
    if original_gate['pass']:
        raise RuntimeError('Frozen rejected candidate unexpectedly changed its strict gate result')
    return {'diagnostic_eligible':True,'original_strict_R14_gate':original_gate,
        'physical_construction_gate_pass':False,'head_clearance_gate_pass':False,
        'head_vertex_precedence_changed':sum(r['obstacles']['head']['precedence_flips'] for r in obstacles),
        'source_reviewed_unambiguous_first_hit_changes':transitions,
        'source_reviewed_near_coincident_first_hit_changes':near_coincident,
        'meaning':'Eligible only for an actual diagnostic image; original failed construction/head/precedence gate retained.',
        'G1':False,'G2':False,'G3':False}


def open_scene(path,sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
    matches=[s for s in bpy.data.scenes if s.get('pipeline')==VERSION]
    if len(matches)!=1:raise RuntimeError('Diagnostic scene missing or ambiguous')
    scene=matches[0];bpy.context.window.scene=scene
    if (scene.get('gravity_r14_diagnostic_source_sha256')!=sid or
        scene.get('candidate_status')!='NON_APPROVED_INHERITED_HEAD_AND_PHYSICAL_CONTACT_FAIL' or
        list(scene.get('gravity_r14_diagnostic_frames',[]))!=list(KEYS)):
        raise RuntimeError('Non-approved diagnostic binding differs')
    if (scene.render.engine!='CYCLES' or scene.cycles.device!='CPU' or scene.cycles.samples!=16 or
        (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)!=(1920,1080,100) or
        scene.render.fps!=30 or scene.render.fps_base!=1.):raise RuntimeError('Protected renderer settings changed')
    if any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images):raise RuntimeError('Image-backed inputs prohibited')
    if any((s.frame_start,s.frame_end)!=(7954,7994) for s in bpy.data.scenes):raise RuntimeError('Component timeline changed')
    return scene


def prepare(root,destination,r12_cache,parent,sid,sources,runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    from research.cup_r14_support import entry as rejected,validation
    from research.cup_r14_comparison import inspect_fixed
    started=time.monotonic();work=Path(tempfile.mkdtemp(prefix='preparing-cup-diagnostic-',dir=root))
    argv=sys.argv
    try:
        sys.argv=[str(inspect_fixed.__file__),'--','--r12',str(r12_cache/r12.SCENE_FILE),
            '--out',str(work/'fixed_target_comparison.json')]
        inspect_fixed.main()
    finally:sys.argv=argv
    comparison=cached.read_json(work/'fixed_target_comparison.json')
    eligibility=diagnostic_checks(comparison)
    scene=bpy.context.scene;names=rejected.identity(scene)
    scene['pipeline']=VERSION;scene['gravity_r14_diagnostic_source_sha256']=sid
    scene['gravity_r14_diagnostic_frames']=list(KEYS)
    scene['candidate_status']='NON_APPROVED_INHERITED_HEAD_AND_PHYSICAL_CONTACT_FAIL'
    scene['gravity_original_r14_source_sha256']=R14_SOURCE
    snapshots={str(f):cached.native_capture(base,names,f) for f in KEYS}
    full_hashes={};flags={}
    for frame in KEYS:
        base.scene_frame(frame)
        full_hashes[str(frame)]=rejected.retained_geometry_signature(names['objects'])
        flags[str(frame)]=validation.flags()
    base.scene_frame(7962)
    bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()),compress=True)
    saved_sha=cached.sha(work/SCENE_FILE)
    scene=open_scene(work/SCENE_FILE,sid)
    replay=cached.verify_native(base,names,snapshots)
    reopened=[]
    for frame in KEYS:
        base.scene_frame(frame)
        if (rejected.retained_geometry_signature(names['objects'])!=full_hashes[str(frame)] or
            validation.flags()!=flags[str(frame)]):raise RuntimeError('Complete native geometry/ray flags changed on reopen')
        expected=next(r for r in comparison['frames'] if r['frame']==frame)
        contacts=validation.contacts(scene);owners=validation.ownership(scene,frame)
        if contacts!=expected['after_contacts'] or owners!=expected['after_arm_owners']:
            raise RuntimeError('Diagnostic contacts/owners changed on reopen')
        reopened.append({'frame':frame,'all_60_native_mesh_coordinate_transform_hashes_equal':True,
            'all_visibility_ray_flags_equal':True,'contacts_and_owners_equal':True})
    report={'version':VERSION,'source_sha256':sid,'status':'NON_APPROVED_ACTUAL_DIAGNOSTIC_ONLY',
        'eligibility':eligibility,'original_failed_source_sha256':R14_SOURCE,
        'fixed_target_comparison':comparison,'saved_replay':replay,'complete_saved_geometry_replay':reopened,
        'native_art':{'persistent_mesh_objects':56,'modified_arm_objects':12,'unchanged_hand_hook_body_objects':44,
            'authored_source_frames':list(KEYS),'complete_source_shot_animation':False},
        'all_meshes_by_frame_sha256':full_hashes,'ray_flags_by_frame_sha256':flags,
        'saved_scene_sha256':saved_sha,'prepare_seconds':time.monotonic()-started,
        'original_strict_R14_gate_pass':False,'head_clearance_gate_pass':False,'physical_construction_gate_pass':False,
        'full_scene_animation_complete':False,'source_image_inputs':0,'external_reference_images':0,
        'local_render_calls':0,'depth_design_changes':0,'depth_push_iterations':0,'G1':False,'G2':False,'G3':False}
    cached.write_json(work/'build_receipt.json',report);cached.write_json(work/'replay_keys.json',snapshots)
    payloads=(SCENE_FILE,'fixed_target_comparison.json','build_receipt.json','replay_keys.json')
    manifest={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'r12_saved_scene_sha256':parent['saved_scene_sha256'],'saved_scene_sha256':saved_sha,
        'object_identity':names,'authored_art_frames':list(KEYS),'external_reference_images':0,
        'payload_sha256':{p:cached.sha(work/p) for p in payloads}}
    cached.write_json(work/'cache_manifest.json',manifest);work.rename(destination)


def validate_cache(cache,sid,sources,runtime,parent):
    from research.cup_r11_cached import entry as cached
    manifest=cached.read_json(cached.regular(cache/'cache_manifest.json'))
    expected={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'r12_saved_scene_sha256':parent['saved_scene_sha256'],'authored_art_frames':list(KEYS),'external_reference_images':0}
    if any(manifest.get(k)!=v for k,v in expected.items()):raise RuntimeError('Diagnostic cache/source/runtime binding differs')
    if set(manifest['payload_sha256'])!={SCENE_FILE,'fixed_target_comparison.json','build_receipt.json','replay_keys.json'}:
        raise RuntimeError('Diagnostic cache inventory differs')
    for p,sha in manifest['payload_sha256'].items():
        if cached.sha(cached.regular(cache/p))!=sha:raise RuntimeError('Diagnostic cache payload SHA differs: '+p)
    if manifest['saved_scene_sha256']!=manifest['payload_sha256'][SCENE_FILE]:raise RuntimeError('Scene SHA binding differs')
    report=cached.read_json(cache/'build_receipt.json')
    if (report['source_sha256']!=sid or report['original_strict_R14_gate_pass'] is not False or
        report['head_clearance_gate_pass'] is not False or report['physical_construction_gate_pass'] is not False or
        not report['eligibility']['diagnostic_eligible'] or not all(r['pass'] for r in report['saved_replay'])):
        raise RuntimeError('Diagnostic failure status or replay was changed')
    return manifest


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--start',type=int,default=7962)
    parser.add_argument('--end',type=int,default=7962);parser.add_argument('--out',type=Path)
    parser.add_argument('--cache-root',type=Path);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--source-id',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources,r12_sources,base_files=source_identity()
    if args.source_id:print(sid);return
    if args.start!=args.end or args.start not in RENDER_KEYS:raise ValueError('NON_APPROVED diagnostic accepts single7962 or7969 only')
    if args.out is None:raise ValueError('--out required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Actual rendering requires GitHub Actions')
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    from research.cup_r14_support import entry as rejected
    started=time.monotonic();runtime=cached.runtime_identity();root=cached.cache_root(args.cache_root)
    base_cache=root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    with cached.cache_lock(root):
        base_hit=base_cache.exists()
        if not base_hit:cached.prepare(root,base_cache,base,base_files,runtime)
        base_manifest=cached.validate_cache(base_cache,base_files,runtime)
    r12_cache=root/(rejected.R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root,rejected.R12_SOURCE):
        r12_hit=r12_cache.exists()
        if not r12_hit:r12.prepare(root,r12_cache,base_cache,base_manifest,rejected.R12_SOURCE,r12_sources,runtime)
        parent=r12.validate_cache(r12_cache,rejected.R12_SOURCE,r12_sources,runtime,base_manifest)
    cache=root/(sid+'-non-approved-diagnostic-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root,sid):
        hit=cache.exists()
        if not hit:prepare(root,cache,r12_cache,parent,sid,sources,runtime)
        manifest=validate_cache(cache,sid,sources,runtime,parent)
    scene=open_scene(cache/SCENE_FILE,sid);names=rejected.identity(scene)
    if names!=manifest['object_identity']:raise RuntimeError('Saved native diagnostic identity differs')
    replay=cached.verify_native(base,names,cached.read_json(cache/'replay_keys.json'))
    report=cached.read_json(cache/'build_receipt.json')
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    artifact=durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact)!=manifest['saved_scene_sha256']:raise RuntimeError('Existing diagnostic artifact differs')
    else:
        part=durable/(SCENE_FILE+'.partial');shutil.copyfile(cache/SCENE_FILE,part)
        if cached.sha(part)!=manifest['saved_scene_sha256']:raise RuntimeError('Native diagnostic copy differs')
        part.replace(artifact)
    frame=args.start;base.scene_frame(frame);args.out.mkdir(parents=True,exist_ok=True)
    original=cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
    receipt=dict(original,**report)
    receipt.update(frame=frame,source_seconds=frame/30.,source_sha256=sid,source_closure=sources,
        base_source_sha256=cached.BASE_SOURCE,r12_source_sha256=rejected.R12_SOURCE,
        original_failed_source_sha256=R14_SOURCE,commit=os.environ.get('GITHUB_SHA','local-build-only'),
        run_id=os.environ.get('GITHUB_RUN_ID'),saved_scene=str(artifact.relative_to(GRAVITY)),
        saved_scene_source_sha256=sid,cache_runtime_binding=runtime,cache_hit=hit,r12_cache_hit=r12_hit,
        base_cache_hit=base_hit,build_seconds=time.monotonic()-started,cache_replay=replay,
        external_reference_images=0,source_image_inputs=0,reference_image_inputs=0,
        limitations=original['limitations']+[
            'NON_APPROVED diagnostic: original R14 head clearance and head-precedence gate remains FAIL.',
            'Inherited physical hand/head/bowl construction remains FAIL; no ray flag or shadow proxy changed.',
            'Only 7962 and7969 are eligible for actual diagnostic rendering; five sparse native keys are not full41 motion.',
            'Source-reviewed first-hit gains and native replay are not visual or physical construction approval.'])
    if not args.build_only:
        scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.monotonic()
        bpy.ops.render.render(write_still=True,scene=scene.name)
        png=Path(scene.render.filepath)
        if not png.is_file():raise RuntimeError('No actual diagnostic PNG produced')
        receipt.update(render_seconds=time.monotonic()-t,png_sha256=cached.sha(png),bytes=png.stat().st_size)
    cached.write_json(durable/f'F{frame:06d}.json',receipt)
    print('CUP_R14_NON_APPROVED_DIAGNOSTIC',json.dumps({'source_sha256':sid,'saved_scene_sha256':manifest['saved_scene_sha256'],
        'cache_hit':hit,'build_seconds':receipt['build_seconds'],'head_clearance_gate_pass':False,
        'physical_construction_gate_pass':False,'G1':False,'G2':False,'rendered':not args.build_only}),flush=True)


if __name__=='__main__':main()
