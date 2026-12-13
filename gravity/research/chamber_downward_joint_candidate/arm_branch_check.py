"""Exact arm-chain branch diagnosis on frozen joint trial, no gauge refit."""
from pathlib import Path
import json,math,itertools
import numpy as np
HERE=Path(__file__).resolve().parent
D=json.loads((HERE/'joint_trial_receipt.json').read_text());CTRL=json.loads((HERE/'joint_candidate_controls.json').read_text());OBS=json.loads((HERE/'source_observations.json').read_text())
def basis(angles):
 y,p,r=angles;F=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),-math.sin(p)]);R=np.array([math.cos(y),-math.sin(y),0]);U=np.cross(R,F)
 return np.column_stack((R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r),F))
def camera(index):return np.array(D['parameters']['camera_positions'][index]),basis(D['parameters']['camera_angles'][index]),D['parameters']['lens'][0]*1920/36

def sphere_intersections(center,pixel,camera,length):
 C,B,f=camera;d=B@np.array([(pixel[0]-960)/f,(540-pixel[1])/f,1.]);d/=np.linalg.norm(d);v=center-C;t=np.dot(v,d);disc=length*length-(np.dot(v,v)-t*t)
 if disc<0:return []
 return [C+d*s for s in (t-math.sqrt(disc),t+math.sqrt(disc)) if s>0]
def angle(a,b):return float(np.degrees(np.arccos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
NAMES=('pelvis','chest','head','shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r')
mid={n:np.array(D['parameters']['poses'][1][i]) for i,n in enumerate(NAMES)}
records={};selected={}
for side in ('l','r'):
 sh=mid['shoulder_'+side];src=OBS['actor']['8280'];elpx=src['elbow_'+side][:2];wrpx=src['wrist_'+side][:2];choices=[]
 for ei,el in enumerate(sphere_intersections(sh,elpx,camera(1),.62)):
  for wi,wr in enumerate(sphere_intersections(el,wrpx,camera(1),.49)):
   a,b=el-sh,wr-el;downward=(a[2]<0 and b[2]<0);bend=angle(a,b)
   choices.append({'elbow_branch':ei,'wrist_branch':wi,'elbow_world':el.tolist(),'wrist_world':wr.tolist(),'bend_degrees':bend,'both_segments_downward':bool(downward),'source_key_used':8280})
 eligible=[v for v in choices if v['both_segments_downward']]
 choice=min(eligible,key=lambda v:v['bend_degrees']) if eligible else None
 oldbend=angle(mid['elbow_'+side]-sh,mid['wrist_'+side]-mid['elbow_'+side])
 records[side]={'old_bend_degrees':oldbend,'old_elbow':mid['elbow_'+side].tolist(),'old_wrist':mid['wrist_'+side].tolist(),'all_exact_ray_sphere_branches':choices,'selection_rule':'minimum elbow bend among two segments descending from shoulder, independent of heldout pixels','selected':choice}
 if choice:selected[side]=choice
# One heldout check only after choosing via source-key chain rule.
def smooth(t):return t*t*t*(t*(6*t-15)+10)
t=smooth((8296-8280)/22);C=(1-t)*np.array(D['parameters']['camera_positions'][1])+t*np.array(D['parameters']['camera_positions'][2]);A=(1-t)*np.array(D['parameters']['camera_angles'][1])+t*np.array(D['parameters']['camera_angles'][2]);B=basis(A);f=D['parameters']['lens'][0]*1920/36
camheld=(C,B,f)
pose_t=smooth((8296-8280)/31);pelvis_delta=pose_t*(np.array(D['parameters']['pelvis_final'][0])-mid['pelvis'])
def project(p,camera):
 C,B,f=camera;v=(p-C)@B
 return np.array([960+f*v[0]/v[2],540-f*v[1]/v[2]])
held={}
for side,v in selected.items():
 wr=np.array(v['wrist_world'])+pelvis_delta;el=np.array(v['elbow_world'])+pelvis_delta;sh=mid['shoulder_'+side]+pelvis_delta
 source=np.array(OBS['actor']['8296']['wrist_'+side][:2]);old=mid['wrist_'+side]+pelvis_delta
 held[side]={'shoulder_projected':project(sh,camheld).tolist(),'elbow_projected':project(el,camheld).tolist(),'wrist_projected':project(wr,camheld).tolist(),'source_wrist_estimated_px':source.tolist(),'wrist_error_px':float(np.linalg.norm(project(wr,camheld)-source)),'old_wrist_error_px':float(np.linalg.norm(project(old,camheld)-source)),'lengths_m':[float(np.linalg.norm(el-sh)),float(np.linalg.norm(wr-el))]}
result={'kind':'ONE_ANALYTIC_ARM_BRANCH_RULE_ON_FROZEN_CAMERA','camera_parameters_changed':False,'gauge_optimization_rerun':False,'selection_uses_heldout':False,'diagnosis':records,'heldout8296':held,'claim_limit':'This source-informed least-bend branch is a hypothesis. No 3D depth or hidden shoulder/elbow was directly measured in heldout crop.','result':'BRANCH_RULE_TESTED_NO_RENDER'}
(HERE/'arm_branch_diagnosis.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
