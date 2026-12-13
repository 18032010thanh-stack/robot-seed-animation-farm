"""Persistent actual-surface evaluator for the private front-hold candidate.

No bpy.ops.render call, image input or original file write. Protocol lines begin
with GRASP_READY / GRASP_RESULT. Whole ARMATURE->limit-SUBSURF skins are used.
"""
import sys,json,time,math,hashlib,collections
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from fk import GraspFK
sys.path.insert(0,str(ROOT.parent/'thumb_port_r06'))
from thumb_port import repair_existing_thumb

fk=GraspFK();source=fk.source
bpy.ops.wm.open_mainfile(filepath=source['native_path'])
assert hashlib.sha256(Path(source['native_path']).read_bytes()).hexdigest()==source['native_sha256']
keep={'GravityV1Rig','GravityArmHand.L','GravityArmHand.R','GravityGoldBowlRoot','GravityGoldBowlClosedShell'}
keep.update(n['name'] for n in source['nails'])
for ob in list(bpy.data.objects):
    if ob.name not in keep:bpy.data.objects.remove(ob,do_unlink=True)
scene=next(s for s in bpy.data.scenes if 'GravityArmHand.L' in s.objects)
if bpy.context.window:bpy.context.window.scene=scene
rig=bpy.data.objects['GravityV1Rig'];rig.animation_data_clear();rig.matrix_world=Matrix.Identity(4)
bowlroot=bpy.data.objects['GravityGoldBowlRoot'];bowlroot.animation_data_clear();bowlroot.matrix_world=Matrix.Identity(4)
bowl=bpy.data.objects['GravityGoldBowlClosedShell']
hands={s:bpy.data.objects['GravityArmHand.'+s.upper()] for s in ('l','r')}
nails={n['name']:bpy.data.objects[n['name']] for n in source['nails']}
for ob in [*hands.values(),*nails.values(),bowl]:
    ob.animation_data_clear()
    ob.hide_render=False;ob.hide_viewport=False;ob.hide_set(False)
thumb_repair={s:repair_existing_thumb(ob,rig,source['hands'][s]['basis']) for s,ob in hands.items()}
patchgroups={}
for side,ob in hands.items():
    patchgroups[side]={}
    assert len(ob.data.vertices)==len(source['hands'][side]['vertices'])
    for digit,ids in source['hands'][side]['stable_distal_patches'].items():
        g=ob.vertex_groups.new(name='GraspStableDistal'+digit);g.add(ids,1.,'REPLACE');patchgroups[side][digit]=g.index

def mesh_geometry(ob,need_groups=False):
    deps=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles()
    M=ev.matrix_world;N=M.to_3x3().inverted().transposed()
    vertices=[M@v.co for v in me.vertices]
    normals=[(N@v.normal).normalized() for v in me.vertices]
    triangles=[tuple(t.vertices) for t in me.loop_triangles]
    groups=[{g.group:g.weight for g in v.groups} for v in me.vertices] if need_groups else None
    ev.to_mesh_clear()
    coords=np.array([list(p) for p in vertices])
    return {'v':vertices,'n':normals,'t':triangles,'g':groups,
            'bounds':(coords.min(0),coords.max(0)),
            'tree':BVHTree.FromPolygons(vertices,triangles,all_triangles=True)}

def parity_votes(geometry,point):
    # Bounds are an exact early-out for a closed surface, not a distance or
    # hand-shape proxy. Corner face normals NEVER decide the global sign.
    p=np.array(point);lo,hi=geometry['bounds']
    if np.any(p<lo-1e-8) or np.any(p>hi+1e-8):return [False,False,False]
    return [inside(geometry['tree'],point,Vector(axis)) for axis in
            [(.813172,.271913,.514931),(-.361827,.921763,.140229),(.22391,-.41878,.88092)]]

def distances(points,geometry):
    d=[];nearest_normals=[]
    for p in points:
        q,n,idx,length=geometry['tree'].find_nearest(p)
        sign=-1. if sum(parity_votes(geometry,p))>=2 else 1.
        d.append(sign*length);nearest_normals.append(n)
    return np.array(d),nearest_normals

def inside(tree,point,direction=Vector((.813172,.271913,.514931))):
    origin=point.copy();direction=direction.normalized();count=0
    for _ in range(30):
        p,n,i,d=tree.ray_cast(origin,direction,10.)
        if p is None:break
        count+=1;origin=p+direction*1e-5
    return bool(count%2)

def crossing_pairs(a,b,self_test=False,limit=80):
    count=0;samples=[]
    for ia,ib in a['tree'].overlap(b['tree']):
        ta=a['t'][ia];tb=b['t'][ib]
        if self_test and (ia>=ib or set(ta).intersection(tb)):continue
        av=[a['v'][j] for j in ta];bv=[b['v'][j] for j in tb]
        found=False;hitpoint=None
        for poly,tri in ((av,bv),(bv,av)):
            for p,q in zip(poly,poly[1:]+poly[:1]):
                d=q-p;length=d.length
                if length<1e-9:continue
                hit=intersect_ray_tri(*tri,d.normalized(),p,True)
                if hit is not None and 2e-5<(hit-p).length<length-2e-5:
                    found=True;hitpoint=hit;break
            if found:break
        if found:
            count+=1
            if len(samples)<8:samples.append({'face_a':int(ia),'face_b':int(ib),'point':list(hitpoint)})
            if count>=limit:break
    return {'count_up_to_limit':count,'limit':limit,'truncated':count>=limit,'samples':samples}

def source_visibility(point,trees,cam=Vector((0,-3,.30))):
    d=point-cam;length=d.length
    for tree in trees:
        hit,_,_,_=tree.ray_cast(cam,d/length,max(0,length-.0003))
        if hit is not None:return False
    return True

bpy.context.view_layer.update();bg=mesh_geometry(bowl)
static_indices=None;initial_params=fk.initial()[0]
evaluations=0

# A causal regression check runs before the corrected optimizer can connect.
previous=json.loads((ROOT.parent/'bowl_grasp_r06/invalid_sign_trial/candidate_diagnosis.json').read_text())
outside=Vector(previous['baseline']['sides']['l']['worst_closest_face_queries'][0]['point'])
inside_thumb=Vector(previous['baseline']['sides']['r']['worst_closest_face_queries'][0]['point'])
precheck={}
for name,p,expected in [('known_outside_upper_arm',outside,False),('known_inside_thumb',inside_thumb,True)]:
    votes=parity_votes(bg,p);signed,_=distances([p],bg)
    precheck[name]={'point':list(p),'three_ray_votes':votes,'inside':sum(votes)>=2,
                    'signed_gap_m':float(signed[0]),'expected_inside':expected}
    assert precheck[name]['inside']==expected
assert precheck['known_outside_upper_arm']['signed_gap_m']>0
assert precheck['known_inside_thumb']['signed_gap_m']<0
(ROOT/'corrected_evaluator_precheck.json').write_text(json.dumps({
    'status':'PASS_CAUSAL_SIGN_REGRESSION_ONLY','local_render':False,
    'method':'closed-shell three-ray parity determines sign; nearest surface distance provides magnitude',
    'checks':precheck},indent=2)+'\n')

def evaluate(params,detail=False):
    global evaluations,static_indices
    started=time.monotonic();mats,info=fk.pose(params)
    for i,name in enumerate(fk.names):
        rest=rig.data.bones[name];par=rest.parent.name if rest.parent else None
        kw={'parent_matrix':Matrix(mats[fk.index[par]].tolist()),'parent_matrix_local':rig.data.bones[par].matrix_local} if par else {}
        rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(Matrix(mats[i].tolist()),rest.matrix_local,invert=True,**kw)
    bpy.context.view_layer.update()
    geos={s:mesh_geometry(ob,need_groups=static_indices is None) for s,ob in hands.items()}
    if static_indices is None:
        static_indices={}
        for side,ob in hands.items():
            groups=geos[side]['g']
            pads={d:[i for i,g in enumerate(groups) if g.get(gi,0)>.05] for d,gi in patchgroups[side].items()}
            support_g=[ob.vertex_groups[n].index for n in ('GravityPadPalm','GravityPadThumb')]
            support=[i for i,g in enumerate(groups) if any(g.get(gi,0)>.30 for gi in support_g)]
            digitbones={g.index for g in ob.vertex_groups if g.name in rig.data.bones and g.name.startswith(('finger','thumb.','hand.'))}
            handids=[i for i,g in enumerate(groups) if sum(w for k,w in g.items() if k in digitbones)>.6]
            labels=[]
            for weights in groups:
                bone_weights={ob.vertex_groups[k].name:w for k,w in weights.items() if ob.vertex_groups[k].name in rig.data.bones}
                dominant=max(bone_weights,key=bone_weights.get)
                label=dominant.split('.')[0]
                if label=='hand':label='palm'
                elif label.startswith('forearm'):label='forearm'
                labels.append(label)
            static_indices[side]={'pads':pads,'support':support,'handids':handids,'regions':labels}
    residual=[];report={'sides':{},'nails':{},'support_pose':info}
    for side,geo in geos.items():
        ds,nb=distances(geo['v'],bg);other='r' if side=='l' else 'l'
        do,no=distances(geo['v'],geos[other])
        # All evaluated skin vertices, including palms/thumbs/intermediate
        # phalanges and arm support: exact mesh nearest queries, not radial gaps.
        residual.extend((np.maximum(.0004-ds,0)/.003).tolist())
        residual.extend((np.maximum(.0004-do,0)/.003).tolist())
        side_report={'vertices':len(geo['v']),'minimum_signed_bowl_gap_m':float(ds.min()),
           'minimum_signed_other_hand_gap_m':float(do.min()),'contacts':{},
           'negative_bowl_vertices':int((ds<-.0005).sum()),'negative_other_vertices':int((do<-.0005).sum())}
        for digit,ids in static_indices[side]['pads'].items():
            ids=np.array(ids);order=ids[np.argsort(abs(ds[ids]))[:6]]
            gaps=ds[order]
            dots=np.array([geo['n'][int(i)].dot(nb[int(i)]) for i in order])
            required=digit in ('2','3')
            if required:
                residual.extend(((gaps-.0012)/.004).tolist())
                residual.extend((np.maximum(dots+.60,0)*.8).tolist())
            else:
                residual.extend((np.maximum(abs(gaps)-.015,0)/.025).tolist())
                residual.extend((np.zeros(len(gaps))).tolist())
            side_report['contacts'][digit]={'required':required,'patch_vertex_count':len(ids),
                'selected_surface_vertices':order.tolist(),'gaps_m':gaps.tolist(),'opposed_normal_dots':dots.tolist()}
        support=np.array(static_indices[side]['support']);order=support[np.argsort(abs(ds[support]))[:6]]
        support_gaps=ds[order];dots=np.array([geo['n'][int(i)].dot(nb[int(i)]) for i in order])
        residual.extend(((support_gaps-.0012)/.006).tolist())
        residual.extend((np.maximum(dots+.45,0)*.6).tolist())
        side_report['palm_or_thumb_support']={'selected_surface_vertices':order.tolist(),
                    'gaps_m':support_gaps.tolist(),'opposed_normal_dots':dots.tolist()}
        report['sides'][side]=side_report
    nailgeos={name:mesh_geometry(ob) for name,ob in nails.items()}
    for name,geo in nailgeos.items():
        side='l' if name.endswith('.L') else 'r';skin=geos[side]
        ds,normals=distances(geo['v'],skin)
        residual.extend((np.maximum(-.0003-ds,0)/.003).tolist())
        residual.extend((np.maximum(ds-.004,0)/.008).tolist())
        centre=sum(geo['v'],Vector())/len(geo['v']);_,normal,_,_=skin['tree'].find_nearest(centre)
        view=(Vector((0,-3,.3))-centre).normalized();facing=normal.dot(view)
        residual.append(max(.25-facing,0)*2.)
        report['nails'][name]={'minimum_skin_gap_m':float(ds.min()),'maximum_skin_gap_m':float(ds.max()),
                             'dorsal_facing_dot':float(facing),'centre':list(centre)}
    # Preserve compact source-like articulation with a weak prior; actual
    # surface and facing conditions determine acceptance independently.
    residual.extend(((np.asarray(params)-initial_params)*.035).tolist())
    evaluations+=1;report.update({'evaluation':evaluations,'seconds':time.monotonic()-started,
       'residual_count':len(residual),'sum_squared_residual':float(np.dot(residual,residual)),
       'local_render':False,'full_evaluated_surfaces':True})
    if detail:
        report['native_pose_max_error']=max(float(np.max(abs(np.array(rig.pose.bones[n].matrix)-mats[i]))) for i,n in enumerate(fk.names))
        report['hand_bowl_crossings']={s:crossing_pairs(g,bg) for s,g in geos.items()}
        report['hand_hand_crossings']=crossing_pairs(geos['l'],geos['r'])
        report['self_crossings']={s:crossing_pairs(g,g,True) for s,g in geos.items()}
        for side,geo in geos.items():
            d,_=distances(geo['v'],bg)
            actual=[i for i,gap in enumerate(d) if gap<-.0005]
            report['sides'][side]['parity_confirmed_vertices_inside_bowl_shell']=len(actual)
            report['sides'][side]['inside_closed_bowl_regions']=dict(collections.Counter(static_indices[side]['regions'][i] for i in actual))
        for name,nail in nailgeos.items():
            side='l' if name.endswith('.L') else 'r'
            centre=sum(nail['v'],Vector())/len(nail['v'])
            report['nails'][name]['canonical_front_visible']=source_visibility(centre,[bg['tree'],geos['l']['tree'],geos['r']['tree']])
        report['bone_matrices_bowl_local']=mats.tolist()
        report['evaluated_surfaces']={s:{'vertices':[list(v) for v in g['v']],
                 'triangles':[list(t) for t in g['t']]} for s,g in geos.items()}
    return {'residual':residual,'report':report}

print('GRASP_READY '+json.dumps({'blender':bpy.app.version_string,'native_sha256':source['native_sha256'],
    'bone_count':len(fk.names),'subdivision':source['hands']['l']['subdivision'],'nails':len(nails),
    'thumb_cage':{s:{k:v[k] for k in ['version','max_thumb_displacement_m','max_non_thumb_displacement_m','polygon_indices_identical']} for s,v in thumb_repair.items()},
    'native_bind_frames':'FULL_OLD_TO_NEW_ANATOMICAL_FRAME_MAPPING',
    'corrected_sign_precheck':precheck,'signed_distance_method':'3ray_parity_not_closest_face_normal'}),flush=True)
for line in sys.stdin:
    try:
        msg=json.loads(line)
        if msg.get('command')=='quit':break
        result=evaluate(msg['parameters'],bool(msg.get('detail',False)))
        print('GRASP_RESULT '+json.dumps(result,separators=(',',':')),flush=True)
    except Exception as exc:
        import traceback
        print('GRASP_ERROR '+json.dumps({'error':str(exc),'traceback':traceback.format_exc()}),flush=True)
