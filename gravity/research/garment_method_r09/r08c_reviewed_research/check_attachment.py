"""One attachment/replay check of preserved caches; no simulation/render."""
import sys,json,hashlib,os
from pathlib import Path
import bpy
BASE=Path('/workspace/scratch/21938aeb3c20');MAIN=BASE/'gravity_repo/gravity';OUT=BASE/'private_qa/r08c_garment_candidate'
for p in (MAIN/'legacy_contours',MAIN,OUT):sys.path.insert(0,str(p))
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose
from volumetric.materials import make_materials,add_outline
from volumetric.cup_stage import cup_state
from build_volume import source_id
from garment_cache import attach_cached_garment,OBJECTS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
artifact=OUT/'attachment_check_artifact';artifact.mkdir(exist_ok=True)
old=json.loads((OUT/'cache_manifest.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);actor=build_actor(make_materials());rig=actor['rig']
rest={b.name:{'head':list(b.head_local),'tail':list(b.tail_local),'parent':b.parent.name if b.parent else None,'matrix':[list(r) for r in b.matrix_local]} for b in rig.data.bones}
sid=source_id();commit='LOCAL_R08C_ATTACHMENT_CHECK_ONLY'
manifest={'schema':old['schema'],'source_sha256':sid,'commit':commit,'blender_version':'4.3.2','external_reference_images':0,'geometry_pose_dependencies':old['geometry_pose_dependencies'],'rig_rest_sha256':hashlib.sha256(json.dumps(rest,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'actor_build_targets':{p.name:list(p.head) for p in rig.pose.bones},'shots':{},'files':[],'status':'LOCAL_ATTACHMENT_CHECK_NOT_GITHUB_CACHE_PROVENANCE'}
for shot in ('rise','cup'):
 spec=old['shots'][shot];manifest['shots'][shot]={'range':spec['range'],'frames':spec['frames'],'path':spec['blend'],'sha256':spec['blend_sha256']}
 for suffix in ('native_prebake','cached_absolute'):
  rel=shot+'/'+shot+'_'+suffix+'.blend';source=OUT/rel;dest=artifact/rel;dest.parent.mkdir(exist_ok=True)
  if not dest.exists():os.link(source,dest)
  manifest['files'].append({'path':rel,'sha256':sha(dest),'bytes':dest.stat().st_size})
(artifact/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
rows=[]
for shot in ('rise','cup'):
 bpy.ops.wm.read_factory_settings(use_empty=True);actor=build_actor(make_materials())
 receipt=attach_cached_garment(actor,shot,artifact,expected_source_sha256=sid,expected_commit=commit)
 shirt=bpy.data.objects['GravityShirt'];hull=add_outline(shirt,.018)
 for frame in manifest['shots'][shot]['range']:
  bpy.context.scene.frame_set(frame)
  if shot=='cup':
   stage=cup_state(frame);actor['rig'].location=stage['actor_transform']['translation'];actor['rig'].rotation_euler=(0,0,stage['actor_transform']['yaw_z'])
  set_pose(actor,frame,shot);bpy.context.view_layer.update();errors={}
  for name in (*OBJECTS,hull.name):
   obj=bpy.data.objects[name];mods=[(m,m.show_viewport) for m in obj.modifiers]
   for m,_ in mods:m.show_viewport=False
   bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();key=obj.data.shape_keys.key_blocks['SOURCE_F%06d'%frame]
   errors[name]=max((v.co-k.co).length for v,k in zip(mesh.vertices,key.data));ev.to_mesh_clear()
   for m,v in mods:m.show_viewport=v
  assert max(errors.values())<1.e-6
  rows.append({'shot':shot,'frame':frame,'max_local_absolute_key_errors_m':errors,'one_linked_armature':sum(o.type=='ARMATURE' for o in bpy.context.scene.objects)==1,'garment_parent_is_current_actor':shirt.parent==actor['rig'],'garment_live_cloth':sum(m.type=='CLOTH' for m in shirt.modifiers),'outline_live_cloth':sum(m.type=='CLOTH' for m in hull.modifiers)})
report={'status':'ATTACHMENT_API_AND_PRESERVED_PLAYBACK_PASS_NOT_VISUAL_OR_CONTACT_PASS','rebakes':0,'renders':0,'source_identity':sid,'local_test_manifest_not_production_commit':commit,'rows':rows,'adapter_sha256':sha(OUT/'garment_cache.py')}
(OUT/'adapter_attachment_check.json').write_text(json.dumps(report,indent=2)+'\n');print('R08C_ATTACH_CHECK',json.dumps(report),flush=True)
