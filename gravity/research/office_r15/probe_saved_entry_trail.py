import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
w=Path('/workspace/scratch/0caf86e1af75');p=next((w/'artifacts/office_r14/b001/outputs').rglob('office_309_309_animated.blend'))
sha=hashlib.sha256(p.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);scene=bpy.context.scene;scene.frame_set(309)
cam=scene.camera;o=cam.matrix_world.translation;q=cam.matrix_world.to_quaternion();fx=1920*cam.data.lens/cam.data.sensor_width;deps=bpy.context.evaluated_depsgraph_get();rows=[]
for which,controls in enumerate([((-80,123),(58,96),(174,126),(273,179)),((-80,242),(58,260),(185,221),(272,187))]):
 a,c,d,e=map(Vector,controls)
 for t in (.3,.5,.7,.9):
  px=(1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*e
  target=o+q@Vector(((px.x-960)/fx*5.6,(540-px.y)/fx*5.6,-5.6));ray=target-o;distance=ray.length;direction=ray.normalized();offset=0;first=None
  for _ in range(50):
   hit,loc,n,idx,obj,m=scene.ray_cast(deps,o+direction*offset,direction,distance=distance-offset+.001)
   if not hit:break
   depth=(loc-o).length
   if obj.hide_render or not obj.visible_camera:offset=depth+.0001;continue
   first={'object':obj.name,'depth':depth,'before_target_m':distance-depth};break
  rows.append({'trail':which,'t':t,'source_authored_pixel':list(px),'first_hit':first})
r={'source_commit':'543df703a8667ed26575f330b48471fc4667aa26','frame':309,'scene_sha256_before':sha,'scene_sha256_after':hashlib.sha256(p.read_bytes()).hexdigest(),'runtime_setters':False,'render_calls':0,'rays':rows}
(w/'private_qa/office_r14_pairs/entry_trail_saved_visibility.json').write_text(json.dumps(r,indent=2)+'\n');print('TRAIL_VISIBILITY '+json.dumps(r))
