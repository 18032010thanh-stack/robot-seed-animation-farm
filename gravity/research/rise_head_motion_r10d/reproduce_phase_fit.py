"""Reproduce the frozen two-parameter phase fit from measured training data.

Only8064/8066 enter the objective. Validation coordinates are never used.
The frozen runtime helper is not rewritten by this research script.
"""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.optimize import minimize,minimize_scalar
from rise_head_track import AMPLITUDE_PHASE,SIGMA_FRAMES

HERE=Path(__file__).resolve().parent
measured=json.loads((HERE/'source_measurements.json').read_text())
target={r['frame']:np.array(r['source_transferred_xy_design']) for r in measured['rows']}
origin=np.array([526.5,181.5]);direction=np.array([8.25,16.5])


def phase(frame,amplitude,sigma):
    u=(np.asarray(frame)-8058.)/16.
    return u*u*(3.-2.*u)+amplitude*np.sin(np.pi*u)**2*np.exp(-.5*((np.asarray(frame)-8066.)/sigma)**2)


def derivative(frame,amplitude,sigma):
    u=(frame-8058.)/16.;offset=frame-8066.
    return (6.*u*(1.-u)/16.+amplitude*np.exp(-.5*(offset/sigma)**2)*
            (np.sin(2.*np.pi*u)*np.pi/16.-np.sin(np.pi*u)**2*offset/sigma**2))


def loss(parameters):
    return sum(float(np.sum((origin+direction*phase(f,*parameters)-target[f])**2)) for f in (8064,8066))


grid=np.linspace(8058.,8074.,2049)[1:-1]
solution=minimize(loss,[.25,1.8],bounds=((0.,.4),(.5,4.)),
    constraints=[{'type':'ineq','fun':lambda p:derivative(grid,*p)}],
    method='SLSQP',options={'ftol':1.e-13,'maxiter':300})
assert solution.success,solution.message
sigma=float(solution.x[1])


def amplitude_limit_at(frame):
    u=(frame-8058.)/16.;base=6.*u*(1.-u)/16.
    bump=derivative(frame,1.,sigma)-base
    return base/(-bump)


limit=minimize_scalar(amplitude_limit_at,bounds=(8066.000001,8073.999999),
    method='bounded',options={'xatol':1.e-11})
amplitude=min(float(solution.x[0]),float(limit.fun)*(1.-1.e-6))
assert abs(amplitude-AMPLITUDE_PHASE)<1.e-8
assert abs(sigma-SIGMA_FRAMES)<1.e-8
fine=np.linspace(8058.,8074.,65537)[1:-1]
minimum=float(derivative(fine,amplitude,sigma).min())
assert minimum>=0.
record={'schema':'gravity.rise.r10d-head-phase-fit-reproduction.v1',
    'status':'TRAINING_FIT_REPRODUCED_NOT_VISUAL_PASS',
    'source_measurements_sha256':hashlib.sha256((HERE/'source_measurements.json').read_bytes()).hexdigest(),
    'fit_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'fit_frames':[8064,8066],'all_other_rows_excluded_from_fit':True,
    'fixed_endpoints':[[8058,526.5,181.5],[8074,534.75,198.]],
    'fixed_pulse_center_frame':8066,'raw_optimizer_parameters':solution.x.tolist(),
    'final_amplitude_phase':amplitude,'final_sigma_frames':sigma,
    'monotonic_amplitude_limit':float(limit.fun),'numeric_margin_fraction':1.e-6,
    'minimum_phase_derivative_per_frame_on_fine_grid':minimum,
    'train_sum_squared_error_design_px2':loss([amplitude,sigma]),
    'matches_frozen_helper':True,'helper_rewritten':False,
    'runtime_modified':False,'render_calls':0}
(HERE/'fit_receipt.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
