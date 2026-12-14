"""Bounded native-camera calibration from manually observed final-shot anchors.

This offline helper reads no images. It fits perspective camera values against
the explicit observations below. Native runtime uses camera_contract.json and
does not import NumPy/SciPy. Residuals remain evidence of approximation, never a
visual quality gate. No other part of the film is indexed by this helper.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
# Final composition observations in full-resolution source pixels; depth is an
# authored scene support in metres, not an inferred physical survey.
ANCHORS={
 'sun':(959,865,34.),'slab_left':(1007,843,36.),'slab_right':(1098,833,36.),
 'rim_left':(740,808,36.7),'rim_valley':(857,846,36.7),
 'window_a':(843,691,38.),'window_b':(914,703,38.),'window_c':(989,715,38.),
 'blue_window':(774,600,38.),'aircraft_light':(874,496,68.),
}
OBSERVATIONS={
 33894:{'sun':(1153,923),'slab_left':(1377,707),'slab_right':(1776,677),
        'rim_left':(137,650),'rim_valley':(687,810),'window_a':(638,546),
        'window_b':(983,586),'window_c':(1324,633),'blue_window':(310,110)},
 33915:{'sun':(1151,766),'slab_left':(1375,596),'slab_right':(1753,565),
        'rim_left':(178,509),'rim_valley':(711,670),'window_a':(638,224),
        'window_b':(959,265),'window_c':(1279,308)},
 33930:{'sun':(1103,704),'slab_left':(1255,596),'slab_right':(1521,576),
        'rim_left':(438,531),'rim_valley':(802,641),'window_a':(741,267),
        'window_b':(957,306),'window_c':(1174,327)},
 33945:{'sun':(1027,766),'slab_left':(1120,708),'slab_right':(1277,696),
        'rim_left':(620,667),'rim_valley':(846,730),'window_a':(807,475),
        'window_b':(937,494),'window_c':(1061,513),'blue_window':(683,308),
        'aircraft_light':(861,117)},
 33960:{'sun':(974,846),'slab_left':(1030,817),'slab_right':(1137,805),
        'rim_left':(709,777),'rim_valley':(857,822),'window_a':(830,643),
        'window_b':(922,655),'window_c':(1009,667),'blue_window':(758,540),
        'aircraft_light':(872,417)},
 33990:{k:(p[0],p[1]) for k,p in ANCHORS.items()},
 34014:{k:(p[0],p[1]) for k,p in ANCHORS.items()},
}

def basis(yaw,pitch,roll):
    right=np.array((math.cos(yaw),math.sin(yaw),0.))
    forward=np.array((-math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    up=np.cross(right,forward)
    return right*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-right*math.sin(roll),forward

def project(p,v):
    x,y,z,yaw,pitch,roll,lens=v;right,up,forward=basis(yaw,pitch,roll)
    q=p-np.array((x,y,z));depth=q@forward
    if depth<=.1:return np.array((100000.,100000.))
    focal=1920*lens/36
    return np.array((960+focal*(q@right)/depth,540-focal*(q@up)/depth))

def main():
    points={k:np.array(((p[0]-960)*p[2]/1600,p[2],(540-p[1])*p[2]/1600)) for k,p in ANCHORS.items()}
    keys=[];residuals={}
    for frame,observed in OBSERVATIONS.items():
        if frame>=33990:
            values=np.array((0.,0.,0.,0.,0.,0.,30.))
        else:
            # The geometry is fixed. Only a single physical perspective camera
            # moves; no projection warp or source-driven pixel resampling.
            guess=np.array((0.,28*(1-(frame-33894)/96),-2.,0.,-.12,.01,30.))
            def loss(v):
                result=[]
                for name,px in observed.items():result.extend(project(points[name],v)-px)
                result.extend((v[0]*2.,(v[6]-30.)*2.,v[3]*120.))
                return result
            fit=least_squares(loss,guess,bounds=([-6,-5,-25,-.25,-.75,-.15,20],[6,32,12,.25,.50,.15,42]),max_nfev=600)
            values=fit.x
        per={k:float(np.linalg.norm(project(points[k],values)-v)) for k,v in observed.items()}
        residuals[str(frame)]={'per_anchor_pixels':per,'maximum_pixels':max(per.values()),
                               'rms_pixels':math.sqrt(sum(v*v for v in per.values())/len(per))}
        keys.append(dict(frame=frame,position=values[:3].tolist(),yaw=float(values[3]),pitch=float(values[4]),
                         roll=float(values[5]),lens_mm=float(values[6])))
    out={'version':'CITY_PLAZA_V1_MANUAL_FINAL_SHOT_SUPPORT_1',
         'source_reference_sha256':REFERENCE_SHA256,'source_shot_id':'PART16_048',
         'frames_inclusive':[33894,34014],'scope':'ENVIRONMENT_DIAGNOSTIC_ONLY',
         'construction_camera':dict(frame=34014,position=[0.,0.,0.],yaw=0.,pitch=0.,roll=0.,lens_mm=30.),
         'authored_anchors':{k:list(p) for k,p in ANCHORS.items()},
         'manual_source_observations':{str(k):v for k,v in OBSERVATIONS.items()},
         'camera_keys':keys,'native_camera_fit':residuals,
         'open':['Manual anchor uncertainty and geometric camera fit require actual synchronized review.',
                 'Intermittent inset corners at33928–52 not yet authored.',
                 'Primary protagonist climb and final occlusion not implemented.',
                 'No broadcast shutdown, fountain or Daybreak scene is covered by this environment.']}
    (HERE/'camera_contract.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({f:{k:v for k,v in r.items() if k!='per_anchor_pixels'} for f,r in residuals.items()},indent=2))

if __name__=='__main__':main()
