"""Source-landmark study with native fixed-length IK. No raster render.

The landmarks below are manually observed skeletal estimates in the exact
source PNG, not pixel-extracted contours and not approval evidence. Native
geometry and the real GitHub frames must validate the candidate.
"""
from pathlib import Path
import json, math
import numpy as np
from scipy.optimize import least_squares

P=Path(__file__).resolve().parent
baseline=json.loads((P/'r13_native_baseline_geometry.json').read_text())
observed={316:{'pelvis':[891,699],'kL':[912,742],'kR':[929,740],'aL':[901,792],'aR':[923,787]},
          330:{'pelvis':[557,454],'kL':[591,479],'kR':[596,478],'aL':[579,509],'aR':[586,507]},
          350:{'pelvis':[786,430],'kL':[805,469],'kR':[824,469],'aL':[792,528],'aR':[810,529]}}
def rz(a):return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def rx(a):return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def warp(p,dp,dh):
    p=np.array(p,dtype=float);z=p[2]
    p[2]+=dp*max(0,min(1,(z-.4)/.8,(2.08-z)/.88))
    p[1]+=dh*max(0,min(1,(z-1.2)/.88))
    return p
def solve(start,end,la,lb,pole):
    v=end-start;d=np.linalg.norm(v);v/=d;u=np.clip(d,abs(la-lb)+1e-5,la+lb-1e-5)
    end=start+v*u;x=(la*la-lb*lb+u*u)/(2*u);h=math.sqrt(max(0,la*la-x*x))
    bend=pole-start-v*np.dot(pole-start,v);bend/=np.linalg.norm(bend)
    return start+v*x+bend*h,end,abs(d-u)
def project(p,camera,focal):
    c=np.linalg.inv(camera)@np.r_[p,1];return np.array([960+c[0]/-c[2]*focal,540-c[1]/-c[2]*focal])
def evaluate(x):
    dp,dh,side,back=x[:4];rows={}
    for idx,f in enumerate(observed):
        frame=baseline['frames'][str(f)];cam=np.array(frame['camera']);head=np.array(frame['head']);scale=frame['scale'][0]*x[16+idx]
        yaw=math.pi/2+frame['camera_rotation'][2]+(back if f==330 else side)
        rotation=rz(yaw)@rx(x[13+idx]);rest=baseline['rest'];newhead=warp(rest['head']['head'],dp,dh)
        origin=head-rotation@newhead*scale;focal=1920*frame['lens']/frame['sensor_width']
        def px(p):return project(origin+rotation@p*scale,cam,focal)
        ankle_y,ankle_z=x[4+idx*2:6+idx*2]
        row={'pelvis':px(warp(rest['pelvis']['head'],dp,dh)),'yaw':yaw,'legs':{}}
        for s in ('L','R'):
            h=warp(rest['thigh.'+s]['head'],dp,dh);k=warp(rest['shin.'+s]['head'],dp,dh);a=warp(rest['foot.'+s]['head'],dp,dh)
            sign=-1 if s=='L' else 1
            goal=a.copy();goal[1]=ankle_y;goal[2]=ankle_z+sign*x[19+idx]
            pole_angle=x[10+idx]+sign*x[22+idx]
            knee,ankle,error=solve(h,goal,np.linalg.norm(k-h),np.linalg.norm(a-k),h+np.array([math.sin(pole_angle),-math.cos(pole_angle),0]))
            row['k'+s]=px(knee);row['a'+s]=px(ankle)
            row['legs'][s]={'hip':h.tolist(),'knee':knee.tolist(),'ankle':ankle.tolist(),'error':error}
        rows[f]=row
    return rows
def residual(x):
    rows=evaluate(x);out=[]
    for f,measure in observed.items():
        for key,p in measure.items():out.extend((rows[f][key]-p)/(4 if key.endswith('R') else 2.5))
    # Sparse pose controls, one shared anatomy and one yaw per source view.
    out.extend([(x[0]-.10)/.15,(x[1]+.10)/.18,(x[2]+.30)/.3,(x[3]+.15)/.3])
    out.extend(x[10:13]/1.2)
    out.extend(x[13:16]/.25)
    out.extend((x[16:19]-np.array([1,1.14,1]))/.04)
    out.extend(x[19:22]/.10)
    out.extend(x[22:25]/.60)
    return out
initial=np.array([.12,-.18,-.35,-.1,.0,.49,-.13,.38,.02,.63,-.8,-.8,-.8,0,0,0,1,1.14,1,0,0,0,0,0,0])
lower=[0,-.35,-.75,-.6,-.4,.25,-.4,.20,-.4,.30,-1.8,-1.8,-1.8,-.4,-.4,-.4,.94,1.07,.94,-.12,-.12,-.12,-.6,-.6,-.6]
upper=[.26,.08,.15,.3,.3,.7,.3,.65,.3,.80,1.8,1.8,1.8,.4,.4,.4,1.06,1.23,1.06,.12,.12,.12,.6,.6,.6]
fit=least_squares(residual,initial,bounds=(lower,upper),max_nfev=500,xtol=1e-12,ftol=1e-12,gtol=1e-12)
rows=evaluate(fit.x)
for f,row in rows.items():
    for k,v in list(row.items()):
        if isinstance(v,np.ndarray):row[k]=v.tolist()
out={'version':'office_r14_pose_design_study/1','render_calls':0,'approved':False,
     'manual_source_landmarks_px':observed,'landmark_uncertainty_px':{'near':2.5,'far_or_occluded':4},
     'parameters':dict(zip(['pelvis_raise_m','upper_body_forward_offset_m','side_relative_yaw_rad','corridor_relative_yaw_rad','first_ankle_y','first_ankle_z','corridor_ankle_y','corridor_ankle_z','lower_ankle_y','lower_ankle_z','first_knee_pole_angle_rad','corridor_knee_pole_angle_rad','lower_knee_pole_angle_rad','first_forward_lean_rad','corridor_forward_lean_rad','lower_forward_lean_rad','first_hero_illustration_scale','corridor_hero_illustration_scale','lower_hero_illustration_scale','first_leg_height_stagger_m','corridor_leg_height_stagger_m','lower_leg_height_stagger_m','first_knee_pole_stagger_rad','corridor_knee_pole_stagger_rad','lower_knee_pole_stagger_rad'],fit.x.tolist())),
     'projected_candidate':rows,'normalized_rms':float(np.sqrt(np.mean(np.square(residual(fit.x))))),
     'method':'One shared rest-proportion warp, constant per-shot camera-relative body yaw and one paired ankle target per source pose family. Fixed bone lengths after rest design. No per-vertex fitting.'}
(P/'pose_design_fit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
