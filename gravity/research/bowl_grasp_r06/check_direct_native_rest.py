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

rig.data.pose_position='REST';bpy.context.view_layer.update();out={}
for side,ob in objects.items():
    full=geometry(ob);fullcross=crossings(full)
    sub=next(m for m in ob.modifiers if m.type=='SUBSURF');enabled=sub.show_viewport;sub.show_viewport=False;bpy.context.view_layer.update()
    presub=geometry(ob);base=np.array([list(v.co) for v in ob.data.vertices]);actual=np.array([list(v) for v in presub['v']])
    error=float(np.max(abs(actual-base)));basecross=crossings(presub)
    sub.show_viewport=enabled
    out[side]={'native_pose_position':'REST','pre_subdivision_vs_base_max_coordinate_error_m':error,
        'base_vertices':len(presub['v']),'evaluated_vertices':len(full['v']),
        'base_self_crossings':basecross,'limit_subdivision_self_crossings':fullcross}
(ROOT/'direct_native_rest_check.json').write_text(json.dumps({'schema':'gravity-direct-rest-self-intersections/1',
    'optimizer_trials_added':0,'local_render':False,'native_path':data['native_path'],'native_sha256':data['native_sha256'],
    'verification':'Native Armature.pose_position REST, no FK matrices. Pre-SUBSURF vertices independently compared with original base data.',
    'sides':out},indent=2)+'\n')
print(json.dumps({s:{'rest_vertex_error':d['pre_subdivision_vs_base_max_coordinate_error_m'],
    'base_crossings':d['base_self_crossings']['region_pairs'],
    'subsurf_crossings':d['limit_subdivision_self_crossings']['region_pairs']} for s,d in out.items()},indent=2))
