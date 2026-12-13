"""Bounded two-zone NPR hypothesis, not an image/texture reconstruction.

Train 14 scalar parameters on two source head interiors, hold out the third.
The native material consumes only a world-normal direction and three colors.
No raster or pixel-coordinate lookup is allowed in the resulting material.
"""
from pathlib import Path
import json, hashlib, time
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

ROOT = Path('/workspace/scratch/21938aeb3c20')
OUT = ROOT/'private_qa/rise_head_style'

def linear(v):
    return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)

def display(v):
    v=np.maximum(v,0)
    return np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)

def samples(row):
    frame=row['frame'];cam=np.array(row['camera_matrix']);head=np.array(row['head_matrix'])
    inv=cam@np.linalg.inv(np.array(row['projection_matrix']))
    xs,ys=np.meshgrid(np.arange(930,1220,3),np.arange(245,569,3))
    pixels=np.c_[xs.ravel(),ys.ravel()]
    ndc=np.c_[2*(pixels[:,0]+.5)/1920-1,1-2*(pixels[:,1]+.5)/1080,-np.ones(len(pixels)),np.ones(len(pixels))]
    p=ndc@inv.T;p=p[:,:3]/p[:,3,None];origin=cam[:3,3];d=p-origin;d/=np.linalg.norm(d,axis=1)[:,None]
    center=head[:3,3];oc=origin-center;r=row['radius'];b=d@oc;c=oc@oc-r*r;disc=b*b-c
    valid=disc>0
    t=-b-np.sqrt(np.maximum(disc,0));pos=origin+t[:,None]*d;n=(pos-center)/r
    facing=-(n*d).sum(axis=1)
    im=np.asarray(Image.open(ROOT/f'private_qa/reference_keys/SOURCE_F{frame:06d}.png').convert('RGB'))/255
    actual=np.asarray(Image.open(ROOT/f'private_qa/r08_keys/GRAVITY_VOLUME_R08_F{frame:06d}.png').convert('RGB'))/255
    color=im[pixels[:,1],pixels[:,0]];native=actual[pixels[:,1],pixels[:,0]]
    # Fixed interior criterion removes silhouette/rim; color exclusions remove
    # ink, sweat, blush, white infographic particles. Robust loss handles AA.
    valid &= (facing>.55)&(color.min(axis=1)>.19)&(color.max(axis=1)<.88)
    valid &= ((color[:,0]-color[:,2])<.025)&((color[:,2]-color[:,0])<.19)
    valid &= (np.abs(color[:,0]-color[:,1])<.055)
    # Exclude visible facial feature regions, specified in source head-relative
    # screen coordinates solely for private measurement, never in the shader.
    ph=np.r_[center,1]@ (np.array(row['projection_matrix'])@np.linalg.inv(cam)).T
    cx=(ph[0]/ph[3]+1)*960;cy=(1-ph[1]/ph[3])*540
    dx=(pixels[:,0]-cx)/115;dy=(pixels[:,1]-cy)/115
    valid &= ~((dx>-.30)&(dx<.90)&(dy>-.43)&(dy<.30))
    return {'frame':frame,'n':n[valid],'target':linear(color[valid]),'baseline':linear(native[valid]),'pixels':pixels[valid]}

def direction(a,b):
    return np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])

def predict(par,n):
    q=n@direction(par[0],par[1]);t,w,p=par[2:5]
    s=np.clip((q-t)/w+.5,0,1);s=s*s*(3-2*s)
    f=np.clip((q-t)/(1-t),0,1)**p
    shadow,low,high=par[5:8],par[8:11],par[11:14]
    lit=low[None,:]*(1-f[:,None])+high[None,:]*f[:,None]
    return shadow[None,:]*(1-s[:,None])+lit*s[:,None]

def metric(pred,target):
    e=np.abs(display(pred)-display(target))*255
    return {'display_rgb_mae':float(e.mean()),'display_rgb_p90':float(np.percentile(e,90))}

def main():
    rows=json.loads((OUT/'native_geometry.json').read_text());data=[samples(r) for r in rows]
    train=[d for d in data if d['frame'] in (8058,8087)]
    n=np.concatenate([d['n'] for d in train]);target=np.concatenate([d['target'] for d in train])
    key=np.array([.42,-.40,.82]);key/=np.linalg.norm(key)
    x=np.r_[np.arctan2(key[1],key[0]),np.arcsin(key[2]),.19,.035,1.35,
        linear(np.array([65,67,88])/255),linear(np.array([81,82,104])/255),linear(np.array([214,202,199])/255)]
    lower=np.r_[-np.pi,-.2,-.4,.006,.35,np.full(9,.012)]
    upper=np.r_[np.pi,1.55,.7,.18,4.0,np.full(9,.85)]
    def residual(p):
        col=p[5:].reshape(3,3);pen=np.minimum(np.diff(col,axis=0),0).ravel()*2
        return np.r_[(predict(p,n)-target).ravel(),pen]
    start=time.monotonic();fit=least_squares(residual,x,bounds=(lower,upper),loss='soft_l1',f_scale=.012,max_nfev=160)
    par=fit.x;results=[]
    for d in data:
        results.append({'frame':d['frame'],'samples':len(d['n']),'role':'held_out' if d['frame']==8117 else 'train',
            'baseline':metric(d['baseline'],d['target']),'candidate_numeric':metric(predict(par,d['n']),d['target'])})
    report={'status':'PRIVATE_NUMERIC_TWO_ZONE_HYPOTHESIS_NOT_RENDERED','parameters':par.tolist(),
        'world_key':direction(par[0],par[1]).tolist(),'threshold':float(par[2]),'transition_width':float(par[3]),'lit_power':float(par[4]),
        'colors_linear':par[5:].reshape(3,3).tolist(),'colors_srgb':display(par[5:].reshape(3,3)).tolist(),
        'results':results,'elapsed_seconds':time.monotonic()-start,'function_evaluations':fit.nfev,'converged':bool(fit.success),
        'limitations':['Only a deliberately sampled head-interior form field. No face/outline/rim/full-frame score.',
        'Geometry uses analytic sphere normals from actual native camera/head, not evaluated smooth-triangle normals.',
        'Target color sample exclusions are private measurement masks. Shader receives no images or pixel coordinates.',
        'Three states share a nearly fixed head angle; later true camera views require separate verification.'],
        'local_render':False,'production_source_changed':False,
        'source_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'}
    (OUT/'fit_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
