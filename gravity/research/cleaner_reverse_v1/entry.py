"""Native39-frame cleaner reverse candidate. Images render on GitHub only."""
from __future__ import annotations
from array import array
import argparse,hashlib,json,os,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_CLEANER_REVERSE_NATIVE_1'
FRAMES=tuple(range(8398,8437));KEYS=(8398,8416,8436)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());d=hashlib.sha256()
    for path,expected in sorted(closure['files'].items()):
        raw=(ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('Reverse dependency changed: '+path)
        d.update(path.encode()+b'\0'+raw)
    if d.hexdigest()!=closure['source_sha256']:raise RuntimeError('Reverse closure identity mismatch')
    return d.hexdigest(),closure

def build_scene():
    import bpy
    from research.cleaner_corridor_v1 import environment
    from research.cleaner_reverse_v1 import camera,staging,foreground
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.name='CleanerReverseNative39'
    cfg=json.loads((ROOT/'render_config.json').read_text());scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=cfg['samples'];scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2;scene.cycles.transparent_max_bounces=128
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.render.fps=30;scene.render.fps_base=1.
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.render.use_motion_blur=False;scene.render.film_transparent=False
    scene.view_settings.view_transform=cfg['view_transform'];scene.view_settings.look=cfg['look'];scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
    scene.frame_start=8398;scene.frame_end=8436
    world=bpy.data.worlds.new('CORRIDOR cool ambient world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.18,.28,1);world.node_tree.nodes['Background'].inputs[1].default_value=.24;scene.world=world
    scene.use_nodes=True;t=scene.node_tree;t.nodes.clear();layer=t.nodes.new('CompositorNodeRLayers');glow=t.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=1.6;glow.size=8;glow.mix=0
    out=t.nodes.new('CompositorNodeComposite');t.links.new(layer.outputs['Image'],glow.inputs['Image']);t.links.new(glow.outputs['Image'],out.inputs['Image'])
    state=environment.build(scene);camera.bake(state)
    actor,receipt=staging.build_and_bake(scene,state);state['cleaner']=actor;state['staging']=receipt
    state['child']=foreground.build(scene,state);state['glint']=foreground.build_glint(scene,state)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path=='hide_render' else 'LINEAR'
    scene.frame_set(8398);bpy.context.view_layer.update();return scene,state

def capture_scope(scene):
    import bpy
    from research.cleaner_corridor_v1.entry import capture
    states={}
    for f in FRAMES:scene.frame_set(f);bpy.context.view_layer.update();states[str(f)]=capture(scene)
    return states

def evaluated_mesh_hash(scene):
    import bpy
    from research.cleaner_corridor_v1.entry import is_cleaner_object
    d=hashlib.sha256()
    for f in KEYS:
        scene.frame_set(f);bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get()
        for obj in sorted(scene.objects,key=lambda o:o.name):
            if obj.type!='MESH' or not (is_cleaner_object(obj) or obj.name.startswith(('GravityHeadVolume','Reverse child'))):continue
            ev=obj.evaluated_get(graph);mesh=ev.to_mesh();d.update(f'{f}:{obj.name}\0'.encode());v=array('f',[0.])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',v);d.update(v.tobytes());ev.to_mesh_clear()
    return d.hexdigest()

def validate(scene,state):
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    from research.cleaner_reverse_v1 import camera
    images=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if images:raise RuntimeError('External image in reverse native scene')
    error=0.;count=0
    anchors=[state['world_window']['glass'].matrix_world@v.co for v in state['world_window']['glass'].data.vertices]
    for f in KEYS:
        scene.frame_set(f);bpy.context.view_layer.update()
        for point in anchors:
            expected=camera.project(f,point);actual=world_to_camera_view(scene,scene.camera,point);got=(actual.x*1920,(1-actual.y)*1080)
            error=max(error,max(abs(a-b) for a,b in zip(got,expected)));count+=1
    if error>.01:raise RuntimeError('Blender reverse camera differs from native perspective/roll')
    actor=state['staging'];mop=max(abs(r['mop_world_length_m']-actor['constant_shaft_length_m']) for r in actor['frames'])
    if mop>1e-5 or actor['max_bone_length_error']>1e-5:raise RuntimeError('Reverse fixed prop or skeleton length changed')
    if actor['maximum_wrist_clamp_m']>.004:raise RuntimeError('Reverse wrist remains detached beyond structural tolerance')
    return dict(mesh_objects=sum(o.type=='MESH' for o in scene.objects),curves=sum(o.type=='CURVE' for o in scene.objects),
        bone_count=len(state['cleaner']['rig'].pose.bones),native_frames=len(FRAMES),camera_projection_maximum_error_px=error,
        camera_probe_count=count,maximum_shaft_length_error_m=mop,maximum_link_length_error_m=actor['max_bone_length_error'],
        maximum_wrist_clamp_m=actor['maximum_wrist_clamp_m'],external_reference_images=0,source_match_pass=False)

def main():
    if '--source-id' in sys.argv:print(source_identity()[0]);return
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true');ap.add_argument('--shot',default='cleaner_reverse');ap.add_argument('--art-profile',default='native_cleaner_reverse')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if a.start>a.end or a.start not in FRAMES or a.end not in FRAMES:raise ValueError('Reverse scope is8398–8436')
    if not a.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Native images render on GitHub only')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    from research.cleaner_reverse_v1 import camera
    from research.cleaner_corridor_v1.entry import geometry_digest,difference
    scene,state=build_scene();staged=state['staging'];child=state['child']['receipt']
    print('REVERSE_STAGING',json.dumps({k:staged[k] for k in ('maximum_head_bounds_residual_px','maximum_wrist_clamp_m','max_bone_length_error')}),flush=True)
    if a.build_only:
        a.out.mkdir(parents=True,exist_ok=True);(a.out/'staging_attempt.json').write_text(json.dumps(dict(actor=staged,child=child),indent=2)+'\n')
    structural=validate(scene,state);expected=capture_scope(scene);geometry=geometry_digest();eval_hash=evaluated_mesh_hash(scene)
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid;scene['source_shot']='PART05_004';scene['candidate_status']='NATIVE_REVERSE_UNAPPROVED';scene['reference_image_inputs']=0
    a.out.mkdir(parents=True,exist_ok=True);durable=(a.out/'native') if a.build_only else ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    scene.frame_set(a.start);blend=durable/'cleaner_reverse_8398_8436_animated.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);blend_sha=sha(blend)
    del state
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene;replay=capture_scope(scene)
    error=difference(expected,replay);geometry_after=geometry_digest();eval_after=evaluated_mesh_hash(scene)
    replay_receipt=dict(all39_object_bone_camera_visibility_maximum_error=error,static_geometry_exact=geometry==geometry_after,
        evaluated_three_key_geometry_exact=eval_hash==eval_after,static_geometry_sha256=geometry,evaluated_geometry_sha256=eval_hash)
    if error>3e-5 or geometry!=geometry_after or eval_hash!=eval_after:raise RuntimeError('Reverse saved native replay/geometry equality failed: '+json.dumps(replay_receipt))
    common=dict(version=VERSION,source_sha256=sid,source_closure_file_count=len(closure['files']),commit=os.environ.get('GITHUB_SHA','local-build-only'),run_id=os.environ.get('GITHUB_RUN_ID'),
        runtime=bpy.app.version_string,renderer='CYCLES',device='CPU',samples=scene.cycles.samples,size=[1920,1080],picture_fps=30,frame_range=[8398,8436],
        native_baked_frames=39,saved_scene_sha256=blend_sha,saved_scene_replay=replay_receipt,structural=structural,staging=staged,foreground_child=child,
        camera_diagnostic=camera.DATA,build_seconds=time.perf_counter()-started,external_reference_images=0,source_image_inputs=0,local_render_calls=0,
        actual_native_render_viewed=False,continuous_motion_compared=False,G1=False,G2=False,G3=False,approved_frames=0,
        known_open=['No native actual has yet been viewed.','Sparse camera residual remains26.54px; source metric camera is not recovered.',
            'Head width, coat silhouette, wrist twist, anatomical grip and hidden grip assumptions need actual comparison.',
            'Canonical prop candidate1.065912m replaces rejected forward2.038m assumption; forward cross-cut compatibility remains open.',
            'Foreground head exit uses observed visible bounds and authored hidden centre/depth; unseen body is not staged.',
            'Late glass glint is pane-owned illustrative geometry, not a recovered optical reflection.','Audio and full-motion gates remain open.'])
    if a.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')
    for f in range(a.start,a.end+1):
        scene.frame_set(f);receipt=dict(common,frame=f,visual_status='NATIVE_REVERSE_NOT_APPROVED')
        if not a.build_only:
            path=a.out.resolve()/f'frame_{f:06d}.png';scene.render.filepath=str(path);t=time.perf_counter();bpy.ops.render.render(write_still=True);receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{f:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('REVERSE_NATIVE_RECEIPT',json.dumps(dict(source_sha256=sid,build_seconds=common['build_seconds'],saved_scene_sha256=blend_sha,replay=replay_receipt,structural=structural,G1=False,G2=False,G3=False)),flush=True)

if __name__=='__main__':main()
