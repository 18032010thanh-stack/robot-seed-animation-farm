"""Two bounded private hypotheses; no random restarts and no render.

Phase I reduces explicit feasibility slacks. Phase II uses SLSQP inequalities.
All physical/image gates are checked independently afterward, regardless of
optimizer status. No infeasible trial is promoted by a numerical success flag.
"""
from pathlib import Path
from collections import OrderedDict,defaultdict
import json,time,hashlib,sys
import numpy as np
import scipy
from scipy.optimize import least_squares,minimize,Bounds
from solver_model import CoupledModel,FRAMES,TRAIN,HOLDOUT

ROOT=Path(__file__).resolve().parent
MAX_EVALUATIONS=900
MAX_SECONDS=150.
PHASE_I_STEPS=8
PHASE_II_ITERATIONS=12

class BudgetReached(RuntimeError):pass

def safe(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    raise TypeError(type(value).__name__)

def solve(model,hypothesis):
    x0,lo,hi=model.initialize(hypothesis)
    free=np.flatnonzero(hi>lo);start=time.monotonic();count=0;cache=OrderedDict();best=None;history=[]
    phases=[]
    def pack(v):
        x=x0.copy();x[free]=v;return x
    def evaluate(v):
        nonlocal count,best
        key=np.asarray(v,dtype=np.float64).tobytes()
        if key in cache:return cache[key]
        if count>=MAX_EVALUATIONS or time.monotonic()-start>MAX_SECONDS:raise BudgetReached()
        x=pack(v);out=model.evaluate(x);r,g,names=model.residuals(out,x)
        if not np.isfinite(r).all() or not np.isfinite(g).all():raise RuntimeError('Nonfinite geometry/residual')
        count+=1;neg=np.minimum(g,0);score=(float(np.dot(neg,neg)),float(np.mean(r*r)))
        entry=(r,g,names,score)
        cache[key]=entry
        if len(cache)>180:cache.popitem(last=False)
        if best is None or score<best[0]:best=(score,v.copy(),count)
        if count%100==0:
            row={'model_evaluations':count,'seconds':time.monotonic()-start,
                 'best_constraint_square_sum':best[0][0],'best_source_motion_objective':best[0][1]}
            history.append(row);print(hypothesis,json.dumps(row),flush=True)
        return entry
    def feasibility(v):
        r,g,_,_=evaluate(v)
        return np.r_[r*.12,np.minimum(g,0)]
    v=x0[free].copy()
    evaluate(v)
    try:
        ans=least_squares(feasibility,v,bounds=(lo[free],hi[free]),max_nfev=PHASE_I_STEPS,
                          ftol=1e-5,xtol=1e-5,gtol=1e-5,x_scale='jac',diff_step=1e-4)
        v=ans.x;phases.append({'phase':'I_explicit_feasibility_slacks','success':bool(ans.success),
                              'status':int(ans.status),'message':str(ans.message),'nfev':int(ans.nfev)})
    except BudgetReached:
        phases.append({'phase':'I_explicit_feasibility_slacks','status':'BUDGET_REACHED'})
    if count<MAX_EVALUATIONS and time.monotonic()-start<MAX_SECONDS:
        try:
            ans=minimize(lambda v:float(np.mean(evaluate(v)[0]**2)),v,method='SLSQP',
                bounds=Bounds(lo[free],hi[free]),
                constraints=[{'type':'ineq','fun':lambda v:evaluate(v)[1]}],
                options={'maxiter':PHASE_II_ITERATIONS,'ftol':1e-6,'eps':1e-4,'disp':False})
            phases.append({'phase':'II_shared_nonlinear_constraints','success':bool(ans.success),
                'status':int(ans.status),'message':str(ans.message),'iterations':int(ans.nit)})
        except BudgetReached:
            phases.append({'phase':'II_shared_nonlinear_constraints','status':'BUDGET_REACHED'})
    x=pack(best[1]);out=model.evaluate(x,full=True);r,g,names=model.residuals(out,x)
    violations={}
    for name in sorted(set(names)):
        vals=g[np.array(names)==name]
        if vals.min()<-1e-5:violations[name]={'minimum_normalized_slack':float(vals.min()),'failed_constraints':int((vals<0).sum())}
    rows=[]
    for i,f in enumerate(FRAMES):
        obs=model.obs.get(int(f));row={'frame':int(f),'is_fit_key':int(f) in TRAIN,
            'is_held_out_bowl_hand_key':int(f) in HOLDOUT,
            'bowl_position_world':out['bowl_position'][i],'bowl_rotation_world':out['bowl_rotation'][i],
            'global_bowl_scale':float(x[48]),'bowl_bbox_px':out['bowl_bbox'][i],
            'bowl_head_exact_triangle_sphere_gap_m':out['head_gap'][i],
            'grasp_weight':float(model.grasp[i]),'active_grasp':bool(model.active[i]),'hands':{}}
        for side,label in [('l','screen_far_visible_finger_cluster_center_px'),('r','screen_near_visible_finger_cluster_center_px')]:
            h=out['hands'][side]
            target=obs['hands'][label] if obs else None
            row['hands'][side]={'wrist_contact_target_world':h['wrist_target'][i],
                'wrist_actual_fixed_length_IK_world':h['wrist_actual'][i],
                'elbow_world':h['elbow'][i],'shoulder_world':h['shoulder'][i],
                'shoulder_wrist_target_distance_m':h['reach'][i],'IK_clamp_m':h['ik_clamp'][i],
                'wrist_angle_deg':np.degrees(h['wrist_flex_radians'][i]),
                'distal_pad_analytic_wall_gap_m':h['pad_proxy_gaps'][i],
                'minimum_sampled_hand_head_gap_m':h['head_clearance_sample'][i].min(),
                'finger_cluster_projection_proxy_px':h['point_pixels'][i,4],
                'observed_cluster_target_px':target,
                'cluster_proxy_error_px':float(np.linalg.norm(h['point_pixels'][i,4]-target)) if target is not None else None,
                'elbow_wrist_projected_px':h['forearm_pixels'][i],
                'forearm_bottom_crop_intersection_x':h['crop_x'][i]}
        rows.append(row)
    deltas=np.diff(out['bowl_position'],axis=0)
    np.savez_compressed(ROOT/(hypothesis+'_pose.npz'),frames=FRAMES,
        bone_world=out['bones'],bowl_position=out['bowl_position'],bowl_rotation=out['bowl_rotation'],
        bowl_scale=np.array(x[48]),parameters=x,
        left_hand_base_world=out['hands']['l']['vertices'],right_hand_base_world=out['hands']['r']['vertices'])
    report={'schema':'gravity-private-cup-coupled-solver/1','hypothesis':hypothesis,
        'status':'NOT_APPROVED_NATIVE_VALIDATION_PENDING','numpy':np.__version__,'scipy':scipy.__version__,
        'hypothesis_definition':'Fixed R06 camera, sphere head, body, bone lengths and bowl profile; fixed physical bowl size.' if hypothesis=='H0_FIXED_SIZE' else
            'Same constraints and actual anatomy; one constant global bowl scale in[.70,1.10]. No per-frame scale.',
        'budget':{'max_unique_model_evaluations':MAX_EVALUATIONS,'max_seconds':MAX_SECONDS,
                  'phase_I_max_nfev':PHASE_I_STEPS,'phase_II_max_iterations':PHASE_II_ITERATIONS},
        'actual_model_evaluations':count,'elapsed_seconds':time.monotonic()-start,'phases':phases,
        'selected_by':'Minimum sum of squared hard-constraint violation, then source/motion objective; this does not confer feasibility.',
        'best_evaluation':best[2],'initialization_parameters':x0,'parameters':x,'parameter_bounds':[lo,hi],
        'global_bowl_scale':x[48],'physical_bowl_dimensions_m':np.array([.420,.420,.270])*x[48],
        'train_bowl_hand_keys':TRAIN,'held_out_bowl_hand_keys':HOLDOUT,
        'held_out_scope_caveat':'Existing fixed camera/head calibration used head observations at held-out keys. Only bowl/hand targets were excluded from the solve objective; no claim of independent camera recovery.',
        'hard_proxy_constraints_pass':bool((g>=-1e-5).all()),'hard_proxy_failure_groups':violations,
        'source_motion_objective':float(np.mean(r*r)),
        'temporal':{'bowl_curve':'one natural cubic world-space spline; rotation three shared knots',
            'maximum_bowl_step_m':float(np.linalg.norm(deltas,axis=1).max()),
            'maximum_bowl_second_difference_m':float(np.linalg.norm(np.diff(deltas,axis=0),axis=1).max()),
            'bone_lengths_constant_by_construction':True,'IK_clamps_remain_failures':True},
        'limitation':'Contact proxies use stable R06 base skin patches; actual SUBSURF surface, solid intersections and camera visibility still require validation. Finger-cluster proxy centroid is not a semantic landmark proof.',
        'source_time_lighting':'source_time_lighting.json: retained independently of new bowl geometry',
        'local_render':False,'main_source_edited':False,'history':history,'frames':rows}
    (ROOT/(hypothesis+'_result.json')).write_text(json.dumps(report,default=safe,indent=2)+'\n')
    print(json.dumps({'hypothesis':hypothesis,'evals':count,'seconds':report['elapsed_seconds'],
        'hard_proxy_pass':report['hard_proxy_constraints_pass'],'failure_groups':violations,'scale':x[48]},default=safe),flush=True)
    return report

if __name__=='__main__':
    model=CoupledModel()
    summaries=[]
    for hypothesis in ('H0_FIXED_SIZE','H1_GLOBAL_SCALE'):
        r=solve(model,hypothesis);summaries.append({k:r[k] for k in ('hypothesis','status','actual_model_evaluations',
            'elapsed_seconds','hard_proxy_constraints_pass','hard_proxy_failure_groups','global_bowl_scale')})
    (ROOT/'solver_summary.json').write_text(json.dumps({'status':'PRIVATE_BOUNDED_PROTOTYPE_NOT_APPROVED',
        'hypotheses':summaries,'hypothesis_count':2,'random_restarts':0,
        'source_files':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ('solver_model.py','run_solver.py')},
        'validation_pending':True},indent=2)+'\n')
