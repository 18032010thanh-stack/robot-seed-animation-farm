"""Read-only static-point triangulation under frozen camera candidates.

Closed-form common point-to-ray least squares. This is a consistency
measurement, not pixel-minimum fitting, a new camera solve or runtime geometry.
All source observations, including historical numeric exclusions, are used.
"""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transport_trial',HERE/'fit_transport.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
T=json.loads((HERE/'transport_trial_receipt.json').read_text())
Q=[T['translation_lead'],T['orientation_lead']]


def solve(rows,q):
    A=np.zeros((3,3));b=np.zeros(3);data=[]
    for frame,pixel,tolerance in rows:
        C,B,f=M.camera(frame,*q)
        d=B@np.array([(pixel[0]-960)/f,(540-pixel[1])/f,1.]);d/=np.linalg.norm(d)
        P=np.eye(3)-np.outer(d,d);A+=P;b+=P@C;data.append((frame,pixel,tolerance,C,d))
    point=np.linalg.solve(A,b);checks=[]
    for frame,pixel,tol,C,d in data:
        projected=M.project(point,frame,q);delta=projected-pixel
        checks.append(dict(frame=frame,estimated=pixel,projected=projected.tolist(),delta_px=delta.tolist(),
            error_px=float(np.linalg.norm(delta)),tolerance_px=tol,positive_camera_ray_depth=bool((point-C)@d>0)))
    return dict(point=point.tolist(),ray_system_condition=float(np.linalg.cond(A)),
        reprojection_rms_px=float(np.sqrt(np.mean([r['error_px']**2 for r in checks]))),
        reprojection_max_px=max(r['error_px'] for r in checks),rows=checks)


def main():
    sets={}
    for name,track in M.TRACK.items():
        sets[name]=[(r['frame'],r['pixel'],None) for r in track['points'] if r['patch_ncc']>=.82]
    actor=dict(M.ACTOR_OBS['points']);actor['8292']=json.loads(M.FILES['excluded_actor_observations'].read_text())['points']
    for side in ['l','r']:
        name='ankle_'+side
        sets[name]=[(int(f),list(points[name][:2]),points[name][2]) for f,points in actor.items() if name in points]
    for i in range(4):sets['tray_corner_'+str(i)]=[(int(f),points[i],M.FLOOR_OBS['tray_uncertainty_px']) for f,points in M.FLOOR_OBS['tray_corners'].items()]
    result={}
    for label,q in [('scalar_timing',[M.LEAD,M.LEAD]),('separate_transport',Q)]:
        entries={name:solve(rows,q) for name,rows in sets.items()}
        entries['shared_foot_properties']=dict(
            distance_m=float(np.linalg.norm(np.array(entries['ankle_l']['point'])-entries['ankle_r']['point'])),
            delta_world_z_m=entries['ankle_l']['point'][2]-entries['ankle_r']['point'][2],
            original_stance_m=M.CAMERA['stance'],original_ankle_z_m=.14,
            tray_world_z_m=[entries['tray_corner_'+str(i)]['point'][2] for i in range(4)])
        result[label]=entries
    report=dict(status='READ_ONLY_CONDITIONAL_STATIC_RAY_CONSISTENCY_NOT_RUNTIME',
        canonical_source_sha256=T['canonical_source_sha256'],transport_trial_sha256=hashlib.sha256((HERE/'transport_trial_receipt.json').read_bytes()).hexdigest(),
        all_source_observations_historically_seen=True,uses_previous_numeric_fit_exclusions=True,
        method='One closed-form common point-to-ray Euclidean least-squares solution per static semantic feature, for two frozen camera hypotheses; no iterative pixel fitting.',
        results=result,source_observations_changed=False,camera_changed=False,native_geometry_created=False,
        local_render_calls=0,G1=False,G2=False,G3=False,
        limits=['This is not a globally minimal pixel RMS or a minimax lower bound.',
                'Weak ray intersections produce uncertain metric points; condition numbers are retained.',
                'Anatomical ankle centres are uncertain inferred points inside moving clothing, not measured source bones.',
                'Triangle or decorative floor curves are not assumed to be an orthogonal metric grid.',
                'Triangulated positions are diagnostic only and must not be copied into production or declared recovered dimensions.'])
    (HERE/'ray_consistency_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    for label,entries in result.items():
        print(label)
        for name,e in entries.items():
            if name=='shared_foot_properties':print(name,e)
            else:print(name,'condition',round(e['ray_system_condition'],1),'rms',round(e['reprojection_rms_px'],3),'max',round(e['reprojection_max_px'],3),'point',[round(p,4) for p in e['point']])


if __name__=='__main__':main()
