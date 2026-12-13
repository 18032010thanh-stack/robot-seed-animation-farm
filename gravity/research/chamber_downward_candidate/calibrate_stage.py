from pathlib import Path
import json, numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parent
C=np.array((0.,-10.,2.6));F=np.array((0.,10.,-1.8));F/=np.linalg.norm(F);R=np.array((1.,0.,0.));U=np.cross(R,F)*-1
# Camera up z+, front positive ray.
U=np.cross(R,F)
def ray(x,y):return F+R*((x-480)/1000)+U*((270-y)/1000)
def hit(x,y,p,n):
 d=ray(x,y);return C+d*np.dot(p-C,n)/np.dot(d,n)
corner=hit(527,306,np.zeros(3),np.array((0,0,1.)))
left=hit(-400,330,np.zeros(3),np.array((0,0,1.)))
n=np.cross(left-corner,np.array((0,0,1.)));n/=np.linalg.norm(n)
# Approximate semantic correspondence (not exact contour pixel fitting).
obs=[('window_upper_left',(346.5,108.5),(766,440),6),
 ('vault_far_right',(231,175),(421,651),18),
 ('tally_upper_left',(240,174),(450,633),14),
 ('tally_lower_left',(240,285),(431,952),14),
 ('tally_lower_right',(344,285),(781,960),18),
 ('floor_basin_center',(453,350),(988,1240),25)]
points=np.array([hit(*p, np.zeros(3) if k=='floor_basin_center' else corner,np.array((0,0,1.)) if k=='floor_basin_center' else n) for k,p,px,s in obs])
target=np.array([px for k,p,px,s in obs]);sigma=np.array([s for k,p,px,s in obs])
# Keep first camera elevation equal native, translate toward room; focal and shift.
# This is one bounded shared hypothesis, not a recovered camera.
def project(params,points):
 distance,lens,dx,dy=params
 cp=C+F*distance
 rel=points-cp;z=rel@F;f=1920*lens/36
 return np.column_stack((960+f*(rel@R)/z+dx,540-f*(rel@U)/z+dy))
def loss(params):return ((project(params,points)-target)/sigma[:,None]).ravel()
fit=least_squares(loss,[3.8,37.5,-30,150],bounds=([0,20,-600,-600],[6.5,90,600,600]),max_nfev=100)
params=fit.x;pred=project(params,points)
result={'camera_hypothesis':'Fixed perspective direction inherited from native room; one dolly/focal/shift baseline fitted jointly to rough room landmarks; temporal camera filmback follows independent static-background motion',
 'base_position':(C+F*params[0]).tolist(),'right':R.tolist(),'up':U.tolist(),'forward':F.tolist(),'lens_mm':float(params[1]),'pixel_offset':params[2:].tolist(),
 'reference_gauge':{'head_radius_m':.57,'native_room':True,'floor_z':0},'landmarks':[{'name':k,'native_design_pixel':p,'source_pixel_estimated':px,'uncertainty_px':s,'world':world.tolist(),'projected':pr.tolist(),'error_px':float(np.linalg.norm(pr-px))} for (k,p,px,s),world,pr in zip(obs,points,pred)],
 'rms_pixel_error':float(np.sqrt(np.mean((pred-target)**2))), 'fit_status':'BOUNDED_CANDIDATE_NOT_VISUALLY_APPROVED','max_nfev':100,'actual_nfev':fit.nfev}
(ROOT/'camera_fit.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
# Fit one smooth angular-camera family to tracked static background. The source
# landmarks are observation rays, not room geometry or render inputs.
track=json.loads((ROOT/'background_observation.json').read_text())
cp=np.array(result['base_position']);lens0=result['lens_mm'];offs0=np.array(result['pixel_offset']);f0=1920*lens0/36
src={name:np.array(v['points'][0]['pixel']) for name,v in track['tracks'].items()}
rayobs={name:F+R*((p[0]-960-offs0[0])/f0)+U*((540+offs0[1]-p[1])/f0) for name,p in src.items()}
keys=[]
for frame in (8266,8272,8280,8290,8296,8302,8315):
 vals={n:next((p for p in t['points'] if p['frame']==frame),None) for n,t in track['tracks'].items()}
 vals={n:q for n,q in vals.items() if q is not None and q['patch_ncc']>.65}
 dirs=np.array([rayobs[n] for n in vals]);obs=np.array([v['pixel'] for v in vals.values()])
 def pathproject(p):
  angle,lscale,xshift,yshift=p
  ff=F*np.cos(angle)-U*np.sin(angle);uu=U*np.cos(angle)+F*np.sin(angle)
  zz=dirs@ff
  return np.column_stack((960+f0*lscale*(dirs@R)/zz+offs0[0]+xshift,540-f0*lscale*(dirs@uu)/zz+offs0[1]+yshift))
 def pathres(p):return np.r_[(pathproject(p)-obs).ravel()/3, p[2]/25,p[3]/35,(p[1]-1)/.06]
 fitted=least_squares(pathres,[max(0,frame-8272)*.009,1.,0.,0.],bounds=([-.1,.8,-150,-150],[.7,1.2,150,150]),max_nfev=100)
 pr=pathproject(fitted.x);err=np.linalg.norm(pr-obs,axis=1)
 keys.append({'frame':frame,'pitch_down_radians':float(fitted.x[0]),'lens_scale':float(fitted.x[1]),'pixel_offset_delta':fitted.x[2:].tolist(),'rms_static_landmark_error_px':float(np.sqrt(np.mean(err**2))),'max_static_landmark_error_px':float(max(err)),'observed_landmark_count':len(vals),'names':list(vals)})
result['camera_keys']=keys
result['temporal_status']='Same fixed camera centre; shared pitch/lens/filmback controls; inferred mechanism reproduces tracked static landmark movement; no room or actor is animated by this fit'
(ROOT/'camera_fit.json').write_text(json.dumps(result,indent=2))
for k in keys:print('CAMERA_KEY',k)
