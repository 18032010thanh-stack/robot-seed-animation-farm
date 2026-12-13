"""Bounded 3-pose articulated solve against the actual native skin/solids.

This is a candidate initializer, not a replacement for proper-crossing,
subdivision, native replay or visual gates. Every fixed anatomical length
is enforced by FK; all source image observations are uncertain residuals.
No endpoint/vertex is pushed onto a desired ray or collision surface.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
from collections import OrderedDict

import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import block_diag,csr_matrix,vstack

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.kinematics import (PARAMETERS_PER_HAND,initialize_hand,hand,project,parameter_bounds,upgrade_parameters)
from research.cup_rigid_constraints_r10e.buffers import hand_buffers
from research.cup_rigid_constraints_r10e.surfaces import Surface
from research.cup_joint_r10e.peer_probe import curvature as arm_curvature

N=PARAMETERS_PER_HAND
FRAMES=(7962,7969,7975)
SURFACE_MARGIN=.0010
CONTACT_GAP=.0032


class FrameModel:
    def __init__(self,context):
        self.context=context
        self.fixed={label:Surface(**context[label+'_geometry']) for label in ('head','bowl')}
        self.initial=np.concatenate([initialize_hand(context,s,context['source'][s]) for s in ('l','r')])
        bounds=[parameter_bounds(self.initial[i*N:(i+1)*N]) for i in range(2)]
        self.lower=np.concatenate([b[0] for b in bounds]);self.upper=np.concatenate([b[1] for b in bounds])
        self.calls=0;self.last=None;self.component_cache=OrderedDict()

    def geometry(self,q):
        models={};data={};surfaces={};samples={}
        for i,side in enumerate(('l','r')):
            parameters=q[i*N:(i+1)*N];key=(side,tuple(parameters))
            if key in self.component_cache:
                model,raw,skin,sp,fixed_distance,self_distance=self.component_cache[key]
                models[side]=model;data[side]=raw;surfaces[side]=skin;samples[side]=sp
                self.component_cache.move_to_end(key)
                continue
            model=hand(self.context,side,parameters);model['sweep_curvature']=arm_curvature(model,model['joint_tension']);models[side]=model
            raw=hand_buffers(model,side,self.context['rig']);data[side]=raw
            skin=Surface(raw['points'],raw['faces'],raw['regions']);surfaces[side]=skin
            # All vertices + every polygon centre. These are the complete
            # raw cage, not selected fingertip centroids. The independent
            # proper-triangle crossing gate checks edges between samples.
            centers=np.array([skin.points[list(f)].mean(axis=0) for f in skin.faces])
            samples[side]=np.concatenate((skin.points,centers))
            fixed_distance={label:solid.signed_distances(samples[side],robust=True) for label,solid in self.fixed.items()}
            parts={j:skin.closed_patch(lambda r,j=j:r in ('finger'+str(j),'finger'+str(j)+'_tip')) for j in range(1,5)}
            self_distance=[]
            for a in range(1,5):
                for b in range(a+1,5):
                    A,aid=parts[a];B,bid=parts[b]
                    self_distance.extend(B.signed_distances(skin.points[aid],robust=True));self_distance.extend(A.signed_distances(skin.points[bid],robust=True))
            thumb,tids=skin.closed_patch(lambda r:r in ('thumb','thumb_tip'))
            rest,rids=skin.closed_patch(lambda r:r not in ('thumb','thumb_tip'))
            self_distance.extend(rest.signed_distances(skin.points[tids],robust=True));self_distance.extend(thumb.signed_distances(skin.points[rids],robust=True))
            self.component_cache[key]=(model,raw,skin,samples[side],fixed_distance,np.array(self_distance))
            while len(self.component_cache)>6:self.component_cache.popitem(last=False)
        return models,data,surfaces,samples

    def evaluate(self,q,report=False):
        self.calls+=1;models,data,skins,samples=self.geometry(q)
        values=[];details={};feature_cost=[]
        for i,side in enumerate(('l','r')):
            model=models[side];raw=data[side];skin=skins[side];source=self.context['source'][side]
            primary=project(self.context,model['markers'][source['kind']]);order=np.argsort(primary[:,0]);primary=primary[order]
            target=np.array([r['point_px'] for r in source['points']]);sigma=np.array([r['sigma_px'] for r in source['points']])
            feature=(primary-target)/sigma[:,None];values.extend(feature.ravel());feature_cost.extend(feature.ravel())
            # Visible reference features must not be placed behind the
            # unchanged head/vessel. The partially hidden far inner digits
            # at 7969 are deliberately excluded from this visibility cue.
            C=np.asarray(self.context['camera_actor'],dtype=float)
            marker_points=np.asarray(model['markers'][source['kind']],dtype=float)[order]
            for j,point in enumerate(marker_points):
                hidden=(self.context['frame']==7969 and side=='l' and j>=2)
                ray=point-C;distance=np.linalg.norm(ray);ray/=distance
                occlusion=0.
                if not hidden:
                    for solid in (*self.fixed.values(),skins['r' if side=='l' else 'l']):
                        occlusion=max(occlusion,solid.visibility(C,point))
                values.append(occlusion/.004)
            if 'caps_px' in source:
                caps=project(self.context,model['markers']['caps'])[order]
                cap_error=(caps-np.array(source['caps_px']))/np.array(source['caps_sigma_px'])[:,None]
                values.extend(cap_error.ravel());feature_cost.extend(cap_error.ravel())
            key=(side,tuple(q[i*N:(i+1)*N]))
            distances=dict(self.component_cache[key][4])
            self_distances=self.component_cache[key][5]
            values.extend(np.maximum(0.,-self_distances)/.0010)
            distances['other_hand']=skins['r' if side=='l' else 'l'].signed_distances(samples[side],robust=True)
            for label,signed in distances.items():
                values.extend(np.maximum(0.,SURFACE_MARGIN-signed)/.0015)
            # Contact coverage is measured across actual palm/thenar/digit
            # patches. The source changes grip phase; forcing the two
            # middle digits at every frame falsely excludes a supported
            # lower palm/opposed thumb grip. Two distinct skin patches are
            # required; a lone thumb touching is never called a grasp.
            patch_distances={}
            for patch in ('GravityPadPalm','GravityPadThumb',*[f'GravityPadFinger{j}' for j in range(1,5)]):
                ids=[k for k,w in enumerate(raw['all_weights']) if w.get(patch,0.)>.6]
                minimum=float(np.min(distances['bowl'][ids]))
                patch_distances[patch]=minimum
            contact_names=sorted(patch_distances,key=patch_distances.get)[:2]
            contacts=[patch_distances[name] for name in contact_names]
            values.extend((minimum-CONTACT_GAP)/.004 for minimum in contacts)
            # Guard the actual centreline/radius construction, rather than
            # imposing a universal elbow angle limit. This sampled local
            # Jacobian guard still requires full-surface native validation.
            kappa_radius=model['sweep_curvature']['maximum']['kappa_times_radius']
            values.append(max(0.,kappa_radius-.95)/.04)
            values.append(model['reach_error_m']/.0005)
            # Small per-joint and palm priors select a stable solution when
            # source parts are hidden, without treating them as observed.
            p=q[i*N:(i+1)*N];initial=self.initial[i*N:(i+1)*N]
            scales=np.array([.20]*3+[.70]*3+[1.2]*12+[.10]*4+[.8]+[.6]*4)
            values.extend((p-initial)/scales*.12)
            # Preserve ordered visible digit routing. Final skin checking
            # determines validity; this regularizer does not certify it.
            splay=p[18:22]
            values.extend(np.maximum(0.,np.diff(splay))/.02)
            details[side]={'source_feature_error_px':(primary-target).tolist(),
                'source_feature_error_norm_px':np.linalg.norm(primary-target,axis=1).tolist(),
                'source_sigma_px':sigma.tolist(),'contact_patch_minimum_m':contacts,
                'contact_patch_names':contact_names,'all_contact_patch_minimum_m':patch_distances,
                'minimum_signed_m':{k:float(np.min(v)) for k,v in distances.items()},
                'self_part_minimum_signed_m':float(np.min(self_distances)),
                'elbow_turn_degrees':model['elbow_turn_degrees'],'arm_reach_error_m':model['reach_error_m'],
                'wrist_turn_degrees':model['wrist_turn_degrees'],
                'maximum_sampled_kappa_radius':kappa_radius,'joint_tension':model['joint_tension'],
                'maximum_link_error_m':model['markers']['maximum_link_length_error_m'],
                'palm_scale':1.,'wrist_px':project(self.context,[model['wrist']])[0].tolist()}
        result=np.asarray(values)
        if report:
            for side in ('l','r'):
                details[side]['raw_self']=skins[side].crossing_gate()
                for label,solid in self.fixed.items():details[side]['raw_'+label]=skins[side].crossing_gate(solid)
            return result,{'frame':self.context['frame'],'cost':float(np.dot(result,result)/2.),'hands':details,
                'inter_hand':skins['l'].crossing_gate(skins['r']),
                'geometry_vertices_per_hand':len(skins['l'].points),
                'complete_cage_samples_per_hand':len(samples['l'])}
        self.last=(np.asarray(q).copy(),result)
        return result

    def jacobian(self,q):
        base=self.evaluate(q);matrix=np.empty((len(base),len(q)))
        for k in range(len(q)):
            step=3.e-5 if k%N<3 else 2.e-4
            if q[k]+step>self.upper[k]:step=-step
            test=np.asarray(q).copy();test[k]+=step
            matrix[:,k]=(self.evaluate(test)-base)/step
        return csr_matrix(matrix)


def temporal_matrix(models):
    count=len(models)*2*N;matrix=np.zeros((2*N,count))
    # Acceleration of bowl-local rigid poses, with independent expected
    # phase interpolation in palm_reference/finger priors. Units are
    # metres/frame and radians/frame, not screen coordinates.
    scale=np.tile(np.array([.018]*3+[.18]*3+[.22]*12+[.035]*4+[.20]+[.18]*4),2)
    for k in range(2*N):
        matrix[k,k]=-1./(7.*scale[k]);matrix[k,2*N+k]=(1./7.+1./6.)/scale[k]
        matrix[k,4*N+k]=-1./(6.*scale[k])
    return csr_matrix(matrix*.30)


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    p.add_argument('--max-nfev',type=int,default=35);p.add_argument('--seed')
    p.add_argument('--locked-frame',type=int)
    p.add_argument('--profile-only',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    started=time.monotonic();env=build_contexts(FRAMES);models=[FrameModel(c) for c in env['contexts']]
    initial=np.concatenate([m.initial for m in models]);lower=np.concatenate([m.lower for m in models]);upper=np.concatenate([m.upper for m in models])
    temporal=temporal_matrix(models);evaluation_count=0;last_progress=0.;best_cost=float('inf')
    output=Path(args.output);output.mkdir(parents=True,exist_ok=True)
    if args.seed:
        saved=json.loads(Path(args.seed).read_text());initial=upgrade_parameters(saved['parameters']).ravel()
    def objective(q):
        nonlocal evaluation_count,last_progress,best_cost
        result=np.concatenate([m.evaluate(q[i*2*N:(i+1)*2*N]) for i,m in enumerate(models)]+[temporal@q])
        evaluation_count+=1
        cost=float(np.dot(result,result)/2.)
        if cost<best_cost:
            best_cost=cost
            (output/'best_parameters.json').write_text(json.dumps({'status':'SOLVER_ITERATE_NOT_VALIDATION',
                'frames':list(FRAMES),'parameters':q.reshape(3,2,N).tolist(),'cost':cost,
                'seconds':time.monotonic()-started},indent=2)+'\n')
        if time.monotonic()-last_progress>30.:
            print('RIGID_CONSTRAINT_SOLVE',evaluation_count,'cost',float(np.dot(result,result)/2.),'seconds',time.monotonic()-started,flush=True)
            last_progress=time.monotonic()
        return result
    def jacobian(q):
        blocks=[]
        for i,m in enumerate(models):
            value=q[i*2*N:(i+1)*2*N]
            blocks.append(csr_matrix((len(m.evaluate(value)),2*N)) if m.context['frame']==args.locked_frame else m.jacobian(value))
        return vstack([block_diag(blocks,format='csr'),temporal],format='csr')
    t=time.monotonic();v=objective(initial);profile={'full_residual_seconds':time.monotonic()-t,'residuals':len(v),'parameters':len(initial),'initial_cost':float(np.dot(v,v)/2.)}
    print('RIGID_PROFILE',json.dumps(profile),flush=True)
    if args.profile_only:
        (output/'profile.json').write_text(json.dumps(profile,indent=2)+'\n');return
    scale=np.tile(np.array([.10]*3+[.5]*3+[.7]*12+[.08]*4+[.5]+[.4]*4),6)
    active=np.array([j for j in range(len(initial)) if FRAMES[j//(2*N)]!=args.locked_frame])
    def expand(value):
        full=initial.copy();full[active]=value;return full
    fit=least_squares(lambda q:objective(expand(q)),np.minimum(upper[active]-1.e-8,np.maximum(lower[active]+1.e-8,initial[active])),
        jac=lambda q:jacobian(expand(q))[:,active],bounds=(lower[active],upper[active]),x_scale=scale[active],max_nfev=args.max_nfev,ftol=5.e-4,xtol=5.e-5,gtol=5.e-4,
        tr_solver='lsmr',tr_options={'maxiter':80},verbose=2)
    fit.x=expand(fit.x)
    rows=[]
    for i,m in enumerate(models):
        _,row=m.evaluate(fit.x[i*2*N:(i+1)*2*N],report=True);rows.append(row)
        print('RIGID_FINAL',row['frame'],json.dumps({s:{k:v for k,v in h.items() if not isinstance(v,dict)} for s,h in row['hands'].items()}),flush=True)
    receipt={'status':'BOUNDED_ARTICULATED_CANDIDATE_REQUIRES_NATIVE_SUBDIVISION_GATE',
        'frames':list(FRAMES),'parameters':fit.x.reshape(3,2,N).tolist(),'rows':rows,'profile':profile,
        'optimizer':{'success':bool(fit.success),'message':str(fit.message),'nfev':fit.nfev,'njev':fit.njev,
            'cost':float(fit.cost),'optimality':float(fit.optimality),'seconds':time.monotonic()-started,
            'locked_frame':args.locked_frame,'active_parameters':len(active)},
        'constraints':{'camera_changed':False,'bowl_scale_changed':False,'head_support_changed':False,
            'arm_lengths_m':[.62,.49],'finger_link_scaling_during_fit':False,'MCP_nonrigid_displacement_m':0.,
            'contact_gap_m':CONTACT_GAP,'nonpenetration_margin_m':SURFACE_MARGIN,
            'sweep_local_jacobian_prior':'MAX_SAMPLED_KAPPA_RADIUS_BELOW_0.95_NOT_GLOBAL_SURFACE_CERTIFICATE',
            'arm_tension':.90,'signed_surface_classification':'THREE_RAY_CONSENSUS_WITH_DOUBLE_PRECISION_WINDING_FALLBACK_AND_AABB_EXTERIOR_TEST',
            'source_points_are_soft_observations':True,'hidden_wrist_and_MCP_are_not_anchors':True},
        'source_modules':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('cage.py','buffers.py','kinematics.py','surfaces.py','context.py','solve.py','source_observations.json')},
        'local_render_calls':0,'source_image_inputs':0,'G1':False,'G2':False,'G3':False}
    (output/'solve_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
