"""One shared hand orientation/anchor; source uncertainty and actual surface constraints.
This is only a feasibility study. No projected vertex edits or frame patches.
"""
import json,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent
cloud=json.loads((P/'v1_closed_grip_rest.json').read_text())
native=json.loads((P/'baseline_native_projection.json').read_text())['frames']
fit=json.loads((P/'grip_surface_fit.json').read_text())
anchors=fit['rows'];shapes={k:np.array(v['points_relative_grip_center_rest']) for k,v in cloud['shapes'].items()}
projections={k:np.array(native[k]['body_local_to_clip']) for k in anchors}
ratios={k:np.linalg.norm(np.array(native[k]['hero_world'])[:3,0])/np.linalg.norm(np.array(native[k]['protagonist_world'])[:3,0]) for k in anchors}
head=np.array([0,0,1.74]);radius=.30
def px(k,p):
 q=projections[k]@np.r_[p,1.];return np.array([(q[0]/q[3]+1)*960,(1-q[1]/q[3])*540])
def residual(x,details=False):
 target=x[:3];rot=Rotation.from_rotvec(x[3:]).as_matrix();res=[];rows={}
 for k in anchors:
  source=anchors[k]['source'];delta=(px(k,target)-source['point'])/source['uncertainty_px'];res.extend(delta)
  stats={}
  for name,pts in shapes.items():
   p=target+ratios[k]*(pts@rot.T);d=np.linalg.norm(p-head,axis=1)-radius
   # Every sampled surface stays outside head. Contact is judged by actual
   # mesh later; this smooth soft penalty does not declare a feasible pose.
   res.extend(np.minimum(0,d)/.0015/np.sqrt(len(d)))
   res.append(np.min(d)/.020)
   stats[name]={'minimum_signed_m':float(d.min()),'nearest_abs_m':float(abs(d).min()),'inside_count':int((d<0).sum())}
  rows[k]={'source_error_px':float(np.linalg.norm(delta)*source['uncertainty_px']),'target_px':px(k,target).tolist(),'scale_ratio':float(ratios[k]),'surfaces':stats}
 # Soft anatomy location prior only; never a target per frame.
 res.extend((target-np.array(fit['candidate']))/np.array([.10,.10,.10]))
 return rows if details else np.array(res)
starts=[[0,0,0],[0,math.pi/2,0],[0,-math.pi/2,0],[math.pi/2,0,0],[-math.pi/2,0,0],[0,0,math.pi/2],[0,0,-math.pi/2],[1,1,1],[-1,-1,1]]
solutions=[]
for rot in starts:
 x=np.r_[fit['candidate'],rot]
 opt=least_squares(residual,x,bounds=([-.16,-.40,1.37,-3.14,-3.14,-3.14],[.22,-.03,1.65,3.14,3.14,3.14]),max_nfev=250)
 solutions.append((float(opt.cost),opt))
 print('START',rot,'cost',opt.cost,'nfev',opt.nfev,flush=True)
cost,best=min(solutions,key=lambda p:p[0])
out={'schema':'gravity.office.r15.one-rigid-hand-feasibility.v1','status':'UNRENDERED_CONSTRAINT_STUDY_NOT_PROMOTED','cost':cost,
 'target':best.x[:3].tolist(),'rotation_vector':best.x[3:].tolist(),'rotation_matrix':Rotation.from_rotvec(best.x[3:]).as_matrix().tolist(),
 'rows':residual(best.x,True),'render_calls':0,'runtime_changed':False,
 'limitations':['Existing closed neck-grip mesh may be infeasible for source lower-jaw grip; residuals are reported, not hidden.',
 'Sphere sampling does not prove zero edge/face penetration. Requires evaluated native surface and visibility review.',
 'Rigid orientation is fixed in protagonist body space; hero anatomical size remains its existing pose family size.']}
(P/'rigid_grip_surface_fit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
