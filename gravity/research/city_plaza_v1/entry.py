"""Source-closed native final-plaza ENVIRONMENT diagnostic.

Blender rendering is GitHub Actions only. Local operation builds and proves
saved native replay without generating any frame. An environment image cannot
satisfy the complete-scene, character or final-film gates.
"""
from __future__ import annotations
import argparse,hashlib,json,os,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_CITY_PLAZA_FINAL_ENVIRONMENT_1'
FRAMES=range(33894,34015)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());digest=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        path=ROOT/relative
        if sha(path)!=expected:raise RuntimeError('Frozen plaza dependency changed: '+relative)
        digest.update(relative.encode()+b'\0');digest.update(path.read_bytes())
    return digest.hexdigest(),closure

def capture(scene):
    rows={}
    for obj in scene.objects:
        if not obj.name.startswith('PLAZA '):continue
        rows[obj.name]={'matrix':[list(r) for r in obj.matrix_world],'hide_render':bool(obj.hide_render)}
    cam=scene.camera
    return {'objects':rows,'camera':{'matrix':[list(r) for r in cam.matrix_world],'lens':cam.data.lens}}

def capture_scope(scene):
    import bpy
    result={}
    for frame in FRAMES:
        scene.frame_set(frame);bpy.context.view_layer.update();result[str(frame)]=capture(scene)
    return result

def maximum_difference(a,b):
    if type(a)!=type(b):raise RuntimeError('Native plaza replay type differs')
    if isinstance(a,dict):
        if a.keys()!=b.keys():raise RuntimeError('Native plaza replay identities differ')
        return max((maximum_difference(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,list):
        if len(a)!=len(b):raise RuntimeError('Native plaza replay array differs')
        return max((maximum_difference(x,y) for x,y in zip(a,b)),default=0.)
    if isinstance(a,(str,bool)):
        if a!=b:raise RuntimeError('Native plaza replay discrete state differs')
        return 0.
    return abs(a-b)

def mesh_digest():
    import bpy,struct
    digest=hashlib.sha256()
    for mesh in sorted(bpy.data.meshes,key=lambda m:m.name):
        digest.update(mesh.name.encode()+b'\0')
        for v in mesh.vertices:digest.update(struct.pack('<3f',*v.co))
        for p in mesh.polygons:
            digest.update(struct.pack('<II',p.material_index,len(p.vertices)))
            for i in p.vertices:digest.update(struct.pack('<I',i))
    return digest.hexdigest()

def build_scene():
    import bpy
    from research.city_plaza_v1 import environment
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;cfg=json.loads((ROOT/'render_config.json').read_text())
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=cfg['samples'];scene.cycles.seed=cfg['seed']
    scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.cycles.transparent_max_bounces=128
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1.;scene.render.use_motion_blur=False;scene.render.film_transparent=False
    scene.frame_start=FRAMES.start;scene.frame_end=FRAMES.stop-1
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
    world=bpy.data.worlds.new('PLAZA night world');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.012,.020,.040,1.)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25;scene.world=world
    state=environment.build(scene)
    # Native Blender optical response is driven only by actual emissive lamps.
    # Window pigment is below the threshold. No image or reference is composited.
    scene.use_nodes=True;t=scene.node_tree;t.nodes.clear()
    layer=t.nodes.new('CompositorNodeRLayers');layer.name='Native rendered environment'
    glow=t.nodes.new('CompositorNodeGlare');glow.name='Aircraft light optical halo';glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=2.;glow.size=9;glow.mix=0.
    streak=t.nodes.new('CompositorNodeGlare');streak.name='Aircraft light optical rays';streak.glare_type='STREAKS';streak.quality='HIGH';streak.threshold=4.;streak.streaks=6;streak.angle_offset=.27;streak.fade=.96;streak.color_modulation=.10;streak.mix=-.7
    out=t.nodes.new('CompositorNodeComposite');t.links.new(layer.outputs['Image'],glow.inputs['Image']);t.links.new(glow.outputs['Image'],streak.inputs['Image']);t.links.new(streak.outputs['Image'],out.inputs['Image'])
    return scene,state,environment

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,required=True);parser.add_argument('--end',type=int,required=True)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--compare-native',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if not FRAMES.start<=args.start<=args.end<FRAMES.stop:raise ValueError('Only final source shot33894–34014 exists in plaza diagnostic')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    prior=None;prior_sha=None
    if args.compare_native:
        if not args.build_only:raise ValueError('Local native comparison is build-only')
        prior_sha=sha(args.compare_native);bpy.ops.wm.open_mainfile(filepath=str(args.compare_native.resolve()),use_scripts=False)
        prior=capture_scope(bpy.context.scene)
    scene,state,environment=build_scene();structural=environment.validate(state)
    expected=capture_scope(scene);geometry=mesh_digest()
    prior_error=maximum_difference(prior,expected) if prior is not None else None
    if prior_error is not None and prior_error>=3e-5:raise RuntimeError('Rebuilt plaza differs from native proof')
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid
    scene['candidate_status']='ENVIRONMENT_DIAGNOSTIC_ONLY_NOT_COMPLETE_SCENE'
    scene['missing_primary_actor']=True;scene['source_shot']='PART16_048'
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);blend=durable/f'city_plaza_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);scene_sha=sha(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=capture_scope(scene);error=maximum_difference(expected,replay)
    if error>=3e-5 or geometry!=mesh_digest():raise RuntimeError('Saved plaza scene failed native replay/geometry equality')
    common={'version':VERSION,'source_sha256':sid,'commit':os.environ.get('GITHUB_SHA','local-build-only'),
        'run_id':os.environ.get('GITHUB_RUN_ID'),'source_reference_sha256':environment.REFERENCE_SHA256,
        'source_closure_file_count':len(closure['files']),'runtime':bpy.app.version_string,
        'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
        'implemented_animation_scope':[FRAMES.start,FRAMES.stop-1],'source_shot':'PART16_048',
        'diagnostic_role':'ENVIRONMENT_ONLY','full_scene_animation_complete':False,'primary_actor_present':False,
        'native_baked_frames':len(FRAMES),'saved_scene_sha256':scene_sha,'native_mesh_sha256':geometry,
        'saved_scene_replay_maximum_error':error,'native_build_compare_scene_sha256':prior_sha,
        'native_build_compare_maximum_error':prior_error,'build_seconds':time.perf_counter()-started,
        'source_image_inputs':0,'external_reference_images':0,'production_files_changed':False,
        'G1':False,'G2':False,'G3':False,'structural':structural,
        'known_open':environment.contract()['open']+[
            'All actual native visual and movement comparisons remain open.',
            'Early close camera fit has large residuals; use34014 then33960 as first environment diagnostics.',
            'Native tree surface art, fracture shapes, windows and optical glare are first construction candidates.',
            'The primary actor, source-specific actor support/contact effects, and inset-corner animation are missing.',
            '33774–33893 broadcast/fountain/Daybreak shots are not implemented or substituted.']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        receipt=dict(common,frame=frame,source_seconds=frame/30.,visual_status='ENVIRONMENT_DIAGNOSTIC_NOT_SCENE_APPROVAL')
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name);path=Path(scene.render.filepath)
            if not path.is_file():raise RuntimeError('Missing actual native plaza output')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('CITY_PLAZA_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','G1','G2','G3')}),flush=True)
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')

if __name__=='__main__':main()
