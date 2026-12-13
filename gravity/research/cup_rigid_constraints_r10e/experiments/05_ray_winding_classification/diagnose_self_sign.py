"""Independent parity/winding check of a finite-step self-distance jump."""
from pathlib import Path
import sys,json,argparse,hashlib
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.kinematics import hand,upgrade_parameters
from research.cup_rigid_constraints_r10e.buffers import hand_buffers
from research.cup_rigid_constraints_r10e.surfaces import Surface
from research.cup_contact_reassessment_r10d.inspect_native import winding,barycentric


def parity(surface,point,direction):
    direction=Vector(direction).normalized();cursor=Vector(point);hits=0
    for _ in range(40):
        p,normal,index,distance=surface.tree.ray_cast(cursor,direction,8.)
        if p is None:break
        hits+=1;cursor=p+direction*2.e-6
    return hits%2,hits


def observations(c,q,robust=False):
    model=hand(c,'l',q);raw=hand_buffers(model,'l',c['rig']);skin=Surface(raw['points'],raw['faces'],raw['regions'])
    parts={i:skin.closed_patch(lambda r,i=i:r in ('finger'+str(i),'finger'+str(i)+'_tip')) for i in range(1,5)}
    results=[]
    def add(label,target,ids):
        d=target.signed_distances(skin.points[ids],robust=robust)
        results.extend({'label':label,'vertex':int(i),'point':skin.points[i],'signed':float(x),'target':target} for i,x in zip(ids,d))
    for a in range(1,5):
        for b in range(a+1,5):
            A,ai=parts[a];B,bi=parts[b];add(f'finger{a}_to_finger{b}',B,ai);add(f'finger{b}_to_finger{a}',A,bi)
    T,ti=skin.closed_patch(lambda r:r in ('thumb','thumb_tip'));R,ri=skin.closed_patch(lambda r:r not in ('thumb','thumb_tip'))
    add('thumb_to_rest',R,ti);add('rest_to_thumb',T,ri)
    return results,skin


p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
p.add_argument('--frame',type=int,default=7969);p.add_argument('--parameter',type=int,default=3);p.add_argument('--robust',action='store_true');p.add_argument('--query-index',type=int)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);saved=json.loads(Path(args.parameters).read_text());q=upgrade_parameters(saved['parameters'])[saved['frames'].index(args.frame),0]
c=build_contexts([args.frame])['contexts'][0];a,sa=observations(c,q,args.robust);changed=q.copy();changed[args.parameter]+=.0002;b,sb=observations(c,changed,args.robust)
differences=np.array([abs(x['signed']-y['signed']) for x,y in zip(a,b)]);indices=list(np.argsort(differences)[-3:][::-1]);rows=[]
if args.query_index is not None and args.query_index not in indices:indices.append(args.query_index)
for k in indices:
    pair=[]
    for result in (a[k],b[k]):
        target=result['target'];point=result['point'];near,normal,index,distance=target.tree.find_nearest(point)
        geo={'triangles':target.triangles,'points64':target.points}
        pair.append({'label':result['label'],'vertex':result['vertex'],'point':point.tolist(),'signed_nearest_feature_m':result['signed'],
            'closest_triangle':int(index),'closest_barycentric':list(barycentric(near,target.points[target.indices[index]])),
            'winding_number':winding(point,geo),
            'parity_rays':[parity(target,point,d) for d in ((.317,.547,.775),(-.571,.325,.751),(.21,-.93,.3))],
            'closed_target_self_crossings':target.crossing_gate()['proper_crossing_pairs']})
    rows.append({'query_sequence_index':int(k),'signed_change_m':float(differences[k]),'actual_query_step_m':float(np.linalg.norm(a[k]['point']-b[k]['point'])),'before_after':pair})
result={'status':'INDEPENDENT_SELF_SIGN_CLASSIFICATION_DIAGNOSIS','frame':args.frame,'side':'L','parameter':args.parameter,'rotation_step_rad':.0002,
    'maximum_skin_vertex_step_m':float(np.max(np.linalg.norm(sa.points-sb.points,axis=1))),'rows':rows,'robust_classifier':args.robust,
    'local_render_calls':0,'geometry_modified_to_match_measurement':False}
Path(args.output).write_text(json.dumps(result,indent=2)+'\n');print('SELF_SIGN_DIAGNOSIS',json.dumps(result),flush=True)
