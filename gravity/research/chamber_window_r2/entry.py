"""Shared anatomical window cleanup over the frozen V1 stage and58-bone rig."""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];BASE=HERE.parent/'chamber_window_v1'
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(BASE),str(ROOT),str(ROOT/'legacy_contours')]
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
from controls import START,END,RISK_FRAMES,VERSION,POSE,DATA,DESIGN_POSITION,FORWARD,UP,RIGHT,FOCAL,chart_point,camera as camera_control,face as face_control,mop
import art
import scene as stage
from volumetric import character,illustration
from volumetric.materials import make_materials
from volumetric.camera import basis,projected_pixel

VERSION='GRAVITY_V1_CHAMBER_WINDOW_R2_SHARED_BOUNDARY_1'
_OLD_TARGETS=character._targets
illustration.VERSION=VERSION
# The same metric actor is2.5times larger in this close view. Only screen
# influence radii scale; physical support radii and native bones are retained.
illustration.SUPPORT=tuple((name,radius,sigma*2.5) for name,radius,sigma in illustration.SUPPORT)


def source_paths():
    frozen=json.loads((BASE/'source_closure.json').read_text())['paths']
    for relative,expected in frozen.items():
        if hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Frozen window dependency changed: '+relative)
    paths=[ROOT/relative for relative in frozen]
    paths += [HERE/'entry.py',HERE/'art.py',HERE/'profiles.py']
    return sorted(set(paths))


def source_closure():
    return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths()}


def source_id():
    h=hashlib.sha256()
    for p in source_paths():h.update(p.relative_to(ROOT).as_posix().encode());h.update(b'\0');h.update(p.read_bytes())
    return h.hexdigest()


def _joint_on_chart(x,y,parent,length,preferred_depth):
    origin=Vector(DESIGN_POSITION)
    ray=(Vector(FORWARD)+Vector(RIGHT)*(x-480)/FOCAL+Vector(UP)*(270-y)/FOCAL).normalized()
    delta=origin-parent;b=ray.dot(delta);c=delta.length_squared-length*length
    discriminant=b*b-c
    if discriminant>=0:
        root=math.sqrt(discriminant)
        choices=[origin+ray*t for t in (-b-root,-b+root) if t>0]
        if choices:return min(choices,key=lambda q:abs((q-origin).dot(Vector(FORWARD))-preferred_depth)),0.
    closest=origin+ray*max(0.,-b);direction=closest-parent
    error=max(0.,direction.length-length)
    return parent+direction.normalized()*length,error


def targets():
    head=Vector(chart_point(*POSE['head'][:2]));pelvis=Vector(chart_point(*POSE['pelvis']))
    chest=Vector(chart_point(*POSE['chest']));joints={};errors={}
    for side,sign in (('l',-1.),('r',1.)):
        shoulder=Vector(chart_point(*POSE['shoulder_'+side],4.05))
        elbow,error=_joint_on_chart(*POSE['elbow_'+side],shoulder,.62,3.8)
        wrist,wrist_error=_joint_on_chart(*POSE['wrist_'+side],elbow,.49,3.7)
        hip=pelvis+Vector((sign*.13,0,0));ankle=Vector(POSE['ankle_'+side])
        knee,ankle,leg_error=character._solve_two(hip,ankle,.84,.72,hip+Vector((sign*.1,-1.,-.3)))
        joints.update({f'shoulder_{side}':shoulder,f'elbow_{side}':elbow,f'wrist_{side}':wrist,
                       f'hip_{side}':hip,f'knee_{side}':knee,f'ankle_{side}':ankle})
        errors.update({f'elbow_ray_{side}':error,f'wrist_ray_{side}':wrist_error,f'hidden_leg_{side}':leg_error})
    return dict(head=head,chest=chest,pelvis=pelvis,
        **{k:v for k,v in joints.items() if not k.startswith(('hip_','knee_','elbow_'))},
        fitted_joints=joints,fitting_residuals=errors,garment_impact=0.,head_yaw=0.,
        head_pitch=0.,hand_curl=.10,cup_center=None,transform=None)


def _target_dispatch(frame,shot):
    if shot=='chamber_window':
        if not START<=frame<=END:raise ValueError('Window pose outside declared source range')
        return targets()
    return _OLD_TARGETS(frame,shot)


character._targets=_target_dispatch


def set_camera(camera,frame,keyframe=False):
    state=camera_control(frame);camera.location=state['position']
    # Retained ray/basis helpers read rotation_euler explicitly.
    camera.rotation_mode='XYZ';camera.rotation_euler=Vector(FORWARD).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=state['lens'];camera.data.shift_x=0.;camera.data.shift_y=0.
    camera['gravity_camera_evidence']='frontal_source_head_scale_and_center; fixed_retained_pitch; inferred_metric_depth'
    if keyframe:
        camera.keyframe_insert(data_path='location',frame=frame)
        camera.keyframe_insert(data_path='rotation_euler',frame=frame)
        camera.data.keyframe_insert(data_path='lens',frame=frame)


def _configure():
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    cfg=json.loads((ROOT/'render_config.json').read_text())
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=cfg['samples']
    scene.cycles.use_denoising=False;scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False
    scene.cycles.transparent_max_bounces=128;scene.cycles.max_bounces=4
    scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1;scene.frame_start=START;scene.frame_end=END
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8';scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    world=bpy.data.worlds.new('WindowChamberWorld');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.014,.019,.034,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.18;scene.world=world
    data=bpy.data.cameras.new('WindowSourceCamera');camera=bpy.data.objects.new('WindowSourceCamera',data)
    scene.collection.objects.link(camera);scene.camera=camera;data.type='PERSP'
    data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.lens=37.5
    set_camera(camera,START)
    light_data=bpy.data.lights.new('WindowExteriorSoftKey','AREA');light_data.energy=450
    light_data.shape='DISK';light_data.size=4.;light_data.color=(.72,.84,1.)
    light=bpy.data.objects.new('WindowExteriorSoftKey',light_data);scene.collection.objects.link(light)
    light.location=(-2.4,-4.4,5.6);light.rotation_euler=(Vector(chart_point(*POSE['head'][:2]))-light.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    return scene,camera


def _support_data(actor,camera):
    definitions=[];rig=actor['rig']
    for name,radius,sigma in illustration.SUPPORT:
        bone=rig.pose.bones[name];a=rig.matrix_world@bone.head
        b=a if name=='head' else rig.matrix_world@bone.tail
        aa,da=illustration._project(camera,a);bb,db=illustration._project(camera,b)
        definitions.append(dict(bone=name,radius=radius,sigma=sigma,a=aa,b=bb,da=da,db=db,
            wanted_a=aa.copy(),wanted_b=bb.copy(),actual_a=a,actual_b=b))
    return definitions


def build_art(scene,camera,actor,frame):
    definitions=_support_data(actor,camera);state=camera_control(frame)
    canvas=art.Canvas((0,0,960,540),2,name=f'WindowFrontalArt_F{frame:06}',scene=scene)
    scale=state['observed_actor_scale'];cx,cy=state['observed_head_center'];hx,hy,_=POSE['head']
    # Source circle controls provide a small view-aware cleanup over genuine
    # skinned depth, as in V1's retained illustration route. It prevents the
    # closer support-surface projection from changing the observed circle
    # scale relative to the actual bone-center camera calibration.
    canvas.c.matrix=(scale,0,0,scale,cx-scale*hx,cy-scale*hy)
    art.draw(canvas,frame);stats=canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:raise RuntimeError('Frontal actor must use shared scene depth')
    objects=[o for o in canvas.collection.all_objects if o.type=='MESH']
    vertices=[v.co for o in objects for v in o.data.vertices]
    illustration.BOUNDS=(min(v.x for v in vertices)-2,min(-v.y for v in vertices)-2,
                         max(v.x for v in vertices)+2,max(-v.y for v in vertices)+2)
    cells,grid=illustration._support_grid(definitions,camera)
    details=[illustration._lift_object(o,actor,camera,cells,frame,definitions) for o in objects]
    for o in objects:
        o['gravity_source_art_module']='research/chamber_window_r2/art.py'
        o['gravity_source_art_lineage']='retained_V1_head_camera_stage_shared_neck_shoulder_sleeve_contour_ownership'
    depths=[r['depth'] for r in grid.values()]
    return {'objects':objects,'receipt':dict(frame=frame,objects=len(objects),
        triangles=sum(r['triangles'] for r in details),vertices=sum(r['vertices'] for r in details),
        max_reprojection_error_design_pixels=max(r['projection_error_design_pixels'] for r in details),
        max_relative_art_area_error=max(r['relative_area_error'] for r in details),
        support_depth_span_m=max(depths)-min(depths),face=face_control(frame),
        source_head_center=list(state['observed_head_center']),source_scale=scale,
        semantic_domains={d:sum(r['anatomical_domain']==d for r in details) for d in illustration.DOMAINS},
        shared_fill_stroke_support_facets=True,image_inputs=0,source_pixels=0)}


def build(frames):
    started=time.perf_counter();scene,camera=_configure()
    room=stage.build_stage(scene,camera);actor=character.build_actor(make_materials())
    prop=stage.build_mop(scene)
    for f in range(START,END+1):
        scene.frame_set(f);character.set_pose(actor,f,'chamber_window',keyframe=True)
        set_camera(camera,f,keyframe=True);bpy.context.view_layer.update()
        stage.set_mop(prop,camera,f,keyframe=True)
    states={}
    for f in frames:
        scene.frame_set(f);bpy.context.view_layer.update()
        state=build_art(scene,camera,actor,f);fx=stage.build_fx(scene,camera,f)
        state['fx_objects']=fx['objects'];state['fx_receipt']=fx['receipt']
        state['expected_pose']={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
        illustration.visibility_keys(state['objects']+fx['objects'],f,min(frames),max(frames));states[f]=state
        print('WINDOW_NATIVE_ART_BUILT '+str(f),flush=True)
    hidden=illustration.hide_support_from_camera(scene,actor)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
    scene['gravity_candidate_version']=VERSION;scene['gravity_source_range']=[START,END]
    scene['pipeline']='V1_native_frontal_chamber_window_with58bone_depth_cleanup'
    scene['reference_pixels']=0;scene.frame_set(frames[0]);bpy.context.view_layer.update()
    return dict(scene=scene,camera=camera,room=room,actor=actor,prop=prop,states=states,
                hidden_support=hidden,build_seconds=time.perf_counter()-started)


def validate(bundle,reopened=False):
    scene=bundle['scene'];rig=bundle['actor']['rig'];rows=[]
    if any(i.source in {'FILE','MOVIE','SEQUENCE'} for i in bpy.data.images):raise RuntimeError('External images in native scene')
    for f,state in bundle['states'].items():
        scene.frame_set(f);bpy.context.view_layer.update()
        error=max(abs(b.matrix[r][c]-state['expected_pose'][b.name][r][c])
                  for b in rig.pose.bones for r in range(4) for c in range(4))
        if error>1.e-5:raise RuntimeError('Saved skeletal pose changed')
        for other,s in bundle['states'].items():
            if any(o.hide_render!=(other!=f) for o in s['objects']+s['fx_objects']):raise RuntimeError('Native art state visibility mismatch')
        got=projected_pixel(scene,bundle['camera'],rig.matrix_world@rig.pose.bones['head'].head)
        target=camera_control(f)['observed_head_center'];head_error=math.hypot(got[0]/2-target[0],got[1]/2-target[1])
        if head_error>.002:raise RuntimeError('Bone-center camera projection differs from measured head control')
        got_prop=projected_pixel(scene,bundle['camera'],bundle['prop']['root'].matrix_world.translation)
        want_prop=mop(f)['screen_top'];prop_error=math.hypot(got_prop[0]/2-want_prop[0],got_prop[1]/2-want_prop[1])
        if prop_error>.002:raise RuntimeError('Saved mop trajectory differs from source control')
        rows.append(dict(frame=f,pose_matrix_max_error=error,head_projection_error_design_pixels=head_error,
            mop_projection_error_design_pixels=prop_error,visible_art_objects=len(state['objects']),
            visible_fx_objects=len(state['fx_objects']),face=face_control(f)))
    return dict(runtime=bpy.app.version_string,bones=len(rig.data.bones),saved_reopened=reopened,
        frames=rows,external_reference_images=0,render_calls=0,status='NATIVE_STRUCTURE_ONLY_NOT_VISUAL_APPROVAL')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--shot',choices=['chamber_window'],default='chamber_window')
    ap.add_argument('--art-profile',choices=['hybrid_chamber_window'],default='hybrid_chamber_window')
    ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True)
    ap.add_argument('--frames');ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true')
    ap.add_argument('--verify-reopen',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not START<=args.start<=args.end<=END:raise ValueError('Window scope is8376–8397 only')
    frames=sorted(set(map(int,args.frames.split(',')))) if args.frames else list(range(args.start,args.end+1))
    if not frames or not all(args.start<=f<=args.end for f in frames):raise ValueError('Invalid source frame list')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Actual rendering is GitHub Actions only')
    args.out.mkdir(parents=True,exist_ok=True);sid=source_id()
    durable=args.out if args.build_only else ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    bundle=build(frames);checked=validate(bundle);scene=bundle['scene']
    blend=durable/f'chamber_window_{args.start}_{args.end}_animated.blend';saved_hash=None
    if args.save_scene or args.verify_reopen:
        bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True);saved_hash=hashlib.sha256(blend.read_bytes()).hexdigest()
    if args.verify_reopen:
        names={f:([o.name for o in s['objects']],[o.name for o in s['fx_objects']]) for f,s in bundle['states'].items()}
        rig_name=bundle['actor']['rig'].name;camera_name=bundle['camera'].name;prop_name=bundle['prop']['root'].name
        bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
        bundle['scene']=bpy.context.scene;bundle['camera']=bpy.data.objects[camera_name]
        bundle['actor']['rig']=bpy.data.objects[rig_name];bundle['prop']['root']=bpy.data.objects[prop_name]
        for f,s in bundle['states'].items():
            s['objects']=[bpy.data.objects[n] for n in names[f][0]];s['fx_objects']=[bpy.data.objects[n] for n in names[f][1]]
        checked=validate(bundle,True);scene=bundle['scene']
    metrics=dict(version=VERSION,source_sha256=sid,source_closure=source_closure(),source_range=[START,END],
        source_reference_sha256=DATA['source_reference_sha256'],status='SOURCE_READY_AWAITING_ACTUAL_GITHUB_CANARIES',
        actor_animation_frames=END-START+1,art_frames=frames,risk_frames=list(RISK_FRAMES),
        full_native_art_animation_complete=frames==list(range(START,END+1)),validation=checked,
        room=bundle['room']['stats'],art_receipts={f:s['receipt'] for f,s in bundle['states'].items()},
        fx_receipts={f:s['fx_receipt'] for f,s in bundle['states'].items()},build_seconds=bundle['build_seconds'],
        hidden_support=bundle['hidden_support'],source_pixels=0,external_reference_images=0,render_calls=0,
        visual_gates={'G1_graphics':False,'G2_motion':False,'G3_complete_video':False},
        limits=['No actual rendered comparison yet.','Frontal body cleanup, expression, glass, room paint and prop require source comparison.',
                'Metric camera/chamber depths and hidden lower anatomy are reconstruction hypotheses.',
                'Source circle controls include a native view-aware cleanup over the58bone support.',
                'Sparse native art is not a22-frame motion proof.'])
    if saved_hash:metrics['saved_scene_sha256']=saved_hash
    if args.build_only:(durable/'native_receipt.json').write_text(json.dumps(metrics,indent=2)+'\n')
    for f in frames:
        scene.frame_set(f);bpy.context.view_layer.update()
        row=dict(metrics,frame=f,source_seconds=f/30.,fps=30,size=[1920,1080],renderer='CYCLES',device='CPU',
                 runtime=bpy.app.version_string,commit=os.environ.get('GITHUB_SHA','local-build-only'),
                 art=bundle['states'][f]['receipt'],events=bundle['states'][f]['fx_receipt'])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{f:06}.png');started=time.perf_counter()
            bpy.ops.render.render(write_still=True);output=Path(scene.render.filepath)
            if not output.is_file():raise RuntimeError('Native render output missing')
            row.update(render_calls=1,render_seconds=time.perf_counter()-started,png_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),bytes=output.stat().st_size)
        (durable/f'F{f:06}.json').write_text(json.dumps(row,indent=2)+'\n')
    print('WINDOW_NATIVE_SOURCE_ID '+sid,flush=True)
    print('WINDOW_NATIVE_VALIDATION '+json.dumps(checked),flush=True)


if __name__=='__main__':
    if '--source-id' in sys.argv:print(source_id())
    else:main()
