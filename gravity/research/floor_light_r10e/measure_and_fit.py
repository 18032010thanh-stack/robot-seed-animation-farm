"""Measure broad floor illumination from actual R10D; no image production.

Original/native frames are private measurement inputs only. The candidate
contains a few shared procedural coefficients, never image data or masks.
Native rendering and actual visual review remain mandatory.
"""
from pathlib import Path
import argparse, ast, hashlib, json
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent

def linear(rgb):
    v = np.asarray(rgb) / 255.
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)

def srgb(v):
    v = np.maximum(v, 0.)
    return 255. * np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055)

def field(uv, spec):
    x, y = uv.T
    result = np.stack([np.interp(y, spec['y_knots'], np.asarray(spec['base_linear_rgb'])[:, c]) for c in range(3)], axis=1)
    for name in ('warm', 'cool'):
        cx, cy, sx, sy, power, rgb = spec[name]
        r2 = ((x-cx)/sx)**2 + ((y-cy)/sy)**2
        result += np.exp(-r2 ** (power/2))[:, None] * np.asarray(rgb)
    return result

def metrics(native, predicted, source, mask):
    a, p, s = native[mask], predicted[mask], source[mask]
    return {'n': int(mask.sum()),
      'actual_median_abs_rgb': float(np.median(abs(a-s))),
      'predicted_median_abs_rgb': float(np.median(abs(p-s))),
      'actual_rgb_rmse': float(np.sqrt(np.mean((a-s)**2))),
      'predicted_rgb_rmse': float(np.sqrt(np.mean((p-s)**2))),
      'actual_mean_rgb_delta': np.mean(a-s, axis=0).tolist(),
      'predicted_mean_rgb_delta': np.mean(p-s, axis=0).tolist()}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--workspace', type=Path, required=True)
    args=ap.parse_args(); root=args.workspace
    module=ast.parse((HERE.parents[1]/'room_native.py').read_text())
    spec=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FLOOR_FIELD' for t in n.targets))
    uv_data=json.loads((root/'private_qa/floor_light_r10e_uv.json').read_text())
    rows=[]; inputs=[]
    for f in (8058,8087,8117):
        paths=[root/f'private_qa/r10d_pairs/REFERENCE_F{f:06d}.png',root/f'artifacts/r10d/R10D_FRAME_{f:06d}.png']
        arrays=[np.asarray(Image.open(p).convert('RGB'),float) for p in paths]
        inputs.append({'frame':f,'reference_sha256':hashlib.sha256(paths[0].read_bytes()).hexdigest(),'native_sha256':hashlib.sha256(paths[1].read_bytes()).hexdigest()})
        for point in uv_data['frames'][str(f)]:
            u,v=point['uv']; x,y=point['pixel']
            if not (28<u<932 and 330<v<519): continue
            # Wide common exclusion protects actor, basin, support shadow and
            # right scraped area. This is an analytic QA selection, not a
            # shader mask. Contact improvements must not enter this fit.
            if 345<u<650 and v<392: continue
            if 315<u<700 and 392<=v<405: continue
            if not (8<x<1912 and 8<y<1072): continue
            a,b=[np.median(im[y-6:y+7,x-6:x+7].reshape(-1,3),axis=0) for im in arrays]
            # Exclude samples that straddle a strong foreground crack, leaving
            # broad medium-frequency surface light as the measured feature.
            spreads=[np.percentile(im[y-6:y+7,x-6:x+7],90,axis=(0,1))-np.percentile(im[y-6:y+7,x-6:x+7],10,axis=(0,1)) for im in arrays]
            if max(np.max(s) for s in spreads)>12: continue
            rows.append({'frame':f,'uv':[u,v],'pixel':[x,y],'source':a.tolist(),'native':b.tolist()})
    uv=np.asarray([r['uv'] for r in rows]); native=np.asarray([r['native'] for r in rows]); source=np.asarray([r['source'] for r in rows]); frames=np.asarray([r['frame'] for r in rows])
    old=field(uv,spec); original=np.asarray(spec['base_linear_rgb'])
    # Model A: shared component gains only, keeping old lobe shapes. Nine
    # coefficients test whether a broad balance error explains the mismatch.
    def with_gains(p):
        new=dict(spec)
        new['base_linear_rgb']=(original*np.asarray(p[:3])).tolist()
        new['warm']=list(spec['warm'][:5])+[(np.asarray(spec['warm'][5])*np.asarray(p[3:6])).tolist()]
        new['cool']=list(spec['cool'][:5])+[(np.asarray(spec['cool'][5])*np.asarray(p[6:9])).tolist()]
        return new
    train=(frames!=8117)
    def predict(p): return srgb(linear(native)*field(uv,with_gains(p))/old)
    def residual(p):
        return np.concatenate([(predict(p)[train]-source[train]).ravel(), (np.asarray(p)-1.)*6.])
    fit=least_squares(residual,np.ones(9),bounds=(np.full(9,.45),np.full(9,1.8)),loss='soft_l1',f_scale=3.)
    predicted=predict(fit.x)
    by_frame={str(f):metrics(native,predicted,source,frames==f) for f in (8058,8087,8117)}
    zones={
      'left_back':(uv[:,0]<345)&(uv[:,1]<392),
      'right_back':(uv[:,0]>=650)&(uv[:,1]<392),
      'middle_front':(uv[:,0]>315)&(uv[:,0]<700)&(uv[:,1]>=405),
      'side_front':((uv[:,0]<=315)|(uv[:,0]>=700))&(uv[:,1]>=392)}
    result={'schema':'gravity.rise-floor-light-numeric-diagnostic.v1',
      'status':'ISOLATED_NUMERIC_SHARED_COMPONENT_TEST_NOT_RENDERED',
      'canonical_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
      'native_run':49096600989,'native_source_sha256':'eeb40db4a0f48b9a5d525aa5d8352f66c518a1655ef3711c9839bc75639658c6',
      'input_hashes':inputs,'sample_count':len(rows),
      'fit_frames':[8058,8087],'withheld_from_this_fit':[8117],
      'uncertainty':'8117 was viewed in previous work; this is withheld from this fit, not a new blind scene.',
      'old_field':spec,'gain_order':['base.R','base.G','base.B','warm.R','warm.G','warm.B','cool.R','cool.G','cool.B'],
      'candidate_gains':fit.x.tolist(),'candidate_field':with_gains(fit.x),
      'by_frame':by_frame,'by_zone':{k:metrics(native,predicted,source,m) for k,m in zones.items()},
      'contact_and_scrape_excluded':True,'render_invoked':False,'runtime_modified':False,
      'source_pixels_are_shader_inputs':False,
      'limits':['Native composition, paint, vignette and AO can depart from the multiplicative estimate.',
        'The fit cannot establish correct lobe position, floor mark geometry or source texture.',
        'This is diagnostic only; no candidate is integrated from a numeric score.']}
    (HERE/'component_fit.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'private_qa/floor_light_r10e_samples.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('sample_count','candidate_gains','by_frame','by_zone')},indent=2))

if __name__=='__main__': main()
