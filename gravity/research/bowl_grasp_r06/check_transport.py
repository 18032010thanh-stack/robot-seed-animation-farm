"""Bounded algebra check of the frame convention, not a source motion test."""
from pathlib import Path
import json,hashlib
import numpy as np
from transport import continuous_frames,axis_rotation,unit
from fk import GraspFK
ROOT=Path(__file__).resolve().parent

theta=np.linspace(0,.35,41)
axes=np.array([unit([.2*np.sin(t),.25*np.cos(t),1.]) for t in theta])
base,_=continuous_frames(axes,[1,0,0])
requested=np.linspace(np.deg2rad(170),np.deg2rad(230),41)
desired=np.array([R[:,0]*np.cos(a)+R[:,2]*np.sin(a) for R,a in zip(base,requested)])
frames,roll=continuous_frames(axes,[1,0,0],desired)
complete=np.array([axis_rotation(R[:,1],-a)@R for R,a in zip(frames,roll)])
alignment=max(float(np.linalg.norm(R[:,0]-want)) for R,want in zip(complete,desired))
step_angles=[float(np.rad2deg(np.arccos(np.clip((np.trace(b@a.T)-1)/2,-1,1)))) for a,b in zip(complete,complete[1:])]
f=GraspFK();matrices,info=f.pose(f.initial()[0]);length_errors=[];rotation_errors=[]
for i,name in enumerate(f.names):
    if not name.startswith(('finger','thumb.')):continue
    R=matrices[i,:3,:3];rotation_errors.append(float(np.max(abs(R.T@R-np.eye(3)))))
    parent=f.parent[name];j=f.index[parent]
    length_errors.append(abs(float(np.linalg.norm(matrices[i,:3,3]-matrices[j,:3,3]))-float(np.linalg.norm(f.head[i]-f.head[j]))))
out={'schema':'gravity-native-grasp-frame-convention/1','status':'PASS_SYNTHETIC_ALGEBRA_ONLY',
    'scope':'Synthetic 41-sample continuous axes with desired wrist roll crossing 180 degrees. Not Gravity source frames, not an animated grasp validation.',
    'roll_convention':'atan2(target dot Z,target dot X), applied with NEGATIVE right-hand rotation around Y',
    'requested_roll_degrees':np.rad2deg(requested).tolist(),'unwrapped_roll_degrees':np.rad2deg(roll).tolist(),
    'max_transverse_alignment_error':alignment,'max_complete_frame_step_degrees':max(step_angles),
    'max_joint_head_distance_rest_error_m':max(length_errors),'max_finger_thumb_rotation_orthonormal_error':max(rotation_errors),
    'files':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['fk.py','transport.py']}}
assert alignment<1e-8 and max(step_angles)<3 and max(length_errors)<1e-6
(ROOT/'transport_algebra_check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if isinstance(v,(str,float))},indent=2))
