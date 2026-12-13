"""Isolated R15 actor: actual evaluated contacts and saved46-frame replay.
The saved R14 environment/camera remains unchanged; this is not joint R15
camera validation or a rendered likeness/motion pass.
"""
import bpy,sys,json,math,hashlib,random,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;ROOT=P.parents[1];WORK=ROOT.parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(P))
import office_actors
from research.cup_contact_reassessment_r10d.inspect_native import triangle_crossings
start=time.perf_counter();scene=bpy.context.scene
source=Path(bpy.data.filepath);base_sha=hashlib.sha256(source.read_bytes()).hexdigest()
for o in list(bpy.data.objects):
 if o.name.startswith(('OFFICE HERO','OFFICE PROTAGONIST','OFFICE native impact star')):bpy.data.objects.remove(o,do_unlink=True)
scene.frame_set(309)
pair=office_actors.build(scene,{'camera':scene.camera,'contract':{'source_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'}})
rows=[];expected={};names={k:pair[k]['rig'].name for k in ('hero','protagonist')}
def geo(o,deps,invhead):
 e=o.evaluated_get(deps);m=e.to_mesh();m.calc_loop_triangles()
 pts=[e.matrix_world@v.co for v in m.vertices];tris=[tuple(t.vertices) for t in m.loop_triangles];e.to_mesh_clear()
 local=[invhead@p for p in pts];tree=BVHTree.FromPolygons(local,tris,all_triangles=True)
 return {'points':local,'triangles':tris,'tree':tree,'minimum_head_signed_m':tree.find_nearest(Vector())[3]-.30}
def crossings(a,b,same=False):
 count=coplanar=0
 for i,j in a['tree'].overlap(b['tree']):
  if same and (i>=j or set(a['triangles'][i])&set(b['triangles'][j])):continue
  hits,co=triangle_crossings([tuple(a['points'][q]) for q in a['triangles'][i]],[tuple(b['points'][q]) for q in b['triangles'][j]])
  count+=bool(hits);coplanar+=co
 return {'proper_triangle_crossings':count,'coplanar_candidates':coplanar}
for frame in range(309,355):
 scene.frame_set(frame);state=office_actors.set_frame(pair,frame,keyframe=True)
 deps=bpy.context.evaluated_depsgraph_get();invhead=pair['protagonist']['head'].matrix_world.inverted()
 meshes={o.name:geo(o,deps,invhead) for o in pair['hero']['objects'] if o.type=='MESH' and not o.name.endswith('_outline') and any(s in o.name for s in ('neck-grip palm','grip finger','opposing grip thumb','anatomical arm L'))}
 row={'frame':frame,'hidden':state['source_occlusion_hidden'],'point_gap_m':state['native_grip_neck_gap_m'],
  'pose_residuals':state['pose_residuals'],'head_center_native_px':state['protagonist_head_native_center_px'],
  'head_center_source_px':state['protagonist_head_source_px'],'contact_target_body':state['neck_grip_local_surface_target'],
  'surface_minimum_head_signed_m':{n:g['minimum_head_signed_m'] for n,g in meshes.items()},
  'self_crossings':{n:crossings(g,g,True) for n,g in meshes.items()},'digit_crossings':{}}
 digits=[n for n in meshes if 'grip finger' in n or 'opposing grip thumb' in n]
 for i,n in enumerate(digits):
  for m in digits[i+1:]:row['digit_crossings'][n+' / '+m]=crossings(meshes[n],meshes[m])
 rows.append(row)
 expected[frame]={role:{b.name:[list(pair[role]['rig'].matrix_world@b.head),list(pair[role]['rig'].matrix_world@b.tail)] for b in pair[role]['rig'].pose.bones} for role in names}
 print('R15',frame,'hidden',row['hidden'],'arm_head',round(meshes['OFFICE HERO anatomical arm L']['minimum_head_signed_m'],5),
  'self',sum(v['proper_triangle_crossings'] for v in row['self_crossings'].values()),
  'digits',sum(v['proper_triangle_crossings'] for v in row['digit_crossings'].values()),flush=True)
for action in bpy.data.actions:
 for curve in action.fcurves:
  for point in curve.keyframe_points:point.interpolation='CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
scene.frame_set(330);out=WORK/'office_research/office_actor_r15_staging_candidate.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);blend_sha=hashlib.sha256(out.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);scene=bpy.context.scene
order=list(range(309,355));random.Random(2510).shuffle(order);error=0.;visible=[]
for frame in order:
 scene.frame_set(frame)
 for role,name in names.items():
  rig=bpy.data.objects[name]
  for bone in rig.pose.bones:
   old=expected[frame][role][bone.name]
   error=max(error,(rig.matrix_world@bone.head-Vector(old[0])).length,(rig.matrix_world@bone.tail-Vector(old[1])).length)
 row=rows[frame-309];head=bpy.data.objects['OFFICE PROTAGONIST circular adult head'];visible.append(bool(head.hide_render)==row['hidden'])
active=[r for r in rows if not r['hidden']]
receipt={'schema':'gravity.office-r15.coupled-staging-native.v1','status':'COUPLED_STAGE_BEFORE_C1_NOT_RENDERED_NOT_APPROVED',
 'baseline_actual_blend_sha256':base_sha,'candidate_sha256':hashlib.sha256((P/'office_actors.py').read_bytes()).hexdigest(),
 'constraint_helper_sha256':hashlib.sha256((P/'office_grip_constraints_r15.py').read_bytes()).hexdigest(),
 'source_camera_scope':'Frozen R15 C+D environment with its actual saved46 camera/light/effect states; coupled R15 actor candidate. C1 surface/attachments are not yet installed in this receipt.',
 'render_calls':0,'runtime_changed':False,'frame_count':46,'rows':rows,
 'visible_max_point_gap_m':max(r['point_gap_m'] for r in active),
 'visible_minimum_hand_head_signed_m':min(d for r in active for n,d in r['surface_minimum_head_signed_m'].items() if 'anatomical arm' not in n),
 'visible_minimum_arm_head_signed_m':min(r['surface_minimum_head_signed_m']['OFFICE HERO anatomical arm L'] for r in active),
 'visible_self_crossings':sum(v['proper_triangle_crossings'] for r in active for v in r['self_crossings'].values()),
 'visible_digit_crossings':sum(v['proper_triangle_crossings'] for r in active for v in r['digit_crossings'].values()),
 'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_shuffled_bone_replay_max_m':error,
 'saved_visibility_matches':all(visible),'elapsed_seconds':time.perf_counter()-start,
 'G1':False,'G2':False,'G3':False}
(P/'native_candidate_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('R15_NATIVE_SUMMARY',json.dumps({k:v for k,v in receipt.items() if k!='rows'}),flush=True)
