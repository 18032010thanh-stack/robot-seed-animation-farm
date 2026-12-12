import bpy,sys,os,json,math,time,tempfile,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/k) for k in ('BLENDER','ASSETS','ANIMATIONS','CHARACTERS')]
from ink import *
import city,nova
argv=sys.argv[sys.argv.index('--')+1:]
ap=argparse.ArgumentParser()
ap.add_argument('--shot',default='portrait');ap.add_argument('--out',default='out');ap.add_argument('--start',type=int,default=1);ap.add_argument('--end',type=int,default=1);ap.add_argument('--blend',action='store_true');ap.add_argument('--samples',type=int,default=4);ap.add_argument('--config');ap.add_argument('--fast',action='store_true')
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
def portrait():
 plate('Courtyard',city.court(),5.4);node('Set','Courtyard')
 plate('Dust',city.dust());node('Motes','Dust');place('Motes',0,0,20)
 plate('skin',nova.skull());plate('chest',nova.torso());plate('expression',nova.face('smile','shut',13))
 node('Root');node('Body','chest','Root');node('Pivot',None,'Root');node('Head','skin','Pivot');node('Gaze','expression','Pivot')
 place('Root',517,312,5,.044,1.83);place('Pivot',0,0,1,.04);place('Body',0,4,0,0,1.16,1);place('Gaze',1,-2,1)
def render(f):
 sc.frame_set(f);t=time.perf_counter();sc.render.filepath=str(out/('frame_%06d.png'%f))
 bpy.ops.render.render(write_still=True)
 with (out/'benchmark.jsonl').open('a') as a:a.write(json.dumps(dict(shot=args.shot,frame=f,seconds=round(time.perf_counter()-t,4),blender=bpy.app.version_string,engine=sc.render.engine,samples=sc.cycles.samples))+'\n')
portrait()
if args.blend:bpy.ops.wm.save_as_mainfile(filepath=str(out/(args.shot+'.blend')),compress=True)
for f in range(args.start,args.end+1):render(f)
