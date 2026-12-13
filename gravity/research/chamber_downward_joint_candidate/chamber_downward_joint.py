"""Frozen PRIVATE joint-stage implementation for source F8266--8315.

This module is intentionally pure Python/NumPy. It produces a coherent camera
and fixed-length skeletal state without Blender, reference media or source
pixel contours. The unresolved analytic gate prevents building/rendering it
as an accepted scene. Native R07 surfaces and room art are not replaced here.
"""
from pathlib import Path
import json,math
import numpy as np
CONFIG=json.loads(Path(__file__).with_name('joint_candidate_controls.json').read_text())
FIRST,LAST=8266,8315
VERSION='gravity_downward_joint_private_stage_1_rejected'


def _frame(frame):
    if isinstance(frame,bool) or int(frame)!=frame or not FIRST<=frame<=LAST:raise ValueError('Scoped to F8266--8315')
    return int(frame)


def _ease(value):
    value=max(0.,min(1.,value));return value**3*(value*(6*value-15)+10)


def _direction(value):
    value=np.asarray(value,float);return value/max(1e-10,np.linalg.norm(value))


def _basis(angles):
    yaw,pitch,roll=angles
    forward=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
    right=np.array([math.cos(yaw),-math.sin(yaw),0.]);up=np.cross(right,forward)
    return np.column_stack((right*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-right*math.sin(roll),forward))


def camera_state(frame):
    frame=_frame(frame);keys=CONFIG['camera_states']
    if frame<=8272:i,j,t=0,0,0.
    elif frame<=8280:i,j,t=0,1,_ease((frame-8272)/8)
    elif frame<=8302:i,j,t=1,2,_ease((frame-8280)/22)
    else:i,j,t=2,2,0.
    A,B=keys[i],keys[j]
    position=(1-t)*np.array(A['position'])+t*np.array(B['position'])
    angles=(1-t)*np.array(A['angles_yaw_pitch_roll'])+t*np.array(B['angles_yaw_pitch_roll'])
    basis=_basis(angles)
    return {'position':position.tolist(),'right':basis[:,0].tolist(),'up':basis[:,1].tolist(),'forward':basis[:,2].tolist(),
            'lens':A['lens'],'shift_x':0.,'shift_y':0.,'source_frame':frame,
            'status':'BOUND_HITTING_INFERRED_CAMERA; NOT_ORIGINAL_CAMERA'}


def _ik(start,end,la,lb,pole):
    start,end,pole=map(lambda v:np.array(v,float),(start,end,pole))
    delta=end-start;distance=np.linalg.norm(delta);direction=_direction(delta)
    usable=np.clip(distance,abs(la-lb)+.00001,la+lb-.00001)
    along=(la*la-lb*lb+usable*usable)/(2*usable)
    height=math.sqrt(max(0,la*la-along*along));bend=pole-start-direction*np.dot(pole-start,direction);bend=_direction(bend)
    return start+direction*along+bend*height,float(abs(distance-usable))


def skeletal_state(frame):
    frame=_frame(frame);keys=CONFIG['pose_states']
    if frame<=8271:i,j,t=0,0,0.
    elif frame<=8280:i,j,t=0,1,_ease((frame-8271)/9)
    else:i,j,t=1,2,_ease((frame-8280)/24) # source body settles by8303--8304
    A={n:np.array(v,float) for n,v in keys[i]['targets_world'].items()}
    B={n:np.array(v,float) for n,v in keys[j]['targets_world'].items()}
    out={n:(1-t)*A[n]+t*B[n] for n in A if n in B}
    final={n:np.array(v,float) for n,v in keys[-1]['targets_world'].items()};residuals={}
    for side in ('l','r'):
        upper=_direction((1-t)*_direction(A['elbow_'+side]-A['shoulder_'+side])+t*_direction(B['elbow_'+side]-B['shoulder_'+side]))
        fore=_direction((1-t)*_direction(A['wrist_'+side]-A['elbow_'+side])+t*_direction(B['wrist_'+side]-B['elbow_'+side]))
        out['elbow_'+side]=out['shoulder_'+side]+.62*upper
        out['wrist_'+side]=out['elbow_'+side]+.49*fore
        out['knee_'+side],error=_ik(out['hip_'+side],out['ankle_'+side],.84,.72,final['knee_'+side])
        residuals['leg_reach_'+side]=error
    return {'targets_world':{n:v.tolist() for n,v in out.items()},'residuals':residuals,
            'fixed_arm_lengths_m':[.62,.49],'fixed_leg_lengths_m':[.84,.72],
            'bone_count_contract':58,'head_radius_m':.57,'head_yaw':.30,'head_pitch':.02,
            'hands':'native open hanging digits; no screen contour rebuild','actor_world_transform':'IDENTITY',
            'status':'UNAPPROVED_ACTOR_PATH; HELDOUT_WRISTS_FAIL'}


def downward_state(frame):
    frame=_frame(frame)
    return {'frame':frame,'version':VERSION,'scope':[FIRST,LAST],'camera':camera_state(frame),'actor':skeletal_state(frame),
            'events':{'eye_opening':max(0,min(1,(frame-8271)/4)),'sole_loops_visible':frame>=8305,'waves_and_dots_visible':frame>=8306},
            'room_planes':CONFIG['room_planes'],'basin_circle_world':CONFIG['basin_circle'],
            'analytic_gate':CONFIG['analytic_gate'],'AssetReady':False,'native_render_allowed':False}


def require_build_gate():
    if not CONFIG['analytic_gate']['analytic_residuals_acceptable']:
        raise RuntimeError('G1 analytic FAIL: held-out actor path does not match source; do not build/render this candidate')
    if CONFIG.get('native_room_paint_mapping_status')!='BOUND_AND_VERIFIED':
        raise RuntimeError('Native V1 pigment still requires static-plane binding before a build candidate exists')


def project(point,camera):
    B=np.column_stack([camera[k] for k in ('right','up','forward')]);v=(np.asarray(point)-np.array(camera['position']))@B
    focal=camera['lens']*1920/36
    return [float(960+focal*v[0]/v[2]),float(540-focal*v[1]/v[2])]
