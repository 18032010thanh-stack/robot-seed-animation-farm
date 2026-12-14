"""One bounded physical path test: translation and orientation progress separately.

Analytic geometry only. No Blender, source images, per-frame fit or native
render. All spatial camera endpoints, room, lens, stance and rig stay frozen.
"""
import hashlib
import importlib.util
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parent
FILES={
    'timing_runtime':RESEARCH/'chamber_downward_timing_r1/fit_timing.py',
    'timing_receipt':RESEARCH/'chamber_downward_timing_r1/timing_trial_receipt.json',
    'camera':RESEARCH/'chamber_downward_path_candidate/frozen_camera_joint_candidate_controls.json',
    'path_runtime':RESEARCH/'chamber_downward_path_candidate/path_model.py',
    'room':RESEARCH/'chamber_downward_joint_candidate/joint_trial_receipt.json',
    'background_observations':RESEARCH/'chamber_downward_candidate/background_observation.json',
    'floor_observations':RESEARCH/'chamber_downward_joint_candidate/source_observations.json',
    'actor_controls':RESEARCH/'chamber_downward_path_candidate/articulated_path_controls.json',
    'actor_observations':RESEARCH/'chamber_downward_path_candidate/source_animation_controls.json',
    'excluded_actor_observations':RESEARCH/'chamber_downward_path_candidate/heldout_8292_observations.json',
}
spec=importlib.util.spec_from_file_location('preserved_timing_trial',FILES['timing_runtime'])
OLD=importlib.util.module_from_spec(spec);spec.loader.exec_module(OLD)
CAMERA=json.loads(FILES['camera'].read_text())
ROOM=json.loads(FILES['room'].read_text())
TRACK=json.loads(FILES['background_observations'].read_text())['tracks']
FLOOR_OBS=json.loads(FILES['floor_observations'].read_text())
ACTOR_OBS=json.loads(FILES['actor_observations'].read_text())
LEAD=json.loads(FILES['timing_receipt'].read_text())['lead']


def camera(frame,translation_lead,orientation_lead):
    if frame<=8280:return OLD.OLD_MODEL.camera(frame)
    s=float(OLD.OLD_MODEL.ease((frame-8280)/22.))
    u=s+translation_lead*s*(1-s)
    v=s+orientation_lead*s*(1-s)
    a,b=CAMERA['camera_states'][1:]
    C=(1-u)*np.array(a['position'])+u*np.array(b['position'])
    yaw,pitch,roll=(1-v)*np.array(a['angles_yaw_pitch_roll'])+v*np.array(b['angles_yaw_pitch_roll'])
    forward=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
    right=np.array([math.cos(yaw),-math.sin(yaw),0.]);up=np.cross(right,forward)
    B=np.column_stack((right*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-right*math.sin(roll),forward))
    return C,B,a['lens']*1920/36


def project(point,frame,q):
    C,B,f=camera(frame,*q);p=(np.array(point)-C)@B
    return np.array((960+f*p[0]/p[2],540-f*p[1]/p[2]))


def point_check(name,P,pixel,frame,tolerance,q):
    old=project(P,frame,[LEAD,LEAD])-pixel
    new=project(P,frame,q)-pixel
    return dict(name=name,frame=frame,source_estimated=list(pixel),tolerance_px=tolerance,
        baseline_error_px=float(np.linalg.norm(old)),new_error_px=float(np.linalg.norm(new)),
        baseline_delta_px=old.tolist(),new_delta_px=new.tolist())


def stats(rows):
    return dict(count=len(rows),baseline_rms_distance_px=float(np.sqrt(np.mean([r['baseline_error_px']**2 for r in rows]))),
        new_rms_distance_px=float(np.sqrt(np.mean([r['new_error_px']**2 for r in rows]))),
        baseline_max_px=max(r['baseline_error_px'] for r in rows),new_max_px=max(r['new_error_px'] for r in rows))


def main():
    started=time.perf_counter();observations=[]
    for name,P in ROOM['static_room_landmarks_world'].items():
        observations.extend(dict(name=name,world=P,**r) for r in TRACK[name]['points'])
    train=[r for r in observations if 8280<r['frame']<8302 and r['frame']!=8292 and r['name']!='pipe_band' and r['patch_ncc']>=.82]
    def residual(q):
        return np.concatenate([(project(r['world'],r['frame'],q)-r['pixel'])*math.sqrt(r['patch_ncc']) for r in train])
    # Exactly one solve; no restart and no extra camera key or metric-gauge fit.
    fit=least_squares(residual,[LEAD,LEAD],bounds=([-.9,-.9],[.9,.9]),loss='soft_l1',f_scale=4.,
        max_nfev=40,xtol=1e-10,ftol=1e-10,gtol=1e-10)
    q=fit.x;rows=[]
    for r in observations:
        rr=point_check(r['name'],r['world'],r['pixel'],r['frame'],None,q)
        rr.update(patch_ncc=r['patch_ncc'],numeric_fit_excluded=r['frame']==8292 or r['name']=='pipe_band');rows.append(rr)
    tray=[]
    for frame in [8280,8296,8315]:
        for i,(P,px) in enumerate(zip(ROOM['tray_world'],FLOOR_OBS['tray_corners'][str(frame)])):
            tray.append(point_check('tray_corner_'+str(i),P,px,frame,FLOOR_OBS['tray_uncertainty_px'],q))
    actor_points=dict(ACTOR_OBS['points']);actor_points['8292']=json.loads(FILES['excluded_actor_observations'].read_text())['points']
    planted=[];old_actor=[];controls=np.array(json.loads(FILES['actor_controls'].read_text())['controls'])
    for frame,points in actor_points.items():
        frame=int(frame);pose,_=OLD.OLD_MODEL.state(frame,controls)
        for name,(x,y,tol) in points.items():
            row=point_check(name,pose[name],[x,y],frame,tol,q)
            if name.startswith('ankle_'):planted.append(row)
            else:old_actor.append(row)
    endpoint_error=0.
    for f in list(range(8266,8281))+list(range(8302,8316)):
        A=OLD.OLD_MODEL.camera(f);B=camera(f,*q)
        endpoint_error=max(endpoint_error,*[float(np.max(np.abs(a-b))) for a,b in zip(A,B)])
    jac_singular=np.linalg.svd(fit.jac,compute_uv=False)
    max_phase_difference=max(abs((float(OLD.OLD_MODEL.ease((f-8280)/22.))+q[0]*float(OLD.OLD_MODEL.ease((f-8280)/22.))*(1-float(OLD.OLD_MODEL.ease((f-8280)/22.))))-(float(OLD.OLD_MODEL.ease((f-8280)/22.))+q[1]*float(OLD.OLD_MODEL.ease((f-8280)/22.))*(1-float(OLD.OLD_MODEL.ease((f-8280)/22.))))) for f in range(8281,8302))
    report=dict(schema='gravity-bounded-translation-orientation-path-test/1',status='DIAGNOSTIC_ONLY_NO_ACCEPTED_NATIVE_CANDIDATE',
        canonical_source_sha256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',scope=[8266,8315],
        source_runtime_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        frozen_input_sha256={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in FILES.items()},
        parameter_count=2,baseline_shared_lead=LEAD,translation_lead=float(q[0]),orientation_lead=float(q[1]),
        max_phase_difference=float(max_phase_difference),minimum_phase_derivatives=(1-abs(q)).tolist(),bounds=[-.9,.9],
        fit_count=1,fit_nfev=fit.nfev,fit_success=bool(fit.success),fit_message=fit.message,
        fit_jacobian_singular_values=jac_singular.tolist(),fit_jacobian_condition=float(jac_singular[0]/jac_singular[-1]),
        parameter_bounds_hit=[i for i,v in enumerate(q) if .9-abs(v)<1e-5],training_count=len(train),
        fit_excluded_frame=8292,fit_excluded_landmark='pipe_band',numeric_exclusions_were_historically_seen=True,
        all_static_room=stats(rows),moving_room=stats([r for r in rows if 8280<r['frame']<8302]),
        numerical_exclusions=stats([r for r in rows if r['numeric_fit_excluded']]),
        floor_tray_diagnostic=tray,planted_ankle_diagnostic=planted,old_actor_no_refit_diagnostic=old_actor,
        endpoint_and_early_camera_maximum_change=endpoint_error,rows=rows,
        Blender_build=False,local_render_calls=0,source_images_in_runtime=0,G1=False,G2=False,G3=False,
        elapsed_seconds=time.perf_counter()-started,
        limits=['Static world and all spatial endpoints remain the inherited rejected gauge; this test cannot establish them as original dimensions.',
          'No new image measurements or uncertain hidden anatomy were supplied to the optimizer.',
          'The tray and ankle checks were historically seen but are excluded from this two-parameter numerical fit.',
          'Old actor controls were not refitted and may compensate the inherited camera.',
          'No per-frame camera fitting, image warp, native stage, image render or motion approval is supplied.'])
    (HERE/'transport_trial_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    keys=['translation_lead','orientation_lead','fit_nfev','fit_success','parameter_bounds_hit','fit_jacobian_condition','moving_room','numerical_exclusions','floor_tray_diagnostic','planted_ankle_diagnostic','elapsed_seconds']
    print(json.dumps({k:report[k] for k in keys},indent=2))


if __name__=='__main__':main()
