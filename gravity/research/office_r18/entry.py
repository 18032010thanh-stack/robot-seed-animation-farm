"""Source-closed A+B+C+D OFFICE R18 source-direction diagnostic; Blender rendering on GitHub only.

Builds all46 authored native states, installs the common C1 surface, then
saves/reloads and renders exclusively through frame_set. No reference
image, live pose correction during rendering, or quality-pass inference.
"""
from __future__ import annotations
import argparse,hashlib,importlib,json,os,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
FRAMES=tuple(range(309,355))
KEYS=(330,332,326,316)
SURFACES=('OFFICE HERO anatomical arm L','OFFICE HERO anatomical arm L_outline',
          'OFFICE HERO gold wrist cuff L','OFFICE HERO gold wrist cuff L_outline',
          'OFFICE HERO arm gold piping L')
VERSION='GRAVITY_V1_OFFICE_R18_SOURCE_DIRECTION_OWNED_FIXTURE_FILL_1'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());digest=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        path=ROOT/relative
        if sha(path)!=expected:raise RuntimeError('Frozen OFFICE dependency changed: '+relative)
        digest.update(relative.encode()+b'\0');digest.update(path.read_bytes())
    return digest.hexdigest(),closure

def capture(scene):
    import bpy
    deps=bpy.context.evaluated_depsgraph_get();surfaces={}
    for name in SURFACES:
        obj=bpy.data.objects[name];evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
        surfaces[name]={'points':[list(evaluated.matrix_world@v.co) for v in mesh.vertices],
                        'faces':[list(p.vertices) for p in mesh.polygons],
                        'hidden':bool(obj.hide_render)}
        evaluated.to_mesh_clear()
    rigs={}
    for name in ('OFFICE HERO Rig','OFFICE PROTAGONIST Rig'):
        rig=bpy.data.objects[name]
        rigs[name]={'matrix':[list(r) for r in rig.matrix_world],
                    'bones':{b.name:[list(r) for r in b.matrix] for b in rig.pose.bones}}
    camera=scene.camera
    environment={}
    for obj in scene.objects:
        if not obj.name.startswith('OFFICE ') or obj.name.startswith(('OFFICE HERO','OFFICE PROTAGONIST')):continue
        row={'matrix':[list(r) for r in obj.matrix_world],'hidden':bool(obj.hide_render)}
        if obj.type=='MESH' and obj.data.shape_keys:row['shape_values']={b.name:b.value for b in obj.data.shape_keys.key_blocks}
        environment[obj.name]=row
    pigment={}
    for mat in bpy.data.materials:
        if not mat.name.startswith('OFFICE ') or not mat.use_nodes:continue
        controls={}
        for node in mat.node_tree.nodes:
            if node.type not in {'RGB','VALUE'}:continue
            value=node.outputs[0].default_value
            controls[node.name]=list(value) if hasattr(value,'__iter__') else float(value)
        if controls:pigment[mat.name]=controls
    return {'surfaces':surfaces,'rigs':rigs,'environment':environment,'pigment_controls':pigment,
            'camera':{'matrix':[list(r) for r in camera.matrix_world],
                      'lens':camera.data.lens,'shift':[camera.data.shift_x,camera.data.shift_y]}}

def numeric_difference(a,b):
    if type(a)!=type(b):raise RuntimeError('Native replay type changed')
    if isinstance(a,dict):
        if a.keys()!=b.keys():raise RuntimeError('Native replay keys changed')
        return max((numeric_difference(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,list):
        if len(a)!=len(b):raise RuntimeError('Native replay length changed')
        return max((numeric_difference(x,y) for x,y in zip(a,b)),default=0.)
    if isinstance(a,bool) or isinstance(a,str):
        if a!=b:raise RuntimeError('Native replay state changed')
        return 0.
    return abs(a-b)

def capture_scope(scene):
    import bpy
    values={}
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update();values[str(f)]=capture(scene)
    return values

def load_modules():
    sys.path.insert(0,str(ROOT/'research/office_actor_r15_staging'))
    office=importlib.import_module('research.office_r18.illustrated_office')
    actor=importlib.import_module('research.office_actor_r15_staging.office_actors')
    sys.modules['illustrated_office']=office;sys.modules['office_actors']=actor
    driver=importlib.import_module('build_office')
    from research.office_r15_joint_surface import surface
    return office,actor,driver,surface

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,required=True);parser.add_argument('--end',type=int,required=True)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--compare-native',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if not 309<=args.start<=args.end<=354:raise ValueError('Only the source OFFICE309–354 is implemented here')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid,closure=source_identity()
    import bpy
    started=time.perf_counter();prior=None;prior_sha=None
    if args.compare_native:
        if not args.build_only:raise ValueError('Local native comparison is build-only')
        prior_sha=sha(args.compare_native)
        bpy.ops.wm.open_mainfile(filepath=str(args.compare_native.resolve()),use_scripts=False)
        prior=capture_scope(bpy.context.scene)
    office,actor,driver,surface=load_modules()
    scene,state=driver.build_scene(with_actors=True)
    construction=surface.bake(scene,FRAMES)
    # Native scene playback must never interpolate across either graphic cut.
    cut_keys=0
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                if round(key.co.x,6) in (312.,315.):
                    key.interpolation='CONSTANT';cut_keys+=1
    scene.render.use_motion_blur=False
    scene.frame_set(args.start);bpy.context.view_layer.update()
    structural=office.validate(state);structural['actor_structure']=actor.validate(state['actor_pair'])
    static_fields=office.static_field_identity(scene)
    external=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if external:raise RuntimeError('External image input in OFFICE candidate')
    expected=capture_scope(scene)
    prior_error=numeric_difference(prior,expected) if prior is not None else None
    if prior_error is not None and prior_error>=3.e-5:raise RuntimeError('Rebuilt scene differs from native proof: '+str(prior_error))
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid
    scene['candidate_status']='ACTUAL_SOURCE_IMAGE_AND_MOTION_REVIEW_REQUIRED'
    scene.frame_set(args.start)
    blend=durable/f'office_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True)
    scene_sha=sha(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    saved_fields=office.static_field_identity(scene)
    if static_fields!=saved_fields:raise RuntimeError('Saved native receiving geometry or attribute weights changed')
    replay=capture_scope(scene);error=numeric_difference(expected,replay)
    if error>=3.e-5:raise RuntimeError('Saved OFFICE scene does not replay: '+str(error))
    common={'version':VERSION,'source_sha256':sid,'commit':os.environ.get('GITHUB_SHA','local-build-only'),
        'run_id':os.environ.get('GITHUB_RUN_ID'),'source_reference_sha256':office.REFERENCE_SHA256,
        'source_closure_file_count':len(closure['files']),'runtime':bpy.app.version_string,
        'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
        'implemented_animation_scope':[309,354],'full_scene_animation_complete':False,
        'source_cuts':[313,316],'source_cut_outgoing_constant_keys':cut_keys,
        'motion_blur_enabled':False,
        'native_surface_baked_frames':construction['visible_baked_frames'],
        'native_source_hidden_basis_frames':construction['source_hidden_basis_frames'],
        'native_build_compare_scene_sha256':prior_sha,'native_build_compare_maximum_error':prior_error,
        'saved_scene_sha256':scene_sha,'saved_scene_replay_maximum_error':error,
        'native_field_geometry_and_weight_identity':static_fields,
        'saved_native_field_geometry_and_weight_identity':saved_fields,
        'build_seconds':time.perf_counter()-started,'source_image_inputs':0,'external_reference_images':0,
        'production_files_changed':False,'prior_r15_runtime_preserved':True,'prior_r16_runtime_preserved':True,'prior_r17_runtime_preserved':True,'G1':False,'G2':False,'G3':False,
        'structural':structural,
        'known_open':['Actual R18 imagery has not yet been reviewed; real R16 comparisons and read-only R17 transport diagnosis drove this bounded correction.',
            'Preserved R15 adult pose, ink/head ownership and rest-embedded gold piping remain visual risks.',
            'Source cut keys are discrete and motion blur disabled; no intermediate frame is treated as source evidence.',
            'Complete46-frame motion and full34015-frame final are not approved by a build-only result.']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        receipt=dict(common,frame=frame,source_seconds=frame/30.,
                     visible_hero=not bpy.data.objects['OFFICE HERO anatomical arm L'].hide_render,
                     visual_status='UNREVIEWED_ACTUAL_NATIVE_CANDIDATE')
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            path=Path(scene.render.filepath)
            if not path.is_file():raise RuntimeError('No native Blender output')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('OFFICE_R18_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','native_build_compare_maximum_error','G1','G2','G3')}),flush=True)
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')

if __name__=='__main__':main()
