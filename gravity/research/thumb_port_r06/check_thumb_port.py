"""One thumb construction candidate, native REST gates, no rendering/solve."""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
import bpy,bmesh
from mathutils import Matrix
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from thumb_port import repair_existing_thumb
import geometry_checks as check
anatomy=json.loads((ROOT.parent/'bowl_grasp_r06/anatomy.json').read_text())
bpy.ops.wm.open_mainfile(filepath=anatomy['native_path'])
assert hashlib.sha256(Path(anatomy['native_path']).read_bytes()).hexdigest()==anatomy['native_sha256']
keep={'GravityV1Rig','GravityArmHand.L','GravityArmHand.R'}
for ob in list(bpy.data.objects):
    if ob.name not in keep:bpy.data.objects.remove(ob,do_unlink=True)
scene=next(s for s in bpy.data.scenes if 'GravityArmHand.L' in s.objects)
if bpy.context.window:bpy.context.window.scene=scene
rig=bpy.data.objects['GravityV1Rig'];rig.animation_data_clear();rig.matrix_world=Matrix.Identity(4);rig.data.pose_position='REST';check.rig=rig
bone_before={b.name:(np.array(b.matrix_local).tolist(),list(b.head_local),list(b.tail_local)) for b in rig.data.bones}
result={};geometry={};failures=[]
for side in ['l','r']:
    ob=bpy.data.objects['GravityArmHand.'+side.upper()];ob.animation_data_clear();ob.hide_viewport=False;ob.hide_set(False)
    before_weights=[[[g.group,g.weight] for g in v.groups] for v in ob.data.vertices]
    receipt=repair_existing_thumb(ob,rig,anatomy['hands'][side]['basis'])
    bpy.context.view_layer.update();full=check.geometry(ob);fullcross=check.crossings(full)
    sub=next(m for m in ob.modifiers if m.type=='SUBSURF');enabled=sub.show_viewport;sub.show_viewport=False;bpy.context.view_layer.update()
    presub=check.geometry(ob);basecross=check.crossings(presub);base=np.array([list(v.co) for v in ob.data.vertices])
    resterror=float(np.max(abs(np.array([list(v) for v in presub['v']])-base)))
    sub.show_viewport=enabled
    bm=bmesh.new();bm.from_mesh(ob.data)
    nonmanifold=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
    after_weights=[[[g.group,g.weight] for g in v.groups] for v in ob.data.vertices]
    euler=len(ob.data.vertices)-len(ob.data.edges)+len(ob.data.polygons)
    facts={'base_vertices':len(presub['v']),'base_faces':len(ob.data.polygons),'evaluated_vertices':len(full['v']),
        'edge_nonmanifold_count':nonmanifold,'euler':euler,'signed_volume_m3':volume,
        'deform_and_semantic_weights_identical':before_weights==after_weights,
        'native_REST_pre_subsurf_max_error_m':resterror,
        'base_self_crossings':basecross,'limit_subdivision_self_crossings':fullcross}
    for key,condition in [('closed_manifold',nonmanifold==0 and euler==2),('positive_volume',volume>0),
        ('base_no_proper_triangle_crossings',basecross['proper_crossings_up_to_limit']==0),
        ('subsurf_no_proper_triangle_crossings',fullcross['proper_crossings_up_to_limit']==0),
        ('native_rest_binding',resterror<1e-6),('weights_identical',before_weights==after_weights)]:
        if not condition:failures.append(side+'_'+key)
    result[side]={'construction':receipt,'gates':facts}
    geometry[side]={'source_object':ob.name,'source_base_vertex_count':len(ob.data.vertices),
        'changed_vertex_coordinates':{str(i):list(ob.data.vertices[i].co) for i in receipt['changed_thumb_vertices']},
        'faces_and_all_other_vertices_unchanged':True,'source_anatomy_sha256':hashlib.sha256((ROOT.parent/'bowl_grasp_r06/anatomy.json').read_bytes()).hexdigest()}
bone_after={b.name:(np.array(b.matrix_local).tolist(),list(b.head_local),list(b.tail_local)) for b in rig.data.bones}
if bone_before!=bone_after:failures.append('native_bones_changed')
report={'schema':'gravity-private-thumb-port-repair/1','status':'REJECTED_REST_GEOMETRY_GATES' if failures else 'PASS_REST_ONLY_GRASP_AND_VISUAL_UNAPPROVED',
    'candidate_count':1,'optimization_trials':0,'source_native_sha256':anatomy['native_sha256'],
    'retained_58bones_exact':bone_before==bone_after and len(bone_after)==58,
    'source_commit':anatomy['source_commit'],'source_id':anatomy['source_id'],'sides':result,'hard_failures':failures,
    'local_render':False,'grasp_solver_run':False,'production_edited':False,
    'scope':['REST construction only. Closed genus-zero topology alone does not qualify the asset.',
        'All nonadjacent proper triangle crossings are tested before and after native limit SUBSURF.',
        'Rest gate cannot certify posed thumb joints, actual bowl contact, source silhouette or motion.',
        'Native semantic pad weights retained; contact identity must be checked on the changed actual surface.'],
    'source_hashes':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['thumb_port.py','geometry_checks.py','check_thumb_port.py']}}
(ROOT/'rest_geometry_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
(ROOT/'candidate_geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
print(json.dumps({'status':report['status'],'hard_failures':failures,
    'crossings':{s:{'base':d['gates']['base_self_crossings']['region_pairs'],'subsurf':d['gates']['limit_subdivision_self_crossings']['region_pairs']} for s,d in result.items()}},indent=2))
