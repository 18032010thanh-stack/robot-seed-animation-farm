"""One bounded temporal-camera test over the preserved spatial path.

Only one scalar changes. No camera pose, room point, lens, gauge, actor,
anatomical dimension, source observation or acceptance threshold is fitted.
"""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parent
OLD=RESEARCH/'chamber_downward_path_candidate'
FILES={
    'spatial_camera':OLD/'frozen_camera_joint_candidate_controls.json',
    'runtime':OLD/'path_model.py',
    'room':RESEARCH/'chamber_downward_joint_candidate/joint_trial_receipt.json',
    'observations':RESEARCH/'chamber_downward_candidate/background_observation.json',
    'actor':OLD/'articulated_path_controls.json',
    'actor_observations':OLD/'source_animation_controls.json',
    'heldout_actor':OLD/'heldout_8292_observations.json'}

spec=importlib.util.spec_from_file_location('preserved_downward_path',FILES['runtime'])
OLD_MODEL=importlib.util.module_from_spec(spec);spec.loader.exec_module(OLD_MODEL)
FROZEN=json.loads(FILES['spatial_camera'].read_text())
ROOM=json.loads(FILES['room'].read_text())['static_room_landmarks_world']
TRACK=json.loads(FILES['observations'].read_text())['tracks']


def camera(frame,lead):
    if frame<=8280:return OLD_MODEL.camera(frame)
    s=float(OLD_MODEL.ease((frame-8280)/22.))
    # |lead|<1 preserves monotonicity and both exact endpoint camera states.
    u=s+lead*s*(1-s)
    a,b=FROZEN['camera_states'][1:]
    C=(1-u)*np.array(a['position'])+u*np.array(b['position'])
    yaw,pitch,roll=(1-u)*np.array(a['angles_yaw_pitch_roll'])+u*np.array(b['angles_yaw_pitch_roll'])
    forward=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
    right=np.array([math.cos(yaw),-math.sin(yaw),0.])
    up=np.cross(right,forward)
    basis=np.column_stack((right*math.cos(roll)+up*math.sin(roll),
                           up*math.cos(roll)-right*math.sin(roll),forward))
    return C,basis,a['lens']*1920/36


def project(point,frame,lead):
    C,B,f=camera(frame,lead);v=(np.array(point)-C)@B
    return np.array((960+f*v[0]/v[2],540-f*v[1]/v[2]))


def main():
    started=time.perf_counter();observations=[]
    for name,P in ROOM.items():
        for r in TRACK[name]['points']:
            observations.append({'name':name,'world':P,**r})
    # Numeric holdouts are fixed before this one fit. Their original source
    # was seen by the prior task; no globally unseen-visual claim is made.
    train=[r for r in observations if 8280<r['frame']<8302
           and r['frame']!=8292 and r['name']!='pipe_band' and r['patch_ncc']>=.82]
    held=[r for r in observations if r['frame']==8292 or r['name']=='pipe_band']
    def residual(x):
        return np.concatenate([(project(r['world'],r['frame'],float(x[0]))-r['pixel'])
                                *math.sqrt(max(0.,r['patch_ncc'])) for r in train])
    fit=least_squares(residual,[0.],bounds=([-.9],[.9]),loss='soft_l1',
                      f_scale=4.,max_nfev=40,xtol=1.e-10,ftol=1.e-10,gtol=1.e-10)
    lead=float(fit.x[0]);rows=[]
    for r in observations:
        a=project(r['world'],r['frame'],0.)-r['pixel']
        b=project(r['world'],r['frame'],lead)-r['pixel']
        rows.append({'name':r['name'],'frame':r['frame'],'source_pixel':r['pixel'],
                     'patch_ncc':r['patch_ncc'],'old_error_px':float(np.linalg.norm(a)),
                     'new_error_px':float(np.linalg.norm(b)),
                     'old_delta_px':a.tolist(),'new_delta_px':b.tolist(),
                     'numeric_holdout':r['frame']==8292 or r['name']=='pipe_band'})
    def stats(seq):
        return {'count':len(seq),
                'old_rms_distance_px':float(np.sqrt(np.mean([r['old_error_px']**2 for r in seq]))),
                'new_rms_distance_px':float(np.sqrt(np.mean([r['new_error_px']**2 for r in seq]))),
                'old_max_px':max(r['old_error_px'] for r in seq),
                'new_max_px':max(r['new_error_px'] for r in seq)}
    held_rows=[r for r in rows if r['numeric_holdout']]
    moving=[r for r in rows if 8280<r['frame']<8302]
    state_error=0.
    for f in list(range(8266,8281))+list(range(8302,8316)):
        a=OLD_MODEL.camera(f);b=camera(f,lead)
        state_error=max(state_error,*[float(np.max(np.abs(x-y))) for x,y in zip(a,b)])
    actor_cfg=json.loads(FILES['actor'].read_text());Q=np.array(actor_cfg['controls'])
    actor_obs=json.loads(FILES['heldout_actor'].read_text())
    p,_=OLD_MODEL.state(8292,Q);actor_rows=[]
    for name,(x,y,tol) in actor_obs['points'].items():
        old=project(p[name],8292,0.);new=project(p[name],8292,lead)
        actor_rows.append({'name':name,'source_estimated':[x,y],'tolerance_px':tol,
                           'old_error_px':float(np.linalg.norm(old-[x,y])),
                           'new_error_px':float(np.linalg.norm(new-[x,y]))})
    report={'schema':'gravity-single-causal-camera-trial/1',
            'source_reference_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
            'scope':[8266,8315],'parameter_count':1,'lead':lead,'bounds':[-.9,.9],
            'fit_nfev':fit.nfev,'fit_success':bool(fit.success),'fit_message':str(fit.message),
            'frozen_input_sha256':{n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in FILES.items()},
            'training_observation_count':len(train),'fit_excluded_frame':8292,
            'fit_excluded_landmark':'pipe_band','all_static_room':stats(rows),
            'moving_static_room':stats(moving),'numeric_holdouts':stats(held_rows),
            'frame8292':[r for r in rows if r['frame']==8292],
            'endpoint_and_early_camera_maximum_change':state_error,
            'minimum_time_map_derivative':1-abs(lead),
            'actor_no_refit_heldout':actor_rows,'rows':rows,
            'blender_build':False,'local_render_calls':0,'G1':False,'G2':False,'G3':False,
            'seconds':time.perf_counter()-started,
            'limits':['Source observations are quantized2px patch tracks with compression/occlusion uncertainty.',
                      'The spatial path/world gauge remains the rejected inherited hypothesis.',
                      'Old actor controls compensated the wrong projection; no corrected actor path is supplied.',
                      'This is a camera-only causal test, not permission to bypass the preserved failed combined gate.']}
    (HERE/'timing_trial_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['lead','fit_nfev','fit_success','moving_static_room',
          'numeric_holdouts','endpoint_and_early_camera_maximum_change','actor_no_refit_heldout','seconds']},indent=2))


if __name__=='__main__':main()
