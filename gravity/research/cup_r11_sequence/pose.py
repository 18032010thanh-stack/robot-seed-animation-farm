"""New whole-pose CUP trajectory, distinct from the one-frame frozen gate.

The approved-to-continue F7975 construction is a preserved pose anchor.
Rigid palm charts and every link length come from its immutable profile.
The remaining trajectory is an explicit new candidate, never a claim that
the old canary accepts other frames or that contact has been solved there.
"""
from __future__ import annotations

from collections import OrderedDict
import numpy as np
import bpy
from mathutils import Matrix,Vector
from volumetric import character as native,props
from research.cup_construction_r10d.family import _candidate_pose_state,_head_tail_matrix
from research.cup_grasp_r10c.depth_model import set_head_relief,VESSEL_SCALE
from . import tracks

VERSION='GRAVITY_V1_CUP_R11_WHOLE_POSE_RIGID_LINK_TRAJECTORY_1'


def context(camera,actor,frame):
    state=_candidate_pose_state(frame);rig=actor['rig'];inv=rig.matrix_world.inverted()
    rotation=inv.to_3x3();cam=camera.matrix_world.to_quaternion()
    return {'frame':frame,'rig':rig,'state':state,
        'camera_actor':inv@camera.matrix_world.translation,
        'camera_forward_actor':rotation@(cam@Vector((0.,0.,-1.))),
        'camera_right_actor':rotation@(cam@Vector((1.,0.,0.))),
        'camera_up_actor':rotation@(cam@Vector((0.,1.,0.))),
        'focal_px':1920.*camera.data.lens/camera.data.sensor_width,
        'bowl_position_actor':Vector(state['bowl_position_actor']),
        'bowl_rotation_actor':state['bowl_actor_rotation'].copy(),
        'shoulders':{s:rig.pose.bones['upper_arm.'+s.upper()].head.copy() for s in ('l','r')}}


def initialize(camera,actor,reference_parameters,kinematics):
    ctx=context(camera,actor,tracks.REFERENCE)
    offsets={};depth_offsets={}
    head_actor=actor['rig'].matrix_world.inverted()@actor['head'].matrix_world.translation
    head_depth=(head_actor-ctx['camera_actor']).dot(ctx['camera_forward_actor'])
    for i,side in enumerate(('l','r')):
        hand=kinematics.hand(ctx,side,reference_parameters[i])
        px=kinematics.project(ctx,[hand['wrist']])[0]*.5
        offsets[side]=px-tracks.art_wrist(side,tracks.REFERENCE)
        depth_offsets[side]=(hand['wrist']-ctx['camera_actor']).dot(ctx['camera_forward_actor'])-head_depth
    return {'parameters':np.asarray(reference_parameters,dtype=float),
            'kinematics':kinematics,'offsets':offsets,'depth_offsets':depth_offsets}


def parameters(state,ctx,actor,frame):
    if frame==tracks.REFERENCE:return state['parameters'].copy()
    result=state['parameters'].copy()
    head=actor['rig'].matrix_world.inverted()@actor['head'].matrix_world.translation
    depth=(head-ctx['camera_actor']).dot(ctx['camera_forward_actor'])
    for i,side in enumerate(('l','r')):
        xy=(tracks.art_wrist(side,frame)+state['offsets'][side])*2.
        d=depth+state['depth_offsets'][side]
        wrist=(ctx['camera_actor']+ctx['camera_forward_actor']*d+
            ctx['camera_right_actor']*((xy[0]-960.)*d/ctx['focal_px'])+
            ctx['camera_up_actor']*((540.-xy[1])*d/ctx['focal_px']))
        result[i,:3]=np.asarray(ctx['bowl_rotation_actor'].transposed()@(wrist-ctx['bowl_position_actor']))
        if side=='l':
            t=state['kinematics'].phase(frame)
            result[i,6:18]=np.tile((.15,1.15,1.25),4)*(1.-t)+result[i,6:18]*t
    return result


def set_frame(state,camera,actor,bowl,frame):
    ctx=context(camera,actor,frame);rig=actor['rig'];staging=ctx['state']
    bowl['root'].scale=VESSEL_SCALE
    props.set_bowl_pose(bowl['root'],staging['bowl_position'],staging['bowl_quaternion'])
    set_head_relief(actor['cup_head_relief'],camera,frame,keyframe=True)
    values=parameters(state,ctx,actor,frame)
    models={s:state['kinematics'].hand(ctx,s,values[i]) for i,s in enumerate(('l','r'))}
    altered=OrderedDict();markers={k:Vector(v) for k,v in actor['landmarks'].items()}
    for side,model in models.items():
        suffix=side.upper();S,E,W=(model[k] for k in ('shoulder','elbow','wrist'));basis=model['basis']
        altered['upper_arm.'+suffix]=(S,E,'clavicle.'+suffix)
        altered['forearm.'+suffix]=(E,W,'upper_arm.'+suffix)
        altered['forearm_twist_mid.'+suffix]=(E,W,'forearm.'+suffix)
        altered['forearm_twist_end.'+suffix]=(E,W,'forearm_twist_mid.'+suffix)
        altered['hand.'+suffix]=(W,W+basis.col[1]*.030,'forearm.'+suffix)
        for names,points,_ in model['specs']:
            for j,(name,a,b) in enumerate(zip(names,points,points[1:])):
                altered[name]=(a,b,'hand.'+suffix if j==0 else names[j-1])
        markers['wrist_'+side]=W;markers['elbow_'+side]=E
        markers['palm_'+side]=W+basis.col[1]*(.030*.62)
        for i,(_,points,_) in enumerate(model['specs'][:4],1):markers[f'finger{i}_tip_{side}']=points[-1]
        markers['thumb_tip_'+side]=model['specs'][4][1][-1]
    matrices=OrderedDict((b.name,b.matrix.copy()) for b in rig.pose.bones)
    for name,(a,b,parent) in altered.items():
        side='l' if name.endswith('.L') else 'r'
        matrices[name]=_head_tail_matrix(rig,name,a,b,actor['hand_rest_bases'][side].col[0],models[side]['basis'].col[0])
    for name,matrix in matrices.items():
        rest=rig.data.bones[name];parent=rest.parent
        kw={'parent_matrix':matrices[parent.name],'parent_matrix_local':parent.matrix_local} if parent else {}
        bone=rig.pose.bones[name]
        bone.matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**kw)
        for path in ('location','rotation_quaternion','scale'):
            bone.keyframe_insert(data_path=path,frame=frame,group=name)
    for path in ('location','rotation_quaternion','scale'):bowl['root'].keyframe_insert(data_path=path,frame=frame)
    actor['landmarks']={k:tuple(v) for k,v in markers.items()}
    actor['landmarks_world']={k:tuple(rig.matrix_world@v) for k,v in markers.items()}
    if actor.get('garment_kinematic'):
        from volumetric.garment_kinematic import update_pose
        update_pose(actor,frame,'cup',keyframe=True)
    bpy.context.view_layer.update()
    head_error=max((rig.pose.bones[n].head-a).length for n,(a,b,_) in altered.items())
    tail_error=max((rig.pose.bones[n].tail-b).length for n,(a,b,_) in altered.items() if not n.startswith('forearm_twist_'))
    if max(head_error,tail_error)>1.e-4:raise RuntimeError(f'R11 fixed-link native pose mismatch F{frame}')
    row={'frame':frame,'bone_head_error_m':head_error,'bone_tail_error_m':tail_error,
         'maximum_link_error_m':max(m['markers']['maximum_link_length_error_m'] for m in models.values()),
         'reach_error_m':{s:m['reach_error_m'] for s,m in models.items()},
         'contact_status':'NEW_POSE_TRAJECTORY_CONTACT_NOT_APPROVED',
         'rigid_palm_chart':True,'parameters':values.tolist()}
    return staging['staging'],row
