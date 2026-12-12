import bpy as B, math, mathutils as M
from pathlib import Path
def load(name):
 f=Path('supply',name+'.glb')
 if not f.exists():f=Path('supply',name,name+'.gltf')
 before=set(B.data.objects)
 B.ops.import_scene.gltf(filepath=str(f.absolute()),import_pack_images=True)
 B.context.view_layer.update()
 obs=set(B.data.objects)-before
 meshes=[o for o in obs if o.type=='MESH']
 bbox=[o.matrix_world@M.Vector(p) for o in meshes for p in o.bound_box]
 low=M.Vector(tuple(map(min,zip(*bbox))));hi=M.Vector(tuple(map(max,zip(*bbox))))
 group=B.data.objects.new(name,None);B.context.collection.objects.link(group)
 for o in obs:
  if not o.parent:
   o.parent=group;o.location-=(low+hi)*.5
 print('MODEL',name,tuple(round(v,3) for v in hi-low),sum(len(ob.data.polygons) for ob in meshes),flush=True)
 return group,hi-low,meshes
def inventory():
 B.ops.wm.read_factory_settings(use_empty=True)
 s=B.context.scene
 names=sorted([p.stem for p in Path('supply').glob('*.glb')]+[d.name for d in Path('supply').iterdir() if d.is_dir()])
 for i,name in enumerate(names):
  ob,d,parts=load(name)
  ob.scale=(1.7/max(d),)*3
  ob.location=(i%5*2.25-4.5,0,(2-i//5)*2.12)
  ob.rotation_euler=(math.radians(24),0,math.radians(27))
 B.ops.object.camera_add(location=(0,-14,0),rotation=(math.pi/2,0,0))
 s.camera=B.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=11.6
 s.world=B.data.worlds.new('Soft studio');s.world.color=(.46,.48,.52)
 B.ops.object.light_add(type='AREA',location=(0,-6,6),rotation=(.82,0,0))
 B.context.object.data.energy=1250;B.context.object.data.shape='DISK';B.context.object.data.size=8
 s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.use_denoising=True
 s.render.resolution_x=1200;s.render.resolution_y=1200;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.render.filepath='catalog.jpg'
 B.ops.render.render(write_still=True)
 B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(Path('model-bank.blend').absolute()),compress=True)
if __name__=='__main__':inventory()
