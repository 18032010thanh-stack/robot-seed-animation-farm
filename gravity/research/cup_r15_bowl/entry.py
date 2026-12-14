"""Cached native bowl-only form material candidate on frozen R12 risk keys."""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
VERSION='GRAVITY_V1_CUP_R15_BOWL_FORM_RISK_KEYS_1'
R12_SOURCE='04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4'
KEYS=(7962,7969,7975,7990,7994)
RENDER_KEYS=(7962,7975,7994)
SCENE_FILE='cup_r15_bowl_form_three_risk_keys.blend'
CACHE_SCHEMA='gravity-cup-bowl-form-cache/1'


def source_identity():
    from research.cup_r12_layers import entry as r12
    from research.cup_r11_cached import entry as cached
    sid,inherited,base_files=r12.source_identity()
    if sid!=R12_SOURCE:raise RuntimeError('Frozen R12 source changed')
    declared=GRAVITY/'research/cup_r12_layers/source_closure.json'
    if cached.read_json(declared)!={'source_sha256':sid,'files':inherited}:raise RuntimeError('Frozen R12 published closure differs')
    paths=set(inherited)|{declared.relative_to(GRAVITY).as_posix()}
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest=hashlib.sha256();files={}
    for relative in sorted(paths):
        path=GRAVITY/relative;digest.update(relative.encode()+b'\0'+path.read_bytes());files[relative]=cached.sha(path)
    return digest.hexdigest(),files,inherited,base_files


def activate_native_expressions():
    """Populate inherited hidden expression caches once, without mutation."""
    from research.cup_r11_sequence import entry as base
    for frame in KEYS:base.scene_frame(frame)
    base.scene_frame(7975)


def geometry_signature(scene,details=False):
    """All scene transforms and evaluated geometry, excluding form normals.

    Inherited hidden expression objects have lazy cached world matrices.
    Their ordinary native parent/basis transform is used recursively; this
    does not change flags, poses or tolerances and includes the same input.
    See the zero-mutation hidden_evaluation_diagnosis.json.
    """
    import bpy
    from array import array
    graph=bpy.context.evaluated_depsgraph_get();rows={}
    flags=('hide_render','visible_camera','visible_shadow','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter')
    def native_world(obj):
        if obj.hide_render and obj.parent and obj.parent_type=='OBJECT' and not obj.constraints:
            return native_world(obj.parent) @ obj.matrix_parent_inverse @ obj.matrix_basis
        return obj.matrix_world
    for obj in sorted(scene.objects,key=lambda o:o.name):
        digest=hashlib.sha256();digest.update(array('d',(v for r in native_world(obj) for v in r)).tobytes())
        data={'matrix_geometry_sha256':None,'type':obj.type,'flags':{f:bool(getattr(obj,f)) for f in flags if hasattr(obj,f)}}
        data['transform_read']='native_parent_basis' if obj.hide_render and obj.parent and obj.parent_type=='OBJECT' and not obj.constraints else 'evaluated_world'
        if obj.type in {'MESH','CURVE'}:
            evaluated=obj.evaluated_get(graph);mesh=evaluated.to_mesh()
            if mesh is None:
                if obj.type!='CURVE':raise RuntimeError('Native mesh failed evaluation: '+obj.name)
                # Empty native curves have no evaluated surface. Preserve
                # their actual spline/shape input as well as that condition.
                data['no_evaluated_curve_surface']=True
                data['curve_shape']={'bevel_depth':obj.data.bevel_depth,'bevel_resolution':obj.data.bevel_resolution,
                    'resolution_u':obj.data.resolution_u,'splines':[
                        {'type':s.type,'cyclic':s.use_cyclic_u,'points':[list(p.co) for p in s.points],
                         'bezier':[(list(p.co),list(p.handle_left),list(p.handle_right)) for p in s.bezier_points]}
                        for s in obj.data.splines]}
            else:
                digest.update(array('d',(v for p in mesh.vertices for v in p.co)).tobytes())
                digest.update(array('I',(i for p in mesh.polygons for i in p.vertices)).tobytes())
            evaluated.to_mesh_clear()
        if obj.type=='ARMATURE':
            data['bones']={b.name:[list(r) for r in b.matrix] for b in obj.pose.bones}
        if obj.type=='CAMERA':data['lens']=obj.data.lens
        data['matrix_geometry_sha256']=digest.hexdigest();rows[obj.name]=data
    return rows if details else hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()


def open_scene(path,sid):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
    matches=[s for s in bpy.data.scenes if s.get('pipeline')==VERSION]
    if len(matches)!=1:raise RuntimeError('Bowl candidate scene missing or ambiguous')
    scene=matches[0];bpy.context.window.scene=scene
    if (scene.get('gravity_r15_source_sha256')!=sid or list(scene.get('gravity_r15_art_frames',[]))!=list(KEYS)):
        raise RuntimeError('Saved bowl source/sparse scope binding differs')
    if (scene.render.engine!='CYCLES' or scene.cycles.device!='CPU' or scene.cycles.samples!=16 or
        (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)!=(1920,1080,100) or
        scene.render.fps!=30 or scene.render.fps_base!=1.):raise RuntimeError('Protected renderer settings changed')
    if any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images):raise RuntimeError('Reference/raster-backed inputs prohibited')
    if any((s.frame_start,s.frame_end)!=(7954,7994) for s in bpy.data.scenes):raise RuntimeError('Component source timeline changed')
    activate_native_expressions()
    return scene


def prepare(root,destination,r12_cache,parent,sid,sources,runtime):
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12,layers
    from research.cup_r15_bowl import form,inspect_native
    started=time.monotonic();work=Path(tempfile.mkdtemp(prefix='preparing-cup-bowl-',dir=root))
    scene=r12.open_candidate(r12_cache/r12.SCENE_FILE,R12_SOURCE)
    activate_native_expressions()
    before={}
    for frame in KEYS:base.scene_frame(frame);before[str(frame)]=geometry_signature(scene)
    baseline=inspect_native.read(scene,RENDER_KEYS)
    base.scene_frame(7975);change=form.install(scene)
    preservation=[]
    for frame in KEYS:
        base.scene_frame(frame);after=geometry_signature(scene)
        if after!=before[str(frame)]:raise RuntimeError('Bowl-only material candidate changed native geometry/transforms/ray flags')
        preservation.append({'frame':frame,'all_scene_geometry_transform_ray_bone_camera_sha256':after,'pass':True})
    normals=form.verify_normals(scene,KEYS);material_sha=form.material_signature()
    scene['pipeline']=VERSION;scene['gravity_r15_source_sha256']=sid;scene['gravity_r15_art_frames']=list(KEYS)
    scene['candidate_status']='BOWL_ONLY_MATERIAL_HYPOTHESIS_NO_G1_CONTACT_APPROVAL'
    identity=r12.identity_for(scene,layers)
    snapshots={str(f):cached.native_capture(base,identity,f) for f in KEYS}
    base.scene_frame(7975);bpy.ops.wm.save_as_mainfile(filepath=str((work/SCENE_FILE).resolve()),compress=True)
    saved_sha=cached.sha(work/SCENE_FILE);scene=open_scene(work/SCENE_FILE,sid)
    replay=cached.verify_native(base,identity,snapshots);normal_replay=form.verify_normals(scene,KEYS)
    reopened=[]
    for frame in KEYS:
        base.scene_frame(frame);actual=geometry_signature(scene)
        if actual!=before[str(frame)]:raise RuntimeError('Full native geometry/ray/bone state changed on reopen')
        if form.material_signature()!=material_sha:raise RuntimeError('Bowl native material changed on reopen')
        reopened.append({'frame':frame,'all_scene_geometry_transform_ray_bone_camera_sha256':actual,'material_sha256':material_sha,'pass':True})
    report={'version':VERSION,'source_sha256':sid,'base_r12_source_sha256':R12_SOURCE,
        'native_bowl_change':change,'baseline_normal_diagnostic':baseline,'normal_field_verification':normals,
        'normal_field_saved_replay':normal_replay,'protected_native_geometry':preservation,
        'saved_replay':replay,'complete_saved_replay':reopened,'material_sha256':material_sha,
        'saved_scene_sha256':saved_sha,'prepare_seconds':time.monotonic()-started,
        'native_bowl_material_build_invocations':1,'base_native_build_invocations':0,
        'native_initial_expression_activation_frames':list(KEYS),
        'hidden_transform_comparison':'ordinary_unconstrained_native_parent_basis_chain',
        'native_art':{'persistent_mesh_objects':56,'authored_source_frames':list(KEYS),
                      'complete_source_shot_animation':False,'changed_actor_art_objects':0},
        'render_risk_frames':list(RENDER_KEYS),'external_reference_images':0,'reference_image_inputs':0,
        'local_render_calls':0,'physical_contact_pass':False,'contact_shadow_pass':False,
        'full_scene_animation_complete':False,'G1':False,'G2':False,'G3':False}
    cached.write_json(work/'build_receipt.json',report);cached.write_json(work/'replay_keys.json',snapshots)
    payloads=(SCENE_FILE,'build_receipt.json','replay_keys.json')
    manifest={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'base_source_sha256':cached.BASE_SOURCE,'r12_source_sha256':R12_SOURCE,
        'r12_saved_scene_sha256':parent['saved_scene_sha256'],'saved_scene_sha256':saved_sha,
        'object_identity':identity,'authored_art_frames':list(KEYS),'external_reference_images':0,
        'payload_sha256':{p:cached.sha(work/p) for p in payloads}}
    cached.write_json(work/'cache_manifest.json',manifest);work.rename(destination);return manifest


def validate_cache(path,sid,sources,runtime,parent):
    from research.cup_r11_cached import entry as cached
    m=cached.read_json(cached.regular(path/'cache_manifest.json'))
    expected={'schema':CACHE_SCHEMA,'source_sha256':sid,'source_closure':sources,'runtime':runtime,
        'base_source_sha256':cached.BASE_SOURCE,'r12_source_sha256':R12_SOURCE,
        'r12_saved_scene_sha256':parent['saved_scene_sha256'],'authored_art_frames':list(KEYS),'external_reference_images':0}
    if any(m.get(k)!=v for k,v in expected.items()):raise RuntimeError('Bowl cache source/runtime/base-scene binding differs')
    if set(m['payload_sha256'])!={SCENE_FILE,'build_receipt.json','replay_keys.json'}:raise RuntimeError('Bowl cache inventory differs')
    for p,v in m['payload_sha256'].items():
        if cached.sha(cached.regular(path/p))!=v:raise RuntimeError('Bowl cache payload SHA differs: '+p)
    if m['saved_scene_sha256']!=m['payload_sha256'][SCENE_FILE]:raise RuntimeError('Bowl saved SHA binding differs')
    report=cached.read_json(path/'build_receipt.json')
    if (report['source_sha256']!=sid or report['saved_scene_sha256']!=m['saved_scene_sha256'] or
        report['G1'] or report['physical_contact_pass'] or report['full_scene_animation_complete'] or
        any(not r['pass'] for k in ('normal_field_verification','normal_field_saved_replay','protected_native_geometry','saved_replay','complete_saved_replay') for r in report[k])):
        raise RuntimeError('Bowl cache native receipt differs')
    return m


def main():
    p=argparse.ArgumentParser();p.add_argument('--start',type=int,default=7975);p.add_argument('--end',type=int,default=7975)
    p.add_argument('--out',type=Path);p.add_argument('--cache-root',type=Path);p.add_argument('--save-scene',action='store_true')
    p.add_argument('--build-only',action='store_true');p.add_argument('--source-id',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources,r12_files,base_files=source_identity()
    if args.source_id:print(sid);return
    if args.start!=args.end or args.start not in RENDER_KEYS:raise ValueError('Bowl candidate accepts one risk key:7962,7975,7994')
    if args.out is None:raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Actual Blender render is GitHub-only')
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12,layers
    from research.cup_r15_bowl import form
    started=time.monotonic();runtime=cached.runtime_identity();root=cached.cache_root(args.cache_root)
    base_cache=root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    with cached.cache_lock(root):
        base_hit=base_cache.exists()
        if not base_hit:cached.prepare(root,base_cache,base,base_files,runtime)
        base_manifest=cached.validate_cache(base_cache,base_files,runtime)
    r12_cache=root/(R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root,R12_SOURCE):
        r12_hit=r12_cache.exists()
        if not r12_hit:r12.prepare(root,r12_cache,base_cache,base_manifest,R12_SOURCE,r12_files,runtime)
        parent=r12.validate_cache(r12_cache,R12_SOURCE,r12_files,runtime,base_manifest)
    cache=root/(sid+'-bowl-form-blender-'+cached.BLENDER_VERSION)
    with r12.candidate_lock(root,sid):
        hit=cache.exists()
        if not hit:prepare(root,cache,r12_cache,parent,sid,sources,runtime)
        manifest=validate_cache(cache,sid,sources,runtime,parent)
    scene=open_scene(cache/SCENE_FILE,sid);identity=r12.identity_for(scene,layers)
    if identity!=manifest['object_identity']:raise RuntimeError('Bowl cache object identity differs')
    replay=cached.verify_native(base,identity,cached.read_json(cache/'replay_keys.json'))
    report=cached.read_json(cache/'build_receipt.json')
    if form.material_signature()!=report['material_sha256']:raise RuntimeError('Bowl cache material differs')
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    artifact=durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact)!=manifest['saved_scene_sha256']:raise RuntimeError('Existing bowl artifact differs')
    else:
        temporary=durable/(SCENE_FILE+'.partial');shutil.copyfile(cache/SCENE_FILE,temporary)
        if cached.sha(temporary)!=manifest['saved_scene_sha256']:raise RuntimeError('Bowl artifact changed during copy')
        temporary.replace(artifact)
    args.out.mkdir(parents=True,exist_ok=True);frame=args.start;base.scene_frame(frame)
    original=cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
    receipt=dict(original,**report)
    receipt.update(frame=frame,source_seconds=frame/30.,source_sha256=sid,source_closure=sources,
        base_source_sha256=cached.BASE_SOURCE,base_source_closure=base_files,base_r12_source_sha256=R12_SOURCE,
        base_saved_scene_sha256=base_manifest['saved_scene_sha256'],r12_saved_scene_sha256=parent['saved_scene_sha256'],
        preparation_data_sha256=cached.PREPARATION_DATA,commit=os.environ.get('GITHUB_SHA','local-build-only'),run_id=os.environ.get('GITHUB_RUN_ID'),
        saved_scene=str(artifact.relative_to(GRAVITY)),saved_scene_source_sha256=sid,cache_runtime_binding=runtime,
        cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'),cache_schema=CACHE_SCHEMA,
        cache_hit=hit,base_cache_hit=base_hit,r12_cache_hit=r12_hit,cache_replay=replay,
        build_seconds=time.monotonic()-started,native_bowl_material_build_invocations_this_command=0 if hit else 1,
        external_reference_images=0,reference_image_inputs=0,source_image_inputs=0,local_render_calls=0,
        G1=False,G2=False,G3=False,physical_contact_pass=False,full_scene_animation_complete=False,
        limitations=original['limitations']+[
            'Bowl-only native form/reflection hypothesis; unchanged contact mesh and pose are not a construction pass.',
            'The depth-compressed vessel uses explicit retained round-profile form normals for illustration color.',
            'Warm grazing reflection is an authored gold-material response, not source-recovered photometry.',
            'No contact shadow, silhouette, hand, head, environment or motion approval is claimed.',
            'Only the five retained sparse R12 art keys are valid; this adapter renders only7962,7975,7994.'])
    if not args.build_only:
        scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');start=time.monotonic()
        bpy.ops.render.render(write_still=True,scene=scene.name);png=Path(scene.render.filepath)
        if not png.is_file():raise RuntimeError('No actual GitHub Blender PNG')
        receipt.update(render_seconds=time.monotonic()-start,png_sha256=cached.sha(png),bytes=png.stat().st_size)
    cached.write_json(durable/f'F{frame:06d}.json',receipt)
    print('CUP_R15_BOWL_RECEIPT',json.dumps({'source_sha256':sid,'cache_hit':hit,'startup_seconds':receipt['build_seconds'],
        'saved_scene_sha256':manifest['saved_scene_sha256'],'rendered':not args.build_only,'G1':False,'physical_contact_pass':False}),flush=True)


if __name__=='__main__':main()
