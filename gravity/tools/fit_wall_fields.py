"""Fit a low-order wall illumination correction from private QA stills.

This is analysis only. It writes 36 scalar shader coefficients and diagnostics;
no source raster, lookup texture or per-pixel color array enters Blender.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import least_squares


def linear(rgb):
    x=np.asarray(rgb,dtype=float)/255
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)


def encode(x):
    x=np.maximum(x,0)
    return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)*255


def allowed(x,y,side):
    if side=='left':
        if not (242<x<505 and 10<y<280):return False
        if 342<x<456 and 106<y<221:return False  # Window/bevel.
        if 374<x<433 and 44<y<99:return False   # Vent.
        if x<348 and y>165:return False        # Tally field.
        if x>455 and y>165:return False        # Head/label/tallies.
        if y>253 and x>393:return False        # Near arm and shirt.
        if abs(x-415)<6 and y>219:return False # Chalk arrow.
    else:
        if not (550<x<935 and 10<y<285):return False
        if x>705 and y<110:return False        # Framed picture.
        if x<605 and y>150:return False        # Actor head/sleeve.
        if 725<x<797 and 180<y<263:return False # Hanging slats.
        pipe_y=215-(x-568)*.087
        if abs(y-pipe_y)<9:return False
        if 590<x<730 and y>245:return False    # Pipe returns/fittings.
    # Keep values away from dark structural seams and raised-corner planes.
    if any(abs(x-v)<5 for v in [228,355,454,509,527,544,598,616,720,867]):return False
    for y0,slope in [(-248,324/909),(37,153/909)]:
        if side=='left' and abs(y-(y0+(x+400)*slope))<5:return False
    for y0,slope in [(75,-261/816),(189,-118/816)]:
        if side=='right' and abs(y-(y0+(x-544)*slope))<5:return False
    return True


def fit(source,native):
    src=np.asarray(Image.open(source).convert('RGB'))
    nat=np.asarray(Image.open(native).convert('RGB'))
    if src.shape!=(1080,1920,3) or nat.shape!=src.shape:
        raise ValueError('Requires exact source/native1920x1080; no resize.')
    result={'status':'ANALYTIC_PROPOSAL_NOT_NATIVE_RENDER_APPROVAL',
            'formula':'factorRGB=exp(c0+c1*u+c2*v+c3*u*v+c4*u*u+c5*v*v), clamped0.25..1.8',
            'coordinates':{'u':'(x-480)/250','v':'(y-145)/145'},
            'sample_method':'11x11 original-pixel medians; masks exclude visible props/actor/seams. Robust low-order fit of log linear-RGB ratio.',
            'source_images_in_renderer':0,'fields':{}}
    for side in ['left','right']:
        rows=[]
        for y in range(14,279,11):
            for x in range(244,932,11):
                if not allowed(x,y,side):continue
                s=np.median(src[2*y-5:2*y+6,2*x-5:2*x+6],axis=(0,1))
                n=np.median(nat[2*y-5:2*y+6,2*x-5:2*x+6],axis=(0,1))
                rows.append((x,y,s,n))
        xy=np.array([(x,y) for x,y,s,n in rows]);u=(xy[:,0]-480)/250;v=(xy[:,1]-145)/145
        basis=np.column_stack([np.ones_like(u),u,v,u*v,u*u,v*v])
        s=linear([s for x,y,s,n in rows]);n=linear([n for x,y,s,n in rows])
        target=np.log(np.maximum(s,.002)/np.maximum(n,.002))
        coefficients=[]
        for channel in range(3):
            def residual(c):
                return np.r_[basis@c-target[:,channel],.13*c[1:]]
            fitted=least_squares(residual,np.zeros(6),loss='soft_l1',f_scale=.14)
            coefficients.append(fitted.x.tolist())
        factor=np.clip(np.exp(basis@np.array(coefficients).T),.25,1.8)
        old=encode(n);pred=encode(n*factor);observed=encode(s)
        result['fields'][side]={'sample_count':len(rows),'coefficients_rgb':coefficients,
            'baseline_median_abs_rgb':np.median(abs(old-observed),axis=0).tolist(),
            'predicted_median_abs_rgb':np.median(abs(pred-observed),axis=0).tolist(),
            'factor_range_rgb':[factor.min(axis=0).tolist(),factor.max(axis=0).tolist()]}
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True)
    p.add_argument('--native',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();result=fit(args.source,args.native)
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
