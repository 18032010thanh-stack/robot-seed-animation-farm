"""One bounded camera / static planes / floor circle / same-proportion rig trial.
No Blender or renderer is imported. Inputs are manually annotated observations.
F8296 is excluded from optimization and evaluated only after the trial is frozen.
"""
from pathlib import Path
import json,math,hashlib,time,sys
from types import SimpleNamespace
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'chamber_downward_candidate'
TRACK=json.loads((OLD/'background_observation.json').read_text())
TRAIN=(8266,8280,8315);HELD=8296
# Reference observations; the ring is partially occluded and irregular. These
# are measurement intervals on one parametric circle hypothesis, not mesh data.
BASIN=np.array([(544,643),(590,613),(710,584),(920,566),(1150,572),(1320,603),(1409,647),(1347,683),(1178,711),(940,724),(710,702),(584,674)],float)
BASIN_HELD=np.array([(553,717),(598,683),(717,650),(936,635),(1157,644),(1330,683),(1421,729),(1352,763),(1176,789),(950,797),(715,776),(588,748)],float)
TRAY={8266:np.array([(220,1056),(352,1046),(335,1070),(245,1076)],float),
      8280:np.array([(232,1024),(363,1013),(346,1034),(256,1043)],float),
      8315:np.array([(279,457),(405,457),(394,468),(296,469)],float),
      8296:np.array([(284,512),(410,512),(397,525),(300,527)],float)}
SOURCE={8266:{'head':(1141,329,8),'shoulder_l':(831,708,18),'shoulder_r':(1308,754,18),'elbow_l':(735,924,16),'elbow_r':(1330,1005,18)},
8280:{'head':(1195,190,12),'shoulder_l':(890,580,18),'shoulder_r':(1355,640,18),'elbow_l':(845,836,18),'elbow_r':(1340,860,18),'wrist_l':(895,1060,15),'wrist_r':(1305,1040,18)},
8315:{'knee_l':(922,240,20),'knee_r':(1145,230,20),'ankle_l':(838,616,12),'ankle_r':(1092,616,12)},
8296:{'wrist_l':(843,135,14),'wrist_r':(1252,143,25),'knee_l':(930,365,20),'knee_r':(1213,359,20),'ankle_l':(845,702,12),'ankle_r':(1092,704,12)}}
NAMES=('pelvis','chest','head','shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r')
# Positions, Euler yaw/pitch/roll, common lens. Filmback is fixed to zero.
# World +Z up, actor front -Y. Cameras see mostly +Y.
SLICES={};seed=[];lower=[];upper=[]
def var(name,value,lo,hi):
 a=len(seed);seed.extend(np.asarray(value).ravel());lower.extend(np.broadcast_to(lo,np.shape(value)).ravel());upper.extend(np.broadcast_to(hi,np.shape(value)).ravel());SLICES[name]=(a,len(seed),np.shape(value))
def get(q,name):
 a,b,shape=SLICES[name];return np.array(q[a:b]).reshape(shape)
var('lens',[35.],[28.],[55.])
var('camera_positions',[(0,-3.5,2.),(0,-3.5,1.95),(-.009,-3.21,.96)],[-.6,-5.,.55],[.6,-2.2,2.8])
var('camera_angles',[(0,.07,0),(0,.075,0),(0,.21,0)],[-.20,-.25,-.035],[.20,.45,.035])
var('stance',[.45],[.32],[.60])
var('walls',[(.18,2.0),(-.40,2.0)],[-.9,.7],[.9,5.])
var('basin',[0,.04,.77],[-.4,-.4,.50],[.4,.5,1.2])
# One continuous anatomical state at early/mid keys. Final off-crop upper body
# is carried from the mid state by the pelvis translation, not separately fit.
pose0=np.array([(0,.0,.92),(.25,.24,1.52),(.38,.43,2.18),(-.26,.3,1.45),(.71,.3,1.36),(-.48,.2,.94),(.73,.25,.78),(-.11,.2,.62),(.66,.2,.42)])
pose1=np.array([(.03,.0,1.08),(.28,.25,1.69),(.52,.6,2.42),(-.17,.3,1.62),(.78,.3,1.51),(-.28,.2,1.1),(.73,.2,1.03),(-.13,.2,.60),(.70,.2,.53)])
var('poses',[pose0,pose1],[-1.5,-.9,.25],[1.6,1.8,3.3])
var('pelvis_final',[(0,-.1,1.63)],[-.30,-.50,1.35],[.30,.50,1.70])
var('knees_final',[(-.07,-.21,.81),(.28,-.21,.82)],[-.6,-.8,.3],[.8,.8,1.15])
P0=np.array(seed);LOW=np.array(lower);HIGH=np.array(upper)

def basis(angles):
 yaw,pitch,roll=angles
 F=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
 R=np.array([math.cos(yaw),-math.sin(yaw),0.]);U=np.cross(R,F)
 return np.column_stack((R*math.cos(roll)+U*math.sin(roll),U*math.cos(roll)-R*math.sin(roll),F))
def cam(q,index):return get(q,'camera_positions')[index],basis(get(q,'camera_angles')[index]),float(get(q,'lens')[0])*1920/36

def rays(px,camera):
 C,B,f=camera;px=np.atleast_2d(px);local=np.column_stack(((px[:,0]-960)/f,(540-px[:,1])/f,np.ones(len(px))))
 return local@B.T

def project(points,camera):
 C,B,f=camera;v=(np.atleast_2d(points)-C)@B;depth=np.maximum(v[:,2],.12)
 return np.column_stack((960+f*v[:,0]/depth,540-f*v[:,1]/depth)),v[:,2]

def hit_plane(px,camera,point,normal):
 C,B,f=camera;D=rays(px,camera);den=D@normal;den=np.where(np.abs(den)<.015,np.where(den<0,-.015,.015),den)
 t=np.dot(point-C,normal)/den
 return C+D*t[:,None],t

def wall_points(q):
 C,B,f=cam(q,0);out={};depths=[]
 for name,track in TRACK['tracks'].items():
  which=1 if name in ('pipe_band','right_wall_panel_joint','shelf_left') else 0
  angle,distance=get(q,'walls')[which];normal=np.array([math.sin(angle),-math.cos(angle),0.]);point=np.array([0,distance,0.])
  P,t=hit_plane([track['points'][0]['pixel']],cam(q,0),point,normal);out[name]=P[0];depths.append(t[0])
 return out,depths

def pose_dict(q,index):
 poses=get(q,'poses');p={n:poses[index][i].copy() for i,n in enumerate(NAMES)} if index<2 else {n:poses[1][i].copy() for i,n in enumerate(NAMES)}
 if index==2:
  delta=get(q,'pelvis_final')[0]-p['pelvis'];p={n:v+delta for n,v in p.items()}
 W=float(get(q,'stance')[0]);p['ankle_l']=np.array([-W/2,0.,.14]);p['ankle_r']=np.array([W/2,0.,.14]);p['hip_l']=p['pelvis']+[-.12,0,0];p['hip_r']=p['pelvis']+[.12,0,0]
 if index==2:p['knee_l'],p['knee_r']=get(q,'knees_final')
 return p

def circle_points(q):
 x,y,r=get(q,'basin');a=np.linspace(0,math.tau,96,endpoint=False)
 return np.column_stack((x+r*np.cos(a),y+r*np.sin(a),np.zeros(len(a))))

def ellipse_distance(observed,projected):
    # Actual closest distance to the projected circle's 96-edge polygon.
    # SVD-conic coefficients have an arbitrary sign; using their raw sign
    # in a finite-difference optimizer produced a false xtol stop. This
    # geometric residual is sign-independent, bounded even at the centre,
    # and never generates mesh geometry from reference contours.
    starts=projected;edges=np.roll(projected,-1,axis=0)-projected
    delta=observed[:,None,:]-starts[None,:,:]
    t=np.clip(np.sum(delta*edges[None,:,:],axis=2)/np.maximum(np.sum(edges*edges,axis=1)[None,:],1e-10),0,1)
    closest=starts[None,:,:]+t[:,:,None]*edges[None,:,:]
    distance=np.linalg.norm(observed[:,None,:]-closest,axis=2)
    return np.min(distance,axis=1)

def residual(q,detail=False):
 rr=[];groups={}
 def add(name,values):
  v=np.asarray(values).ravel();groups[name]=v.copy();rr.extend(v)
 wp,dep=wall_points(q)
 for index,frame in enumerate(TRAIN[1:],1):
  arr=[]
  for name,P in wp.items():
   found=next((x for x in TRACK['tracks'][name]['points'] if x['frame']==frame),None)
   if found:
    px,z=project([P],cam(q,index));arr.extend((px[0]-found['pixel'])/6.)
  add(f'wall_{frame}',arr)
 floor_pts,t=hit_plane(TRAY[8266],cam(q,0),np.array([0,0,.025]),np.array([0,0,1.]))
 for index,frame in enumerate(TRAIN[1:],1):
  px,z=project(floor_pts,cam(q,index));add(f'floor_tray_{frame}',(px-TRAY[frame])/7.)
 circle,z=project(circle_points(q),cam(q,2));add('full_basin_ellipse',ellipse_distance(BASIN,circle)/10.)
 for index,frame in enumerate(TRAIN):
  p=pose_dict(q,index)
  for n,(x,y,sigma) in SOURCE[frame].items():
   pp,z=project([p[n]],cam(q,index));add(f'actor_{frame}_{n}',(pp[0]-[x,y])/sigma)
  if index<2:
   camera=cam(q,index);head=p['head'];px,z=project([head],camera)
   r=camera[2]*.597/max(.2,z[0]);add(f'head_radius_{frame}',[(r-(281 if frame==8266 else 272))/9.])
   for side in ('l','r'):
    sh,el,wr=(p[n+'_'+side] for n in ('shoulder','elbow','wrist'))
    add(f'arm_lengths_{frame}_{side}',[(np.linalg.norm(el-sh)-.62)/.003,(np.linalg.norm(wr-el)-.49)/.003])
   # Same actor proportions; occluded pelvis/torso use anatomy, not image contours.
   add(f'torso_{frame}',[(np.linalg.norm(p['chest']-p['pelvis'])-.72)/.10,(np.linalg.norm(p['shoulder_r']-p['shoulder_l'])-.84)/.12])
   add(f'neck_{frame}',(p['head']-p['chest']-np.array([.15,.10,.68]))/.22)
   for side in ('l','r'):
    dist=np.linalg.norm(p['hip_'+side]-p['ankle_'+side]);add(f'leg_reach_{frame}_{side}',[max(0,dist-1.559)/.003])
  else:
   for side in ('l','r'):
    add(f'leg_lengths_{side}',[(np.linalg.norm(p['knee_'+side]-p['ankle_'+side])-.72)/.002,(np.linalg.norm(p['knee_'+side]-p['hip_'+side])-.84)/.002])
 # Smooth coherent physical camera: small initial move and no unrelated roll.
 positions=get(q,'camera_positions');angles=get(q,'camera_angles')
 add('initial_camera_motion',(positions[1]-positions[0])/.12)
 add('initial_camera_rotation',(angles[1]-angles[0])/.035)
 add('camera_roll',angles[:,2]/.018)
 add('camera_side_drift',(positions[:,0]-positions[0,0])/.25)
 add('camera_height_down',[max(0,positions[2,2]-positions[0,2])/.08])
 # Mild gauges only, not anatomy pixel fitting. No filmback parameter exists.
 add('camera_depth_prior',[(positions[0,1]+3.5)/1.2,(positions[2,1]+3.2)/1.2])
 add('basin_centred',[get(q,'basin')[0]/.18,get(q,'basin')[1]/.25])
 add('wall_depth_bounds',[max(0,.3-d)/.1 for d in dep])
 add('floor_depth_bounds',[max(0,.3-d)/.1 for d in t])
 # Upper body moves continuously from initial toward the mid pose; late is
 # carried by pelvis. Soft regularizer avoids a second invented torso pose.
 poses=get(q,'poses');add('pose_regularizer',(poses-np.array([pose0,pose1]))/np.array([.6,.8,.5]))
 return (np.array(rr),groups) if detail else np.array(rr)

start=time.perf_counter()
if '--replay-frozen' in sys.argv:
 prior=json.loads((HERE/'joint_trial_receipt.json').read_text()); frozen=P0.copy()
 for name,(a,b,shape) in SLICES.items():frozen[a:b]=np.asarray(prior['parameters'][name]).ravel()
 fit=SimpleNamespace(x=frozen,success=prior['solver']['success'],message=prior['solver']['message'],nfev=prior['solver']['nfev'],cost=prior['solver']['cost'])
else:
 fit=least_squares(residual,P0,bounds=(LOW,HIGH),max_nfev=140,ftol=2e-8,xtol=2e-8,gtol=2e-8,verbose=0)
q=fit.x;rr,groups=residual(q,True)
# Freeze before the held-out evaluation. Timing uses observed source event
# bounds only: camera settles at8302; body starts extending after8271.
def ease(t):t=max(0,min(1,t));return t*t*t*(t*(6*t-15)+10)
def camera_at(frame):
 if frame<=8272:i,j,t=0,0,0
 elif frame<=8280:i,j,t=0,1,ease((frame-8272)/8)
 elif frame<=8302:i,j,t=1,2,ease((frame-8280)/22)
 else:i,j,t=2,2,0
 C=(1-t)*get(q,'camera_positions')[i]+t*get(q,'camera_positions')[j]
 # Interpolate small unwrapped eulers; bound excludes singular orientations.
 A=(1-t)*get(q,'camera_angles')[i]+t*get(q,'camera_angles')[j]
 return C,basis(A),float(get(q,'lens')[0])*1920/36

def interpolate_pose(frame):
 if frame<=8271:a,b,t=0,0,0
 elif frame<=8280:a,b,t=0,1,ease((frame-8271)/9)
 else:a,b,t=1,2,ease((frame-8280)/24)
 pa,pb=pose_dict(q,a),pose_dict(q,b)
 out={n:(1-t)*pa[n]+t*pb[n] for n in pa if n in pb}
 # Interpolate articulated segment directions, then reconstruct with fixed
 # lengths. Independent elbow/wrist point lerps can shrink the chain.
 for side in ('l','r'):
  def direction(v):return v/max(np.linalg.norm(v),1e-10)
  upper=direction((1-t)*direction(pa['elbow_'+side]-pa['shoulder_'+side])+t*direction(pb['elbow_'+side]-pb['shoulder_'+side]))
  fore=direction((1-t)*direction(pa['wrist_'+side]-pa['elbow_'+side])+t*direction(pb['wrist_'+side]-pb['elbow_'+side]))
  out['elbow_'+side]=out['shoulder_'+side]+upper*.62
  out['wrist_'+side]=out['elbow_'+side]+fore*.49
 # Actual fixed chain IK, with final fitted knee as a stable anatomical pole.
 def ik(hip,ank,pole):
  v=ank-hip;dist=np.linalg.norm(v);D=v/max(dist,1e-8);use=np.clip(dist,.12001,1.55999)
  s=(.84*.84-.72*.72+use*use)/(2*use);h=np.sqrt(max(0,.84*.84-s*s));P=pole-hip;P-=D*np.dot(P,D);P/=max(np.linalg.norm(P),1e-8)
  return hip+D*s+P*h
 final=pose_dict(q,2)
 for side in ('l','r'):out['knee_'+side]=ik(out['hip_'+side],out['ankle_'+side],final['knee_'+side])
 return out

def collect(frame,camera,p):
 output={}
 for n,(x,y,sig) in SOURCE[frame].items():
  pp,z=project([p[n]],camera);output[n]={'source_pixel_estimated':[x,y],'uncertainty_px':sig,'projected':pp[0].tolist(),'error_px':float(np.linalg.norm(pp[0]-[x,y])),'normalized_error':float(np.linalg.norm(pp[0]-[x,y])/sig)}
 return output
wp,dep=wall_points(q);floor_pts,t=hit_plane(TRAY[8266],cam(q,0),np.array([0,0,.025]),np.array([0,0,1.]))
train_receipts=[]
for i,frame in enumerate(TRAIN):
 camera=cam(q,i);wall=[]
 for n,P in wp.items():
  found=next((z for z in TRACK['tracks'][n]['points'] if z['frame']==frame),None)
  if found:
   px,z=project([P],camera);wall.append({'name':n,'projected':px[0].tolist(),'source_pixel_estimated':found['pixel'],'error_px':float(np.linalg.norm(px[0]-found['pixel']))})
 traypx,z=project(floor_pts,camera)
 train_receipts.append({'frame':frame,'actor':collect(frame,camera,pose_dict(q,i)),'wall':wall,'tray_projected':traypx.tolist(),'tray_errors_px':np.linalg.norm(traypx-TRAY[frame],axis=1).tolist()})
heldcam=camera_at(HELD);heldpose=interpolate_pose(HELD);heldwall=[]
for n,P in wp.items():
 found=next((z for z in TRACK['tracks'][n]['points'] if z['frame']==HELD),None)
 if found:
  pp,z=project([P],heldcam);heldwall.append({'name':n,'projected':pp[0].tolist(),'source_pixel_estimated':found['pixel'],'error_px':float(np.linalg.norm(pp[0]-found['pixel']))})
traypx,z=project(floor_pts,heldcam);heldcircle,z=project(circle_points(q),heldcam)
held={'frame':HELD,'never_in_optimization':True,'actor':collect(HELD,heldcam,heldpose),'wall':heldwall,'tray_errors_px':np.linalg.norm(traypx-TRAY[HELD],axis=1).tolist(),'basin_circle_signed_errors_px':ellipse_distance(BASIN_HELD,heldcircle).tolist()}
actormax=max(v['normalized_error'] for row in train_receipts for v in row['actor'].values());wallmax=max(v['error_px'] for row in train_receipts for v in row['wall']);ell=np.array(groups['full_basin_ellipse'])*10
heldmax=max(v['normalized_error'] for v in held['actor'].values())
lengthmax=max(abs(v)*(.003 if name.startswith('arm_lengths') else .002) for name,vals in groups.items() if name.startswith(('arm_lengths','leg_lengths')) for v in vals)
acceptable=(actormax<=2. and wallmax<=18 and max(abs(ell))<=20 and heldmax<=2.5 and max(v['error_px'] for v in heldwall)<=25 and lengthmax<=.005)
bounds_hit=[{'index':i,'value':float(x),'lower':float(LOW[i]),'upper':float(HIGH[i])} for i,x in enumerate(q) if min(x-LOW[i],HIGH[i]-x)<1e-4]
result={'version':'downward_joint_trial_1','train_frames':list(TRAIN),'heldout_frame':HELD,'canonical_reference_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b','solver':{'single_bounded_trial':True,'numerical_harness_correction':'replaced sign-ambiguous SVD residual; same observations/bounds/hypothesis/seed; earlier numerical stop preserved separately','success':bool(fit.success),'message':fit.message,'nfev':fit.nfev,'max_nfev':140,'elapsed_seconds':(prior['solver']['elapsed_seconds'] if '--replay-frozen' in sys.argv else time.perf_counter()-start),'replay_seconds':(time.perf_counter()-start if '--replay-frozen' in sys.argv else None),'interpolation_pole':'exact fitted final knee; no arbitrary pole offset','path_correction':'body ends8304 instead of8315, articulated arm direction interpolation; no gauge/pose-key refit','cost':float(fit.cost),'bounds_hit':bounds_hit},'constraints':{'rig_bones':58,'head_radius_m':.57,'outer_head_fit_radius_m':.597,'upper_arm_m':.62,'forearm_m':.49,'thigh_m':.84,'shin_m':.72,'filmback_x_y':[0,0],'world_ankles_planted':True,'final_upper_body':'mid_body_plus_pelvis_translation','floor':'z0; basin true world circle hypothesis; tray top parallel atz.025','floor_lines':'tray edge correspondences constrain plane; decorative curved floor marks are not assumed an orthogonal rectangular grid'},'parameters':{name:get(q,name).tolist() for name in SLICES},'camera_states':[{'frame':fr,'angles_yaw_pitch_roll':get(q,'camera_angles')[i].tolist(),'position':cam(q,i)[0].tolist(),'right':cam(q,i)[1][:,0].tolist(),'up':cam(q,i)[1][:,1].tolist(),'forward':cam(q,i)[1][:,2].tolist(),'lens':float(get(q,'lens')[0]),'shift_x':0,'shift_y':0} for i,fr in enumerate(TRAIN)],'static_room_landmarks_world':{n:p.tolist() for n,p in wp.items()},'tray_world':floor_pts.tolist(),'train':train_receipts,'heldout':held,'gates':{'training_actor_max_normalized_error':actormax,'training_wall_max_error_px':wallmax,'training_circle_max_abs_error_px':float(max(abs(ell))),'heldout_actor_max_normalized_error':heldmax,'limb_length_max_error_m':lengthmax,'analytic_residuals_acceptable':bool(acceptable),'blender_build_authorized_by_this_receipt':bool(acceptable),'AssetReady':False},'status':'REVISED_ANALYTIC_CANDIDATE_REQUIRES_BUILD' if acceptable else 'REJECTED_COMBINED_ANALYTIC_RESIDUALS','limitations':['Basin circularity and tray plane are inferred, not original metric data.','Manual source marks carry uncertainty; postulated room depths are not recovered truth.','Source background may contain graphic deformation or depth behavior outside this plane/camera family.','No Blender build and no native render have been performed for this revision.']}
(HERE/'joint_trial_receipt.json').write_text(json.dumps(result,indent=2))
controls={'camera_states':result['camera_states'],'pose_states':[{'frame':fr,'targets_world':{n:v.tolist() for n,v in pose_dict(q,i).items()}} for i,fr in enumerate(TRAIN)],'room_planes':get(q,'walls').tolist(),'basin_circle':get(q,'basin').tolist(),'stance':float(get(q,'stance')[0]),'camera_hold_before':8272,'camera_hold_after':8302,'actor_hold_before':8271,'actor_hold_after':8304,'path_rule':'fixed-length articulated arm directions; source-observed body settle8303-8304','status':result['status'],'analytic_gate':result['gates'],'native_room_paint_mapping_status':'NOT_BOUND_UNTIL_ANALYTIC_GATE_PASSES','build_allowed':False,'runtime_reference_pixels':0}
(HERE/'joint_candidate_controls.json').write_text(json.dumps(controls,indent=2))
(HERE/'source_observations.json').write_text(json.dumps({'canonical_reference_sha256':result['canonical_reference_sha256'],'train_frames':list(TRAIN),'heldout_frame':HELD,'basin_8315':BASIN.tolist(),'basin_8296_heldout':BASIN_HELD.tolist(),'basin_uncertainty_px':10,'tray_corners':{f:v.tolist() for f,v in TRAY.items()},'tray_uncertainty_px':7,'actor':SOURCE,'floor_line_semantics':'No reliable rectangular grid observed; use tray edge directions and native decorative floor curves only as such.'},indent=2))
print(json.dumps({'status':result['status'],'solver':result['solver'],'gates':result['gates'],'lens':result['parameters']['lens'],'camera_positions':result['parameters']['camera_positions'],'stance':result['parameters']['stance'],'basin':result['parameters']['basin']},indent=2))
