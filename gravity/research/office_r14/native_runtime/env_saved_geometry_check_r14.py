import bpy,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
p=Path('/workspace/scratch/0caf86e1af75/office_research/env_build_check_r14.blend')
pre=hashlib.sha256(p.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(p));scene=bpy.context.scene
rows=[]
for frame,points in [(340,[(75,500)]),(346,[(75,500)]),(350,[(75,500),(870,336)]),(354,[(75,500)]),(330,[(1815,550)]),(335,[(1800,500)])]:
 scene.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();cam=scene.camera;rot=cam.rotation_euler.to_matrix();f=1920*cam.data.lens/36
 for x,y in points:
  direction=(rot@Vector(((x-960)/f,(540-y)/f,-1))).normalized()
  origin=cam.location.copy()
  ignored=[]
  for step in range(80):
   hit,location,normal,idx,obj,matrix=scene.ray_cast(dg,origin,direction)
   if not hit or (not obj.hide_render and obj.visible_camera and not obj.get('gravity_expected_foreground_fx',False)):break
   ignored.append(obj.name);origin=location+direction*.002
  mat=None
  if hit and obj.type=='MESH' and idx<len(obj.data.polygons):
   midx=obj.data.polygons[idx].material_index
   if midx<len(obj.data.materials):mat=obj.data.materials[midx].name
  rows.append({'frame':frame,'pixel':[x,y],'hit':hit,'object':obj.name if obj else None,'material':mat,'ignored_hidden_or_expected_fx':ignored,'location':list(location) if hit else None})
phases=[]
for frame in [309,316,319,321,330,350,354]:
 scene.frame_set(frame)
 keys=[]
 for obj in scene.objects:
  if obj.type=='MESH' and obj.data.shape_keys:
   keys.append({'object':obj.name,'visible':not obj.hide_render,'value':float(obj.data.shape_keys.key_blocks[1].value)})
 phases.append({'frame':frame,'keys':keys,'ceiling_amounts':{mat.name:mat.node_tree.nodes['Office event ceiling amount'].outputs[0].default_value for mat in bpy.data.materials if mat.use_nodes and mat.node_tree.nodes.get('Office event ceiling amount')}})
result={'status':'SAVED_ENV_GEOMETRY_REPLAY_ONLY_NOT_VISUAL_PASS','scene_sha256_before':pre,'scene_sha256_after':hashlib.sha256(p.read_bytes()).hexdigest(),'local_renders':0,'runtime_setters_called_after_reload':False,'ray_scope':'Structural first hit; hide_render/camera-invisible and explicitly tagged foreground FX are skipped, not disabled in scene.','rays':rows,'phases':phases}
out=Path('/workspace/scratch/0caf86e1af75/office_research/env_saved_geometry_r14.json');out.write_text(json.dumps(result,indent=2)+'\n')
print('ENV_SAVED_GEOMETRY_OK',json.dumps(rows),flush=True)
