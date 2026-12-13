"""Blender camera, print layers, optical finishing and headless renderer."""
import sys,os,json,time,math,hashlib,glob
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
try:
 import cairo
 sys.modules["cairocffi"]=cairo
except ImportError: pass
import numpy as np
from paint import draw
def make(width=1920,variant=0):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name="Gravity | First minute"
 s.frame_start=1;s.frame_end=1800;r=s.render
 r.engine='CYCLES';r.resolution_x=width;r.resolution_y=width*9//16;r.resolution_percentage=100;r.fps=30
 r.use_persistent_data=False;r.film_transparent=False;r.dither_intensity=0
 s.cycles.samples=1;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
 s.cycles.filter_width=0.01;s.cycles.pixel_filter_type='BOX' if variant else 'BLACKMAN_HARRIS'
 s.cycles.max_bounces=0
 s.view_settings.view_transform='Raw';s.view_settings.look='None'
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=12
 bpy.ops.object.camera_add(location=(0,0,20));cam=bpy.context.object
 cam.data.type='ORTHO';cam.data.ortho_scale=9.6;cam.name='01 | Rostrum';s.camera=cam
 bpy.ops.mesh.primitive_plane_add(size=2);obj=bpy.context.object;obj.name='02 | Exposure gate';obj.scale=(4.8,2.7,1.)
 mat=bpy.data.materials.new('Cel | Background • Acting • Atmospheric FX')
 mat.use_nodes=True;obj.data.materials.append(mat)
 tree=mat.node_tree;tree.nodes.clear();links=tree.links.new
 def N(t,x,y,label):
  n=tree.nodes.new('ShaderNode'+t);n.location=(x,y);n.label=label;return n
 uv=N('TexCoord',-1200,0,'Registration pins')
 images={}
 for i,part in enumerate(('back','actors','front')):
  tex=N('TexImage',-910,380-320*i,part);tex.name=part;tex.interpolation='Closest';tex.extension='EXTEND'
  links(uv.outputs['UV'],tex.inputs[0]);im=bpy.data.images.new('Cel.'+part,width,r.resolution_y,alpha=True)
  im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED';tex.image=im
  images[part]=im
  if i==0:base=tex.outputs[0];continue
  x=-520+(i-1)*430;y=300-i*160
  n=N('MixRGB',x,y,'Holdout');n.inputs[2].default_value=(0,0,0,1)
  links(tex.outputs['Alpha'],n.inputs[0]);links(base,n.inputs[1])
  add=N('MixRGB',x+210,y,'Paint');add.blend_type='ADD';add.inputs[0].default_value=1
  links(n.outputs[0],add.inputs[1]);links(tex.outputs[0],add.inputs[2]);base=add.outputs[0]
 # Lens falloff in shader, adjustable per camera
 d=N('VectorMath',-470,-690,'Optical axis');d.operation='DISTANCE';links(uv.outputs['UV'],d.inputs[0]);d.inputs[1].default_value=(.5,.5,0)
 fall=N('MapRange',-230,-640,'Corner shading');fall.interpolation_type='SMOOTHERSTEP'
 links(d.outputs[1],fall.inputs[0]);fall.inputs[1].default_value=.22;fall.inputs[2].default_value=.73;fall.inputs[3].default_value=1.;fall.inputs[4].default_value=.865
 em=N('Emission',425,15,'Screen light');links(base,em.inputs[0]);links(fall.outputs[0],em.inputs[1])
 o=N('OutputMaterial',680,15,'Output');links(em.outputs[0],o.inputs[0])
 return s,images
def expose(s,images,f):
 s.frame_set(f+1);w=s.render.resolution_x
 for p,im in images.items():
  a=draw(f,w,p);b=np.empty(a.shape,'float32')
  b[:,:,0]=a[::-1,:,2];b[:,:,1]=a[::-1,:,1];b[:,:,2]=a[::-1,:,0];b[:,:,3]=a[::-1,:,3]
  b*=1./255;im.pixels.foreach_set(b.ravel());im.update()
def execute(frames,w,out,variant=0,save=False):
 out=Path(out).resolve();out.mkdir(exist_ok=True,parents=True)
 s,images=make(w,variant);data={}
 for f in frames:
  assert 0<=f<1800
  tm=time.monotonic();expose(s,images,f);stamp=time.monotonic()
  name=out/('%04d.png'%f);s.render.filepath=str(name)
  bpy.ops.render.render(write_still=True)
  t=time.monotonic()
  data[f]={'sha256':hashlib.sha256(name.read_bytes()).hexdigest(),'draw':round(stamp-tm,4),'render':round(t-stamp,4)}
  print('FRAME',f,data[f],flush=True)
  if save:
   for im in images.values():im.pack()
   bpy.ops.wm.save_as_mainfile(filepath=str(out/'Gravity.blend'))
 (out/'log.json').write_text(json.dumps(data,indent=1))
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
 if args[0]=='--batch':
  cfg=json.load(open('batch.json'));b=int(args[1]);execute(cfg['sets'][b],cfg['width'],'rendered')
 else:execute(list(map(int,args[2:])),int(args[1]),args[0],int(os.getenv('FILTER',0)),os.getenv('SAVE'))
