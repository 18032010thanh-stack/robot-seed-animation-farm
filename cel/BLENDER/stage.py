"""Camera-space orthographic renderer for unlit, packed, parallel cel planes."""
import bpy,cairo,math,os
from mathutils import Vector
CACHE={};DONE=set()
class CelCamera(bpy.types.RenderEngine):
 bl_idname="CEL_CAMERA";bl_label="Cel Camera";bl_use_preview=False
 def render(self,graph):
  s=graph.scene_eval;cam=s.camera;w=s.render.resolution_x;h=s.render.resolution_y
  assert cam.data.type=='ORTHO'
  inv=cam.matrix_world.inverted();z=w/cam.data.ortho_scale
  surf=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);c=cairo.Context(surf)
  for ob in sorted((o for o in graph.objects if o.type=='MESH' and not o.hide_render),key=lambda o:o.matrix_world.translation.z):
   m=inv@ob.matrix_world
   if abs(m.to_3x3().determinant())<.00001:continue
   assert len(ob.data.vertices)==4 and abs(m[2][0])+abs(m[2][1])<1e-5
   a,b,d,e=[m@v.co for v in ob.data.vertices]
   im=next(x.image for x in ob.active_material.node_tree.nodes if x.type=='TEX_IMAGE')
   if im.name not in CACHE:
    import io
    CACHE[im.name]=cairo.ImageSurface.create_from_png(io.BytesIO(im.packed_file.data))
   tex=CACHE[im.name];tw=tex.get_width();th=tex.get_height()
   c.save();c.translate(w*.5,h*.5);c.scale(z,-z)
   c.transform(cairo.Matrix((e.x-a.x)/tw,(e.y-a.y)/tw,(b.x-a.x)/th,(b.y-a.y)/th,a.x,a.y))
   c.set_source_surface(tex);c.get_source().set_filter(cairo.FILTER_GOOD);c.rectangle(0,0,tw,th);c.fill();c.restore()
  # Exact sRGB film. Also pass the image to Blender's Render Result buffer.
  fn=bpy.path.abspath(s.render.filepath)
  from PIL import Image
  Image.frombuffer('RGB',(w,h),surf.get_data(),'raw','BGRX',0,1).save(fn,compress_level=1)
  result=self.begin_result(0,0,w,h);result.layers[0].load_from_file(fn);self.end_result(result);DONE.add(s.frame_current)
def enable(sc):
 bpy.utils.register_class(CelCamera);sc.render.engine='CEL_CAMERA'
