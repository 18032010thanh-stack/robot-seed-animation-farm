"""Full-resolution, bidirectionally checked reference-feature observations.

This offline tracker is not a renderer or camera fitter. Original pixels are
read only from an explicitly supplied private source directory; outputs are
numeric measurements. Failed/ambiguous tracks are retained with stop reasons.
"""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,label
from scipy.signal import correlate

HERE=Path(__file__).resolve().parent
HALF=20
SEARCH=(36,80)
NCC_MIN=.78
CYCLE_MAX=3.
AMBIGUITY_MAX=10.


def patch(im,xy,half=HALF):
    grid=np.arange(-half,half+1,dtype=float)
    yy,xx=np.meshgrid(grid+xy[1],grid+xy[0],indexing='ij')
    return map_coordinates(im,[yy,xx],order=1,mode='nearest')


def match(source,target,source_xy,centre):
    h,w=target.shape;rx,ry=SEARCH
    x0=max(HALF,int(math.floor(centre[0]-rx)));x1=min(w-HALF-1,int(math.ceil(centre[0]+rx)))
    y0=max(HALF,int(math.floor(centre[1]-ry)));y1=min(h-HALF-1,int(math.ceil(centre[1]+ry)))
    if x1<=x0 or y1<=y0:return None
    p=patch(source,source_xy);p=p-p.mean();energy=float(np.sum(p*p))
    if energy<1e-8:return None
    region=target[y0-HALF:y1+HALF+1,x0-HALF:x1+HALF+1]
    ones=np.ones(p.shape);s=correlate(region,ones,mode='valid',method='fft');ss=correlate(region*region,ones,mode='valid',method='fft')
    den=np.sqrt(np.maximum(ss-s*s/p.size,1e-12)*energy)
    corr=correlate(region,p,mode='valid',method='fft')/den
    iy,ix=np.unravel_index(np.argmax(corr),corr.shape);score=float(corr[iy,ix]);delta=[]
    for dim,index in [(1,ix),(0,iy)]:
        length=corr.shape[dim]
        if not 0<index<length-1:delta.append(0.);continue
        a,b,c=(corr[iy,ix-1],corr[iy,ix],corr[iy,ix+1]) if dim==1 else (corr[iy-1,ix],corr[iy,ix],corr[iy+1,ix])
        denom=float(a-2*b+c);delta.append(float(np.clip(.5*(a-c)/denom,-.75,.75)) if denom<0 else 0.)
    xy=np.array([x0+ix+delta[0],y0+iy+delta[1]])
    components,_=label(corr>=score-.01);component=components==components[iy,ix]
    cy,cx=np.where(component);ambiguity=[float(max(abs(cx-ix))) if len(cx) else 0.,float(max(abs(cy-iy))) if len(cy) else 0.]
    far=corr.copy();far[max(0,iy-8):iy+9,max(0,ix-8):ix+9]=-2.
    second=float(np.max(far));boundary=ix in (0,corr.shape[1]-1) or iy in (0,corr.shape[0]-1)
    return dict(xy=xy,score=score,ambiguity=ambiguity,second_peak=second,boundary_hit=boundary,template_std=float(np.sqrt(energy/p.size)))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source-dir',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    start=time.perf_counter();seeds=json.loads((HERE/'seeds.json').read_text());first,last=seeds['scope'];reference=seeds['reference_frame']
    paths={f:args.source_dir/f'F{f:06d}.png' for f in range(first,last+1)}
    images={f:np.asarray(Image.open(p).convert('L'),np.float32)/255 for f,p in paths.items()}
    tracks={}
    for seed in seeds['seeds']:
        seedxy=np.array(seed['pixel'],float);unc=seed['manual_anchor_uncertainty_px']
        records={reference:dict(frame=reference,pixel=seedxy.tolist(),valid=True,ncc=1.,cycle_error_px=0.,ambiguity_axes_px=[0.,0.],uncertainty_px=unc,seed=True)};stops=[]
        for direction in [-1,1]:
            xy=seedxy.copy();previous=reference
            for f in range(reference+direction,first-1 if direction<0 else last+1,direction):
                result=match(images[previous],images[f],xy,xy)
                if result is None:stops.append(dict(frame=f,reason='Insufficient patch support or image boundary'));break
                q=result['xy'];reverse=match(images[f],images[previous],q,xy)
                cycle=float(np.linalg.norm(reverse['xy']-xy)) if reverse else float('inf')
                ambiguity=max(result['ambiguity']);uncertainty=float(math.sqrt(unc*unc+cycle*cycle+ambiguity*ambiguity+1.))
                reasons=[]
                if result['score']<NCC_MIN:reasons.append('NCC below fixed threshold')
                if cycle>CYCLE_MAX:reasons.append('Bidirectional step disagrees')
                if ambiguity>AMBIGUITY_MAX:reasons.append('Correlation peak has excessive aperture ambiguity')
                if result['boundary_hit']:reasons.append('Best match touches search/image boundary')
                valid=not reasons
                records[f]=dict(frame=f,pixel=q.tolist(),valid=valid,ncc=result['score'],second_peak_ncc=result['second_peak'],
                    cycle_error_px=cycle,ambiguity_axes_px=result['ambiguity'],uncertainty_px=uncertainty,
                    patch_std=result['template_std'],source_of_patch_frame=previous,reason=reasons)
                if not valid:stops.append(dict(frame=f,reason=reasons));break
                xy=q;previous=f
        tracks[seed['id']]=dict(seed=seed,points=[records[f] for f in sorted(records)],stop_events=stops)
        good=[r for r in records.values() if r['valid']]
        print(seed['id'],min(r['frame'] for r in good),max(r['frame'] for r in good),'max_cycle',round(max(r['cycle_error_px'] for r in good),3),'max_unc',round(max(r['uncertainty_px'] for r in good),3),'stops',stops,flush=True)
    report=dict(schema='gravity-private-floor-feature-observations/1',canonical_source_sha256=seeds['canonical_source_sha256'],scope=seeds['scope'],reference_frame=reference,pixel_space=seeds['pixel_space'],
        seed_file_sha256=hashlib.sha256((HERE/'seeds.json').read_bytes()).hexdigest(),tracker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        source_png_sha256={str(f):hashlib.sha256(p.read_bytes()).hexdigest() for f,p in paths.items()},
        method='Full-resolution sequential normalized41x41patch correlation with2Dparabolic subpixel peak, independent reverse-step check, measured near-peak aperture and explicit stop reasons.',
        fixed_thresholds=dict(minimum_ncc=NCC_MIN,maximum_cycle_px=CYCLE_MAX,maximum_peak_ambiguity_axis_px=AMBIGUITY_MAX,search_radius_xy_px=list(SEARCH)),
        uncertainty='Conservative root-sum-square of manual seed tolerance, measured reverse-step error, maximum connected1%-NCC-peak radius, and1px compression/interpolation floor. Not a statistical confidence interval; cumulative identity drift requires separate manual key and endpoint checks.',
        tracks=tracks,elapsed_seconds=time.perf_counter()-start,
        camera_fitted=False,source_pixels_in_runtime=False,local_render_calls=0,G1=False,G2=False,G3=False)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2)+'\n')
    print('WROTE',args.out,'SECONDS',report['elapsed_seconds'],flush=True)


if __name__=='__main__':main()
