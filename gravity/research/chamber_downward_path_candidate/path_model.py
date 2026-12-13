"""Private fixed-camera, articulated multi-key PART05_001 path.

No Blender or source image input. Controls are pelvis plus articulated angles,
not independent per-frame vertices or screen contours. Runtime uses only this
module, NumPy, frozen camera JSON and the frozen fitted controls JSON.
"""
from pathlib import Path
import json, math
import numpy as np
HERE=Path(__file__).resolve().parent
FROZEN=json.loads((HERE/'frozen_camera_joint_candidate_controls.json').read_text())
FIRST,LAST=8266,8315
KEYS=np.array([8266,8275,8280,8286,8290,8296,8304],int)
# Rest actor clavicle/neck lengths recovered from the already-existing native
# build receipt actor_build_targets; no new build or modified bone dimensions.
CLAVICLE=.4419855693405228
NECK=.7173615175858473
UPPER,FORE,THIGH,SHIN=.62,.49,.84,.72
DIM=26
NAMES=['pelvis_x','pelvis_y','pelvis_z','torso_slope_x','torso_slope_y','torso_span',
       'shoulder_yaw','shoulder_roll','neck_slope_x','neck_slope_y',
       'upper_l_x','upper_l_y','fore_l_x','fore_l_y','upper_r_x','upper_r_y','fore_r_x','fore_r_y',
       'knee_pole_l_angle','knee_pole_r_angle','hand_l_x','hand_l_y','hand_r_x','hand_r_y','hand_l_roll','hand_r_roll']

def unit(x):
 x=np.asarray(x,float);return x/max(1.e-12,float(np.linalg.norm(x)))
def ease(t):
 t=np.clip(t,0.,1.);return t**3*(t*(6*t-15)+10)
def camera(frame):
 keys=FROZEN['camera_states']
 if frame<=8272:i,j,t=0,0,0.
 elif frame<=8280:i,j,t=0,1,ease((frame-8272)/8)
 elif frame<=8302:i,j,t=1,2,ease((frame-8280)/22)
 else:i,j,t=2,2,0.
 A,B=keys[i],keys[j];C=(1-t)*np.array(A['position'])+t*np.array(B['position'])
 yaw,pitch,roll=(1-t)*np.array(A['angles_yaw_pitch_roll'])+t*np.array(B['angles_yaw_pitch_roll'])
 F=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)])
 R=np.array([math.cos(yaw),-math.sin(yaw),0.]);U=np.cross(R,F)
 basis=np.column_stack((R*math.cos(roll)+U*math.sin(roll),U*math.cos(roll)-R*math.sin(roll),F))
 return C,basis,A['lens']*1920/36

def project(points,frame):
 C,B,f=camera(frame);v=(np.atleast_2d(points)-C)@B
 return np.column_stack((960+f*v[:,0]/v[:,2],540-f*v[:,1]/v[:,2]))

def hand_basis(direction,roll):
 y=unit(direction);x=unit(np.array([1.,0,0])-y*y[0]);z=unit(np.cross(x,y))
 return np.column_stack((x*math.cos(roll)+z*math.sin(roll),y,z*math.cos(roll)-x*math.sin(roll)))

def hand_points(wrist,direction,roll,side):
 B=hand_basis(direction,roll);curl=.18
 out={'palm':wrist+B@np.array([0.,.105*.62,0.]),'knuckles':wrist+B@np.array([0.,.100,0.])}
 point=np.array([-.024,.100,0.])
 for length,angle in zip((.096,.0648,.0432),(1.18*curl,2.12*curl,2.90*curl)):
  point+=np.array([math.sin(-.045)*math.cos(angle),math.cos(-.045)*math.cos(angle),math.sin(angle)])*length
 out['middle_tip']=wrist+B@point
 return out,B

def leg(hip,ankle,angle):
 delta=ankle-hip;distance=float(np.linalg.norm(delta));d=unit(delta)
 use=np.clip(distance,abs(THIGH-SHIN)+1.e-7,THIGH+SHIN-1.e-7)
 along=(THIGH**2-SHIN**2+use**2)/(2*use);height=math.sqrt(max(0.,THIGH**2-along**2))
 preferred=np.array([math.cos(angle),math.sin(angle),0.]);bend=unit(preferred-d*np.dot(preferred,d))
 return hip+d*along+bend*height,max(0.,distance-use)

def pose(q):
 q=np.asarray(q,float);pelvis=q[:3];chest=pelvis+unit([q[3],q[4],1.])*q[5]
 axis=np.array([math.cos(q[6])*math.cos(q[7]),math.sin(q[6])*math.cos(q[7]),math.sin(q[7])])
 neck=chest+np.array([.06,0,.08]);head=neck+unit([q[8],q[9],1.])*NECK
 out={'pelvis':pelvis,'chest':chest,'neck':neck,'head':head};errors={}
 for side,sign,aidx,hidx,ridx,pidx in [('l',-1.,10,20,24,18),('r',1.,14,22,25,19)]:
  shoulder=chest+axis*CLAVICLE*sign
  upper=unit([q[aidx],q[aidx+1],-1.]);fore=unit([q[aidx+2],q[aidx+3],-1.])
  elbow=shoulder+UPPER*upper;wrist=elbow+FORE*fore
  hip=pelvis+np.array([sign*.12,0,0]);ankle=np.array([sign*FROZEN['stance']/2,0,.14]);knee,err=leg(hip,ankle,q[pidx])
  hd=unit([q[hidx],q[hidx+1],-1.]);hp,B=hand_points(wrist,hd,q[ridx],side)
  out.update({f'{name}_{side}':p for name,p in [('shoulder',shoulder),('elbow',elbow),('wrist',wrist),('hip',hip),('knee',knee),('ankle',ankle),*hp.items()]})
  out['hand_direction_'+side]=hd;out['hand_basis_'+side]=B
  errors['leg_reach_'+side]=err
 errors['spine_reach']=max(0.,q[5]-(.45+.47))
 return out,errors

def _pchip_slopes(x,y):
 h=np.diff(x);d=np.diff(y,axis=0)/h[:,None];m=np.zeros_like(y)
 for i in range(1,len(x)-1):
  same=d[i-1]*d[i]>0;w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
  m[i,same]=(w1+w2)/(w1/d[i-1,same]+w2/d[i,same])
 for idx,di,dj,hi,hj in ((0,d[0],d[1],h[0],h[1]),(-1,d[-1],d[-2],h[-1],h[-2])):
  v=((2*hi+hj)*di-hi*dj)/(hi+hj);v=np.where(v*di<=0,0,v);v=np.where((di*dj<0)&(abs(v)>abs(3*di)),3*di,v);m[idx]=v
 # Authored hold at both ends joins with zero velocity.
 m[0]=0.;m[-1]=0.
 return m

def control_at(frame,controls):
 frame=float(frame)
 # Source is held initially, before the first body onset. The duplicated
 # first pose is represented by time8271, not a new independently fit key.
 x=KEYS.astype(float).copy();x[0]=8271
 if frame<=x[0]:return np.array(controls[0])
 if frame>=x[-1]:return np.array(controls[-1])
 m=_pchip_slopes(x,np.asarray(controls));i=int(np.searchsorted(x,frame)-1);h=x[i+1]-x[i];t=(frame-x[i])/h
 return ((2*t**3-3*t**2+1)*controls[i]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*controls[i+1]+(t**3-t**2)*h*m[i+1])

def state(frame,controls):
 if isinstance(frame,bool) or not FIRST<=frame<=LAST:raise ValueError('Private scope F8266--8315 only')
 return pose(control_at(frame,controls))
