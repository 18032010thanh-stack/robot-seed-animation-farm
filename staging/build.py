import os,sys,bpy,mathutils,argparse,time,json,math,random
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'art'))
from boards import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ap=argparse.ArgumentParser();ap.add_argument('out');ap.add_argument('frames',nargs='+');ap.add_argument('--save',action='store_true');ap.add_argument('--reuse',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(args.out).resolve();out.mkdir(exist_ok=True,parents=True);ids=[]
for a in args.frames:
 v=list(map(int,a.split('-')));ids.extend(range(v[0],v[-1]+1))
if not args.reuse:bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=30;s.frame_start=min(ids);s.frame_end=max(ids)
s.view_settings.view_transform='Standard'
def add(name,data=None):
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o)
 if data==None:o.empty_display_type='CIRCLE';o.empty_display_size=8
 return o
def layout(f):
 if f<400:
  camera,q,u,d=cues(f)
  return camera,{'Student':q,'Flier':u,'Grip':(*d,1)}
 if f<7000:
  from weight import child_layout
  return child_layout(f)
 if f<9100:
  from weight import rise_layout
  return rise_layout(f)
 if f<27000:
  from reserve import reserve_layout
  return reserve_layout(f)
 from ascent import fly_layout
 return fly_layout(f)
def init():
 cam=add('Perspective',bpy.data.cameras.new('Camera'));s.camera=cam;cam.data.type='PERSP';cam.data.lens=37.5;cam.data.clip_end=35000
 rng=random.Random(871)
 # Buildings are prisms behind the cel plane. Projection and parallax use Blender camera matrices.
 for j in range(67):
  z=-rng.uniform(550,3600);t=(1000-z)/1000;x=rng.uniform(-150,1210);y=rng.uniform(147,316)
  if j==0:x,y,z,t=86,-145,-640,1.64
  if j==1:x,y,z,t=182,298,-410,1.41
  w=rng.uniform(28,128)*t;hx=480+(x-480)*t;hy=270+(y-270)*t;h=1130*t
  verts=[(hx+a*w,-hy-b*h,z-d*w*.88) for d in [0,1] for b in [0,1] for a in [0,1]]
  m=bpy.data.meshes.new('Tower');m.from_pydata(verts,[],[(0,1,3,2),(0,2,6,4),(1,5,7,3),(0,4,5,1)]);m.update()
  ob=add('Tower.%02d'%j,m);ob['id']=j;ob.display_type='WIRE'
 for f in ids:
  k,actors=layout(f);x,y,w,roll,tilt=k
  cam.location=(x,-y,1000*w/960);cam.rotation_euler=(tilt,0,-roll)
  for prop in ['location','rotation_euler']:cam.keyframe_insert(data_path=prop,frame=f)
  for tag,(a,b,c) in actors.items():
   obj=bpy.data.objects.get(tag) or add(tag)
   obj.location=(a,-b,0);obj.scale=(c,c,1)
   for prop in ['location','scale']:obj.keyframe_insert(data_path=prop,frame=f)
 for ac in bpy.data.actions:
  for fc in ac.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
def towers(p,g,cam,s):
 planes=[];M=cam.calc_matrix_camera(g,x=1920,y=1080)@cam.matrix_world.inverted()
 for o in g.objects:
  if o.type!='MESH':continue
  arr=[]
  for v in o.data.vertices:
   x,y,z,k=M@(o.matrix_world@v.co).to_4d()
   arr.append((480*(1+x/k),270*(1-y/k)))
  planes.append((o.data.vertices[0].co.z,o['id'],arr))
 for z,j,pts in sorted(planes):
  a,b,c,d,e,h,i,l=pts
  if max(a[0],b[0],h[0])<0 or min(a[0],b[0],e[0])>960:continue
  noise=random.Random(j+800);q=clip(-z/3300)
  fog='8596b1%02x'%int(q*77);f='47394a' if j==1 else '29314b' if j%4 else '31425a'
  for quad in [[a,e,i,c],[b,h,l,d],[a,b,h,e],[a,b,d,c]]:
   poly(p,quad,f if quad[1]==b else '262b40','465069',.8);poly(p,quad,fog,None)
  step=max(4,(b[0]-a[0])/10);n=min(155,int((540-a[1])/(1.38*step))+1)
  for t in range(n):
   y=a[1]+t*step*1.38
   if y<-8:continue
   for m in range(10):
    x=a[0]+(m+.25)*step
    p.box(x,y+2,step*.39,step*.66,noise.choice(['ffe8b1a2','ffbe8766','b4dbf687']) if (t*71+m*m*37+j*83+t*m)%101<18 else '12182a73')
   if t%4==0:p.line([a[0],y,(b[0],y)],'afbcd944',.8)
NOISE=np.random.default_rng(71).normal(0,1.75,(1080,1920,1)).astype(np.int16)
cache={};done=set()
class Atlas(bpy.types.RenderEngine):
 bl_idname='INK_STAGE';bl_label='Ink Stage • perspective & articulated contours';bl_use_preview=False
 def render(self,dg):
  sc=dg.scene_eval;cam=sc.camera;f=sc.frame_current;cx,cy,z=cam.location;cy=-cy
  p=Pad((0,0,960,540),2)
  S={o.name:(o.location.x,-o.location.y,o.scale.x) for o in dg.objects if o.type=='EMPTY'}
  if f<400:
   with tx(p,480,270,1,-cam.rotation_euler.z):
    with tx(p,-480,-270):
     clouds(p)
     if 179<=f<231:towers(p,dg,cam,sc)
   with tx(p,480,270,1000/z,-cam.rotation_euler.z):
    with tx(p,-cx,-cy):edge(p,f,S)
  elif f<9100:
   from weight import weight
   weight(p,f,S,cx,cy,z,cache)
  elif f<27000:
   from reserve import held
   held(p,f,S,cx,cy,z,cache)
  else:
   from ascent import fly
   fly(p,f,S,cx,cy,z,cache)
  p.box(0,0,960,540,p.grad((462,254,623),['19142a00','25163600','0c0c23a6']))
  p.s.flush();im=Image.frombuffer('RGB',(1920,1080),p.s.get_data(),'raw','BGRX',0,1)
  buf=np.asarray(im.filter(ImageFilter.GaussianBlur(.59)),dtype=np.int16)
  np.add(buf,NOISE,out=buf);np.clip(buf,0,255,out=buf)
  file=bpy.path.abspath(sc.render.filepath);Image.fromarray(buf.astype('uint8')).save(file,compress_level=1)
  res=self.begin_result(0,0,1920,1080);res.layers[0].load_from_file(file);self.end_result(res);done.add(f)
if not args.reuse:init()
bpy.utils.register_class(Atlas);s.render.engine='INK_STAGE'
if args.save:
 s.frame_set(ids[0]);bpy.ops.wm.save_as_mainfile(filepath=str(out/'stage.blend'),compress=True)
for f in ids:
 t=time.perf_counter();s.frame_set(f);s.render.filepath=str(out/('%05d.png'%f));bpy.ops.render.render()
 if f not in done:raise RuntimeError('Render failed at '+str(f))
 with (out/'time.csv').open('a') as f1:f1.write('%d,%.4f\n'%(f,time.perf_counter()-t))
