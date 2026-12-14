"""Diagnostic same-plane tests on validated source feature observations.

A homography is a necessary projective consequence of a rigid plane under a
perspective camera; this script tests that consequence without estimating any
camera, metric depth or runtime background. Matrices here are diagnostic only.
"""
import argparse,hashlib,importlib.util,json,math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
KEYS=(8290,8292,8296,8299,8305,8310,8315)
SETS={
 'rear_cracks_only':['crack_back_left_kink','crack_back_left_elbow','crack_back_centre_turn','crack_back_right_hook','crack_mid_right_kink'],
 'mixed_ground':['crack_back_left_kink','crack_back_centre_turn','crack_back_right_hook','crack_mid_right_kink','outline_left_vertex_independent'],
 'deep_ground':['crack_back_left_kink','crack_back_centre_turn','crack_back_right_hook','crack_front_centre_fork','ink_outline_front_corner']}


def normalise(p):
    c=np.mean(p,axis=0);scale=math.sqrt(2)/np.mean(np.linalg.norm(p-c,axis=1));T=np.array([[scale,0,-scale*c[0]],[0,scale,-scale*c[1]],[0,0,1.]])
    return np.column_stack((p,np.ones(len(p))))@T.T,T


def fit_homography(source,target,weights):
    a,T=normalise(source);b,U=normalise(target);rows=[]
    for (x,y,_),(u,v,_),w in zip(a,b,weights):
        rows.append(np.array([-x,-y,-1,0,0,0,u*x,u*y,u])*w)
        rows.append(np.array([0,0,0,-x,-y,-1,v*x,v*y,v])*w)
    _,s,V=np.linalg.svd(np.array(rows),full_matrices=True);H=np.linalg.inv(U)@V[-1].reshape(3,3)@T;H/=H[2,2]
    return H,s,float(s[0]/s[-2])


def project(H,p):
    v=H@np.array([*p,1.]);return v[:2]/v[2]


def jacobian(H,p):
    x,y=p;v=H@np.array([x,y,1.]);z=v[2]
    return np.array([[(H[0,0]*z-v[0]*H[2,0])/z**2,(H[0,1]*z-v[0]*H[2,1])/z**2],[(H[1,0]*z-v[1]*H[2,0])/z**2,(H[1,1]*z-v[1]*H[2,1])/z**2]])


def main():
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--identity',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=json.loads(a.raw.read_text());identity=json.loads(a.identity.read_text());observations={}
    excluded=['ink_outline_left_corner','tray_back_left_corner','floor_gloss_left_junction']
    for name,track in raw['tracks'].items():
        if name in excluded:continue
        good={r['frame']:r for r in track['points'] if r['valid']}
        observations[name]=dict(group=track['seed']['group'],points=good,reference=good[8302])
    recovered=identity['recovered_outline_vertex'];good={r['frame']:r for r in recovered['points'] if r['valid']}
    # An independent last-frame manual observation is not claimed to be an
    # uninterrupted automatic track through the late effect occlusion.
    good[8315]=dict(frame=8315,pixel=[366.,589.],uncertainty_px=4.5,manual=True,valid=True,reason='Independent visible vertex after the automatic sequence stopped at8312')
    observations[recovered['id']]=dict(group=recovered['group'],points=good,reference=good[8302])
    results=[];rng=np.random.default_rng(83028290)
    for frame in KEYS:
      for label,names in SETS.items():
        train=[n for n in names if frame in observations[n]['points']]
        if len(train)<5:continue
        ref=np.array([observations[n]['reference']['pixel'] for n in train]);dst=np.array([observations[n]['points'][frame]['pixel'] for n in train]);unc=np.array([observations[n]['points'][frame]['uncertainty_px'] for n in train]);weights=1/unc
        H,s,condition=fit_homography(ref,dst,weights)
        rows=[]
        for name,o in observations.items():
            if frame not in o['points']:continue
            r=o['points'][frame];pred=project(H,o['reference']['pixel']);error=pred-r['pixel'];J=jacobian(H,o['reference']['pixel']);scale=np.linalg.norm(J,ord=2)
            combined=math.sqrt(r['uncertainty_px']**2+(scale*o['reference']['uncertainty_px'])**2)
            rows.append(dict(id=name,group=o['group'],used_in_homography=name in train,reference_pixel=o['reference']['pixel'],source_pixel=r['pixel'],
                predicted_pixel=pred.tolist(),delta_px=error.tolist(),error_px=float(np.linalg.norm(error)),combined_point_uncertainty_px=combined,
                ratio_to_combined_uncertainty=float(np.linalg.norm(error))/combined))
        # Fixed perturbations show extrapolation sensitivity; the input
        # uncertainty is an engineering bound, not a calibrated distribution.
        spread={r['id']:[] for r in rows if not r['used_in_homography']}
        for _ in range(160):
            noisy=dst+rng.uniform(-1,1,size=dst.shape)*unc[:,None]
            HH,_,_=fit_homography(ref,noisy,weights)
            for r in rows:
                if r['id'] in spread:spread[r['id']].append(project(HH,r['reference_pixel']))
        for r in rows:
            if r['id'] in spread:
                offsets=np.array(spread[r['id']])-r['predicted_pixel'];norm=np.linalg.norm(offsets,axis=1)
                r['bounded_input_perturbation_p95_prediction_shift_px']=float(np.percentile(norm,95))
                r['bounded_input_perturbation_max_prediction_shift_px']=float(max(norm))
        groups={}
        for group in sorted({r['group'] for r in rows}):
            rr=[r for r in rows if r['group']==group and not r['used_in_homography']]
            if rr:groups[group]=dict(independent_test_count=len(rr),rms_px=float(np.sqrt(np.mean([r['error_px']**2 for r in rr]))),max_px=max(r['error_px'] for r in rr),max_uncertainty_ratio=max(r['ratio_to_combined_uncertainty'] for r in rr))
        results.append(dict(frame=frame,training_subset=label,training_ids=train,homography_diagnostic_only=H.tolist(),
            normalised_DLT_identifiability_condition=condition,independent_groups=groups,rows=rows))
    # The existing rejected camera is evaluated, never fitted or changed.
    module=HERE.parent/'chamber_downward_transport_r1/fit_transport.py';spec=importlib.util.spec_from_file_location('transport',module);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    previous=json.loads((module.parent/'transport_trial_receipt.json').read_text());q=[previous['translation_lead'],previous['orientation_lead']]
    C,B,f=M.camera(8302,*q);old_camera_checks=[]
    for name,o in observations.items():
        if o['group'] not in ('dark_cracks','thin_floor_outline'):continue
        px=o['reference']['pixel'];ray=B@np.array([(px[0]-960)/f,(540-px[1])/f,1.]);t=-C[2]/ray[2];world=C+t*ray
        for frame in [8290,8296,8315]:
            if frame in o['points']:
                actual=o['points'][frame]['pixel'];delta=M.project(world,frame,q)-actual
                old_camera_checks.append(dict(id=name,frame=frame,zero_floor_embedding_world=world.tolist(),delta_px=delta.tolist(),error_px=float(np.linalg.norm(delta))))
    report=dict(schema='gravity-floor-projective-consistency-diagnostic/1',canonical_source_sha256=raw['canonical_source_sha256'],reference_frame=8302,
        raw_observations_sha256=hashlib.sha256(a.raw.read_bytes()).hexdigest(),identity_validation_sha256=hashlib.sha256(a.identity.read_bytes()).hexdigest(),
        excluded_raw_track_ids=excluded,independently_anchored_replacement='outline_left_vertex_independent',
        method='Normalised weighted DLT homographies of predefined feature subsets; no RANSAC or per-feature residual removal. Holdout features are numeric cross-checks on already-seen source images.',
        metric_camera_fit=False,runtime_geometry_created=False,runtime_background_warp_created=False,
        matrices_are_analysis_only=True,source_pixels_in_runtime=0,local_render_calls=0,G1=False,G2=False,G3=False,
        observations=observations,results=results,unchanged_rejected_camera_checks=old_camera_checks,
        limits=['A shared image homography supports a projective plane but does not recover metric dimensions, camera position or rigidity in an absolute world frame.',
          'A discrepant depression point may reflect native relief, graphic-layer motion, effect occlusion or correspondence ambiguity; it is not alone evidence of nonphysical source.',
          'The perturbation envelope is conditioning evidence under declared measurement bounds, not a probabilistic confidence interval.',
          'Per-frame diagnostic homographies are not authored runtime animation and must not be used to generate fake photographic backgrounds.',
          'Earlier8266/8280wide floor features are out of crop; only validated visible tray evidence is available there.'])
    a.out.write_text(json.dumps(report,indent=2)+'\n')
    for r in results:
        print(r['frame'],r['training_subset'],'condition',round(r['normalised_DLT_identifiability_condition'],1),'groups',r['independent_groups'])
    print('OLD CAMERA')
    for frame in [8290,8296,8315]:
        rr=[r['error_px'] for r in old_camera_checks if r['frame']==frame];print(frame,'count',len(rr),'rms',float(np.sqrt(np.mean(np.square(rr)))),'max',max(rr))


if __name__=='__main__':main()
