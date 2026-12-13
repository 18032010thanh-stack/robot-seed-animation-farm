"""One bounded pose-path solve. Camera/gauge is not an optimization variable.
F8292 observations are deliberately absent from this program and its inputs.
"""
from pathlib import Path
import json, math, time, hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
import path_model as M
HERE=Path(__file__).resolve().parent
OBS=json.loads((HERE/'source_animation_controls.json').read_text())
CFG=M.FROZEN
keys=M.KEYS

def seed_pose(frame):
 P=CFG['pose_states']
 if frame<=8280:i,j,t=0,1,float(M.ease((frame-8271)/9))
 else:i,j,t=1,2,float(M.ease((frame-8280)/24))
 a,b=P[i]['targets_world'],P[j]['targets_world']
 p={n:(1-t)*np.array(a[n])+t*np.array(b[n]) for n in a if n in b}
 p['chest']=(p['shoulder_l']+p['shoulder_r'])*.5
 torso=p['chest']-p['pelvis'];axis=M.unit(p['shoulder_r']-p['shoulder_l'])
 neck=p['head']-p['chest']-np.array([.06,0,.08])
 q=np.zeros(M.DIM);q[:3]=p['pelvis'];q[3:5]=torso[:2]/max(.3,torso[2]);q[5]=np.linalg.norm(torso)
 q[6:8]=[math.atan2(axis[1],axis[0]),math.asin(axis[2])];q[8:10]=neck[:2]/max(.2,neck[2])
 for side,idx,hi,pi,ri in [('l',10,20,18,24),('r',14,22,19,25)]:
  for aa,bb,ii in [('shoulder','elbow',idx),('elbow','wrist',idx+2)]:
   d=p[bb+'_'+side]-p[aa+'_'+side];q[ii:ii+2]=d[:2]/max(.15,-d[2])
  q[hi:hi+2]=q[idx+2:idx+4];q[pi]=-.8;q[ri]=-.5 if side=='l' else .2
 return q

lo=np.array([-.55,-.65,.75,-1.,-1.,.50,-.65,-.35,-.8,-1., -2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-2.5,-1.4,-1.4])
hi=np.array([.55,.80,1.70,1.2,1.,.915,.65,.35,.8,1.2, 2.5,2.5,2.5,2.5,2.5,2.5,2.5,2.5,.5,.5,2.5,2.5,2.5,2.5,1.4,1.4])
seed=np.array([np.clip(seed_pose(f),lo+1.e-5,hi-1.e-5) for f in keys])
# Frozen prior deliberately does not encode guessed off-crop source points.
scale=np.array([.35,.45,.28,.6,.6,.20,.35,.20,.5,.6,1.2,1.2,1.2,1.2,1.2,1.2,1.2,1.2,1.,1.,1.2,1.2,1.2,1.2,.8,.8])

last_dep=[]
def residual(flat,record=False):
 Q=flat.reshape((-1,M.DIM));res=[];deps=[];posekeys=[]
 def add(values,indices):
  v=np.asarray(values).ravel();res.extend(v);deps.extend([indices]*len(v))
 for i,frame in enumerate(keys):
  q=Q[i];p,err=M.pose(q);posekeys.append(p);dep=[i]
  for n,(x,y,tol) in OBS['points'][str(frame)].items():
   add((M.project([p[n]],frame)[0]-[x,y])/tol,dep)
  if str(frame) in OBS['head_radius_px']:
   rad,tol=OBS['head_radius_px'][str(frame)];C,B,f=M.camera(frame);z=((p['head']-C)@B)[2]
   add([(f*.597/z-rad)/tol],dep)
  for side,row in OBS['forearm_visible_axis'].get(str(frame),{}).items():
   a,b=M.project([p['elbow_'+side],p['wrist_'+side]],frame);u=M.unit(b-a);v=M.unit(np.array(row['to'])-row['from'])
   add((u-v)/math.radians(row['tolerance_degrees']),dep)
  # Reach is a hard structural gate; no stretching, foot sliding or
  # camera compensation is allowed to reduce the image residuals.
  add([err['leg_reach_l']/.0005,err['leg_reach_r']/.0005,err['spine_reach']/.0005],dep)
  add((q-seed[i])/scale*.10,dep)
  # Mild hanging-hand joint prior; fingers may rotate relative to forearm.
  for side,idx,hidx in [('l',10,20),('r',14,22)]:
   fore=M.unit([q[idx+2],q[idx+3],-1]);hand=M.unit([q[hidx],q[hidx+1],-1])
   add((hand-fore)/.65*.3,dep)
  # Off-crop shoulders/head follow one trunk, not independently animated XYZ.
  if i:
   prior=posekeys[i-1];add([max(0,prior['pelvis'][2]-p['pelvis'][2])/.03], [i-1,i])
   add([max(0,prior['head'][2]-p['head'][2])/.05], [i-1,i])
 for i in range(1,len(keys)-1):
  dt0=float(keys[i]-keys[i-1]);dt1=float(keys[i+1]-keys[i]);
  if i==1:dt0=float(keys[i]-8271)
  v0=(Q[i]-Q[i-1])/dt0;v1=(Q[i+1]-Q[i])/dt1
  add((v1-v0)*4/scale*.7,[i-1,i,i+1])
 # Endpoint hold joins: PCHIP endpoint tangents are fixed to zero, while
 # acceleration regularization above prevents a chain from changing branch.
 if record:return np.array(res),deps
 return np.array(res)

r0,deps=residual(seed.ravel(),True)
sparsity=lil_matrix((len(r0),seed.size),dtype=int)
for row,indices in enumerate(deps):
 for i in indices:sparsity[row,i*M.DIM:(i+1)*M.DIM]=1
start=time.perf_counter()
fit=least_squares(residual,seed.ravel(),bounds=(np.tile(lo,len(keys)),np.tile(hi,len(keys))),
                 jac_sparsity=sparsity.tocsr(),max_nfev=120,ftol=2e-7,xtol=2e-7,gtol=2e-7,x_scale='jac',verbose=0)
Q=fit.x.reshape((-1,M.DIM));elapsed=time.perf_counter()-start
# Save/freeze fitted runtime controls BEFORE any independent holdout is viewed.
config={'schema':'gravity_downward_articulated_path_v1','scope':[8266,8315],
        'train_frames':keys.tolist(),'independent_holdout_frame':8292,'control_names':M.NAMES,
        'controls':Q.tolist(),'control_interpolation':'monotone piecewise cubic Hermite, body hold before8271/after8304',
        'camera_frozen_sha256':hashlib.sha256((HERE/'frozen_camera_joint_candidate_controls.json').read_bytes()).hexdigest(),
        'camera_parameters_fitted_in_this_trial':0,'source_frame_images_runtime_inputs':0,
        'rig_bone_count':58,'fixed_lengths_m':{'upper_arm':M.UPPER,'forearm':M.FORE,'thigh':M.THIGH,'shin':M.SHIN,'clavicle':M.CLAVICLE,'neck':M.NECK,'spine_lower':.45,'spine_upper':.47},
        'hand_curl':.18,'head_yaw':.30,'head_pitch':.02,'toe_direction_world':[.98,-.20,0],
        'AssetReady':False,'native_render_allowed':False,'status':'FROZEN_ANALYTIC_TRIAL_AWAITING_INDEPENDENT_HOLDOUT'}
(HERE/'articulated_path_controls.json').write_text(json.dumps(config,indent=2)+'\n')
report={'solver':{'nfev':fit.nfev,'success':bool(fit.success),'message':str(fit.message),'cost':float(fit.cost),'seconds':elapsed,'budget_nfev':120,'single_optimization':True},
        'frozen_config_sha256':hashlib.sha256((HERE/'articulated_path_controls.json').read_bytes()).hexdigest(),
        'train':[],'camera_changed':False,'unseen_holdout_frame':8292,'holdout_in_objective':False,'bound_hits':[]}
for i,frame in enumerate(keys):
 p,err=M.pose(Q[i]);row={'frame':int(frame),'points':{},'forearm_axes':{},'structural_residuals_m':err}
 for n,(x,y,tol) in OBS['points'][str(frame)].items():
  xy=M.project([p[n]],frame)[0];e=float(np.linalg.norm(xy-[x,y]));row['points'][n]={'source_estimated':[x,y],'tolerance_px':tol,'projected':xy.tolist(),'error_px':e,'error_over_tolerance':e/tol}
 for side,ob in OBS['forearm_visible_axis'].get(str(frame),{}).items():
  a,b=M.project([p['elbow_'+side],p['wrist_'+side]],frame);u=M.unit(b-a);v=M.unit(np.array(ob['to'])-ob['from']);angle=math.degrees(math.acos(np.clip(np.dot(u,v),-1,1)))
  row['forearm_axes'][side]={'error_degrees':angle,'tolerance_degrees':ob['tolerance_degrees']}
 report['train'].append(row)
 for j,v in enumerate(Q[i]):
  if min(v-lo[j],hi[j]-v)<.002:report['bound_hits'].append({'frame':int(frame),'control':M.NAMES[j],'value':float(v),'bounds':[float(lo[j]),float(hi[j])]})
# Dense runtime check is analytic, never rendering. Captures generated pose
# lengths/plant continuity and numerical steps, not a visual motion PASS.
dense=[];allposes=[]
for frame in range(8266,8316):
 p,err=M.state(frame,Q);allposes.append(p);lengtherr={}
 for side in ('l','r'):
  for a,b,length in [('shoulder','elbow',M.UPPER),('elbow','wrist',M.FORE),('hip','knee',M.THIGH),('knee','ankle',M.SHIN)]:
   lengtherr[f'{a}_{b}_{side}']=abs(float(np.linalg.norm(p[a+'_'+side]-p[b+'_'+side]))-length)
 dense.append({'frame':frame,'length_error_max_m':max(lengtherr.values()),'reach_residuals_m':err})
maxstep={n:max(float(np.linalg.norm(b[n]-a[n])) for a,b in zip(allposes,allposes[1:])) for n in ('pelvis','chest','head','shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r','knee_l','knee_r','ankle_l','ankle_r')}
report['analytic_50_frame_check']={'max_point_step_m_per_frame':maxstep,'max_length_error_m':max(r['length_error_max_m'] for r in dense),'max_reach_residual_m':max(max(r['reach_residuals_m'].values()) for r in dense),'plant_displacement_m':0.,'camera_source_sha256':config['camera_frozen_sha256']}
report['training_max_normalized_error']=max(v['error_over_tolerance'] for row in report['train'] for v in row['points'].values())
report['training_max_forearm_angle_error_degrees']=max(v['error_degrees'] for row in report['train'] for v in row['forearm_axes'].values())
report['build_performed']=False;report['render_performed']=False;report['status']='FROZEN_TRAINING_ONLY_NOT_VISUAL_PASS'
(HERE/'animation_path_trial_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('solver','training_max_normalized_error','training_max_forearm_angle_error_degrees','analytic_50_frame_check','bound_hits')},indent=2))
