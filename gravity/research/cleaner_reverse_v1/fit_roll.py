"""One bounded reverse-camera correction: add the omitted optical-axis roll.

Static corridor/aperture/warm-window geometry and all forward keys stay frozen.
Manual sparse guides are construction constraints, not an image likeness gate.
"""
from pathlib import Path
import json
import math
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
BASE=json.loads((HERE.parent/'cleaner_corridor_v1/camera_fit.json').read_text())
W=BASE['world'];R=BASE['reverse_world']

def project(points,c):
    y,p,r=c[3:6];f=c[6]
    fw=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)])
    right=np.array([math.cos(y),-math.sin(y),0.]);up=np.cross(right,fw)
    rr=right*math.cos(r)+up*math.sin(r);uu=up*math.cos(r)-right*math.sin(r)
    q=np.asarray(points)-c[:3];z=q@fw
    return np.column_stack([480+f*(q@rr)/z,270-f*(q@uu)/z])

def predictions(c):
    pts={'warm_left_bottom':(W['width'],R['warm_window_y_far'],R['warm_window_z_bottom']),
         'warm_right_bottom':(W['width'],R['warm_window_y_near'],R['warm_window_z_bottom']),
         'panel_rail_joint':(W['width'],R['panel_joint_y'],W['rail_z'])}
    out={k:project([v],c)[0].tolist() for k,v in pts.items()}
    for name,y in [('aperture_far_x',W['window_y_far']),('aperture_near_x',W['window_y_near'])]:
        a,b=project([(0,y,1),(0,y,2)],c)
        out[name]=float(a[0]+(b[0]-a[0])*(270-a[1])/(b[1]-a[1]))
        out[name+'_at50']=float(a[0]+(b[0]-a[0])*(25-a[1])/(b[1]-a[1]))
    return out

def main():
    rows={};cameras={};all_before=[];all_after=[]
    # Independently inspected upper jamb guides are held out, not fitted.
    holdout={8398:117.,8416:71.,8436:59.}
    for frame in (8398,8416,8436):
        c=BASE['reverse_cameras'][str(frame)]
        initial=np.array([*c['location'],c['yaw'],c['pitch'],0.,c['focal_design_px']])
        observed=BASE['reverse_manual_observations'][str(frame)]
        def residual(v,prior=False):
            pred=predictions(v);out=[]
            for k,t in observed.items():
                aa=pred[k] if isinstance(pred[k],list) else [pred[k]]
                bb=t if isinstance(t,list) else [t]
                out.extend(a-b for a,b in zip(aa,bb))
            if prior:out.extend((v-initial)/np.array([.4,.4,.25,.20,.18,.08,300.]))
            return np.array(out)
        result=least_squares(lambda v:residual(v,True),initial,
            bounds=([-2.1,.6,1.1,1.1,-.4,-.12,350.],[-.6,2.9,2.1,2.,.02,.12,1200.]),
            max_nfev=180,xtol=1e-9,ftol=1e-9,gtol=1e-9)
        before=residual(initial)*2;after=residual(result.x)*2
        all_before.extend(before);all_after.extend(after)
        rows[str(frame)]={'before_rms_px':float(np.sqrt(np.mean(before**2))),
            'after_rms_px':float(np.sqrt(np.mean(after**2))),
            'before_max_px':float(max(abs(before))),'after_max_px':float(max(abs(after))),
            'converged':bool(result.success),'evaluations':result.nfev,
            'before_holdout_jamb_error_px':(predictions(initial)['aperture_far_x_at50']-holdout[frame])*2,
            'after_holdout_jamb_error_px':(predictions(result.x)['aperture_far_x_at50']-holdout[frame])*2,
            'predictions_design':predictions(result.x)}
        v=result.x;cameras[str(frame)]={'location':v[:3].tolist(),'yaw':float(v[3]),'pitch':float(v[4]),
            'roll':float(v[5]),'lens_mm':float(v[6]*36/960)}
    # Late source background holds (independently viewed8424/8430/8436).
    # The clipped right aperture made the old terminal6-DOF solution drift
    # half a metre. Reject that unsupported depth motion; hold the middle
    # camera location/roll and solve only optical yaw/pitch/focal at the end.
    late_unconstrained=cameras['8436'];middle=cameras['8416']
    fixed=np.array([*middle['location'],middle['yaw'],middle['pitch'],middle['roll'],middle['lens_mm']*960/36])
    targets=BASE['reverse_manual_observations']['8436']
    def late_res(v,prior=False):
        c=fixed.copy();c[[3,4,6]]=v;pred=predictions(c);rr=[]
        for k,t in targets.items():
            aa=pred[k] if isinstance(pred[k],list) else [pred[k]];bb=t if isinstance(t,list) else [t]
            rr.extend(a-b for a,b in zip(aa,bb))
        if prior:rr.extend((v-fixed[[3,4,6]])/np.array([.1,.1,200.]))
        return np.array(rr)
    fit=least_squares(lambda v:late_res(v,True),fixed[[3,4,6]],max_nfev=60)
    final=fixed.copy();final[[3,4,6]]=fit.x
    cameras['8436']={'location':final[:3].tolist(),'yaw':float(final[3]),'pitch':float(final[4]),'roll':float(final[5]),'lens_mm':float(final[6]*36/960)}
    rr=late_res(fit.x)*2
    rows['8436']['rejected_unconstrained_terminal_camera']=late_unconstrained
    rows['8436']['after_rms_px']=float(np.sqrt(np.mean(rr**2)));rows['8436']['after_max_px']=float(max(abs(rr)))
    rows['8436']['after_holdout_jamb_error_px']=(predictions(final)['aperture_far_x_at50']-holdout[8436])*2
    rows['8436']['predictions_design']=predictions(final)
    rows['8436']['constrained_terminal_evaluations']=fit.nfev;rows['8436']['terminal_location_and_roll_held']=True
    all_after=all_after[:-7]+rr.tolist()
    output={'method':'bounded_reverse_roll_correction_and_reject_underconstrained_late_depth_drift',
        'frozen_world_changed':False,'forward_camera_changed':False,
        'parent_source_sha256':'9bc589a84dfc098443411c4bfaf42f1159d522ac6b9bd8c6a525b4970318c104',
        'reference_image_inputs':0,'source_observations':BASE['reverse_manual_observations'],
        'held_out_upper_jamb_x_at_source_y50':{str(k):v*2 for k,v in holdout.items()},
        'cameras':cameras,'key_diagnostics':rows,'last_camera_reframe_finishes':8420,
        'combined_before_rms_px':float(np.sqrt(np.mean(np.square(all_before)))),
        'combined_after_rms_px':float(np.sqrt(np.mean(np.square(all_after)))),
        'visual_gate_pass':False,'original_metric_camera_recovered':False}
    (HERE/'camera_controls.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:output[k] for k in ('combined_before_rms_px','combined_after_rms_px','key_diagnostics')},indent=2))

if __name__=='__main__':main()
