"""Bounded retiming of the retained V1 camera path, without a scene/render.

Only three monotone progress controls are fitted. The camera's three spatial
states, lens, sensor, room landmarks, stance and actor controls are immutable.
This continues the causal test requested by the rejected articulated-path
receipt; it is not a replacement scene or a production gate.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
from scipy.optimize import least_squares, minimize_scalar

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PATH_DIR=ROOT/'chamber_downward_path_candidate'
INPUTS={
    'frozen_camera':PATH_DIR/'frozen_camera_joint_candidate_controls.json',
    'frozen_actor':PATH_DIR/'articulated_path_controls.json',
    'room_world':ROOT/'chamber_downward_joint_candidate/joint_trial_receipt.json',
    'observations':ROOT/'chamber_downward_candidate/background_observation.json',
    'original_path':PATH_DIR/'path_model.py',
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def basis(angles):
    yaw,pitch,roll=angles
    f=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
    r=np.array([math.cos(yaw),-math.sin(yaw),0.]);u=np.cross(r,f)
    return np.column_stack((r*math.cos(roll)+u*math.sin(roll),u*math.cos(roll)-r*math.sin(roll),f))

def camera_at_progress(progress,keys):
    progress=float(np.clip(progress,0.,2.))
    index=min(1,int(progress));weight=progress-index
    a,b=keys[index:index+2]
    position=(1-weight)*np.array(a['position'])+weight*np.array(b['position'])
    angles=(1-weight)*np.array(a['angles_yaw_pitch_roll'])+weight*np.array(b['angles_yaw_pitch_roll'])
    return position,basis(angles),a['lens']*1920/36

def _held_monotone_spline(times,values):
    monotone=PchipInterpolator(times,values)
    slopes=monotone.derivative()(times)
    slopes[0]=slopes[-1]=0.
    return CubicHermiteSpline(times,values,slopes)

def progress(frame,parameters):
    early,a,b=parameters
    late1=1+a;late2=late1+(2-late1)*b
    if frame<=8272:return 0.
    if frame>=8302:return 2.
    if frame<=8280:
        return float(_held_monotone_spline([8272,8276,8280],[0,early,1])(frame))
    return float(_held_monotone_spline([8280,8286,8296,8302],[1,late1,late2,2])(frame))

def project(point,camera):
    c,b,f=camera;v=(np.asarray(point)-c)@b
    return np.array([960+f*v[0]/v[2],540-f*v[1]/v[2]])

def run():
    hashes={key:digest(path) for key,path in INPUTS.items()}
    frozen=json.loads(INPUTS['frozen_camera'].read_text())
    keys=frozen['camera_states']
    world=json.loads(INPUTS['room_world'].read_text())['static_room_landmarks_world']
    tracks=json.loads(INPUTS['observations'].read_text())['tracks']
    spec=importlib.util.spec_from_file_location('retained_v1_path',INPUTS['original_path'])
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    samples=[]
    for name,point in world.items():
        for observed in tracks[name]['points']:
            if observed['patch_ncc']<.70:continue
            frame=observed['frame']
            holdout=(frame%2==1 or frame==8292 or name=='shelf_left')
            samples.append({'frame':frame,'name':name,'world':point,
                            'source':observed['pixel'],'ncc':observed['patch_ncc'],
                            'split':'holdout' if holdout else 'fit'})
    fit=[s for s in samples if s['split']=='fit']
    def residual(parameters):
        cameras={f:camera_at_progress(progress(f,parameters),keys) for f in {s['frame'] for s in fit}}
        return np.concatenate([(project(s['world'],cameras[s['frame']])-s['source'])*math.sqrt(s['ncc']) for s in fit])
    solved=least_squares(residual,[.5,.25,.9],bounds=([.0001,.0001,.0001],[.9999,.9999,.9999]),
                         loss='soft_l1',f_scale=4.,max_nfev=120,ftol=1e-10,xtol=1e-10,gtol=1e-10)
    rows=[]
    for s in samples:
        old_pixel=project(s['world'],old.camera(s['frame']))
        new_pixel=project(s['world'],camera_at_progress(progress(s['frame'],solved.x),keys))
        rows.append({**s,'before_px':old_pixel.tolist(),'after_px':new_pixel.tolist(),
                     'before_error_px':float(np.linalg.norm(old_pixel-s['source'])),
                     'after_error_px':float(np.linalg.norm(new_pixel-s['source']))})
    def stats(selected):
        return {'count':len(selected),**{label:{'median':float(np.median([s[key] for s in selected])),
                                              'rms':float(np.sqrt(np.mean(np.square([s[key] for s in selected])))),
                                              'max':float(max(s[key] for s in selected))}
                                         for label,key in [('before','before_error_px'),('after','after_error_px')]}}
    dense=np.array([progress(f,solved.x) for f in np.linspace(8266,8315,491)])
    frames=[{'frame':f,'progress':progress(f,solved.x),
             'camera_position':camera_at_progress(progress(f,solved.x),keys)[0].tolist(),
             'stats':stats([s for s in rows if s['frame']==f])} for f in range(8266,8316)]
    assert np.min(np.diff(dense))>=-1e-10 and min(dense)>=0 and max(dense)<=2
    assert all(digest(INPUTS[k])==v for k,v in hashes.items())
    report={'schema':'gravity.camera.frozen-spatial-path-retiming.v1',
            'status':'NUMERIC_CAUSAL_PROBE_ONLY_NO_SCENE_GATE',
            'scope':[8266,8315],'source_reference_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
            'input_hashes':hashes,'inputs_unchanged':True,
            'free_scalar_count':3,'parameters':solved.x.tolist(),
            'key_times':[8272,8276,8280,8286,8296,8302],
            'key_progress':[progress(f,solved.x) for f in [8272,8276,8280,8286,8296,8302]],
            'solver':{'success':bool(solved.success),'nfev':solved.nfev,'message':solved.message},
            'fit':stats([s for s in rows if s['split']=='fit']),
            'numeric_holdout':stats([s for s in rows if s['split']=='holdout']),
            'holdout_definition':'Odd frames plus F8292 plus the entire shelf_left track excluded from timing fit. These observations were already available in earlier V1 research; this is numeric, not globally unseen-visual, independence.',
            'frames':frames,'samples':rows,
            'monotone_progress':True,'spatial_camera_lens_room_stance_actor_changes':0,
            'production_runtime_changes':0,'blender_builds':0,'renders':0,'image_inputs':0,
            'limitations':['Static landmark residuals test camera timing only. They do not establish floor contact, pixel likeness, actor trajectory or motion approval.',
                           'The retained spatial camera was previously bound-hitting and may still be wrong. Its three states and lens are unchanged.',
                           'Old actor controls partly compensate for old camera timing. They must be re-evaluated causally under any selected new timing; no automatic combination is authorized by this receipt.',
                           'Tracker observations are uncertain and sampled at half-resolution. Actual source/frame review is still required.'],
            'quality_gates':{'G1':False,'G2':False,'G3':False,'production_expansion_allowed':False}}
    HERE.joinpath('timing_probe_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    lower_bound=[]
    for frame in range(8281,8303):
        selected=[row for row in rows if row['frame']==frame]
        def errors(phase):
            cam=camera_at_progress(phase,keys)
            return np.array([np.linalg.norm(project(s['world'],cam)-s['source']) for s in selected])
        optimum=minimize_scalar(lambda phase:float(np.sum(errors(phase)**2)),bounds=(1,2),
                                method='bounded',options={'xatol':1e-10})
        values=errors(optimum.x)
        lower_bound.append({'frame':frame,'closest_progress':float(optimum.x),
                            'rms_px':float(np.sqrt(np.mean(values**2))),
                            'max_px':float(max(values)),'count':len(selected)})
    diagnostic={'status':'DIAGNOSTIC_LOWER_BOUND_NOT_RUNTIME_KEYS',
                'method':'Independent nearest point on unchanged spatial camera path, all static observations. Uses held-out samples only diagnostically; does not select or alter the frozen three-control timing candidate.',
                'rows':lower_bound,
                'note':'Residual after this per-frame minimization distinguishes spatial-path or tracking error from the three-control timing family. No actor, geometry, lens, runtime or gate changed.'}
    HERE.joinpath('spatial_path_lower_bound.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','parameters','solver','fit','numeric_holdout','monotone_progress']}))

if __name__=='__main__':run()
