"""Bounded sparse 3D skeletal fit. Images are observations, never mesh inputs."""
from pathlib import Path
import json,math
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parent
cam=json.loads((ROOT/'camera_fit.json').read_text());C=np.array(cam['base_position']);R=np.array(cam['right']);F=np.array(cam['forward']);U=np.array(cam['up'])
def camstate(frame):
 keys=cam['camera_keys'];q=keys[0]
 for a,b in zip(keys,keys[1:]):
  if frame<=b['frame']:
   t=max(0,min(1,(frame-a['frame'])/(b['frame']-a['frame'])));t=t*t*(3-2*t)
   q={k:(1-t)*np.array(a[k])+t*np.array(b[k]) for k in ('pitch_down_radians','lens_scale','pixel_offset_delta')};break
 else:q=keys[-1]
 angle=float(q['pitch_down_radians']);f=1920*cam['lens_mm']/36*float(q['lens_scale']);off=np.array(cam['pixel_offset'])+q['pixel_offset_delta']
 return F*np.cos(angle)-U*np.sin(angle),U*np.cos(angle)+F*np.sin(angle),f,off
def project(P,frame):
 ff,uu,f,off=camstate(frame);rel=np.asarray(P)-C;z=rel@ff
 return np.array([960+off[0]+f*(rel@R)/z,540+off[1]-f*(rel@uu)/z])
def at_plane(px,frame,axis,value):
 ff,uu,f,off=camstate(frame);d=ff+R*((px[0]-960-off[0])/f)+uu*((540+off[1]-px[1])/f)
 return C+d*((value-C[axis])/d[axis])
ankles={'l':at_plane((838,616),8315,2,.14),'r':at_plane((1092,616),8315,2,.14)}
NAMES=('pelvis','chest','head','shoulder_l','shoulder_r','wrist_l','wrist_r')
OBS={8266:{'head':(1141,329,8),'shoulder_l':(831,708,18),'shoulder_r':(1308,754,18),'elbow_l':(735,924,16),'elbow_r':(1330,1005,18)},
8280:{'head':(1195,190,12),'shoulder_l':(890,580,18),'shoulder_r':(1355,640,18),'elbow_l':(845,836,18),'elbow_r':(1340,860,18),'wrist_l':(895,1060,15),'wrist_r':(1305,1040,18)},
8296:{'wrist_l':(843,135,14),'wrist_r':(1252,143,25),'knee_l':(930,365,20),'knee_r':(1213,359,20),'ankle_l':(845,702,12),'ankle_r':(1092,704,12)},
8315:{'knee_l':(922,240,20),'knee_r':(1145,230,20),'ankle_l':(838,616,12),'ankle_r':(1092,616,12)}}
# Anatomical hypotheses for occluded controls. They are priors, not source measurements.
seeds={}
for frame,hipz in ((8266,1.02),(8280,1.12),(8296,1.32),(8315,1.58)):
 h=np.array((.76,-.90,2.22+(hipz-1.02)));ch=np.array((.43,-.45,1.47+(hipz-1.02)));pel=np.array((-.05,-.10,hipz))
 sl=ch+[-.44,-.07,.04];sr=ch+[.44,.03,.02]
 wl=sl+[-.11,-.08,-.98];wr=sr+[-.12,-.06,-.98]
 seeds[frame]=np.array([pel,ch,h,sl,sr,wl,wr])
def solve_two(a,b,la,lb,pole):
 d=b-a;dist=np.linalg.norm(d);u=d/max(dist,1e-9);usable=np.clip(dist,abs(la-lb)+1e-5,la+lb-1e-5);end=a+u*usable
 along=(la*la-lb*lb+usable*usable)/(2*usable);height=np.sqrt(max(0,la*la-along*along));v=pole-a-u*np.dot(pole-a,u);v/=max(np.linalg.norm(v),1e-9)
 return a+u*along+v*height,end,abs(dist-usable)
def skeleton(vals):
 p={name:vals[i] for i,name in enumerate(NAMES)};clamps=[]
 for side,sgn in (('l',-1),('r',1)):
  hip=p['pelvis']+np.array((sgn*.12,0,0));knee,ank,er=solve_two(hip,ankles[side],.84,.72,hip+np.array((.85,-.30,-.3)))
  p['hip_'+side]=hip;p['knee_'+side]=knee;p['ankle_'+side]=ank;clamps.append(er)
  sh=p['shoulder_'+side];el,wr,er=solve_two(sh,p['wrist_'+side],.62,.49,sh+np.array((sgn*.10,-.12,-.5)))
  p['elbow_'+side]=el;p['wrist_'+side]=wr;clamps.append(er)
 return p,np.array(clamps)
keys=[]
for frame in OBS:
 seed=seeds[frame]
 def res(q):
  vals=q.reshape((-1,3));p,clamps=skeleton(vals);rr=[]
  for n,(x,y,sigma) in OBS[frame].items():rr.extend((project(p[n],frame)-[x,y])/sigma)
  rr.extend((vals-seed).ravel()/np.array([.50,.55,.40]*7))
  rr.extend(clamps/.003)
  rr.extend((p['head']-p['chest']-np.array((.30,-.40,.75)))/.22)
  rr.append((np.linalg.norm(p['chest']-p['pelvis'])-.65)/.12)
  rr.append((np.linalg.norm(p['shoulder_r']-p['shoulder_l'])-.82)/.15)
  if frame in (8266,8280):
   ff,uu,f,off=camstate(frame);rr.append((f*.597/np.dot(p['head']-C,ff)-(281 if frame==8266 else 272))/10)
  return rr
 fit=least_squares(res,seed.ravel(),bounds=(np.tile([-1.5,-2.,.1],7),np.tile([2.,1.2,3.8],7)),max_nfev=100)
 p,clamps=skeleton(fit.x.reshape((-1,3)));observations=[]
 for n,(x,y,sigma) in OBS[frame].items():
  pp=project(p[n],frame);observations.append(dict(name=n,source_estimated_pixel=[x,y],uncertainty_px=sigma,projected_pixel=pp.tolist(),error_px=float(np.linalg.norm(pp-[x,y]))))
 keys.append(dict(frame=frame,targets={n:p[n].tolist() for n in NAMES},fitted_joints={n:v.tolist() for n,v in p.items() if n.startswith(('hip_','knee_','ankle_','elbow_'))},observations=observations,max_clamp_m=float(max(clamps)),actual_nfev=fit.nfev,solver_success=bool(fit.success)))
result={'scope':[8266,8315],'version':'downward_sparse_metric_pose_candidate_1','rig_bones':58,'joint_space':'WORLD_EQUALS_ARMATURE_LOCAL','ankles_world_fixed':{s:a.tolist() for s,a in ankles.items()},'thigh_length':.84,'shin_length':.72,'upperarm_length':.62,'forearm_length':.49,'toe_direction_world':[.98,-.20,0], 'keys':keys,'status':'CANDIDATE_NOT_VISUALLY_APPROVED','limitations':['Occluded pelvis/chest/head at late keys are anatomical priors, not measured source.','Depth and body proportions depend on nonunique camera gauge.','All key residuals retained; no mesh contour fitted or remade.','Interpolated controls are re-solved with fixed limb lengths; sparse poses need exact 50-frame native render comparison.']}
(ROOT/'actor_fit.json').write_text(json.dumps(result,indent=2))
for k in keys:print(k['frame'],'maxclamp',k['max_clamp_m'],'nfev',k['actual_nfev'],'errors',[(v['name'],round(v['error_px'],1)) for v in k['observations']])
