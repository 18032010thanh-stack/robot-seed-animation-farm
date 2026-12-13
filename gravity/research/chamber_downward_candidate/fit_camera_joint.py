"""One bounded static-room + fixed-floor camera gauge solve. Read-only evidence."""
from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parent
old=json.loads((ROOT/'camera_preliminary_rejected.json').read_text());tracking=json.loads((ROOT/'background_observation.json').read_text())
C0=np.array((0.,-10.,2.6));F=np.array(old['forward']);U=np.array(old['up']);R=np.array(old['right'])
points=np.array([q['world'] for q in old['landmarks'][:-1]]);target=np.array([q['source_pixel_estimated'] for q in old['landmarks'][:-1]]);sigma=np.array([q['uncertainty_px'] for q in old['landmarks'][:-1]])
endtracks={n:next((p for p in t['points'] if p['frame']==8302),None) for n,t in tracking['tracks'].items()};endtracks={n:q for n,q in endtracks.items() if q is not None}
start=np.array([tracking['tracks'][n]['points'][0]['pixel'] for n in endtracks]);end=np.array([q['pixel'] for q in endtracks.values()])
basin=np.array(old['landmarks'][-1]['world']);basin_target=np.array([991.,648.])
def camera(p):return C0+F*p[1]+R*p[0],1920*p[2]/36,np.array(p[3:5])
def project(pts,p,late=False):
 C,f,off=camera(p);ff,uu=F,U
 if late:
  a=p[5];ff=F*np.cos(a)-U*np.sin(a);uu=U*np.cos(a)+F*np.sin(a);f*=p[6];off=off+p[7:9]
 rel=np.atleast_2d(pts)-C;z=rel@ff
 return np.column_stack((960+off[0]+f*(rel@R)/z,540+off[1]-f*(rel@uu)/z))
def rotationpath(src,p,path):
 C,f,off=camera(p);dirs=F+np.outer((src[:,0]-960-off[0])/f,R)+np.outer((540+off[1]-src[:,1])/f,U)
 a,scale,dx,dy=path;ff=F*np.cos(a)-U*np.sin(a);uu=U*np.cos(a)+F*np.sin(a);z=dirs@ff
 return np.column_stack((960+off[0]+dx+f*scale*(dirs@R)/z,540+off[1]+dy-f*scale*(dirs@uu)/z))
def residual(p):
 return np.r_[((project(points,p)-target)/sigma[:,None]).ravel(),((rotationpath(start,p,p[5:9])-end)/5).ravel(),(project(basin,p,True)[0]-basin_target)/8,p[7]/100,p[8]/200,(p[6]-1)/.12]
seed=[-.8,5.8,31,100,350,.30,1.,50,-100]
bounds=([-2,0,20,-600,-600,0,.8,-200,-400],[2,7.5,90,600,600,.7,1.2,200,400])
fit=least_squares(residual,seed,bounds=bounds,max_nfev=140)
p=fit.x;C,f,off=camera(p)
keys=[]
for frame in (8266,8272,8280,8290,8296,8302):
 vals={n:next((pt for pt in t['points'] if pt['frame']==frame),None) for n,t in tracking['tracks'].items()};vals={n:q for n,q in vals.items() if q is not None}
 s=np.array([tracking['tracks'][n]['points'][0]['pixel'] for n in vals]);e=np.array([q['pixel'] for q in vals.values()])
 if frame==8266:pp=np.array([0,1,0,0.])
 elif frame==8302:pp=p[5:9]
 else:
  def rr(v):return np.r_[(rotationpath(s,p,v)-e).ravel()/5,v[2]/100,v[3]/200,(v[1]-1)/.12]
  tt=(frame-8266)/36
  pp=least_squares(rr,p[5:9]*np.array([tt,1,tt,tt]),bounds=([-.1,.8,-200,-400],[.7,1.2,200,400]),max_nfev=80).x
 err=np.linalg.norm(rotationpath(s,p,pp)-e,axis=1)
 keys.append(dict(frame=frame,pitch_down_radians=float(pp[0]),lens_scale=float(pp[1]),pixel_offset_delta=pp[2:].tolist(),rms_static_landmark_error_px=float(np.sqrt(np.mean(err**2))),max_static_landmark_error_px=float(max(err)),observed_landmark_count=len(vals)))
keys.append(dict(keys[-1],frame=8315,hold_from=8302))
new={k:old[k] for k in ('reference_gauge','fit_status')}
new.update(base_position=C.tolist(),right=R.tolist(),up=U.tolist(),forward=F.tolist(),lens_mm=float(p[2]),pixel_offset=off.tolist(),camera_keys=keys,max_nfev=140,actual_nfev=fit.nfev,solver_success=bool(fit.success),camera_hypothesis='One fixed 3D camera centre and room; downward perspective pitch with small focal/filmback controls; final floor centre constrained with initial native wall landmarks',limitations=['Nonunique metric/depth/lens gauge.','Source points are approximate manual semantic landmarks; floor z and native plane geometry are inherited hypotheses.','Held camera from8302 based dense source evidence; exact end-key fitted parameters do not drift when a tracked feature leaves crop.','Residuals of native art and perspective mapping remain; not visual approval.'])
new['landmarks']=[]
for q,pr in zip(old['landmarks'][:-1],project(points,p)):
 q=dict(q);q['projected']=pr.tolist();q['error_px']=float(np.linalg.norm(pr-q['source_pixel_estimated']));new['landmarks'].append(q)
new['final_basin']={'frame':8315,'native_design_pixel':[453,350],'world':basin.tolist(),'source_pixel_estimated':basin_target.tolist(),'uncertainty_px':12,'projected':project(basin,p,True)[0].tolist(),'error_px':float(np.linalg.norm(project(basin,p,True)[0]-basin_target))}
new['initial_room_rms_coordinate_error_px']=float(np.sqrt(np.mean((project(points,p)-target)**2)))
(ROOT/'camera_fit.json').write_text(json.dumps(new,indent=2))
print(json.dumps({k:new[k] for k in ['base_position','lens_mm','pixel_offset','initial_room_rms_coordinate_error_px','final_basin','actual_nfev','camera_keys']},indent=2))
