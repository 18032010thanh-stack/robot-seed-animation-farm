"""Read-only evaluation after the single solve; never changes its controls."""
from pathlib import Path
import json,hashlib,math,importlib.util
import numpy as np
import path_model as M
HERE=Path(__file__).resolve().parent
CFG=json.loads((HERE/'articulated_path_controls.json').read_text());Q=np.array(CFG['controls'])
TRIAL=json.loads((HERE/'animation_path_trial_receipt.json').read_text());HELD=json.loads((HERE/'heldout_8292_observations.json').read_text())
assert hashlib.sha256((HERE/'articulated_path_controls.json').read_bytes()).hexdigest()==TRIAL['frozen_config_sha256']
frame=HELD['frame'];p,errs=M.state(frame,Q);row={'frame':frame,'excluded_from_fit':True,'points':{},'forearm_axes':{},'structural_residuals_m':errs}
for name,(x,y,tol) in HELD['points'].items():
 pix=M.project([p[name]],frame)[0];error=float(np.linalg.norm(pix-[x,y]));row['points'][name]={'source_estimated':[x,y],'tolerance_px':tol,'projected':pix.tolist(),'error_px':error,'error_over_tolerance':error/tol}
for side,ob in HELD['forearm_visible_axis'].items():
 a,b=M.project([p['elbow_'+side],p['wrist_'+side]],frame);u=M.unit(b-a);v=M.unit(np.array(ob['to'])-ob['from']);angle=math.degrees(math.acos(np.clip(np.dot(u,v),-1,1)));row['forearm_axes'][side]={'error_degrees':angle,'tolerance_degrees':ob['tolerance_degrees']}
# Use the already-existing independent static-room tracker to diagnose the
# frozen camera's temporal interpolation. This is a projection check, not a
# refit, time warp, new lens, shifted floor or invented foot movement.
old=HERE.parent/'chamber_downward_joint_candidate';REF=json.loads((old/'joint_trial_receipt.json').read_text());TRACK=json.loads((old.parent/'chamber_downward_candidate/background_observation.json').read_text())
room=[]
for frame in (8286,8290,8292,8296,8304):
 rr=[]
 for name,P in REF['static_room_landmarks_world'].items():
  point=next((v for v in TRACK['tracks'][name]['points'] if v['frame']==frame),None)
  if point is None:continue
  xy=M.project([P],frame)[0];delta=xy-point['pixel'];rr.append({'name':name,'source_observation':point['pixel'],'tracker_ncc':point['patch_ncc'],'projected':xy.tolist(),'delta_px':delta.tolist(),'error_px':float(np.linalg.norm(delta))})
 room.append({'frame':frame,'landmarks':rr,'max_error_px':max(r['error_px'] for r in rr)})
# Compare old and new actor paths at matching known frame coordinates.
spec=importlib.util.spec_from_file_location('old_downward_runtime',old/'chamber_downward_joint.py');om=importlib.util.module_from_spec(spec);spec.loader.exec_module(om)
old_new=[];obs=json.loads((HERE/'source_animation_controls.json').read_text())['points'];obs[str(HELD['frame'])]=HELD['points']
for f in (8286,8290,8292,8296,8304):
 a=om.skeletal_state(f)['targets_world'];b,_=M.state(f,Q);rr={}
 for name,source in obs[str(f)].items():
  if name not in a:continue
  oldpix=np.array(om.project(a[name],om.camera_state(f)));newpix=M.project([b[name]],f)[0]
  rr[name]={'old_error_px':float(np.linalg.norm(oldpix-source[:2])),'new_error_px':float(np.linalg.norm(newpix-source[:2]))}
 old_new.append({'frame':f,'points':rr})
# Audit speed/acceleration and branch continuity; no claim that C1 interpolation
# alone means the measured motion has been recreated.
frames=[]
for f in range(8266,8316):
 pp,ee=M.state(f,Q);frames.append(pp)
speeds=[]
for n in ('pelvis','chest','head','elbow_l','elbow_r','wrist_l','wrist_r','knee_l','knee_r'):
 arr=np.array([v[n] for v in frames]);steps=np.linalg.norm(np.diff(arr,axis=0),axis=1);acc=np.linalg.norm(np.diff(arr,n=2,axis=0),axis=1);i=int(np.argmax(steps))
 speeds.append({'landmark':n,'max_step_m_per_frame':float(steps[i]),'interval':[8266+i,8267+i],'equivalent_speed_m_per_s':float(steps[i]*30),'max_second_difference_m':float(max(acc))})
# Exact camera comparison across all frames against the inherited runtime.
cam_error=0.
for f in range(8266,8316):
 C,B,ff=M.camera(f);oldcam=om.camera_state(f);cam_error=max(cam_error,float(np.max(np.abs(C-oldcam['position']))),float(np.max(np.abs(B-np.column_stack([oldcam[n] for n in ('right','up','forward')])))),abs(ff-oldcam['lens']*1920/36))
report={'frozen_controls_sha256':TRIAL['frozen_config_sha256'],'heldout':row,'frozen_camera_static_room_diagnostic':room,'old_vs_new_actor':old_new,'world_path_diagnostic':speeds,'camera_max_absolute_change':cam_error,'camera_refit_performed':False,'blender_build_performed':False,'render_performed':False}
report['heldout_max_normalized_error']=max(v['error_over_tolerance'] for v in row['points'].values())
report['heldout_forearm_max_angle_error_degrees']=max(v['error_degrees'] for v in row['forearm_axes'].values())
(HERE/'frozen_path_evaluation.json').write_text(json.dumps(report,indent=2)+'\n')
# Objective gate was prescribed from measurement tolerances and fixed native
# chains. Failure is retained even though most train landmarks now fit.
gate={'scope':[8266,8315],'status':'FAIL_DO_NOT_BUILD_OR_RENDER','analytic_build_eligible':False,'AssetReady':False,
      'training_max_error_over_tolerance':TRIAL['training_max_normalized_error'],'heldout_max_error_over_tolerance':report['heldout_max_normalized_error'],
      'nominal_train_and_holdout_limit':2.5,'max_chain_length_error_m':TRIAL['analytic_50_frame_check']['max_length_error_m'],
      'max_chain_reach_residual_m':TRIAL['analytic_50_frame_check']['max_reach_residual_m'],
      'planted_ankles_displacement_m':0.,'exact_source_soles_contact_verified':False,'camera_changed':False,
      'blocking_causes':['Frozen camera time interpolation misses static room/feet at intermediate frames; this cannot be repaired by planted-leg pose controls.',
                         'Continuous control curves still traverse ambiguous arm-depth branches quickly. C1 continuity and fixed bone lengths do not prove correct motion.',
                         'Solver reached the single120-evaluation budget; off-crop shoulder/neck poses remain inferred and some bounds are active.'],
      'native_scene_build_performed':False,'native_scene_render_performed':False,'graphics_pass':False,'motion_pass':False,
      'next_causal_action_not_executed':'Validate/re-time only the frozen spatial camera path against dense static room landmarks, then constrain actor depth branch continuity; do not change focal length/gauge/proportions or slide planted feet.'}
(HERE/'analytic_gate.json').write_text(json.dumps(gate,indent=2)+'\n')
print(json.dumps({'heldout':row,'room_max':[(r['frame'],r['max_error_px']) for r in room],'camera_change':cam_error,'gate':gate},indent=2))
