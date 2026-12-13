"""Read private source/native PNGs and validate the frozen head phase; no render.

The returned geometry is a contrast-edge motion diagnostic, not a head
anatomy/camera solve. This script never fits parameters to holdout frames.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from PIL import Image
from scipy import ndimage,optimize
from rise_head_track import source_head_xy,START_XY

def circle(image,origin,sigma=.6,strength_limit=8):
    lum=ndimage.gaussian_filter(image,sigma)
    theta=np.linspace(0,2*np.pi,720,endpoint=False)
    radii=np.linspace(94,130,361)
    xy=origin+np.stack([np.cos(theta),np.sin(theta)],axis=1)[:,None,:]*radii[None,:,None]
    samples=ndimage.map_coordinates(lum,[xy[:,:,1],xy[:,:,0]],order=1)
    gradient=np.gradient(samples,radii,axis=1)
    ix=gradient.argmin(axis=1)
    strength=gradient[np.arange(len(theta)),ix]
    rr=radii[ix]
    # Remove the curl attachment arc; select high-contrast inner outline edge.
    use=(strength < -strength_limit)&~((theta>4.4)&(theta<4.95))
    points=origin+np.stack([np.cos(theta)*rr,np.sin(theta)*rr],axis=1)
    sol=optimize.least_squares(lambda q:np.linalg.norm(points[use]-q[:2],axis=1)-q[2],
        [*origin,112],loss='soft_l1',f_scale=.7,max_nfev=100)
    residual=np.linalg.norm(points[use]-sol.x[:2],axis=1)-sol.x[2]
    keep=np.abs(residual)<2
    q=optimize.least_squares(lambda q:np.linalg.norm(points[use][keep]-q[:2],axis=1)-q[2],sol.x).x
    return {'center_fullres_pixels':q[:2].tolist(),'inner_edge_radius_pixels':float(q[2]),
            'retained_angular_samples':int(keep.sum()),
            'median_radial_fit_residual_pixels':float(np.median(abs(np.linalg.norm(points[use][keep]-q[:2],axis=1)-q[2])))}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True)
    ap.add_argument('--out',type=Path,default=Path(__file__).with_name('source_measurements.json'))
    args=ap.parse_args();root=args.workspace
    parameters=Path(__file__).with_name('phase_parameters.json')
    params=json.loads(parameters.read_text());frames=(8058,8062,8064,8066,8067,8068,8069,8070,8074)
    raw={}
    for f in frames:
        batch='b001' if f<=8072 else 'b002'
        rp=root/f'artifacts/r10m/{batch}/outputs/volume-73809edbecdfdd8f/F{f:06d}.json'
        receipt=json.loads(rp.read_text());origin=np.array(receipt['head_projected_pixel'][:2])
        source=root/f'private_qa/r10m/REFERENCE_F{f:06d}.png'
        if not source.exists():source=root/f'private_qa/r10_pairs/REFERENCE_F{f:06d}.png'
        native=root/f'artifacts/r10m/R10M_FRAME_{f:06d}.png'
        row={'frame':f,'baseline_target_xy_design':(origin/2).tolist()}
        for label,p in (('source',source),('baseline_native',native)):
            a=np.asarray(Image.open(p).convert('RGB'),dtype=float)@np.array([.2126,.7152,.0722])
            row[label]=circle(a,origin);row[label]['png_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        raw[f]=row
    rows=[];base=np.array(raw[8058]['source']['center_fullres_pixels'])
    for f in frames:
        row=raw[f];measured=np.array(START_XY)+(np.array(row['source']['center_fullres_pixels'])-base)/2
        old=np.array(row['baseline_target_xy_design']);new=np.array(source_head_xy(f,old))
        row['role']=('parameter_fit' if f in params['fit_frames'] else 'new_numeric_validation' if f in params['new_numeric_validation_frames'] else 'model_selection_validation' if f in params['original_validation_frames'] else 'protected_endpoint')
        row['source_transferred_xy_design']=measured.tolist();row['candidate_xy_design']=new.tolist()
        row['baseline_minus_source_xy_design']=(old-measured).tolist();row['candidate_minus_source_xy_design']=(new-measured).tolist()
        row['baseline_error_2d_design']=float(np.linalg.norm(old-measured));row['candidate_error_2d_design']=float(np.linalg.norm(new-measured))
        row['source_radius_change_fullres_pixels']=row['source']['inner_edge_radius_pixels']-raw[8058]['source']['inner_edge_radius_pixels']
        row['candidate_radius_control_changed']=False
        rows.append(row)
    report={'schema':'gravity.rise.r10d-head-phase-source-measurements.v1',
        'status':'NUMERIC_SOURCE_VALIDATION_NOT_VISUAL_APPROVAL',
        'canonical_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
        'parameters_sha256':hashlib.sha256(parameters.read_bytes()).hexdigest(),
        'helper_sha256':hashlib.sha256(Path(__file__).with_name('rise_head_track.py').read_bytes()).hexdigest(),
        'measurement_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'training_frames':params['fit_frames'],'model_selection_validation_frames':params['original_validation_frames'],
        'new_numeric_validation_frames':params['new_numeric_validation_frames'],
        'rows':rows,'runtime_modified':False,'render_calls':0,
        'limits':['All reported candidate coordinates are predicted control positions, not newly rendered pixels.',
          'High-contrast inner outline arcs exclude the curl attachment and use baseline-subtracted source displacement. Radius is not an anatomical measurement.',
          'Existing head landmark uncertainty is about2 design pixels; subpixel fit residuals are not absolute art certainty.',
          '8068/8070 were used for model-family rejection, not optimized parameter values;8067/8069 coordinates were read only after parameter freeze.',
          'Reference pixels stay private and are not loaded by the runtime/head helper.']}
    args.out.write_text(json.dumps(report,indent=2)+'\n')
    for r in rows:print('HEAD_SOURCE_VALIDATION',r['frame'],r['role'],'old',round(r['baseline_error_2d_design'],6),'new',round(r['candidate_error_2d_design'],6),'xy',r['candidate_minus_source_xy_design'])
    print('MEASUREMENTS_SHA256',hashlib.sha256(args.out.read_bytes()).hexdigest())


if __name__=='__main__':main()
