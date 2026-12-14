"""Build/render actual F8144–8265 with the retained V1 native foundation.

This independent entry declares the true return-shot interval. It does not
relax the first60-frame driver's guard or modify any frozen R11 source.
Build-only is local; rendering is permitted only on GitHub Actions.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(ROOT),str(ROOT/'legacy_contours')]
import bpy
from mathutils import Matrix,Quaternion,Vector
import native_canvas
sys.modules['ink']=native_canvas
from controls import START,END,RISK_FRAMES,VERSION,pose,camera_state,event_state,unproject_screen,inverse_screen_matrix
import art
import build_volume as retained
from volumetric import character,illustration,environment
from volumetric.camera import BASE_POSITION,BASE_TARGET,ray_plane,basis,projected_pixel

_OLD_TARGETS=character._targets
_TARGET_CACHE={}
illustration.BOUNDS=(280.,-80.,672.,416.)
illustration.VERSION=VERSION


def source_paths():
    paths=list((ROOT/'volumetric').glob('*.py'))
    paths += [ROOT/n for n in ('build_volume.py','prepare_garment.py','native_canvas.py',
              'room_native.py','head_native.py','character_native.py','rise_head_track.py',
              'contact_native.py','rise_fx.py','render_config.json')]
    paths += list((ROOT/'legacy_contours').glob('*.py'))
    paths += [HERE/n for n in ('entry.py','art.py','profiles.py','controls.py','source_controls.json')]
    return sorted(set(paths))


def source_closure():
    return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths()}


def source_id():
    h=hashlib.sha256()
    for p in source_paths():h.update(p.relative_to(ROOT).as_posix().encode());h.update(b'\0');h.update(p.read_bytes())
    return h.hexdigest()


def _construct_targets(frame,previous=None):
    c=pose(frame);joints={};errors={}
    def xy(name):return unproject_screen(frame,c[name])
    def prior(name,fallback):
        return previous['fitted_joints'][name].y if previous else fallback
    for side in ('l','r'):
        ax,ay=xy('ankle_'+side)
        origin,direction=character._fitting_ray(ax,ay)
        if abs(direction.z)<1.e-7:raise RuntimeError('Ankle ray does not reach floor')
        ankle=origin+direction*((.10-origin.z)/direction.z)
        if (ankle-origin).dot(direction)<=0:raise RuntimeError('Foot contact behind camera')
        knee,error=character._joint_on_ray(*xy('knee_'+side),ankle,.72,prior('knee_'+side,-.65))
        hip,hip_error=character._joint_on_ray(*xy('hip_'+side),knee,.84,prior('hip_'+side,.08))
        shoulder=character._fit_depth(*xy('shoulder_'+side),.15 if side=='l' else .32)
        elbow,elbow_error=character._joint_on_ray(*xy('elbow_'+side),shoulder,.62,prior('elbow_'+side,-.10))
        wrist,wrist_error=character._joint_on_ray(*xy('wrist_'+side),elbow,.49,prior('wrist_'+side,-.30))
        joints.update({f'ankle_{side}':ankle,f'knee_{side}':knee,f'hip_{side}':hip,
                       f'shoulder_{side}':shoulder,f'elbow_{side}':elbow,f'wrist_{side}':wrist})
        errors.update({f'knee_ray_fit_{side}':error,f'hip_ray_fit_{side}':hip_error,
                       f'elbow_ray_fit_{side}':elbow_error,f'wrist_ray_fit_{side}':wrist_error})
    head=character._fit_depth(*unproject_screen(frame,c['head']),0.)
    pelvis=(joints['hip_l']+joints['hip_r'])*.5
    chest=(joints['shoulder_l']+joints['shoulder_r'])*.5
    return dict(head=head,pelvis=pelvis,chest=chest,
                **{k:v for k,v in joints.items() if not k.startswith(('hip_','knee_','elbow_'))},
                fitted_joints=joints,fitting_residuals=errors,garment_impact=0.,
                head_yaw=.26,head_pitch=.035,hand_curl=c['curl'],cup_center=None,transform=None)


def targets(frame):
    if frame!=int(frame) or not START<=frame<=END:raise ValueError('Return pose outside declared source range')
    # Build the deterministic depth branch in source order once. A random
    # access chunk must produce the same skeleton as a complete122-frame bake.
    if not _TARGET_CACHE:
        previous=None
        for f in range(START,END+1):
            previous=_construct_targets(f,previous);_TARGET_CACHE[f]=previous
    return _TARGET_CACHE[int(frame)]


def _target_dispatch(frame,shot):
    if shot=='rise_return':return targets(frame)
    return _OLD_TARGETS(frame,shot)


character._targets=_target_dispatch


def set_camera(camera,frame,keyframe=False):
    state=camera_state(frame)
    camera.location=BASE_POSITION
    base=(BASE_TARGET-camera.location).to_track_quat('-Z','Y')
    camera.rotation_mode='QUATERNION';camera.rotation_quaternion=base@Quaternion((0,0,1),state['roll'])
    camera.data.lens=state['lens'];camera.data.shift_x=state['shift_x'];camera.data.shift_y=state['shift_y']
    camera['source_shot']='rise_return';camera['source_frame']=frame
    camera['gravity_camera_evidence']='nine_exact_source_background_similarity_keys; inferred3D_camera'
    if keyframe:
        for name in ('location','rotation_quaternion'):camera.keyframe_insert(data_path=name,frame=frame)
        for name in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=name,frame=frame)


def frame_state(scene,camera,actor,frame,keyframe=False):
    scene.frame_set(frame)
    character.set_pose(actor,frame,shot='rise_return',keyframe=keyframe)
    set_camera(camera,frame,keyframe)
    bpy.context.view_layer.update()


def _support_data(actor,design):
    definitions=[];rig=actor['rig']
    for name,radius,sigma in illustration.SUPPORT:
        bone=rig.pose.bones[name]
        a=rig.matrix_world@bone.head
        b=a if name=='head' else rig.matrix_world@bone.tail
        aa,da=illustration._project(design,a);bb,db=illustration._project(design,b)
        definitions.append(dict(bone=name,radius=radius,sigma=sigma,a=aa,b=bb,da=da,db=db,
                                wanted_a=aa.copy(),wanted_b=bb.copy(),actual_a=a,actual_b=b))
    return definitions


def build_art(scene,actor,frame,design):
    definitions=_support_data(actor,design)
    canvas=art.SemanticCanvas((0,0,960,540),2,name=f'RiseReturnArt_F{frame:06d}',scene=scene)
    art.draw_actor(canvas,frame);stats=canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:raise RuntimeError('Actor cleanup must share true scene depth')
    objects=[o for o in canvas.collection.all_objects if o.type=='MESH']
    # Grid extent follows real emitted contours. A single union bound for
    # both standing and crouching poses invents unsupported empty corners.
    vertices=[v.co for o in objects for v in o.data.vertices]
    illustration.BOUNDS=(min(v.x for v in vertices)-2.,min(-v.y for v in vertices)-2.,
                         max(v.x for v in vertices)+2.,max(-v.y for v in vertices)+2.)
    cells,grid=illustration._support_grid(definitions,design)
    details=[illustration._lift_object(o,actor,design,cells,frame,definitions) for o in objects]
    for o in objects:
        o['gravity_source_art_module']='research/rise_return_r13/art.py'
        o['gravity_source_art_lineage']='V1 native head/chalk/scalar fields + actual return-shot semantic cleanup'
    depths=[row['depth'] for row in grid.values()]
    return {'objects':objects,'receipt':dict(frame=frame,native_art_objects=len(objects),
          triangles=sum(r['triangles'] for r in details),vertices=sum(r['vertices'] for r in details),
          max_reprojection_error_design_pixels=max(r['projection_error_design_pixels'] for r in details),
          max_relative_art_area_error=max(r['relative_area_error'] for r in details),
          support_depth_span_m=max(depths)-min(depths),
          semantic_domains={d:sum(r['anatomical_domain']==d for r in details) for d in illustration.DOMAINS},
          image_inputs=0,source_pixels=0,
          anatomical_contour_profiles=art.contour_receipt(frame),
          semantic_surface='common_piecewise_linear_support_for_fill_and_stroke')}


def _floor_fx(canvas,frame):
    c=pose(frame);event=event_state(frame);canvas.c.matrix=inverse_screen_matrix(frame)
    if event['floor_rings']:
        age=(frame-8240)/12.
        knee=c['knee_l'];center=(knee[0]-8.,knee[1]+26.)
        alpha=round(158*max(0.,1-age)**1.7);radius=14.+68.*age
        canvas.el(*center,radius,3.+6.*age,None,'c7c9e6'+f'{alpha:02x}',.85)
    canvas.c.matrix=(1,0,0,1,0,0)


def build_fx(scene,design,frame):
    canvas=native_canvas.Canvas((0,0,960,540),2,name=f'RiseReturnChalk_F{frame:06d}',scene=scene)
    art.draw_fx(canvas,frame);stats=canvas.finalize()
    objects=[o for o in canvas.collection.all_objects if o.type=='MESH']
    forward=basis(design)[2];point=design.location+forward*6.8
    for obj in objects:
        for v in obj.data.vertices:
            v.co=ray_plane(design,v.co.x,-v.co.y,point,forward)-forward*obj.get('canvas_order',0)*.000002
        obj.matrix_world=Matrix.Identity(4);obj.data.update()
        obj['gravity_source_frame']=frame;obj['gravity_fx_role']='native_explanatory_chalk_foreground'
        for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,name):setattr(obj,name,False)
    floor=native_canvas.Canvas((0,0,960,540),2,name=f'RiseReturnFloorFX_F{frame:06d}',scene=scene)
    _floor_fx(floor,frame);floor_stats=floor.finalize();materials=set();visited=set()
    floor_objects=[o for o in floor.collection.all_objects if o.type=='MESH']
    for obj in floor_objects:
        depths=[]
        for v in obj.data.vertices:
            v.co=ray_plane(design,v.co.x,-v.co.y,(0,0,.067),(0,0,1))
            depths.append((v.co-design.location).dot(forward))
        attr=obj.data.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',depths)
        for layer in obj.data.uv_layers:
            for loop in obj.data.loops:layer.data[loop.index].uv*=depths[loop.vertex_index]
        obj.matrix_world=Matrix.Identity(4);obj['gravity_source_frame']=frame
        obj['gravity_fx_role']='ground_supported_contact_wave';obj.data.update()
        for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,name):setattr(obj,name,False)
        materials.update(obj.data.materials)
    for mat in materials:environment._projective_uv(mat.node_tree,visited)
    return {'objects':objects+floor_objects,'receipt':dict(frame=frame,events=event_state(frame),
             bone_chains={side:art.bone_chain(frame,side) for side in ('l','r')},
             chalk_objects=len(objects),floor_objects=len(floor_objects),source_pixels=0,
             triangles=stats['triangles']+floor_stats['triangles'])}


def build(frames):
    # The retained driver constructs the room/actor exactly once. Its old
    # first-shot FX loop is deliberately empty; this entry builds real return
    # events below. No first60 source frame is rendered or substituted.
    started=time.perf_counter()
    scene,camera,room,actor,face=retained.build_scene('rise',(1,0),'kinematic')
    scene.frame_start=START;scene.frame_end=END
    pose_bake_matrices={}
    for f in range(START,END+1):
        frame_state(scene,camera,actor,f,keyframe=True)
        pose_bake_matrices[f]={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
        if f in (START,8200,END):print('RISE_RETURN_POSE_BAKED '+str(f),flush=True)
    design=illustration._design_camera(scene);states={}
    for f in frames:
        print('RISE_RETURN_BUILD_ART '+str(f),flush=True)
        frame_state(scene,camera,actor,f)
        state=build_art(scene,actor,f,design);fx=build_fx(scene,design,f)
        state['fx_receipt']=fx['receipt'];state['fx_objects']=fx['objects']
        state['expected_pose']={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
        state['expected_head']=list(targets(f)['head'])
        illustration.visibility_keys(state['objects']+fx['objects'],f,min(frames),max(frames))
        states[f]=state
    hidden=illustration.hide_support_from_camera(scene,actor)
    room['stats']['return_hybrid_contact']=environment.configure_hybrid_contact(room)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
    scene['gravity_candidate_version']=VERSION
    scene['gravity_source_range']=[START,END]
    scene['pipeline']='V1_native_return_cleanup_skinned_to58bone_depth_support_in_native_chamber'
    scene['candidate_status']='SOURCE_READY_NOT_VISUALLY_APPROVED'
    scene['reference_pixels']=0
    frame_state(scene,camera,actor,frames[0])
    return dict(scene=scene,camera=camera,room=room,actor=actor,states=states,
                hidden_support=hidden,build_seconds=time.perf_counter()-started,
                pose_bake_matrices=pose_bake_matrices)


def validate(bundle,reopened=False):
    scene=bundle['scene'];rig=bundle['actor']['rig'];states=bundle['states'];rows=[]
    images=[i.name for i in bpy.data.images if i.source in {'FILE','MOVIE','SEQUENCE'}]
    if images:raise RuntimeError('Image input is forbidden: '+str(images))
    full_pose_error=0.
    for f,expected in bundle['pose_bake_matrices'].items():
        scene.frame_set(f);bpy.context.view_layer.update()
        error=max(abs(b.matrix[r][c]-expected[b.name][r][c])
                  for b in rig.pose.bones for r in range(4) for c in range(4))
        if error>1.e-5:raise RuntimeError(f'Full retained pose replay differs F{f}: {error}')
        full_pose_error=max(full_pose_error,error)
    for f,state in states.items():
        scene.frame_set(f);bpy.context.view_layer.update()
        matrix_error=max(abs(b.matrix[r][c]-state['expected_pose'][b.name][r][c])
                         for b in rig.pose.bones for r in range(4) for c in range(4))
        if matrix_error>1.e-5:raise RuntimeError(f'Saved native pose mismatch F{f}: {matrix_error}')
        active=[o for o in state['objects']+state['fx_objects'] if not o.hide_render]
        if len(active)!=len(state['objects'])+len(state['fx_objects']):raise RuntimeError('Active art/FX missing')
        for other,other_state in states.items():
            if other!=f and any(not o.hide_render for o in other_state['objects']+other_state['fx_objects']):
                raise RuntimeError('Different source art states are visible together')
        got=projected_pixel(scene,bundle['camera'],rig.matrix_world@rig.pose.bones['head'].head)
        want=pose(f)['head'];head_error=math.hypot(got[0]/2-want[0],got[1]/2-want[1])
        if head_error>.002:raise RuntimeError(f'Own camera/rig head projection mismatch F{f}: {head_error}')
        rows.append(dict(frame=f,pose_matrix_max_error=matrix_error,head_projection_error_design_pixels=head_error,
                         visible_native_art_objects=len(state['objects']),visible_native_fx_objects=len(state['fx_objects'])))
    return dict(runtime=bpy.app.version_string,bones=len(rig.data.bones),external_image_inputs=0,
                saved_reopened=reopened,frame_checks=rows,render_calls=0,
                retained_pose_frames_checked=len(bundle['pose_bake_matrices']),
                all122_pose_matrix_max_error=full_pose_error,
                status='NATIVE_STRUCTURE_ONLY_NOT_VISUAL_APPROVAL')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--shot',choices=['rise_return'],default='rise_return')
    parser.add_argument('--art-profile',choices=['hybrid_rise_return'],default='hybrid_rise_return')
    parser.add_argument('--start',required=True,type=int);parser.add_argument('--end',required=True,type=int)
    parser.add_argument('--frames',help='Optional exact source frames inside the requested interval')
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--verify-reopen',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not START<=args.start<=args.end<=END:raise ValueError('Return candidate supports only8144–8265')
    frames=sorted(set(map(int,args.frames.split(',')))) if args.frames else list(range(args.start,args.end+1))
    if not frames or not all(args.start<=f<=args.end for f in frames):raise ValueError('Invalid requested source frames')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':
        raise RuntimeError('User requires all actual Blender rendering on GitHub Actions')
    args.out.mkdir(parents=True,exist_ok=True);sid=source_id()
    durable=args.out if args.build_only else ROOT/'outputs'/('volume-'+sid[:16])
    durable.mkdir(parents=True,exist_ok=True)
    bundle=build(frames);checked=validate(bundle)
    scene=bundle['scene'];rig=bundle['actor']['rig'];scene_path=durable/f'rise_return_{args.start}_{args.end}_animated.blend'
    saved_scene_sha256=None
    if args.save_scene or args.verify_reopen:
        bpy.ops.wm.save_as_mainfile(filepath=str(scene_path),compress=True)
        saved_scene_sha256=hashlib.sha256(scene_path.read_bytes()).hexdigest()
    if args.verify_reopen:
        names={f:dict(objects=[o.name for o in s['objects']],fx_objects=[o.name for o in s['fx_objects']],
                      expected_pose=s['expected_pose']) for f,s in bundle['states'].items()}
        rig_name=rig.name;camera_name=bundle['camera'].name
        bpy.ops.wm.open_mainfile(filepath=str(scene_path))
        bundle['scene']=bpy.context.scene;bundle['camera']=bpy.data.objects[camera_name]
        bundle['actor']['rig']=bpy.data.objects[rig_name]
        for f,state in bundle['states'].items():
            state['objects']=[bpy.data.objects[n] for n in names[f]['objects']]
            state['fx_objects']=[bpy.data.objects[n] for n in names[f]['fx_objects']]
        checked=validate(bundle,reopened=True);scene=bundle['scene']
    all_targets=[targets(f) for f in range(START,END+1)]
    lengths=[]
    for f,t in zip(range(START,END+1),all_targets):
        for side in ('l','r'):
            j=t['fitted_joints']
            for a,b,length in (('hip','knee',.84),('knee','ankle',.72),('shoulder','elbow',.62),('elbow','wrist',.49)):
                lengths.append(abs((j[a+'_'+side]-j[b+'_'+side]).length-length))
    metrics=dict(version=VERSION,source_sha256=sid,source_closure=source_closure(),source_range=[START,END],
          source_reference_sha256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
          status='SOURCE_READY_AWAITING_GITHUB_RISK_KEYS',risk_frames=list(RISK_FRAMES),
          art_frames=frames,full_native_art_animation_complete=frames==list(range(START,END+1)),
          actor_animation_frames=122,max_fixed_limb_length_error_m=max(lengths),
          max_joint_ray_fit_residual_m=max(v for t in all_targets for v in t['fitting_residuals'].values()),
          build_seconds=bundle['build_seconds'],validation=checked,
          art_receipts={f:s['receipt'] for f,s in bundle['states'].items()},
          event_receipts={f:s['fx_receipt'] for f,s in bundle['states'].items()},
          hidden_support=bundle['hidden_support'],reference_pixels=0,render_calls=0,
          visual_gates={'G1_graphics':False,'G2_motion':False,'G3_complete_video':False},
          limits=['New body cleanup, limb anatomy and frame transitions require actual source comparison.',
                  'Camera is a measured screen-similarity approximation with inferred native depth.',
                  'Hidden joint depth, fixed-limb ray residuals and floor contact require visual review.',
                  'Sparse art requests do not constitute a122-frame motion proof.'])
    # Live archives allow only F######.json and .blend below outputs/volume-*.
    # Keep the detailed standalone receipt solely in a local build-only run;
    # every live F receipt carries its own structural and validation context.
    if args.build_only:
        (durable/'native_receipt.json').write_text(json.dumps(metrics,indent=2)+'\n')
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update()
        row=dict(version=VERSION,source_sha256=sid,commit=os.environ.get('GITHUB_SHA','local-build-only'),
                 frame=frame,source_seconds=frame/30.,source_range=[START,END],fps=30,size=[1920,1080],
                 renderer='CYCLES',device='CPU',runtime=bpy.app.version_string,
                 art=bundle['states'][frame]['receipt'],events=event_state(frame),
                 status='CANDIDATE_NOT_VISUALLY_APPROVED',reference_pixels=0,
                 external_reference_images=0,render_calls=0,
                 source_reference_sha256=metrics['source_reference_sha256'],
                 source_closure=metrics['source_closure'],bone_count=checked['bones'],
                 camera_type='PERSP',actor_animation_scope=[START,END],
                 actor_animation_frames=metrics['actor_animation_frames'],art_frames=frames,
                 full_native_art_animation_complete=metrics['full_native_art_animation_complete'],
                 build_seconds=metrics['build_seconds'],native_validation=checked,
                 max_fixed_limb_length_error_m=metrics['max_fixed_limb_length_error_m'],
                 max_joint_ray_fit_residual_m=metrics['max_joint_ray_fit_residual_m'],
                 hidden_support=metrics['hidden_support'],visual_gates=metrics['visual_gates'],
                 limits=metrics['limits'])
        if saved_scene_sha256 is not None:row['saved_scene_sha256']=saved_scene_sha256
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');started=time.perf_counter()
            bpy.ops.render.render(write_still=True);output=Path(scene.render.filepath)
            if not output.is_file():raise RuntimeError('Actual GitHub Blender output is missing')
            row.update(render_seconds=time.perf_counter()-started,png_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),bytes=output.stat().st_size,render_calls=1)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(row,indent=2)+'\n')
        print('RISE_RETURN_RECEIPT '+json.dumps(row),flush=True)
    print('RISE_RETURN_SOURCE_ID '+sid,flush=True)


if __name__=='__main__':main()
