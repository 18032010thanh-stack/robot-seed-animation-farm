from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
ROOT=Path('/workspace/scratch/0caf86e1af75');P=ROOT/'gravity_repo/gravity/data/office_309_354.json';d=json.loads(P.read_text());ks={k['frame']:k for k in d['camera_keys']}
exec((ROOT/'office_research/refit_source340_consistent.py').read_text().split('# Same rail center')[0])
guides={0:(309,[[1375,336],[1427,385],[1341,400],[1276,361]],[[996,36],[859,109]]),1:(330,[[837,330],[758,331],[729,302],[820,301]],[[700,102],[527,104]]),2:(340,[[1450,337],[1505,381],[1416,398],[1350,359]],[[1083,71],[954,140]])}
results={}
for level,(frame,full,near) in guides.items():
 k=ks[frame];cam=np.r_[k['position'],k['yaw'],k['pitch'],k['roll'],k['lens_mm']*1920/36];z=-4.5*level+(3.94 if level==2 else 3.7)-.0365
 full=np.array(full);near=np.array(near)
 def rect(p,y):
  x,cy,w,h,angle,pitch=p;c=np.cos(angle);s=np.sin(angle)
  pts=[]
  for xx,yy in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:pts.append([x+c*xx-s*yy,y+s*xx+c*yy,z])
  return np.array(pts)
 def fun(p,target):
  far=project(cam,rect(p,p[1]));previous=project(cam,rect(p,p[1]-p[5]));chosen=previous[np.argsort(previous[:,1])[-2:]]
  dist1=np.linalg.norm(chosen-near);dist2=np.linalg.norm(chosen-near[::-1]);n=near if dist1<dist2 else near[::-1]
  return np.r_[(far-target).ravel(),(chosen-n).ravel()]
 best=None
 for rev in [False,True]:
  for shift in range(4):
   target=np.roll(full[::-1] if rev else full,shift,axis=0)
   fit=least_squares(lambda p:fun(p,target),[3.0,5.,.7,1.5,0.,5.5],bounds=([.1,-1.,.2,.35,-.4,2.],[8.,16.,2.5,4.,.4,12.]),max_nfev=1000,x_scale='jac',loss='soft_l1',f_scale=2.)
   score=np.linalg.norm(fit.fun)
   if best is None or score<best[0]:best=(score,fit.x,target)
 score,p,target=best;xrow=[p[0],p[0]+6.8,p[0]+13.6]
 if level==1:
  goal=np.array([1400.5,311.1])
  f=least_squares(lambda x:project(cam,np.array([[float(x[0]),p[1],z]]))[0]-goal,[9.],bounds=([p[0]+2],[16]))
  xrow=[p[0],float(f.x[0]),float(f.x[0]+f.x[0]-p[0])]
 results[str(level)]={'source_frame':frame,'x_rows':list(map(float,xrow)),'first_y':float(p[1]-p[5]),'row_pitch':float(p[5]),'size':[float(p[2]),float(p[3])],'angle':float(p[4]),'fit_l2_px':float(score),'source_full_corners':full.tolist(),'source_near_visible_corners':near.tolist(),'full_projected':project(cam,rect(p,p[1])).tolist(),'near_projected':project(cam,rect(p,p[1]-p[5])).tolist()}
 print(level,results[str(level)],flush=True)
d['r14_fixtures']=results;P.write_text(json.dumps(d,indent=2)+'\n');(ROOT/'office_research/r14_fixture_fit.json').write_text(json.dumps(results,indent=2)+'\n')
