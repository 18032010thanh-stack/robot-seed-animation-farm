"""PRIVATE executable PART05_001 articulated animation adapter.

Uses the native actor unchanged. It never renders and never opens reference
media. Read analytic_gate.json before building a proof. This module alone
cannot approve graphics/motion, native chamber mapping or the full film.
"""
from pathlib import Path
import json, math
import numpy as np
import bpy
from mathutils import Vector,Matrix,Quaternion
from volumetric import character as native_actor
import path_model as M
HERE=Path(__file__).resolve().parent
CONFIG=json.loads((HERE/'articulated_path_controls.json').read_text())
CONTROLS=np.asarray(CONFIG['controls'],float)
VERSION='gravity_chamber_downward_private_articulated_path_v1'


def require_analytic_gate():
    path=HERE/'analytic_gate.json'
    if not path.exists() or not json.loads(path.read_text()).get('analytic_build_eligible',False):
        raise RuntimeError('Private downward path did not pass combined train/holdout chain gate')


def camera_state(frame):
    C,B,f=M.camera(frame)
    return {'position':C.tolist(),'right':B[:,0].tolist(),'up':B[:,1].tolist(),'forward':B[:,2].tolist(),
            'lens':f*36/1920,'shift_x':0.,'shift_y':0.,'type':'PERSP',
            'status':'FROZEN_BOUND_HITTING_INFERRED_CAMERA_NOT_ORIGINAL_CAMERA'}


def _targets(frame):
    points,err=M.state(frame,CONTROLS)
    p={n:Vector(v) for n,v in points.items() if np.asarray(v).shape==(3,)}
    joints={n:p[n] for n in p if n.startswith(('elbow_','hip_','knee_','ankle_'))}
    p.update(fitted_joints=joints,fitting_residuals=dict(err),cup_center=None,transform=None,
             head_yaw=CONFIG['head_yaw'],head_pitch=CONFIG['head_pitch'],hand_curl=CONFIG['hand_curl'])
    return p,points


def _hanging_hands(bones,markers,points):
    """Pose persistent hand/finger bones; no mesh rebuild or world jumps."""
    result={}
    for side in ('l','r'):
        suffix=side.upper();wrist=markers['wrist_'+side]
        old=native_actor._hand_bones(bones,markers,side,0.,'rise',neutral_bind=True)[0]
        new=Matrix(np.asarray(points['hand_basis_'+side]).tolist());result[side]=new
        # Rotate the existing native thumb articulation with the hand frame.
        change=new@old.transposed()
        for name,(a,b,parent) in tuple(bones.items()):
            if name.endswith('.'+suffix) and name.startswith('thumb.'):
                bones[name]=(wrist+change@(a-wrist),wrist+change@(b-wrist),parent)
        bones['hand.'+suffix]=(wrist,wrist+new@Vector((0,.105,0)),'forearm.'+suffix)
        markers['palm_'+side]=wrist+new@Vector((0,.105*.62,0))
        lengths=((.071,.048,.033),(.080,.054,.036),(.074,.051,.034),(.060,.042,.029))
        curl=CONFIG['hand_curl']
        for index,(x,ls) in enumerate(zip((-.069,-.024,.025,.069),lengths)):
            pt=Vector((x,.095+(.005 if index in (1,2) else 0),0))
            spread=(-.14,-.045,.045,.14)[index]
            for joint,(length,angle) in enumerate(zip(ls,(1.18*curl,2.12*curl,2.90*curl)),1):
                step=Vector((math.sin(spread)*math.cos(angle),math.cos(spread)*math.cos(angle),math.sin(angle)))
                after=pt+step*(length*1.20);name=f'finger{index+1}.{joint}.{suffix}'
                parent='hand.'+suffix if joint==1 else f'finger{index+1}.{joint-1}.{suffix}'
                bones[name]=(wrist+new@pt,wrist+new@after,parent);pt=after
            markers[f'finger{index+1}_tip_{side}']=wrist+new@pt
        markers['knuckles_'+side]=wrist+new@Vector((0,.100,0))
    return result


def set_camera(camera,frame,keyframe=False):
    s=camera_state(frame);camera.location=s['position'];R,U,F=(Vector(s[n]) for n in ('right','up','forward'))
    camera.rotation_euler=Matrix((R,U,-F)).transposed().to_euler();camera.data.type='PERSP'
    camera.data.sensor_width=36.;camera.data.sensor_fit='HORIZONTAL'
    for n in ('lens','shift_x','shift_y'):setattr(camera.data,n,s[n])
    if keyframe:
        for n in ('location','rotation_euler'):camera.keyframe_insert(data_path=n,frame=frame)
        for n in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=n,frame=frame)
    return s


def apply_pose(actor,frame,keyframe=False):
    p,points=_targets(frame);bones,markers,residuals=native_actor._skeleton(p)
    toe=Vector(CONFIG['toe_direction_world']).normalized()
    for side in ('l','r'):
        suffix=side.upper();ankle=markers['ankle_'+side];ball=ankle+toe*.12+Vector((0,0,-.075));tip=ball+toe*.105+Vector((0,0,-.008))
        bones['foot.'+suffix]=(ankle,ball,'shin.'+suffix);bones['toes.'+suffix]=(ball,tip,'foot.'+suffix)
        markers['ball_'+side]=ball;markers['toe_'+side]=tip
    hands=_hanging_hands(bones,markers,points);rig=actor['rig'];rig.location=(0,0,0);rig.rotation_euler=(0,0,0)
    if set(bones)!=set(actor['rest_bones']) or len(bones)!=58:raise RuntimeError('Native 58-bone topology changed')
    target_matrices={};target_length_errors={}
    for name,(a,b,parent) in bones.items():
        pb=rig.pose.bones[name];rest=rig.data.bones[name]
        restdir=(rest.tail_local-rest.head_local).normalized();direction=(b-a).normalized()
        rotation=restdir.rotation_difference(direction)@rest.matrix_local.to_quaternion()
        if name=='chest':rotation=(native_actor._chest_frame(markers)@actor['rest_chest_frame'].transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        if name.startswith('forearm_twist_'):
            side='l' if name.endswith('.L') else 'r';suffix=side.upper()
            old=native_actor._frame_basis(restdir,actor['hand_rest_bases'][side].col[0]);new=native_actor._frame_basis(direction,hands[side].col[0])
            full=(new@old.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
            rotation=target_matrices['forearm.'+suffix].to_quaternion().slerp(full,.5 if '_mid.' in name else 1.)
        if name.startswith(('hand.','finger','thumb.')):
            side='l' if name.endswith('.L') else 'r'
            old=native_actor._frame_basis(restdir,actor['hand_rest_bases'][side].col[0]);new=native_actor._frame_basis(direction,hands[side].col[0])
            rotation=(new@old.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        if name=='head':rotation=Quaternion((0,0,1),p['head_yaw'])@Quaternion((1,0,0),p['head_pitch'])@rotation
        matrix=rotation.to_matrix().to_4x4();matrix.translation=a;target_matrices[name]=matrix
        convert=({'parent_matrix':target_matrices[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {})
        pb.matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**convert)
        target_length_errors[name]=abs((b-a).length-rest.length)
        if keyframe:
            for n in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=n,frame=frame,group=name)
    bpy.context.view_layer.update()
    headerr=max((rig.pose.bones[n].head-a).length for n,(a,b,parent) in bones.items())
    if headerr>1.e-4:raise RuntimeError('History-independent parent matrix application failed')
    if max(target_length_errors.values())>1.e-4:raise RuntimeError('Private target changed a native bone length')
    topology={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
    if topology!=actor['mesh_topology']:raise RuntimeError('Fixed actor mesh topology changed')
    actor['landmarks']={n:tuple(v) for n,v in markers.items()};actor['landmarks_world']=dict(actor['landmarks'])
    actor['current_shot']='chamber_downward';actor['current_frame']=frame;actor['pose_residuals']=residuals
    return {'frame':frame,'rig_bones':len(bones),'evaluated_bone_head_max_error_m':headerr,
            'target_bone_length_max_error_m':max(target_length_errors.values()),'residuals_m':residuals,
            'topology_unchanged':True,'landmarks_world':actor['landmarks'],'visual_status':'UNREVIEWED_PRIVATE_PATH'}


def downward_state(frame):
    p,points=_targets(frame)
    return {'version':VERSION,'frame':frame,'camera':camera_state(frame),'targets_world':{n:tuple(v) for n,v in p.items() if isinstance(v,Vector)},
            'events':{'eye_opening':max(0,min(1,(frame-8271)/4)),'sole_loops_visible':frame>=8305,'wave_dots_visible':frame>=8306},
            'room_planes':M.FROZEN['room_planes'],'basin_circle_world':M.FROZEN['basin_circle'],
            'AssetReady':False,'native_render_allowed':False,'status':'PRIVATE_ANALYTIC_CANDIDATE_NOT_VISUAL_APPROVAL'}
