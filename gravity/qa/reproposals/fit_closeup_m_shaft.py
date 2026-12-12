"""Measure only the early long lower chalk curve; preserve cap/end joins."""
import ast
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import brentq

ROOT=Path(__file__).resolve().parents[2]
tree=ast.parse((ROOT/'qa/reproposals/closeup_r06l.py').read_text())
values={}
for n in tree.body:
    if isinstance(n,ast.Assign):
        for t in n.targets:
            if isinstance(t,ast.Name) and t.id in ('RIGHT_BONE','RIGHT_BONE_PRE_FLIP','SEAT_BOTTOM_TRACK'):
                values[t.id]=ast.literal_eval(n.value)
functions=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_mix_paths'],type_ignores=[])
exec(compile(functions,'pure_mix','exec'),values)


def cubic(c,t):
    return c[0]*(1-t)**3+3*c[1]*t*(1-t)**2+3*c[2]*t*t*(1-t)+c[3]*t**3


reports=[]
for frame in (8118,8126,8130,8131,8132,8133,8134):
    bottom=values['SEAT_BOTTOM_TRACK'][frame-8118]
    q=values['_mix_paths'](*values['RIGHT_BONE'][:2],(320-bottom)/27.) if frame<=8130 else values['_mix_paths'](values['RIGHT_BONE'][1],values['RIGHT_BONE_PRE_FLIP'],(293-bottom)/27.)
    c=np.array([q[9][-2:],q[10][:2],q[10][2:4],q[10][4:]],float)
    source=ROOT/f'outputs/compare-closeup-r06b/REFERENCE_F{frame:06}.png'
    if not source.exists():source=ROOT/f'private_reference/qa/head_insert_boundary_f/SOURCE_F{frame:06}.png'
    decoded=Image.open(source).convert('RGB');assert decoded.size==(1920,1080)
    image=np.array(decoded)
    rows=[]
    for x in (520,550,580,610,640,670,690,710,730,745,750):
        t=brentq(lambda t:cubic(c[:,0],t)-x,0,1)
        old=cubic(c[:,1],t);top=max(0,int((old-11)*2));end=min(1080,int((old+11)*2))
        light=image[top:end,x*2-1:x*2+2].mean(axis=2).max(axis=1)
        ids=np.where(light>170)[0]
        if not len(ids):continue
        ys=(ids+top+.5)/2
        target=float(np.median(ys));spread=float(np.ptp(ys))
        rows.append({'x':x,'t':float(t),'source_white_y':target,'white_spread':spread,
                     'native_curve_y':float(old),'source_minus_native':float(target-old),
                     'uncertainty_design_px':max(.7,spread/4)})
    # Keep both endpoints and x coordinates exactly; fit only2 y controls.
    valid=[r for r in rows if r['white_spread']<6.5]
    t=np.array([r['t'] for r in valid]);basis=np.column_stack((3*t*(1-t)**2,3*t*t*(1-t)))
    delta=np.array([r['source_minus_native'] for r in valid])
    fit=np.linalg.lstsq(np.vstack((basis,np.eye(2)*.035)),np.r_[delta,[0,0]],rcond=None)[0]
    for row in rows:
        tt=row['t'];new=row['native_curve_y']+3*tt*(1-tt)**2*fit[0]+3*tt*tt*(1-tt)*fit[1]
        row['fitted_curve_y']=float(new);row['residual_source_minus_fit']=row['source_white_y']-new
    reports.append({'frame':frame,'original_cubic':c.tolist(),'control_y_delta':fit.tolist(),
                    'retained_endpoints':c[[0,3]].tolist(),'samples':rows,
                    'rmse_before':float(np.sqrt(np.mean(delta**2))),
                    'rmse_predicted':float(np.sqrt(np.mean((basis@fit-delta)**2)))})
out=ROOT/'private_reference/qa/insert_l_source_fit/M_EARLY_SHAFT_FIT.json'
out.write_text(json.dumps({'status':'SOURCE_CURVE_FIT_REQUIRES_ACTUAL','source_native_size':[1920,1080],
                          'observed':'Source white band centers near the existing long lower curve.',
                          'inferred':'Single cubic with fixed endpoints; only y-control corrections at measured states.',
                          'reports':reports},indent=2)+'\n')
print(json.dumps([{k:r[k] for k in ('frame','control_y_delta','rmse_before','rmse_predicted')} for r in reports],indent=2))
