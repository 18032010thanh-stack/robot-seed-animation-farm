import bpy,sys,os,json,math,time,tempfile,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/k) for k in ('BLENDER','ASSETS','ANIMATIONS','CHARACTERS')]
from ink import *
import city,nova
argv=sys.argv[sys.argv.index('--')+1:]
ap=argparse.ArgumentParser()
ap.add_argument('--shot',default='portrait');ap.add_argument('--out',default='out');ap.add_argument('--start',type=int,default=1);ap.add_argument('--end',type=int,default=1);ap.add_argument('--blend',action='store_true');ap.add_argument('--samples',type=int,default=4);ap.add_argument('--config');ap.add_argument('--fast',action='store_true')
ap.add_argument('--pick',nargs='+',type=int)
args=ap.parse_args(argv)
out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES'
sc.cycles.device='CPU';sc.cycles.samples=args.samples;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=32;sc.cycles.use_animated_seed=False
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.render.fps=30;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=15;sc.view_settings.view_transform='Standard';sc.render.dither_intensity=0.8
sc.render.use_persistent_data=True
cd=bpy.data.cameras.new('Multiplane');cam=bpy.data.objects.new('Lens',cd);sc.collection.objects.link(cam);sc.camera=cam
cd.type='ORTHO';cd.ortho_scale=960;cd.clip_end=3000;cam.location=(480,-270,500)
tmp=tempfile.TemporaryDirectory();mats={};objects={}
def plate(name,pad,blur=0):
 if name in mats:return
 path=os.path.join(tmp.name,name+'.png');pad.save(path,blur)
 img=bpy.data.images.load(path);img.pack();img.filepath='//paint/'+name+'.png'
 mat=bpy.data.materials.new(name);mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
 new=nt.nodes.new;ln=nt.links.new
 tex=new('ShaderNodeTexImage');tex.image=img;tex.location=(-500,100);tex.extension='EXTEND'
 e=new('ShaderNodeEmission');e.location=(-235,120);ln(tex.outputs[0],e.inputs[0])
 t=new('ShaderNodeBsdfTransparent');t.location=(-205,300)
 m=new('ShaderNodeMixShader');m.location=(20,150);ln(tex.outputs[1],m.inputs[0]);ln(t.outputs[0],m.inputs[1]);ln(e.outputs[0],m.inputs[2])
 output=new('ShaderNodeOutputMaterial');output.location=(280,140);ln(m.outputs[0],output.inputs[0]);mats[name]=(mat,pad.b,path)
def node(name,asset=None,parent=None):
 dat=None
 if asset:
  mat,(x,y,w,h),_=mats[asset];dat=bpy.data.meshes.new(name)
  dat.from_pydata([(x,-y,0),(x,-y-h,0),(x+w,-y-h,0),(x+w,-y,0)],[],[(0,1,2,3)]);dat.update()
  uv=dat.uv_layers.new()
  for k,v in enumerate([(0,1),(0,0),(1,0),(1,1)]):uv.data[k].uv=v
  dat.materials.append(mat)
 o=bpy.data.objects.new(name,dat);sc.collection.objects.link(o);objects[name]=o
 if parent:o.parent=objects[parent]
 if not asset:o.empty_display_type='CIRCLE';o.empty_display_size=10
 return o
def place(name,x,y,z=0,roll=0,sx=1,sy=None):
 o=objects[name];o.location=(x,-y,z);o.rotation_euler.z=-roll;o.scale=(sx,sy if sy!=None else sx,1);return o
def render(f):
 sc.frame_set(f);t=time.perf_counter();sc.render.filepath=str(out/('frame_%06d.png'%f))
 png=Path(sc.render.filepath);stamp=png.stat().st_mtime_ns if png.exists() else 0
 bpy.ops.render.render(write_still=not args.fast)
 if not png.exists() or png.stat().st_mtime_ns==stamp:raise RuntimeError('Missing or stale output')
 if args.fast and f not in stage.DONE:raise RuntimeError('Incomplete Blender frame')
 with (out/'benchmark.jsonl').open('a') as a:a.write(json.dumps(dict(shot=args.shot,frame=f,seconds=round(time.perf_counter()-t,4),blender=bpy.app.version_string,engine=sc.render.engine,samples=None if args.fast else sc.cycles.samples))+'\n')
from rig import *
def art(label,builder,*a,blur=0):
 if label not in mats:plate(label,builder(*a),blur)
 return label
def part(tag,asset,parent=None):
 if tag not in objects:node(tag,asset,parent)
 return objects[tag]
def key(o,fields):
 for key in fields:o.keyframe_insert(data_path=key,frame=F)
def setp(n,*a):
 o=place(n,*a);key(o,['location','rotation_euler','scale'])
def setcam(x,y,w,roll=0):
 cam.location=(x,-y,500);cam.rotation_euler.z=-roll;cd.ortho_scale=w
 key(cam,['location','rotation_euler']);key(cd,['ortho_scale'])
def flip(n,asset,parent,x,y,z,roll=0,sx=1,sy=None):
 tag=n+'_'+asset
 if tag not in objects:
  o=node(tag,asset,parent);o.scale=(0,0,1);o.keyframe_insert(data_path='scale',frame=F-1)
 if n in flips and flips[n]!=tag:
  setp(flips[n],x,y,z,0,0)
  objects[tag].scale=(0,0,1);objects[tag].keyframe_insert(data_path='scale',frame=F-1)
 flips[n]=tag;setp(tag,x,y,z,roll,sx,sy)
def hero(x,y,s,tilt,look,expression,wrists,ankles=((-45,548),(51,548)),style='steel',tuft='curl',suit=False,opened=(False,False),head=1,lean=0,spread=1,footturn=(-1,1),reach=0,pockets=(False,False)):
 mood,eye=expression
 part('Actor',None);setp('Actor',x,y,20,lean,s)
 part('Pivot',None,'Actor');setp('Pivot',0,0,5,tilt,head)
 part('Skull',art('Head'+style+tuft,nova.skull,style,tuft),'Pivot')
 part('Torso',art('Chest'+style+str(suit),nova.torso,style,suit),'Actor');setp('Torso',0,0,0,0,spread,1)
 part('Belt',art('Belt',nova.belt),'Actor');setp('Belt',0,0,1)
 flip('Face',art(mood+eye,nova.face,mood,eye),'Pivot',look,0,2,0,1-abs(look)*.005,1)
 for i,side in enumerate([-1,1]):
  for leg in [False,True]:
   start=(side*(13 if footturn==(1,1) else 35),292) if leg else (side*66*spread,133)
   end=ankles[i] if leg else wrists[i]
   length=133 if leg else 75
   j=solve(start,end,length,-1 if leg else (1 if i and (footturn==(1,1) or end[0]>120) else -side))
   if not leg and i==0 and reach:
    elbow=(-120,165)
    j=tuple(mix(m,n,reach) for m,n in zip(j,elbow))
   if not leg and pockets[i]:j=(side*102,214)
   for k,(a,b) in enumerate([(start,j),(j,end)]):
    label=('leg' if leg else 'arm')+str(i)+str(k)
    asset=art('trouser'+str(k),nova.leg,k) if leg else art(label+style,nova.arm,style,k,i==1 and not k)
    part(label,asset,'Actor');rot,mag=segment(a,b,length)
    setp(label,*a,(-7 if leg else -4)+k+(.3*i),rot,1,mag)
   if leg:
    tag='Foot'+str(i);part(tag,art('Sneaker',nova.shoe),'Actor');setp(tag,*end,-4,0,footturn[i],1)
   elif not pockets[i]:
    flip('Hand'+str(i),art('Fist'+style+str(opened[i]),nova.fist,style,opened[i]),'Actor',*end,2,mix(rot,.17,reach) if i==0 else rot,1 if i==0 else -1,1)
def cityset(bg='avenue',seed=19):
 if 'Far' not in objects:
  if bg=='court':part('Far',art('Court',city.court,blur=5.4))
  else:part('Far',art('Avenue',city.avenue,seed,False,blur=1.45))
  part('Dust',art('Motes',city.dust))
 setp('Dust',.28*F,-.25*F,3)
def impact():
 cityset()
 part('Column',art('Column',city.pole));setp('Column',297,407,5)
 part('Fracture',art('Fracture',city.damage));setp('Fracture',297,407,6,0,int(F>=22))
 wx,wy=tween(F,[(1,(-58,265)),(10,(-56,256)),(18,(-92,206)),(20,(-87,189)),(22,(-185,177)),(60,(-185,177))])
 lean,ang=tween(F,[(1,(0,0)),(13,(0,.17)),(19,(.044,.22)),(22,(0,.246)),(27,(0,.246)),(60,(0,.246))])
 hero(489,221,1,ang,-19,('calm' if F<10 else 'smile','shut' if F in [9,10] else 'half'),[(wx,wy),(45,282)],lean=lean,reach=ease((F-18)/4),pockets=(False,True))
 r=random.Random(724)
 for i in range(30):
  tag='Flake_%02d'%i;part(tag,art('chip%d'%(i%3),city.shard,i%3))
  t=(F-22)/30;dx=r.uniform(-171,184);dy=r.uniform(-336,128);h=dy*t+331*t*t
  mag=r.uniform(.28,1.1)*(1-ease((t-.73)/.4)) if t>=0 else 0
  setp(tag,295+dx*t,406+h,10+(.04*i),t*dx*.04,mag)
 kick=0 if F<22 else math.exp(-(F-22)*.40)*sin((F-21)*3.8)
 setcam(480+kick*12,270+kick*9,988-28*ease(F/42),kick*.016)
def portrait_anim():
 cityset('court')
 a,b,h=tween(F,[(1,(432,306,-.046)),(16,(461,304,-.008)),(28,(517,312,.084)),(45,(523,310,.065)),(60,(518,312,-.01))])
 hero(a,b,1.83,h-.044,14,('smile','shut' if 25<=F<=39 else 'open'),[(-59,264),(58,264)],style='ember',lean=.044,spread=1.15)
 setp('Torso',0,4,0,0,1.16,1);setcam(480,270,960)
flips={};sc.frame_start=args.start;sc.frame_end=args.end
dispatch={'portrait':portrait_anim,'impact':impact}
if args.shot=='reaction':
 exec(compile((ROOT/'BLENDER/reaction.py').read_text(),'reaction.py','exec'));dispatch['reaction']=reaction
if args.shot=='load':
 exec(compile((ROOT/'BLENDER/load_test.py').read_text(),'load_test.py','exec'));dispatch['load']=compression
if args.config and 'takes' in json.loads(Path(args.config).read_text()):
 exec(compile((ROOT/'BLENDER/custom.py').read_text(),'custom.py','exec'));dispatch[args.shot]=custom
if args.shot not in dispatch:
 exec(compile((ROOT/'BLENDER/episode.py').read_text(),'episode.py','exec'))
 dispatch[args.shot]=episode
for F in range(args.start,args.end+1):
 dispatch[args.shot]()
for action in bpy.data.actions:
 for fc in action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
sc.frame_set(args.start)
if args.blend:bpy.ops.wm.save_as_mainfile(filepath=str(out/(args.shot+'.blend')),compress=True)
if args.fast:
 import stage
 stage.enable(sc)
for f in (args.pick or range(args.start,args.end+1)):render(f)
