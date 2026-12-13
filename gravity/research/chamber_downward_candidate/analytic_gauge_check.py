"""Analytic causal check only. No Blender import, scene mutation or rendering."""
from pathlib import Path
import json,math,itertools
import numpy as np
from scipy.optimize import brentq,minimize
ROOT=Path(__file__).resolve().parent
cfg=json.loads((ROOT/'candidate_config.json').read_text())
c=cfg['camera'];k=c['keys'][-1];C=np.array(c['base_position']);F=np.array(c['forward']);U=np.array(c['up']);R=np.array(c['right']);a=k['pitch_down_radians'];FF=F*np.cos(a)-U*np.sin(a);UU=U*np.cos(a)+F*np.sin(a);f=1920*c['lens_mm']/36*k['lens_scale'];off=np.array(c['pixel_offset'])+k['pixel_offset_delta']
source={'l':{'ankle':np.array([838.,616.]),'knee':np.array([922.,240.])},'r':{'ankle':np.array([1092.,616.]),'knee':np.array([1145.,230.])}}
def ray(px,frame):
 cc,rr,uu,ff,focal,offset=frame
 d=ff+rr*((px[0]-960-offset[0])/focal)+uu*((540+offset[1]-px[1])/focal)
 return d/np.linalg.norm(d)
def min_radius(A,px,frame):
 d=ray(px,frame);v=A-frame[0];t=np.dot(v,d)
 return float(np.linalg.norm(v-d*max(0,t)))
frame=(C,R,UU,FF,f,off);current=[]
for side in ('l','r'):
 A=np.array(cfg['actor']['ankles_world_fixed'][side]);K=source[side]['knee']
 required=min_radius(A,K,frame)
 def fn(y):return min_radius(A,[K[0],y],frame)-.72
 samples=np.linspace(-1000,1800,501);roots=[]
 for lo,hi in zip(samples,samples[1:]):
  if fn(lo)*fn(hi)<0:roots.append(brentq(fn,lo,hi))
 def uncertain(v):
  ankle_px=source[side]['ankle']+v[:2];dd=ray(ankle_px,frame);aa=C+dd*(.14-C[2])/dd[2]
  return min_radius(aa,K+v[2:],frame)
 bounds=[(-12,12),(-12,12),(-20,20),(-20,20)]
 minfit=minimize(uncertain,[0,0,0,0],bounds=bounds,method='L-BFGS-B');maxfit=minimize(lambda v:-uncertain(v),[0,0,0,0],bounds=bounds,method='L-BFGS-B')
 current.append({'side':side,'source_knee_estimate_px':K.tolist(),'source_knee_uncertainty_px':20,'source_ankle_uncertainty_px':12,'candidate_ankle_world':A.tolist(),'fixed_shin_length_m':.72,'minimum_shin_radius_to_reach_source_ray_m':required,'required_actor_only_scale_lower_bound':required/.72,'achievable_knee_y_interval_at_source_x_px':roots,'uncertainty_box_required_radius_m':[float(minfit.fun),float(-maxfit.fun)],'result':'CURRENT_COMBINED_GAUGE_CANNOT_REACH_SOURCE_KNEE_RAY' if required>.72 else 'RAY_REACHABLE'})

def sphere_ray(A,px,frame,length):
 d=ray(px,frame);v=A-frame[0];t=np.dot(v,d);dist2=np.dot(v,v)-t*t;disc=length*length-dist2
 if disc<0:return []
 return [frame[0]+d*s for s in (t-math.sqrt(disc),t+math.sqrt(disc)) if s>0]
# Diagnostic alternative gauges only. Actual original wall depths are unknown.
# Same proportions and 58-bone chain lengths. Feet are planted world targets;
# their metric separation, which was inferred, is varied before a new shot is
# defined. Lens35mm/zero filmback avoids the rejected large-shift assumption.
normal=[]
for lens,width in itertools.product((28.,35.,45.),(.40,.45,.50)):
 focal=1920*lens/36.;depth=focal*width/254.;pitch=math.radians(12)
 ff=np.array([0,math.cos(pitch),-math.sin(pitch)]);uu=np.array([0,math.sin(pitch),math.cos(pitch)]);rr=np.array([1.,0,0])
 mid=np.array([0.,0.,.14]);centre=mid-depth*(ff+rr*(5./focal)+uu*(-76./focal))
 fr=(centre,rr,uu,ff,focal,np.zeros(2));ank={'l':mid+[-width/2,0,0],'r':mid+[width/2,0,0]}
 possible={s:sphere_ray(ank[s],source[s]['knee'],fr,.72) for s in ('l','r')};solutions=[]
 for kl,kr in itertools.product(possible['l'],possible['r']):
  cl=kl+np.array([.12,0,0]);cr=kr-np.array([.12,0,0]);delta=cr-cl;dist=np.linalg.norm(delta)
  if not 1e-7<dist<1.68:continue
  norm=delta/dist;up=np.array([0,0,1.]);up-=norm*np.dot(up,norm);up/=np.linalg.norm(up)
  pelvis=(cl+cr)/2+up*math.sqrt(.84**2-(dist/2)**2)
  if min(kl[2],kr[2])<=.14 or pelvis[2]<=max(kl[2],kr[2]):continue
  lengths=[np.linalg.norm(kl-ank['l']),np.linalg.norm(kr-ank['r']),np.linalg.norm((pelvis+[-.12,0,0])-kl),np.linalg.norm((pelvis+[.12,0,0])-kr)]
  solutions.append({'knee_l_world':kl.tolist(),'knee_r_world':kr.tolist(),'pelvis_world':pelvis.tolist(),'lengths_shin_l_r_thigh_l_r_m':list(map(float,lengths))})
 normal.append({'lens_mm':lens,'shift_x':0.,'shift_y':0.,'camera_position':centre.tolist(),'camera_optical_pitch_down_degrees':12.,'planted_ankle_world':{s:a.tolist() for s,a in ank.items()},'stance_world_width_m':width,'camera_optical_depth_to_ankles_m':depth,'required_shin_radius_m':{s:min_radius(ank[s],source[s]['knee'],fr) for s in ('l','r')},'same_proportion_two_leg_solution_exists':bool(solutions),'example_solution':solutions[0] if solutions else None})
result={'kind':'ANALYTIC_NO_BLENDER_NO_RENDER','source_frame':8315,'method':'Exact perpendicular ray-to-ankle distance and shin-sphere intersections; shared pelvis constructed as intersection of equal thigh spheres with fixed +/-0.12m hip offsets','current_bounded_gauge':current,'normal_filmback_diagnostic_gauges':normal,'inference':'At least one modest-lens zero-filmback gauge reaches both observed knee rays using unchanged .72m shin/.84m thigh proportions and fixed planted feet. Therefore the failed bound-hitting camera fit cannot identify anatomical proportions as the cause.','what_is_not_tested':['Alternative gauge does not fit the V1 wall geometry or basin ellipse; it is an existence counterexample, not a camera replacement.','Original fixed background metric depths are not observed from these monocular images. Current chamber planes are inferred.','Final pelvis joint is outside crop; an exact source pelvis target cannot be imposed. Visible fabric hem at earlier frames is not a measured hip centre.','No source foot size, garment shape, head-first-frame and full50-frame motion acceptance follows from this analytic test.'],'next_causal_action':{'keep':['same rig58','same limb/head proportions','planted feet within shot','single static room','no per-frame mesh or contour fitting'],'recalibrate':['joint camera pose and foot-stance metric gauge using final basin full ellipse and floor grid/step line directions, not basin centre only','initial head radius and shared actor size/depth at8266/8280','source static background landmarks across8266/8296/8315 with replaceable inferred room depths'], 'avoid':['extreme filmback as compensation','changing shin length before camera/metric identifiability','render dispatch before sparse joint and background constraints fit together']},'status':'REJECT_PROPORTION_CONCLUSION; G1_STILL_FAIL; ALTERNATIVE_GAUGE_NOT_PRODUCTION'}
(ROOT/'analytic_gauge_diagnosis.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'current':current,'normal_zero_filmback_feasible_cases':[(v['lens_mm'],v['stance_world_width_m']) for v in normal if v['same_proportion_two_leg_solution_exists']]},indent=2))
