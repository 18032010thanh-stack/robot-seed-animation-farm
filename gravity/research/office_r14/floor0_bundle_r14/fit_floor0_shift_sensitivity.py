from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
ROOT=Path('/workspace/scratch/0caf86e1af75');OUT=ROOT/'office_research/floor0_bundle_r14'
base=(OUT/'fit_floor0_bundle.py').read_text();exec(base.split('# Manually inspected')[0]);frames=[309,316,321]
old=json.loads((OUT/'candidate_floor0_bundle_r14.json').read_text());p0=np.r_[old['parameters'],0.,0.,0.,0.]
lo=np.r_[[1.,-20.,.6,.25,-.1,-.12]*3,700,1.,.3,4.,.35,.30,3.,-6.,2.,1.05,1.3,.65,1.2,-4.,.4,.8,-250,-250,-250,-250]
hi=np.r_[[15.,5.,3.5,1.25,.5,.12]*3,2200,3.8,3.5,22.,1.6,1.8,9.,6.,12.,2.,4.5,1.25,6.,8.,1.7,2.2,250,250,250,250]
exec(base[base.index('def setup'):base.index('def fun')])
def shifts(p,f):return np.zeros(2) if f==309 else p[34:36] if f==316 else p[36:38]
text=base[base.index('def fun'):base.index('best=None')]
text=text.replace('project(cam,w)-np.array','project(cam,w)+shifts(p,frame)-np.array').replace(' return np.array(arr)',' arr.extend(p[34:38]/150)\n return np.array(arr)')
exec(text)
fit=least_squares(fun,p0,bounds=(lo,hi),loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=5000);p=fit.x
out={'version':'floor0_camera_shift_sensitivity_r14','status':'research only: test optical-center/crop shifts against shared-window residuals','parameters':p.tolist(),'principal_point_offsets_by_frame':{str(f):shifts(p,f).tolist() for f in frames},'score':float(np.linalg.norm(fit.fun)),'fixed_focal_score':old['score'],'native_render_invoked':False,'production_adopted':False,'views':[]}
for f in frames:
 cam,g=setup(p,f);pro={n:(project(cam,w)+shifts(p,f)).tolist() for n,w in g.items()};err={n:np.linalg.norm(np.array(pro[n])-np.array(source[f][n]),axis=1).tolist() for n in g}
 out['views'].append({'frame':f,'camera':cam.tolist(),'principal_point_offset':shifts(p,f).tolist(),'source':source[f],'world':{n:w.tolist() for n,w in g.items()},'projected':pro,'errors_px':err});print(f,err,flush=True)
(OUT/'candidate_floor0_shift_sensitivity_r14.json').write_text(json.dumps(out,indent=2)+'\n')
print('score',out['score'],'fixed',old['score'],'shifts',out['principal_point_offsets_by_frame'],flush=True)
