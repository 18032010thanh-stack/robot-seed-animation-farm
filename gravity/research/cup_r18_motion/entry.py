"""Full41 diagnostic motion foundation; unchanged R12 canaries and native rig.

Only missing R12 art/support correctives are authored. No R13/R15/R17 art is
merged. The saved scene is native and editable; actual rendering is GitHub-only.
"""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sys,tempfile,time
from pathlib import Path

HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
VERSION='GRAVITY_V1_CUP_R18_RETAINED_R12_FULL41_MOTION_FOUNDATION_1'
R12_SOURCE='04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4'
START,END=7954,7994
SCENE_FILE='cup_r18_retained_r12_7954_7994_motion_foundation.blend'
CACHE_SCHEMA='gravity-cup-r18-native-motion-foundation/1'


def source_identity():
    from research.cup_r11_cached import entry as cached
    from research.cup_r12_layers import entry as r12
    sid,files,base_files=r12.source_identity()
    if sid!=R12_SOURCE:raise RuntimeError('Frozen R12 source changed')
    closure=GRAVITY/'research/cup_r12_layers/source_closure.json'
    if cached.read_json(closure)!={'source_sha256':sid,'files':files}:
        raise RuntimeError('Frozen R12 published source closure differs')
    paths=set(files)|{closure.relative_to(GRAVITY).as_posix(),
        (HERE/'source_motion_observations.json').relative_to(GRAVITY).as_posix()}
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest=hashlib.sha256();closed={}
    for relative in sorted(paths):
        path=GRAVITY/relative;digest.update(relative.encode());digest.update(b'\0');digest.update(path.read_bytes())
        closed[relative]=cached.sha(path)
    return digest.hexdigest(),closed,files,base_files


def open_scene(path,sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
    scenes=[s for s in bpy.data.scenes if s.get('pipeline')==VERSION]
    if len(scenes)!=1:raise RuntimeError('R18 native main scene missing or ambiguous')
    scene=scenes[0];bpy.context.window.scene=scene
    if (scene.get('gravity_r18_source_sha256')!=sid or
        list(scene.get('gravity_r18_authored_art_frames',[]))!=list(range(START,END+1))):
        raise RuntimeError('R18 full41 saved source/scope differs')
    if (scene.render.engine!='CYCLES' or scene.cycles.device!='CPU' or scene.cycles.samples!=16
        or (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)!=(1920,1080,100)
        or scene.render.fps!=30 or scene.render.fps_base!=1.):raise RuntimeError('Protected render settings changed')
    if any((s.frame_start,s.frame_end)!=(START,END) for s in bpy.data.scenes):raise RuntimeError('Component timeline changed')
    if any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images):raise RuntimeError('Image-backed inputs prohibited')
    return scene


def replay_all(scene,state,expected):
    from research.cup_r11_sequence import entry as base
    from research.cup_r18_motion import verify
    # Activate all actually used expression variants before reverse replay.
    # This changes no visibility flags and avoids lazily stale hidden groups.
    for frame in range(START,END+1):base.scene_frame(frame)
    replay=[]
    for frame in reversed(range(START,END+1)):
        base.scene_frame(frame)
        art=verify.art_fingerprint(scene,state);protected=verify.protected_frame(scene,state)
        old=expected[str(frame)]
        if art!=old['art_objects'] or protected!=old['protected']:
            changed=[n for n in art if art[n]!=old['art_objects'].get(n)]
            raise RuntimeError('R18 exact native replay differs at '+str(frame)+': '+json.dumps({
                'art_objects':changed,'protected_before':old['protected'],'protected_after':protected}))
        replay.append({'frame':frame,'all_art_evaluated_coordinates_and_transforms_equal':True,
            'all_protected_evaluated_geometry_bones_camera_materials_fx_equal':True,
            'component_frames_equal':True,'face_visibility_equal':True,'pass':True})
    return replay


def prepare(root,destination,r12_cache,r12_manifest,sid,sources,runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12,diagnostic
    from research.cup_r18_motion import motion,verify
    started=time.monotonic();work=Path(tempfile.mkdtemp(prefix='preparing-cup-motion-',dir=root))
    scene=r12.open_candidate(r12_cache/r12.SCENE_FILE,R12_SOURCE);state=motion.restore_state(scene)
    for frame in range(START,END+1):base.scene_frame(frame)
    base.scene_frame(7975);animation_before=verify.retained_animation_digest(state)
    canary_key_hashes=verify.existing_canary_key_hashes(state)
    original_objects={o.name for o in bpy.data.objects};original_meshes={o.name for o in bpy.data.meshes}
    before_coverage=[];protected_before={};canary_before={}
    for frame in range(START,END+1):
        before_coverage.append(verify.coverage(scene,state,frame))
        protected_before[str(frame)]=verify.protected_frame(scene,state)
        if frame in motion.CANARIES:canary_before[str(frame)]=verify.art_fingerprint(scene,state)
    base.scene_frame(7975);old_layers=diagnostic.inspect(scene,state['objects'])
    completion=motion.complete_missing(state)
    if original_objects!={o.name for o in bpy.data.objects} or original_meshes!={o.name for o in bpy.data.meshes}:
        raise RuntimeError('Motion completion unexpectedly created/replaced native objects or meshes')
    if canary_key_hashes!=verify.existing_canary_key_hashes(state):raise RuntimeError('An existing R12 canary key changed')
    after_coverage=[verify.coverage(scene,state,f) for f in range(START,END+1)]
    half_coverage=[verify.coverage(scene,state,f,.5) for f in range(START,END)]
    if any(r['basis_only_objects'] or abs(r['minimum_corrective_sum']-1.)>1e-6
        or abs(r['maximum_corrective_sum']-1.)>1e-6 for r in after_coverage+half_coverage):
        raise RuntimeError('Native artwork still falls back to Basis between source keys')
    rows=[];preservation=[];snapshots={}
    for frame in range(START,END+1):
        row=verify.frame_diagnostic(scene,state,frame)
        if row['protected']!=protected_before[str(frame)]:raise RuntimeError('Retained native state changed at '+str(frame))
        if frame in motion.CANARIES and row['art_objects']!=canary_before[str(frame)]:
            raise RuntimeError('Existing rendered R12 art key changed at '+str(frame))
        if row['maximum_authored_projection_error_px']>.05:
            raise RuntimeError('Native artwork misses its retained authored path by more than0.05px')
        expected=motion.tracks.visible
        for obj in state['objects']:
            if (not obj.hide_render)!=expected(obj['gravity_art_domain'],frame):raise RuntimeError('Source view variant timing differs')
        rows.append(row);snapshots[str(frame)]={'art_objects':row['art_objects'],'protected':row['protected']}
        preservation.append({'frame':frame,'protected_native_equal':True,
            'existing_R12_canary_art_equal':True if frame in motion.CANARIES else None})
        print('CUP_R18_VERIFIED_NATIVE_FRAME',frame,'projection_px',row['maximum_authored_projection_error_px'],
              'layer_inversions',len(row['same_domain_layer_inversions']),flush=True)
    base.scene_frame(7975)
    if verify.retained_animation_digest(state)!=animation_before:raise RuntimeError('Retained rig/cloth/head/FX animation data changed')
    new_layers=diagnostic.inspect(scene,state['objects'])
    if old_layers!=new_layers:raise RuntimeError('Existing47-ray R12 canary diagnostic changed')
    scene['pipeline']=VERSION;scene['gravity_r18_source_sha256']=sid
    scene['gravity_r18_authored_art_frames']=list(range(START,END+1))
    scene['candidate_status']='FULL41_NATIVE_MOTION_FOUNDATION_VISUAL_AND_CONTACT_UNAPPROVED'
    scene['reference_pixels']=0
    base.scene_frame(7975)
    bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()),compress=True)
    saved_sha=cached.sha(work/SCENE_FILE)
    scene=open_scene(work/SCENE_FILE,sid);state=motion.restore_state(scene)
    replay=replay_all(scene,state,snapshots)
    base.scene_frame(7975)
    if verify.retained_animation_digest(state)!=animation_before:raise RuntimeError('Retained native actions changed after save/reopen')
    if canary_key_hashes!=verify.existing_canary_key_hashes(state):raise RuntimeError('Original five canary keys changed after save/reopen')
    report={'version':VERSION,'source_sha256':sid,'saved_scene_sha256':saved_sha,
        'motion_completion':completion,'native_frame_coverage_complete':True,
        'before_integer_coverage':before_coverage,'after_integer_coverage':after_coverage,
        'after_half_frame_coverage':half_coverage,'five_original_key_hashes':canary_key_hashes,
        'retained_animation_digest':animation_before,'native_preservation':preservation,
        'all41_diagnostics':rows,'temporal_summary':verify.temporal_summary(rows),
        'original47_ray_F7975_unchanged':True,'original47_ray_F7975_diagnostic':new_layers,
        'saved_replay':replay,'authored_art_frames':list(range(START,END+1)),
        'diagnostic_render_eligible':True,'full_scene_animation_complete':False,
        'meaning':'Complete native frame coverage, with inherited visual/contact failures. This is not an approved shot or finished animation.',
        'native_rig_rebuilds':0,'native_art_mesh_rebuilds':0,'native_missing_corrective_bakes':36,
        'prepare_seconds':time.monotonic()-started,'source_image_inputs':0,'external_reference_images':0,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False}
    cached.write_json(work/'build_receipt.json',report);cached.write_json(work/'all_frames_proof.json',snapshots)
    manifest={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'r12_source_sha256':R12_SOURCE,'r12_saved_scene_sha256':r12_manifest['saved_scene_sha256'],
        'saved_scene_sha256':saved_sha,'authored_art_frames':list(range(START,END+1)),
        'external_reference_images':0,'payload_sha256':{p:cached.sha(work/p) for p in
            (SCENE_FILE,'build_receipt.json','all_frames_proof.json')}}
    cached.write_json(work/'cache_manifest.json',manifest);work.rename(destination)
    return manifest


def validate_cache(path,sid,sources,runtime,parent):
    from research.cup_r11_cached import entry as cached
    manifest=cached.read_json(cached.regular(path/'cache_manifest.json'))
    expected={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'r12_source_sha256':R12_SOURCE,'r12_saved_scene_sha256':parent['saved_scene_sha256'],
        'authored_art_frames':list(range(START,END+1)),'external_reference_images':0}
    if any(manifest.get(k)!=v for k,v in expected.items()):raise RuntimeError('R18 cache/source/runtime binding differs')
    if set(manifest['payload_sha256'])!={SCENE_FILE,'build_receipt.json','all_frames_proof.json'}:
        raise RuntimeError('R18 cache inventory differs')
    for relative,sha in manifest['payload_sha256'].items():
        if cached.sha(cached.regular(path/relative))!=sha:raise RuntimeError('R18 cache payload SHA differs: '+relative)
    if manifest['saved_scene_sha256']!=manifest['payload_sha256'][SCENE_FILE]:raise RuntimeError('R18 native scene SHA differs')
    report=cached.read_json(path/'build_receipt.json')
    if (report['source_sha256']!=sid or not report['native_frame_coverage_complete']
        or not report['diagnostic_render_eligible'] or len(report['saved_replay'])!=41
        or not all(r['pass'] for r in report['saved_replay']) or any(report[g] is not False for g in ('G1','G2','G3'))):
        raise RuntimeError('R18 native coverage/replay or unapproved status differs')
    return manifest


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--start',type=int,default=7975)
    parser.add_argument('--end',type=int,default=7975);parser.add_argument('--out',type=Path)
    parser.add_argument('--cache-root',type=Path);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--source-id',action='store_true')
    parser.add_argument('--require-retained-cache',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources,r12_sources,base_files=source_identity()
    if args.source_id:print(sid);return
    if not START<=args.start<=args.end<=END:raise ValueError('CUP motion scope is7954..7994 only')
    if args.out is None:raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Actual rendering requires GitHub Actions')
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    from research.cup_r18_motion import motion
    started=time.monotonic();runtime=cached.runtime_identity();root=cached.cache_root(args.cache_root)
    base_cache=root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    r12_cache=root/(R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    if args.require_retained_cache and not all(p.is_dir() for p in (base_cache,r12_cache)):
        raise RuntimeError('This invocation forbids reconstructing the retained native rig or R12 meshes')
    with cached.cache_lock(root):
        base_hit=base_cache.exists()
        if not base_hit:cached.prepare(root,base_cache,base,base_files,runtime)
        base_manifest=cached.validate_cache(base_cache,base_files,runtime)
    with r12.candidate_lock(root,R12_SOURCE):
        r12_hit=r12_cache.exists()
        if not r12_hit:r12.prepare(root,r12_cache,base_cache,base_manifest,R12_SOURCE,r12_sources,runtime)
        parent=r12.validate_cache(r12_cache,R12_SOURCE,r12_sources,runtime,base_manifest)
    cache=root/(sid+'-motion-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root,sid):
        hit=cache.exists()
        if not hit:prepare(root,cache,r12_cache,parent,sid,sources,runtime)
        manifest=validate_cache(cache,sid,sources,runtime,parent)
    scene=open_scene(cache/SCENE_FILE,sid);state=motion.restore_state(scene)
    replay=replay_all(scene,state,cached.read_json(cache/'all_frames_proof.json'))
    report=cached.read_json(cache/'build_receipt.json')
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    artifact=durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact)!=manifest['saved_scene_sha256']:
            raise RuntimeError('Existing native motion artifact differs')
    else:
        temporary=durable/(SCENE_FILE+'.partial');shutil.copyfile(cache/SCENE_FILE,temporary)
        if cached.sha(temporary)!=manifest['saved_scene_sha256']:raise RuntimeError('Native motion copy SHA differs')
        temporary.replace(artifact)
    args.out.mkdir(parents=True,exist_ok=True);startup=time.monotonic()-started
    by_frame={row['frame']:row for row in report['all41_diagnostics']}
    for frame in range(args.start,args.end+1):
        base.scene_frame(frame);original=cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
        receipt=dict(original,version=VERSION,frame=frame,source_seconds=frame/30.,source_sha256=sid,
            source_closure=sources,base_source_sha256=cached.BASE_SOURCE,r12_source_sha256=R12_SOURCE,
            saved_scene=str(artifact.relative_to(GRAVITY)),saved_scene_source_sha256=sid,
            saved_scene_sha256=manifest['saved_scene_sha256'],native_frame_coverage_complete=True,
            authored_art_frames=list(range(START,END+1)),full_scene_animation_complete=False,
            motion_completion=report['motion_completion'],native_motion_frame=by_frame[frame],
            temporal_summary=report['temporal_summary'],all41_saved_replay=replay,
            native_motion_build_receipt_sha256=cached.sha(cache/'build_receipt.json'),
            full_native_motion_build_evidence=report if frame==args.start else None,
            full_native_motion_evidence_receipt_frame=args.start,
            cache_runtime_binding=runtime,cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'),
            cache_schema=CACHE_SCHEMA,cache_hit=hit,r12_cache_hit=r12_hit,base_cache_hit=base_hit,
            native_rig_rebuilds_this_command=0 if base_hit else 1,
            native_r12_mesh_builds_this_command=0 if r12_hit else 1,
            missing_art_bake_invocations_this_command=0 if hit else 1,
            build_seconds=startup,commit=os.environ.get('GITHUB_SHA','local-build-only'),
            run_id=os.environ.get('GITHUB_RUN_ID'),source_image_inputs=0,reference_image_inputs=0,
            external_reference_images=0,local_render_calls=0,G1=False,G2=False,G3=False,
            limitations=original['limitations']+[
                'This route completes36 missing R12 artwork correctives on the retained full41 native rig/cloth/head/bowl/FX bake. The five actual canary states remain unchanged.',
                'All41 native frames and40 half-frame blend intervals have corrective coverage; this is not an approved motion or source-likeness pass.',
                'R13 hands remain rejected; unreviewed R15 bowl and R17 hand changes are not merged.',
                'Finite tracked camera rays and skeletal marker distances do not certify hidden construction or physical contact. All original failures remain.',
                'The source-timed7958 entry,7969 hand-view switch and7989–7991 expression changes require actual sequence review.'])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.monotonic()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            png=Path(scene.render.filepath)
            if not png.is_file():raise RuntimeError('No actual GitHub motion PNG')
            receipt.update(render_seconds=time.monotonic()-t,png_sha256=cached.sha(png),bytes=png.stat().st_size)
        cached.write_json(durable/f'F{frame:06d}.json',receipt)
        if args.build_only:cached.write_json(HERE/'native_build_receipt.json',receipt)
    print('CUP_R18_NATIVE_MOTION_RECEIPT',json.dumps({'source_sha256':sid,'saved_scene_sha256':manifest['saved_scene_sha256'],
        'cache_hit':hit,'startup_seconds':startup,'native_frame_coverage_complete':True,
        'local_render_calls':0,'rendered':not args.build_only,'G1':False,'G2':False,'G3':False}),flush=True)


if __name__=='__main__':main()
