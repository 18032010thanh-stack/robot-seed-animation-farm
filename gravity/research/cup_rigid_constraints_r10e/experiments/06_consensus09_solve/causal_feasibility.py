"""One causal audit of stalled risk controls, without a new optimization.

The contact probe moves the whole rigid hand through its wrist control.
It does not push a skin vertex, stretch links or enlarge any bounds.
"""
from pathlib import Path
import sys,json,argparse,time,hashlib
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.solve import FrameModel,N
from research.cup_rigid_constraints_r10e.kinematics import upgrade_parameters,project


def sections(model,q):
    labels=[]
    for i,side in enumerate(('l','r')):
        cache=model.component_cache[(side,tuple(q[i*N:(i+1)*N]))]
        labels += [side+'/source']*8+[side+'/visibility']*4
        if 'caps_px' in model.context['source'][side]:labels += [side+'/source_caps']*8
        labels += [side+'/self']*len(cache[5])
        for name in ('head','bowl','other_hand'):labels += [side+'/'+name]*len(cache[3])
        labels += [side+'/contact']*2+[side+'/curvature',side+'/reach']+[side+'/prior']*N+[side+'/order']*3
    return np.asarray(labels)


def compact_gate(row):
    return {'inter_hand_pairs':row['inter_hand']['proper_crossing_pairs'],'hands':{
        side:{'self_pairs':h['raw_self']['proper_crossing_pairs'],'head_pairs':h['raw_head']['proper_crossing_pairs'],
              'bowl_pairs':h['raw_bowl']['proper_crossing_pairs'],'contact_patches':h['contact_patch_names'],
              'contact_gaps_m':h['contact_patch_minimum_m'],'minimum_signed_m':h['minimum_signed_m'],
              'source_max_error_px':max(h['source_feature_error_norm_px']),'reach_m':h['arm_reach_error_m'],
              'maximum_kappa_radius':h['maximum_sampled_kappa_radius'],'maximum_link_error_m':h['maximum_link_error_m']}
        for side,h in row['hands'].items()}}


def spectrum(matrix):
    singular=np.linalg.svd(matrix,compute_uv=False)
    return {'singular_values':singular.tolist(),'rank_relative_1e_6':int(np.sum(singular>singular[0]*1.e-6)),
            'condition_number':float(singular[0]/max(singular[-1],1.e-30))}


def main():
    p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);saved=json.loads(Path(args.parameters).read_text());rows=[];started=time.monotonic()
    env=build_contexts([7962,7969]);allq=upgrade_parameters(saved['parameters'])
    for context in env['contexts']:
        model=FrameModel(context);q=allq[saved['frames'].index(context['frame'])].ravel();r,gate=model.evaluate(q,report=True);labels=sections(model,q)
        assert len(labels)==len(r)
        scale=np.tile(np.array([.10]*3+[.5]*3+[.7]*12+[.08]*4+[.5]+[.4]*4),2)
        J=model.jacobian(q).toarray()*scale[None,:]
        geometric=np.array([label.split('/')[1] not in ('prior','order') for label in labels])
        physical=np.array([label.split('/')[1] in ('self','head','bowl','other_hand','contact','curvature','reach') for label in labels])
        costs={label:float(np.sum(r[labels==label]**2)/2.) for label in sorted(set(labels))}
        active=[]
        for k,value in enumerate(q):
            lo=float(value-model.lower[k]);hi=float(model.upper[k]-value);width=float(model.upper[k]-model.lower[k])
            if min(lo,hi)/width<.02:active.append({'side':'LR'[k//N],'control':k%N,'value':float(value),'lower':float(model.lower[k]),'upper':float(model.upper[k]),'fraction_to_nearest_bound':min(lo,hi)/width})
        projection=[];probes=[]
        models,raw,skin,samples=model.geometry(q)
        for si,side in enumerate(('l','r')):
            H=models[side];projection.append({'side':side,'shoulder_px':project(context,[H['shoulder']])[0].tolist(),
                'elbow_px':project(context,[H['elbow']])[0].tolist(),'wrist_px':project(context,[H['wrist']])[0].tolist(),
                'shoulder_wrist_distance_m':float((H['wrist']-H['shoulder']).length),'elbow_turn_degrees':H['elbow_turn_degrees']})
            names=gate['hands'][side]['contact_patch_names']
            for name in names:
                ids=[j for j,w in enumerate(raw[side]['all_weights']) if w.get(name,0.)>.6]
                gaps=model.fixed['bowl'].signed_distances(skin[side].points[ids],robust=True);k=ids[int(np.argmin(gaps))];point=skin[side].points[k]
                near,normal,tri,distance=model.fixed['bowl'].tree.find_nearest(Vector(point));n=(Vector(point)-near).normalized();delta=near+n*.0032-Vector(point)
                changed=q.copy();changed[si*N:si*N+3]+=np.asarray(context['bowl_rotation_actor'].transposed()@delta)
                bounded=bool(np.all(changed>=model.lower)&np.all(changed<=model.upper))
                trial={'side':side,'attach_patch':name,'pad_vertex':k,'original_gap_m':float(min(gaps)),
                    'whole_hand_translation_actor_m':list(delta),'translation_length_m':float(delta.length),'within_unchanged_bounds':bounded}
                if bounded:
                    _,newgate=model.evaluate(changed,report=True);trial['after']=compact_gate(newgate)
                probes.append(trial)
        row={'frame':context['frame'],'cost_by_section':costs,'active_bounds_within_2_percent':active,
             'scaled_jacobian_all':spectrum(J),'scaled_jacobian_without_priors':spectrum(J[geometric]),
             'scaled_jacobian_physical':spectrum(J[physical]),
             'scaled_gradient':(J.T@r).tolist(),'baseline':compact_gate(gate),'projected_arm_chain':projection,
             'whole_hand_contact_probes':probes}
        rows.append(row);print('CAUSAL_FEASIBILITY_FRAME',context['frame'],'cost',sum(costs.values()),'active_bounds',len(active),flush=True)
    out={'status':'STALLED_INITIALIZER_CAUSAL_AUDIT_NO_NEW_FIT','input_sha256':hashlib.sha256(Path(args.parameters).read_bytes()).hexdigest(),
        'rows':rows,'seconds':time.monotonic()-started,'geometry_dimensions_changed':False,'control_bounds_changed':False,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False}
    Path(args.output).write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
