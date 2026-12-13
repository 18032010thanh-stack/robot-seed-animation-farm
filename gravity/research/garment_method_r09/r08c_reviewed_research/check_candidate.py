"""One bounded two-shot pre-roll/cache and six-pose structural check; no rendering."""
import sys,time,json,hashlib,math
from pathlib import Path
from collections import Counter
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
BASE=Path('/workspace/scratch/21938aeb3c20');MAIN=BASE/'gravity_repo/gravity';OUT=BASE/'private_qa/r08c_garment_candidate'
sys.path.insert(0,str(MAIN/'legacy_contours'));sys.path.insert(0,str(MAIN));sys.path.insert(0,str(OUT))
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose
from volumetric.materials import make_materials,add_outline
from volumetric.camera import make_camera,set_camera
from volumetric.cup_stage import cup_state
from garment_cage import replace_garment
from garment_bake import bake_shot,coords
start=time.monotonic();all_results=[]
def meshhash(obj):return hashlib.sha256(json.dumps([[float(x) for x in v.co] for v in obj.data.vertices]).encode()).hexdigest()
def pixel(scene,point):
 v=world_to_camera_view(scene,scene.camera,point);return [v.x*1920,(1-v.y)*1080,v.z]
def tree(obj):
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();verts=[ev.matrix_world@v.co for v in me.vertices];faces=[tuple(f.vertices) for f in me.polygons];ev.to_mesh_clear();return BVHTree.FromPolygons(verts,faces)
for shot,first,last,risks in [('rise',8058,8117,[8058,8064,8117]),('cup',7954,7994,[7954,7969,7994])]:
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
 actor=build_actor(make_materials());rig=actor['rig'];camera=make_camera(scene);bodyhash={o.name:meshhash(o) for o in actor['objects'] if o.name not in ['GravityShirt','GravityNeckBinding'] and not o.name.startswith('GravityCuffBinding')};rest={b.name:[list(b.head_local),list(b.tail_local),b.parent.name if b.parent else None] for b in rig.data.bones}
 state=replace_garment(actor);shirt=state['shirt'];edges=Counter()
 for p in shirt.data.polygons:
  ids=list(p.vertices)
  for a,b in zip(ids,ids[1:]+ids[:1]):edges[tuple(sorted([a,b]))]+=1
 topology={'vertices':len(shirt.data.vertices),'faces':len(shirt.data.polygons),'edges':len(edges),'euler':len(shirt.data.vertices)-len(edges)+len(shirt.data.polygons),'boundary_edges':sum(n==1 for n in edges.values()),'nonmanifold_edges_gt2':sum(n>2 for n in edges.values())}
 print('R08_PATTERN_BUILT',shot,json.dumps(state['receipt']),json.dumps(topology),flush=True)
 assert len(rig.data.bones)==58 and not topology['nonmanifold_edges_gt2']
 (OUT/(shot+'_neutral_rest_gate.json')).write_text(json.dumps(state['neutral_clearance'],indent=2)+'\n')
 if state['neutral_clearance']['status']!='REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS':
  bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(shot+'_neutral_rest_rejected.blend')),compress=True)
  raise RuntimeError('Neutral rest has deep intersections: do not bake or render')
 bake=bake_shot(actor,state,shot,first,last,set_pose,cup_state,OUT/shot)
 # Check reverse playback against exact captured native cloth samples.
 deferred=[]
 for m in shirt.modifiers:deferred.append((m,m.show_viewport));m.show_viewport=False
 replay=[]
 for f in reversed(risks):
  scene.frame_set(f);bpy.context.view_layer.update();actual=coords(shirt);expected=state['baked_samples'][f-first];error=max((a-b).length for a,b in zip(actual,expected));replay.append({'frame':f,'max_local_cache_error_m':error});assert error<1e-6
 for m,shown in deferred:m.show_viewport=shown
 # Only after cache conversion, build a derivative outline with no livecloth.
 hull=add_outline(shirt,.018);assert all(m.type!='CLOTH' for m in hull.modifiers)
 rows=[]
 for f in risks:
  scene.frame_set(f);set_camera(camera,f,shot);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();ev=shirt.evaluated_get(deps);mesh=ev.to_mesh();areas=[p.area for p in mesh.polygons];verts=[ev.matrix_world@v.co for v in mesh.vertices];finite=all(math.isfinite(x) for v in verts for x in v);ev.to_mesh_clear()
  pt=tree(bpy.data.objects['GravityConnectedPants']);tt=tree(bpy.data.objects['GravityTorsoNeck']);proxies=[]
  # Free-front cage vertices, semantic material area; signed gaps are proxies.
  sample=state['baked_samples'][f-first]
  for i,pin in enumerate(state['pins']):
   if pin!=0 or i>=17*6:continue
   w=shirt.matrix_world@sample[i];gaps=[]
   for name,t in [('pants',pt),('torso',tt)]:
    q,n,index,d=t.find_nearest(w)
    if q is not None:gaps.append({'surface':name,'signed_normal_gap':float((w-q).dot(n)),'nearest_distance':float(d)})
   proxies.append({'vertex':i,'pixel':pixel(scene,w),'nearest':gaps})
  rows.append({'frame':f,'evaluated_vertices':len(verts),'all_finite':finite,'zero_area_faces':sum(a<1e-10 for a in areas),'minimum_area':min(areas),'world_z_bounds':[min(v.z for v in verts),max(v.z for v in verts)],'head_pixel':pixel(scene,actor['head'].matrix_world.translation),'free_front_contact_proxies':proxies,'negative_nearest_normal_gap_count':sum(any(g['signed_normal_gap']<-.004 for g in p['nearest']) for p in proxies),'qualification':'Nearest-normal signs are not a full collision or visible-source approval.'})
 assert rest=={b.name:[list(b.head_local),list(b.tail_local),b.parent.name if b.parent else None] for b in rig.data.bones}
 assert bodyhash=={o.name:meshhash(o) for o in actor['objects'] if o.name in bodyhash}
 output=OUT/shot/(shot+'_cached_absolute.blend');bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
 result={'shot':shot,'pattern':state['receipt'],'topology':topology,'bake':bake,'risk_poses':rows,'reverse_replay':replay,'retained_bone_count':58,'retained_rest_bones_exact':True,'retained_other_mesh_coordinates_exact':True,'garment_live_cloth_modifiers':sum(m.type=='CLOTH' for m in shirt.modifiers),'outline_live_cloth_modifiers':sum(m.type=='CLOTH' for m in hull.modifiers),'output_blend':str(output.relative_to(BASE)),'output_blend_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'status':'PRIVATE_BUILD_AND_CACHE_ONLY_REQUIRES_ACTUAL_GITHUB_IMAGES'}
 all_results.append(result);(OUT/(shot+'_structural.json')).write_text(json.dumps(result,indent=2)+'\n');print('R08_SHOT_DONE',shot,round(time.monotonic()-start,2),flush=True)
report={'status':'REVIEWED_R08C_RESEARCH_BAKE_NOT_VISUAL_PASS','method':'One bounded native cloth bake with36frame pre-roll for each fullshot (60rise/41cup), then embedded absolute shape keys. Six risk poses and reverse replay checked. No local render. Main modules untouched.','source_hashes':{str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [OUT/'garment_cage.py',OUT/'garment_bake.py',OUT/'neutral_pose.py',MAIN/'volumetric/character.py',MAIN/'volumetric/pants_cage.py',MAIN/'volumetric/cup_stage.py']},'shots':all_results,'elapsed_seconds':time.monotonic()-start}
(OUT/'combined_structural.json').write_text(json.dumps(report,indent=2)+'\n');print('R08_DONE',report['elapsed_seconds'],flush=True)
