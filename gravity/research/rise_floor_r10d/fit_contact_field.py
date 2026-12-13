"""Private numeric diagnosis of a shared native floor pigment field.

Source pixels are measurements only. This script does not produce an image,
render, raster texture, or production shader. Its scalar candidate needs an
actual GitHub render and visual review before integration.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

parser=argparse.ArgumentParser()
parser.add_argument('--workspace',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args();root=args.workspace
probe=json.loads((root/'private_qa/r10d_floor_uv.json').read_text())
knots=np.array([0,.40,.58,.73,.85,1.])
values=np.array([.25,.25,.33,.60,.93,1.])

def ramp(radius, brightness):
    index=np.clip(np.searchsorted(knots,radius,side='right')-1,0,len(knots)-2)
    t=np.clip((radius-knots[index])/(knots[index+1]-knots[index]),0,1)
    t=t*t*(3-2*t)
    return brightness[index]*(1-t)+brightness[index+1]*t

def factor(uv,params):
    cx,cy,sx,sy,minimum=params
    radius=np.linalg.norm((uv-np.array([cx,cy]))/np.array([sx,sy]),axis=1)
    curve=minimum+(values-.25)/.75*(1-minimum)
    return ramp(radius,curve)

def linear(rgb):
    v=rgb/255.;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)

def srgb(value):
    v=np.maximum(value,0);return 255*np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)

rows=[];sources=[]
for f in (8058,8087,8117):
    ref_path=root/f'private_qa/r10_pairs/REFERENCE_F{f:06d}.png'
    native_path=root/f'artifacts/r10c/R10C_FRAME_{f:06d}.png'
    ref=np.array(Image.open(ref_path).convert('RGB'),float)
    native=np.array(Image.open(native_path).convert('RGB'),float)
    sources.append({'frame':f,'reference_sha256':hashlib.sha256(ref_path.read_bytes()).hexdigest(),'native_sha256':hashlib.sha256(native_path.read_bytes()).hexdigest()})
    for p in probe['frames'][str(f)]:
        u,v=p['uv'];x,y=p['pixel']
        # Source-visible floor only: exclude actor/raised lip, crack spine and
        # the right scraped bank. The full original images remain private.
        if not (345<=u<=550 and 358.5<=v<=399):continue
        if abs(u-447)<7 and v<389:continue
        if u>518 and v<371:continue
        a=np.median(ref[y-4:y+5,x-4:x+5].reshape(-1,3),axis=0)
        b=np.median(native[y-4:y+5,x-4:x+5].reshape(-1,3),axis=0)
        rows.append({'frame':f,'uv':[u,v],'pixel':[x,y],'source':a.tolist(),'native':b.tolist()})
uv=np.array([r['uv'] for r in rows]);actual=np.array([r['native'] for r in rows]);target=np.array([r['source'] for r in rows]);frames=np.array([r['frame'] for r in rows])
old=np.array([449.,365.,85.,22.,.25]);old_factor=factor(uv,old)
base=linear(actual)/old_factor[:,None]
train=frames!=8117

def residual(params):
    pred=srgb(base*factor(uv,params)[:,None]);return (pred[train]-target[train]).ravel()

fit=least_squares(residual,old,bounds=([425,345,60,9,.25],[475,375,145,30,.9]),loss='soft_l1',f_scale=5)
pred=srgb(base*factor(uv,fit.x)[:,None])
metrics=[]
for f in (8058,8087,8117):
    mask=frames==f
    metrics.append({'frame':f,'role':'HOLDOUT' if f==8117 else 'FIT','sample_count':int(mask.sum()),'actual_median_abs_rgb_error':float(np.median(abs(actual[mask]-target[mask]))),'predicted_median_abs_rgb_error':float(np.median(abs(pred[mask]-target[mask]))),'actual_mean_luma_delta':float(np.mean((actual[mask]-target[mask])@np.array([.2126,.7152,.0722]))),'predicted_mean_luma_delta':float(np.mean((pred[mask]-target[mask])@np.array([.2126,.7152,.0722])))})
result={'schema':'gravity.rise-floor-pigment-candidate.v1','status':'NUMERIC_SHARED_FIELD_CANDIDATE_NOT_RENDERED_OR_APPROVED','canonical_reference_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b','native_run_id':49091473083,'native_source_sha256':'73809edbecdfdd8f32bb681ddb838301bde02669968c4c3eb6e6692550a50bf4','sources':sources,'parameter_order':['center_u','center_v','radius_u','radius_v','minimum_linear_multiplier'],'old':old.tolist(),'candidate':fit.x.tolist(),'profile_knots':knots.tolist(),'profile_brightness':(fit.x[4]+(values-.25)/.75*(1-fit.x[4])).tolist(),'metrics':metrics,'sample_count':len(rows),'render_invoked':False,'runtime_modified':False,'source_pixels_are_shader_inputs':False,'model_limit':'Predicts replacement of the existing shared scalar pigment factor from actual PNGs; antialias, alpha composition and geometry AO can depart from this approximation. Exact GitHub render is mandatory. Does not fix floor mark design, architecture or directional shadow.','native_uv_method':'Interpolate actual saved floor BasinFloorDesignUV and ChamberDesignDepth at ray hit, divide exactly as projective native shader.'}
args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
private=root/'private_qa/r10d_floor_fit_samples.json';private.write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({'candidate':fit.x.tolist(),'metrics':metrics,'status':result['status']},indent=2))
