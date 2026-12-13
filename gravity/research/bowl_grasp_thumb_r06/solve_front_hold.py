"""One bounded native-surface front-hold candidate, no random restarts.

Blender is a persistent geometry evaluator, never an image renderer. The
external SciPy process receives full native collision/contact residuals.
Every acceptance condition is independently checked on the final mesh.
"""
from pathlib import Path
import sys,json,time,subprocess,hashlib,collections
import numpy as np
import scipy
from scipy.optimize import least_squares
from fk import GraspFK

ROOT=Path(__file__).resolve().parent
MAX_EVALUATIONS=800
MAX_SECONDS=240.
MAX_MAIN_STEPS=18
class BudgetReached(RuntimeError):pass

def gates(report):
    failures=[]
    for side,s in report['sides'].items():
        if s['parity_confirmed_vertices_inside_bowl_shell']:failures.append(side+'_skin_inside_closed_bowl_shell')
        if s['minimum_signed_other_hand_gap_m']<-.0005:failures.append(side+'_other_hand_volume_penetration')
        for digit,c in s['contacts'].items():
            if not c['required']:continue
            if min(c['gaps_m'])<-.0005 or max(c['gaps_m'])>.003:
                failures.append(side+'_finger'+digit+'_required_surface_contact')
            if np.median(c['opposed_normal_dots'])>-.60:failures.append(side+'_finger'+digit+'_contact_normals')
        c=s['palm_or_thumb_support']
        if min(c['gaps_m'])<-.0005 or max(c['gaps_m'])>.003:failures.append(side+'_palm_or_thumb_support')
        if np.median(c['opposed_normal_dots'])>-.45:failures.append(side+'_support_normals')
        if report['hand_bowl_crossings'][side]['count_up_to_limit']:failures.append(side+'_hand_bowl_proper_triangle_crossings')
        if report['self_crossings'][side]['count_up_to_limit']:failures.append(side+'_hand_self_crossings')
    if report['hand_hand_crossings']['count_up_to_limit']:failures.append('other_hand_proper_triangle_crossings')
    for name,n in report['nails'].items():
        if n['minimum_skin_gap_m']<-.0005 or n['maximum_skin_gap_m']>.005:failures.append(name+'_skin_attachment')
        if n['dorsal_facing_dot']<.25:failures.append(name+'_dorsal_facing')
        if not n['canonical_front_visible']:failures.append(name+'_canonical_front_visibility')
    if report['native_pose_max_error']>3e-5:failures.append('native_bone_pose_binding')
    return failures

def main():
    fk=GraspFK();x0,lower,upper=fk.initial()
    process=subprocess.Popen(['blender','--background','--factory-startup','--threads','1','--python',str(ROOT/'native_server.py')],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
    rawlog=open(ROOT/'native_server.log','w')
    def read(prefix):
        while True:
            line=process.stdout.readline()
            if not line:raise RuntimeError('Native geometry server exited: '+str(process.poll()))
            if line.startswith('GRASP_ERROR '):raise RuntimeError(line)
            if line.startswith(prefix):return json.loads(line[len(prefix):])
            rawlog.write(line);rawlog.flush()
    ready=read('GRASP_READY ');start=time.monotonic();count=0;detail_calls=0
    cache=collections.OrderedDict();best=None;history=[]
    def query(x,detail=False):
        nonlocal detail_calls
        process.stdin.write(json.dumps({'parameters':np.asarray(x).tolist(),'detail':detail},separators=(',',':'))+'\n');process.stdin.flush()
        result=read('GRASP_RESULT ')
        if detail:detail_calls+=1
        return result
    def evaluate(x):
        nonlocal count,best
        key=np.asarray(x,dtype=np.float64).tobytes()
        if key in cache:return cache[key]
        if count>=MAX_EVALUATIONS or time.monotonic()-start>MAX_SECONDS:raise BudgetReached()
        result=query(x);r=np.asarray(result['residual']);rep=result['report']
        if not np.isfinite(r).all():raise RuntimeError('Nonfinite native residual')
        count+=1;score=float(np.dot(r,r))
        cache[key]=(r,rep)
        if len(cache)>120:cache.popitem(last=False)
        if best is None or score<best[0]:best=(score,np.asarray(x).copy(),count,rep)
        if count%50==0:
            row={'unique_native_evaluations':count,'seconds':time.monotonic()-start,
                'best_square_sum':best[0],'best_min_bowl_gap_m':min(s['minimum_signed_bowl_gap_m'] for s in best[3]['sides'].values()),
                'best_min_other_hand_gap_m':min(s['minimum_signed_other_hand_gap_m'] for s in best[3]['sides'].values())}
            history.append(row);print(json.dumps(row),flush=True)
        return r,rep
    steps=np.tile(np.r_[np.full(3,1e-4),np.full(21,1e-3)],2)
    def jacobian(x):
        base=evaluate(x)[0];J=np.empty((len(base),len(x)))
        for j,h in enumerate(steps):
            if x[j]+h>upper[j]:h=-h
            test=np.asarray(x).copy();test[j]+=h
            J[:,j]=(evaluate(test)[0]-base)/h
        return J
    status={}
    try:
        initial=query(x0,detail=True)
        (ROOT/'initial_native_check.json').write_text(json.dumps({
            'status':'INITIALIZATION_ONLY_NOT_A_SEPARATE_OPTIMIZATION_TRIAL',
            'hard_failures':gates(initial['report']),
            'report':{k:v for k,v in initial['report'].items() if k not in ('evaluated_surfaces','bone_matrices_bowl_local')}
        },indent=2)+'\n')
        evaluate(x0)
        ans=least_squares(lambda x:evaluate(x)[0],x0,jac=jacobian,
            bounds=(lower,upper),max_nfev=MAX_MAIN_STEPS,
            x_scale=np.tile(np.r_[np.full(3,.05),np.full(21,.35)],2),
            ftol=1e-5,xtol=1e-5,gtol=1e-5,method='trf')
        status={'optimizer_success':bool(ans.success),'status':int(ans.status),'message':str(ans.message),
                'main_function_evaluations':int(ans.nfev),'jacobian_evaluations':int(ans.njev)}
    except BudgetReached:
        status={'optimizer_success':False,'status':'BUDGET_REACHED','message':'One candidate stopped at its declared evaluation/time budget.'}
    finally:
        if best is not None:
            final=query(best[1],detail=True);report=final['report'];failures=gates(report)
            surfaces=report.pop('evaluated_surfaces');matrices=report.pop('bone_matrices_bowl_local')
            pose={'schema':'gravity-bowl-local-front-hold-pose/1','status':'REJECTED_HARD_CONSTRAINTS' if failures else 'GEOMETRY_CONTACT_GATES_ONLY_SOURCE_RENDER_UNAPPROVED',
                'mode':'front_hold','parameters':best[1].tolist(),'bone_names':fk.names,
                'bone_matrices_bowl_local':matrices,'bowl_scale':1.0,
                'bowl_dimensions_m':[.420,.420,.270],
                'wrist_and_support':report['support_pose'],
                'body_scope':'Virtual support shoulders only; no recovered full-scene pose or camera.',
                'source_lighting_boundary':'../cup_light_timeline/cup_light_timeline.py: source-frame states independent of future bowl position'}
            (ROOT/'front_hold_pose.json').write_text(json.dumps(pose,indent=2)+'\n')
            (ROOT/'front_hold_evaluated_surfaces.json').write_text(json.dumps(surfaces,separators=(',',':'))+'\n')
            receipt={'schema':'gravity-bowl-local-front-hold-native/3','status':pose['status'],
                'trial_kind':'ONE_NATIVE_THUMB_REPAIR_FULL_BIND_PARITY_TRIAL_SAME_HYPOTHESIS_BOUNDS',
                'invalid_previous_trial':'../bowl_grasp_r06/invalid_sign_trial/trial_classification.json',
                'corrections':['Frozen native thumb-port transport loft repair; 58bones/allweights/topology preserved.',
                    'Full native old-to-new anatomical bind frame mapping before every objective evaluation.',
                    'Forearm twist uses negative atan2 roll about local Y.',
                    'Every complete-shell global distance sign uses three-ray parity; nearest triangle supplies only distance magnitude and contact normal.'],
                'candidate_count':1,'random_restarts':0,'global_trajectory_solves':0,'over_lip_started':False,
                'budget':{'unique_native_evaluations':MAX_EVALUATIONS,'seconds':MAX_SECONDS,'main_steps':MAX_MAIN_STEPS},
                'actual_unique_native_evaluations':count,'actual_detail_native_evaluations':detail_calls,
                'elapsed_seconds':time.monotonic()-start,'selected_evaluation':best[2],'optimizer':status,
                'initial_parameters':x0.tolist(),'parameter_lower_bounds':lower.tolist(),'parameter_upper_bounds':upper.tolist(),
                'numpy':np.__version__,'scipy':scipy.__version__,'native_runtime':ready,
                'source_hashes':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in
                    ['../bowl_grasp_r06/anatomy.json','../thumb_port_r06/thumb_port.py','../thumb_port_r06/freeze_manifest.json','fk.py','transport.py','bind_frame_correction.py','native_server.py','solve_front_hold.py']},
                'hard_failures':failures,'native_check':report,'history':history,
                'scope_limits':['Physical contact identities are a stated front-hold hypothesis, not directly measured source finger-pad identities.',
                    'Required contacts use middle/ring distal patches and palm-or-thumb support; other visible pads are not all forced to touch.',
                    'Complete evaluated skins and complete closed bowl are tested; no distance proxy grants acceptance.',
                    'Actual source image and motion comparison still requires GitHub render.',
                    'No new global H0/H1 trial or production edit; no local image rendering.']}
            (ROOT/'front_hold_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
            print(json.dumps({'status':receipt['status'],'evaluations':count,'seconds':receipt['elapsed_seconds'],
                'hard_failures':failures,'native_min_gaps':{s:{k:r[k] for k in ['minimum_signed_bowl_gap_m','minimum_signed_other_hand_gap_m']} for s,r in report['sides'].items()}}),flush=True)
        try:process.stdin.write('{"command":"quit"}\n');process.stdin.flush()
        except BrokenPipeError:pass
        process.wait(timeout=30);rawlog.close()

if __name__=='__main__':main()
