"""Read-only classification of the corrected-sign candidate and bind-frame bug.

No optimization, new contact hypothesis, camera change or image rendering.
The second geometry evaluation changes only the mathematically verified
forearm-twist sign; the finger/hand parameters and all rest anatomy stay fixed.
"""
import json,sys,hashlib,collections,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from transport import axis_rotation,unit
data=json.loads((ROOT/'anatomy.json').read_text());pose=json.loads((ROOT/'front_hold_pose.json').read_text())
bpy.ops.wm.open_mainfile(filepath=data['native_path'])
keep={'GravityV1Rig','GravityArmHand.L','GravityArmHand.R','GravityGoldBowlRoot','GravityGoldBowlClosedShell'}
for ob in list(bpy.data.objects):
    if ob.name not in keep:bpy.data.objects.remove(ob,do_unlink=True)
scene=next(s for s in bpy.data.scenes if 'GravityArmHand.L' in s.objects)
if bpy.context.window:bpy.context.window.scene=scene
rig=bpy.data.objects['GravityV1Rig'];rig.animation_data_clear();rig.matrix_world=Matrix.Identity(4)
bowlroot=bpy.data.objects['GravityGoldBowlRoot'];bowlroot.animation_data_clear();bowlroot.matrix_world=Matrix.Identity(4)
objects={s:bpy.data.objects['GravityArmHand.'+s.upper()] for s in ['l','r']}
for ob in [*objects.values(),bpy.data.objects['GravityGoldBowlClosedShell']]:
    ob.animation_data_clear();ob.hide_viewport=False;ob.hide_set(False)

def geometry(ob):
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles();M=ev.matrix_world
    v=[M@x.co for x in me.vertices];t=[tuple(x.vertices) for x in me.loop_triangles]
    groups=[{ob.vertex_groups[g.group].name:g.weight for g in x.groups} for x in me.vertices]
    ev.to_mesh_clear()
    return {'v':v,'t':t,'g':groups,'tree':BVHTree.FromPolygons(v,t,all_triangles=True),'matrix_world':list(map(list,M))}

def inside(tree,point):
    answers=[]
    for xyz in [(.813172,.271913,.514931),(-.361827,.921763,.140229),(.22391,-.41878,.88092)]:
        origin=point.copy();direction=Vector(xyz).normalized();count=0
        for _ in range(40):
            hit,_,_,_=tree.ray_cast(origin,direction,10)
            if hit is None:break
            count+=1;origin=hit+direction*1e-5
        answers.append(bool(count%2))
    return answers

def region(g):
    boneweights={n:w for n,w in g.items() if n in rig.data.bones}
    n=max(boneweights,key=boneweights.get)
    if n.startswith('finger'):return n.split('.')[0]
    if n.startswith('thumb.'):return 'thumb'
    if n.startswith('hand.'):return 'palm'
    if n.startswith('forearm'):return 'forearm'
    if n.startswith('upper_arm'):return 'upper_arm'
    return n

def crossings(g,limit=1000):
    counts=collections.Counter();n=0;examples=[]
    for ia,ib in g['tree'].overlap(g['tree']):
        a,b=g['t'][ia],g['t'][ib]
        if ia>=ib or set(a).intersection(b):continue
        A=[g['v'][i] for i in a];B=[g['v'][i] for i in b];hit=None
        for points,tri in [(A,B),(B,A)]:
            for p,q in zip(points,points[1:]+points[:1]):
                d=q-p;length=d.length
                if length<1e-9:continue
                h=intersect_ray_tri(*tri,d.normalized(),p,True)
                if h is not None and 2e-5<(h-p).length<length-2e-5:hit=h;break
            if hit is not None:break
        if hit is not None:
            ra=collections.Counter(region(g['g'][i]) for i in a).most_common(1)[0][0]
            rb=collections.Counter(region(g['g'][i]) for i in b).most_common(1)[0][0]
            key=' / '.join(sorted([ra,rb]));counts[key]+=1;n+=1
            if len(examples)<12:examples.append({'regions':key,'triangle_a':ia,'triangle_b':ib,'position':list(hit)})
            if n>=limit:break
    return {'proper_crossings_up_to_limit':n,'limit':limit,'truncated':n>=limit,'region_pairs':dict(counts),'examples':examples}

names=pose['bone_names'];indices={n:i for i,n in enumerate(names)}
def apply(matrices):
    for i,n in enumerate(names):
        rest=rig.data.bones[n];parent=rest.parent.name if rest.parent else None
        kw={'parent_matrix':Matrix(matrices[indices[parent]].tolist()),'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
        rig.pose.bones[n].matrix_basis=rest.convert_local_to_pose(Matrix(matrices[i].tolist()),rest.matrix_local,invert=True,**kw)
    bpy.context.view_layer.update()

def evaluate(matrices):
    apply(matrices);bowl=geometry(bpy.data.objects['GravityGoldBowlClosedShell']);sides={}
    for s,ob in objects.items():
        g=geometry(ob);nearest=[];regions=collections.Counter();uncertain=0;negative=0;inside_count=0
        for i,p in enumerate(g['v']):
            q,n,face,d=bowl['tree'].find_nearest(p);signed=-d if (p-q).dot(n)<-1e-9 else d
            if signed<-.0005:
                negative+=1;votes=inside(bowl['tree'],p);is_inside=sum(votes)>=2
                if len(set(votes))>1:uncertain+=1
                if is_inside:regions[region(g['g'][i])]+=1;inside_count+=1
                nearest.append({'id':i,'region':region(g['g'][i]),'point':list(p),'signed_closest_face_gap_m':signed,
                    'nearest_point':list(q),'face_normal':list(n),'nearest_face':face,'inside_3ray_votes':votes})
        nearest.sort(key=lambda x:x['signed_closest_face_gap_m'])
        sides[s]={'evaluated_vertices':len(g['v']),'negative_closest_face_sign_count':negative,
            'three_ray_inside_count':inside_count,'three_ray_inside_regions':dict(regions),'disagreed_inside_votes':uncertain,
            'worst_closest_face_queries':nearest[:5], 'self_crossings':crossings(g),'object_world_matrix':g['matrix_world']}
    return {'sides':sides,'bowl_world_matrix':bowl['matrix_world'],
        'bowl_world_bounds':[np.array([list(v) for v in bowl['v']]).min(0).tolist(),np.array([list(v) for v in bowl['v']]).max(0).tolist()]}

from fk import GraspFK
from bind_frame_correction import correct_support_bind
fk=GraspFK();baseline=np.array(pose['bone_matrices_bowl_local']);fixed,binding=correct_support_bind(baseline,pose['wrist_and_support'],fk)
receipt=json.loads((ROOT/'front_hold_receipt.json').read_text())
assert receipt['schema']=='gravity-bowl-local-front-hold-native/2'
rest=np.array([b['matrix'] for b in data['bones']])
out={'schema':'gravity-corrected-front-hold-region-diagnosis/1','optimizer_trials_added':0,
    'native_geometry_evaluations':3,'production_source_edits':False,'local_image_render':False,
    'source_pose_sha256':hashlib.sha256((ROOT/'front_hold_pose.json').read_bytes()).hexdigest(),
    'bind_frame_correction':binding,'native_rest':evaluate(rest),
    'optimized_corrected_sign':evaluate(baseline),'bind_only_correction':evaluate(fixed),
    'limits':['Rest-pose bowl collision is not interpreted because a rest actor is not a bowl-local grasp; rest SELF-crossings alone diagnose native topology.',
        'No contact parameter changed after optimizer. Bind mapping changes only upper arm/forearm/twist matrices, preserving all58 bone rest lengths.',
        'Global sign requires closed-shell parity; nearest-face sign is retained in diagnostic fields only to expose the historical bug.',
        'This deterministic correction is not another optimizer trial and does not certify a feasible source grasp.']}
(ROOT/'corrected_candidate_diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
(ROOT/'bind_corrected_pose.json').write_text(json.dumps({'status':'DETERMINISTIC_BIND_CORRECTION_ONLY_NOT_CONTACT_APPROVED',
    'bone_names':names,'bone_matrices_bowl_local':fixed.tolist(),'parameters_unchanged':pose['parameters'],
    'origin_pose_sha256':out['source_pose_sha256'],'bind_frame_correction':binding},indent=2)+'\n')
print(json.dumps({'status':'THREE_NATIVE_GEOMETRY_CHECKS_NO_OPTIMIZATION',
    'inside':{phase:{s:r['three_ray_inside_regions'] for s,r in out[phase]['sides'].items()} for phase in ['optimized_corrected_sign','bind_only_correction']},
    'self_crossings':{phase:{s:r['self_crossings']['region_pairs'] for s,r in out[phase]['sides'].items()} for phase in ['native_rest','optimized_corrected_sign','bind_only_correction']}},indent=2))
