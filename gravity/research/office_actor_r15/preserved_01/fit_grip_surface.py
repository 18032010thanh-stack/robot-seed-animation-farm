"""Fit one shared anatomical contact target from sparse observed contact.

This is a source-position study, not a surface-contact pass or art approval.
"""
from pathlib import Path
import numpy as np,json
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
source=json.loads((HERE/'source_anchor_worksheet.json').read_text())
native=json.loads((HERE/'baseline_native_projection.json').read_text())
observations=source['observed_source_grip_centers_px']

def px(p,f):
    q=np.asarray(native['frames'][str(f)]['body_local_to_clip'])@np.r_[p,1.]
    return np.array([(q[0]/q[3]+1)*960,(1-q[1]/q[3])*540])

def residual(p):
    rows=[(px(p,f)-ob['point'])/ob['uncertainty_px'] for f,ob in observations.items()]
    return np.r_[np.concatenate(rows),(p[0]-.04)/.08]

old=np.array([.04,-.06,1.45]);fit=least_squares(residual,[.04,-.22,1.51],bounds=([-.12,-.34,1.43],[.16,-.07,1.62]))
rows={f:{'source':ob,'old_px':px(old,f).tolist(),'candidate_px':px(fit.x,f).tolist(),'old_distance_px':float(np.linalg.norm(px(old,f)-ob['point'])),'candidate_distance_px':float(np.linalg.norm(px(fit.x,f)-ob['point']))} for f,ob in observations.items()}
result={'status':'ONE_SHARED_ANATOMICAL_CONTACT_CANDIDATE_REQUIRES_SURFACE_AND_VISIBILITY_PROOF','old':old.tolist(),'candidate':fit.x.tolist(),'head_center_local':[0,0,1.74],'distance_to_head_center_m':float(np.linalg.norm(fit.x-[0,0,1.74])),'rows':rows,'renders':0,'runtime_changed':False,'bounds_are_not_contact_acceptance':True,'limits':['Visible finger/hand contact centre has2.5–4px uncertainty and partial FX occlusion.','Fixed grip target alone does not prove hand surfaces touch correctly.','No independent per-frame offset, scale or camera change.']}
(HERE/'grip_surface_fit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
