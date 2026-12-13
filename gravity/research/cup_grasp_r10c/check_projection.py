"""Native build-only head/face projection probe; never invokes rendering."""
import argparse,sys,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',required=True)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import bpy
from mathutils import Vector
from volumetric.character import build_actor,set_pose
from volumetric.face import build_face,set_expression
from volumetric.materials import make_materials,add_outline
from volumetric.camera import make_camera,set_camera,projected_pixel
from volumetric.cup_stage import cup_state
from research.cup_grasp_r10c.depth_model import attach_head_relief,set_head_relief
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
m=make_materials();a=build_actor(m);o=add_outline(a['head'],.027);f=build_face(a['head'],m);c=make_camera(s);rel=attach_head_relief(s,a)
def coords(obj):
 e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();p=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear();return p
rows=[]
for frame in (7954,7969,7994):
 s.frame_set(frame);st=cup_state(frame);a['rig'].location=st['actor_offset'];a['rig'].rotation_euler=(0,0,st['actor_yaw']);set_pose(a,frame,'cup');set_camera(c,frame,'cup');set_expression(f,frame,'cup');bpy.context.view_layer.update()
 enabled=[item for item in rel['objects'] if not item['object'].hide_render]
 for item in rel['objects']:item['modifier'].show_viewport=False
 bpy.context.view_layer.update();old={item['object'].name:coords(item['object']) for item in enabled}
 for item in rel['objects']:item['modifier'].show_viewport=True
 set_head_relief(rel,c,frame,keyframe=True);bpy.context.view_layer.update()
 errors=[];bad=[]
 for item in enabled:
  obj=item['object'];p=coords(obj);q=old[obj.name]
  if len(p)!=len(q):bad.append((obj.name,'topology',len(q),len(p)));continue
  mx=max(((Vector(projected_pixel(s,c,x)[:2])-Vector(projected_pixel(s,c,y)[:2])).length for x,y in zip(p,q)),default=0)
  errors.append((mx,obj.name,obj.type,len(p)))
  if mx>.03:bad.append((obj.name,mx,obj.type))
 row={'frame':frame,'objects':len(errors),'vertices':sum(e[3] for e in errors),'worst':sorted(errors,reverse=True)[:6],'bad':bad};rows.append(row);print('PROJECTION',json.dumps(row),flush=True)
open(args.output,'w').write(json.dumps(rows,indent=2)+'\n')
