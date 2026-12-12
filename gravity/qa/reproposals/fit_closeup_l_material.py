"""Source-derived low-frequency material parameters, not render image inputs.

Reads private exact source frames and frozen K only for measurement. Production
receives a few analytic coefficients, never a raster, array or source frame.
"""
import ast
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import least_squares

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'private_reference/qa/insert_l_source_fit'
OUT.mkdir(parents=True,exist_ok=True)
tree=ast.parse((ROOT/'qa/reproposals/closeup_r06k.py').read_text())
names={'_mix_paths','_frame_path','_reveal_lower_path','_reveal_material'}
pure=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[])
ns={};exec(compile(pure,'pure_reveal_paths','exec'),ns)


def linear(x):
    x=np.asarray(x)/255.
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)


def srgb(x):
    x=np.maximum(x,0)
    return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)*255.


def flatten(q):
    result=[np.asarray(q[:2],float)]
    for part in q[2:]:
        if isinstance(part,str):continue
        if len(part)==2:result.append(np.asarray(part,float));continue
        p=result[-1];a,b,c=np.array(part,float).reshape(3,2)
        for t in np.linspace(0,1,33)[1:]:
            result.append((1-t)**3*p+3*t*(1-t)**2*a+3*t*t*(1-t)*b+t**3*c)
    return np.asarray(result)


def fields(points,q,width):
    ridge=flatten(q);a=ridge[:-1];d=np.diff(ridge,axis=0)
    length=np.linalg.norm(d,axis=1);start=np.r_[0,np.cumsum(length)[:-1]]
    out=[]
    for p in points:
        t=np.clip(np.sum((p-a)*d,axis=1)/(length*length),0,1)
        diff=p-a-t[:,None]*d;dist=np.linalg.norm(diff,axis=1);i=np.argmin(dist)
        signed=dist[i]*np.sign(diff[i,0]*d[i,1]-diff[i,1]*d[i,0])
        out.append(((start[i]+t[i]*length[i])/sum(length),(signed/width+1)/2))
    return np.asarray(out)


source=np.asarray(Image.open(ROOT/'outputs/compare-closeup-r06k/REFERENCE_F008137.png').convert('RGB'))
native=np.asarray(Image.open(ROOT/'outputs/local-closeup-r06k/frame_008137.png').convert('RGB'))
raw=[(x,y) for y in range(104,124,2) for x in range(1452,1477,2)]
points=np.array([(x/2+.25,y/2+.25) for x,y in raw]);s=np.array([source[y,x] for x,y in raw]);k=np.array([native[y,x] for x,y in raw])
q=ns['_reveal_lower_path'](8137);width,_,_=ns['_reveal_material'](8137)
uv=fields(points,q,width)
stops=np.array([(0,0),(.18,0),(.25,.08),(.335,.24),(.41,.59),(.485,.90),(.56,1),(.635,.95),(.71,.90),(.785,.50),(.86,.06),(1,0)])
profile=lambda x:np.interp(x,stops[:,0],stops[:,1])
old=profile(uv[:,1]);valid=(old>.12)&(s[:,0]>35)&(s[:,0]<215)&(s[:,0]>s[:,2]+8)
points,s,k,uv,old=points[valid],s[valid],k[valid],uv[valid],old[valid]
bg=linear(9);pigment=linear(228)
observed_alpha=np.clip((linear(k[:,0])-bg)/(pigment-bg),0,1)


def warm_predict(parameters):
    shift,gain,cutoff=parameters
    window=np.clip((cutoff-uv[:,0])/(cutoff-.025),0,1)
    ratio=profile(uv[:,1]-window*shift/(2*width))/old
    return srgb(bg+(pigment-bg)*observed_alpha*ratio*(1-window*(1-gain)))


warm=least_squares(lambda p:warm_predict(p)-s[:,0],(2.7,.64,.14),bounds=((0,.15,.055),(7,1.1,.2)),loss='soft_l1',f_scale=8)
warm_report={'frame':8137,'profile_width_preserved':width,'parameters':dict(zip(('normal_shift_design_px','onset_gain','along_support_end'),warm.x)),
             'along_full_shift_end':.025,'sample_count':len(points),'rgb_red_rmse_before':float(np.sqrt(np.mean((k[:,0].astype(float)-s[:,0])**2))),
             'rgb_red_rmse_predicted':float(np.sqrt(np.mean((warm_predict(warm.x)-s[:,0])**2))),
             'limitations':'Prediction from frozen native alpha and closest-curve field, excludes fixed L. Actual render required.',
             'samples':[{'xy':p.tolist(),'source':ss.tolist(),'K':kk.tolist(),'uv':u.tolist(),'predicted_red':float(v)} for p,ss,kk,u,v in zip(points,s,k,uv,warm_predict(warm.x))]}


def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)


def cloth_basis(x,y):
    u=(x-735)/85;v=(y-155)/60
    # The observed upper gray reflection has bounded lateral support and a
    # shallow downward-right slope. This is one analytic lobe, not samples.
    ry=(y-(115+.07*(x-710)))/16
    reflection=np.exp(-.5*ry*ry)*smooth(667,690,x)*(1-smooth(752,775,x))
    return np.column_stack((np.ones_like(x),u,v,u*u,v*v,u*v,reflection))


cloth=[]
for frame,cap in ((8133,(800.285714,149.285714)),(8137,(810,143)),(8143,(816,132))):
    img=np.asarray(Image.open(ROOT/f'outputs/compare-closeup-r06b/REFERENCE_F{frame:06}.png').convert('RGB'))
    offset=np.array(cap)-np.array((810,143))
    samples=[]
    for y in range(96,207,4):
        for x in range(670,818,4):
            xp,yp=np.rint((np.array((x,y))+offset)*2).astype(int)
            patch=img[yp-1:yp+2,xp-1:xp+2].astype(float);rgb=np.median(patch,axis=(0,1));r,g,b=rgb
            # Reject ink, warm band, chalk and sharp transition pixels.
            if not(43<r<108 and 5<b-r<25 and -5<g-r<13 and patch.std(axis=(0,1)).max()<4.5):continue
            samples.append((x,y,*rgb))
    a=np.array(samples);basis=cloth_basis(a[:,0],a[:,1]);target=a[:,2:]/255.
    coef=np.linalg.lstsq(basis,target,rcond=None)[0]
    for _ in range(5):
        residual=np.linalg.norm((basis@coef-target)*255,axis=1)
        weight=np.minimum(1,5/np.maximum(residual,1e-5))
        coef=np.linalg.lstsq(basis*weight[:,None],target*weight[:,None],rcond=None)[0]
    error=(basis@coef-target)*255
    cloth.append({'frame':frame,'cap':cap,'coefficients':coef.tolist(),'samples':len(a),
                  'rgb_rmse':np.sqrt(np.mean(error*error,axis=0)).tolist(),
                  'rgb_median_abs_error':np.median(np.abs(error),axis=0).tolist(),
                  'source_anchors':[{'xy':p[:2].tolist(),'rgb':p[2:].tolist(),'fit_rgb':v.tolist()} for p,v in zip(a,(basis@coef)*255)]})

result={'status':'PARAMETER_FIT_ONLY_NOT_ACTUAL_GATE','source_scope':'private full1920 decoded source; no image in scene',
        'warm_onset':warm_report,'cloth_model':{'basis':['1','u','v','u2','v2','uv','bounded_gaussian_reflection'],
        'origin':[735,155],'scale':[85,60],'reflection_center':[710,115],'reflection_slope':.07,
        'reflection_y_sigma':16,'reflection_left_window':[667,690],'reflection_right_window':[752,775],
        'states':cloth,'observed_vs_inferred':'Fit source states8133,8137,8143. Frame interpolation and shared moving cap coordinates are production inference.'}}
path=OUT/'L_MATERIAL_FIT.json';path.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'path':str(path),'warm':{k:v for k,v in warm_report.items() if k!='samples'},'cloth':[{k:v for k,v in d.items() if k not in ('source_anchors','coefficients')} for d in cloth]},indent=2))
