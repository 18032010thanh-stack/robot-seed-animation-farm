"""Render independent charts via Cycles, with tracked UVs and a per-shot camera."""
from stage import *
from pathlib import Path
import bpy as B, sys, time, json, os, math, imageio_ffmpeg as ff, subprocess as sp, mathutils as M
cv.setNumThreads(1)
P=Path('plates'); O=Path('review');O.mkdir(exist_ok=True)
if not P.exists():
 P.mkdir()
 for key in ('surfaces.mp4','ink.mp4','letter.png','tracks.npz'):
  files=sorted(Path('assets').glob(key+'.*'))
  with (P/key).open('wb') as f:
   for fn in files:f.write(fn.read_bytes())
data=dict(np.load(P/'tracks.npz'))
assert len(data['key'])==599
class Atlas:
 def __init__(self,name):
  self.cap=cv.VideoCapture(str(P/name));self.n=-1;self.pic=None
 def get(self,n):
  if self.n==n:return self.pic
  if self.n+1!=n:self.cap.set(1,n)
  ok,tile=self.cap.read();assert ok,n
  self.n=n
  u,v=np.split(tile,2);c,b=np.split(u,2,1);d,a=np.split(v,2,1)
  self.pic=np.vstack((np.hstack((a,b)),np.hstack((c,d))))
  return self.pic
fixed=Atlas('surfaces.mp4');ink=Atlas('ink.mp4')
letter=cv.imread(str(P/'letter.png'))
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene
s.frame_start=1;s.frame_end=599;s.render.fps=24
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=1
s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=0
s.cycles.pixel_filter_type='GAUSSIAN'
s.render.filter_size=.08;s.render.dither_intensity=0
s.view_settings.view_transform='Standard'
s.render.use_file_extension=False;s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=4
s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.render.film_transparent=False
s.world=B.data.worlds.new('Baked radiance');s.world.color=(.018,.018,.018)
B.ops.object.camera_add();camob=B.context.object;s.camera=camob
camob.data.sensor_fit='HORIZONTAL';camob.data.sensor_width=36
for n in range(599):
 lens,pos,rot=cam(n)
 camob.data.lens=float(lens);camob.location=pos;camob.rotation_euler=rot
 camob.keyframe_insert(data_path='location',frame=n+1)
 camob.keyframe_insert(data_path='rotation_euler',frame=n+1)
 camob.data.keyframe_insert(data_path='lens',frame=n+1)
for a in data['cuts'][:-1]:s.timeline_markers.new('F%03d'%a,frame=int(a)+1)
def material(name):
 mat=B.data.materials.new(name);mat.use_nodes=True
 tree=mat.node_tree;tree.nodes.clear()
 tex=tree.nodes.new('ShaderNodeTexImage');tex.extension='EXTEND';tex.location=(-440,100)
 tv=tree.nodes.new('ShaderNodeTexCoord');tv.location=(-680,100)
 emit=tree.nodes.new('ShaderNodeEmission');emit.location=(-130,100)
 out=tree.nodes.new('ShaderNodeOutputMaterial')
 tree.links.new(tv.outputs['UV'],tex.inputs['Vector']);tree.links.new(tex.outputs['Color'],emit.inputs[0]);tree.links.new(emit.outputs[0],out.inputs[0])
 if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
 return mat,tex
mats=[material('Survey • projected radiance'),material('Ink • action & disocclusion'),material('Letterpress • graphic')]
def bind(j,pixels,mode):
 fn=str(Path('texture'+str(j)+'.bmp').absolute())
 cv.imwrite(fn,pixels)
 mat,node=mats[j]
 old=node.image
 if old:B.data.images.remove(old)
 node.image=B.data.images.load(fn)
 node.interpolation=mode
def obj(name,verts,indices,uv,slots,indices_mat):
 mesh=B.data.meshes.new(name)
 ob=B.data.objects.new(name,mesh);s.collection.objects.link(ob)
 for j in slots:mesh.materials.append(mats[j][0])
 polys=len(indices)
 mesh.vertices.add(len(verts));mesh.vertices.foreach_set('co',np.ascontiguousarray(verts,'f').ravel())
 mesh.loops.add(4*polys);mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(indices,'i').ravel())
 mesh.polygons.add(polys);mesh.polygons.foreach_set('loop_start',np.arange(polys,dtype='i')*4)
 if len(slots)>1:mesh.polygons.foreach_set('material_index',np.ascontiguousarray(indices_mat,'i').ravel())
 mesh.update()
 tex=mesh.uv_layers.new(name='Tracked filmback',do_init=False)
 tex.data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
 ob.matrix_world=camob.matrix_world.copy()
 return ob
def p3(u,v,z,f):
 return np.stack(((u-W/2)*z/f,(H/2-v)*z/f,-z),axis=-1)
def make(n,rev,scale):
 s.frame_set(n+1)
 f=camob.data.lens*W/36
 s.render.resolution_percentage=scale
 s.cycles.pixel_filter_type='GAUSSIAN'
 for ob in list(s.objects):
  if ob.get('ephemeral'):
   mesh=ob.data;B.data.objects.remove(ob,do_unlink=True);B.data.meshes.remove(mesh)
 a=fixed.get(int(data['key'][n]));b=ink.get(n)
 mark=data['mask'][n];cor=data['patch'][n]>0
 tracked=(mark==0)&(~cor)
 M1=cv.resize(a,(nx,ny),interpolation=cv.INTER_AREA).mean(2)/255
 t,d,names=scene(n,mark,M1)
 d=np.asarray(d,'f');t=np.asarray(t,'i')
 # motion field lives on the four UV corners, independent of the geometry solve
 u0=np.stack((gx/W,1-gy/H),axis=2)
 uv=u0.copy()
 if rev:
  delta=data['uv'][n].astype('f')/16
  uv[:,:,0]+=delta[:,:,0]/W;uv[:,:,1]-=delta[:,:,1]/H
 if rev>=2:
  for i in (0,1):uv[:,:,i]=np.clip(uv[:,:,i],0,1)
 bind(0,a,'Closest' if int(data['origin'][int(data['key'][n])])==n else 'Linear');bind(1,b,'Closest' if rev>=2 else 'Linear')
 letter_tint=0.0 if not (357<=n<=366) else float(np.clip((data['tint'][n]-data['tint'][0])/max(1,255-data['tint'][0]),0,1))
 bind(2,cv.addWeighted(letter,1-letter_tint,np.full_like(letter,255),letter_tint,0),'Closest' if rev>=2 else 'Linear')
 for k in np.unique(t):
  area=t==k;ix=faces[area]
  vert,local=np.unique(ix,return_inverse=True)
  z=np.bincount(ix.flatten(),weights=np.repeat(d[area],4),minlength=gx.size)[vert]/np.bincount(ix.flatten(),minlength=gx.size)[vert]
  loc=p3(gx.ravel()[vert],gy.ravel()[vert],z,f)
  Dyn=~tracked[area]
  if rev==0:Dyn=mark[area]!=0
  mapped=np.where(Dyn[:,None,None],u0.reshape(-1,2)[ix],uv.reshape(-1,2)[ix])
  ob=obj(names[k],loc,local.reshape(-1,4),mapped,(0,1),Dyn)
  ob['ephemeral']=1
  ob['F']=n
 # independent header with the measured 640 by 86 extent
 x0,y0,x1,y1=220,284,860,370
 outline=[]
 for xc,yc,angle in [(x0+10,y1-10,90),(x0+10,y0+10,180),(x1-10,y0+10,270),(x1-10,y1-10,360)]:
  for h in range(0,91,15):
   rad=math.radians(angle+h);outline.append([xc+10*math.cos(rad),yc+10*math.sin(rad)])
 outline.append([540,327]);pt=np.array(outline,'f')
 v=p3(pt[:,0],pt[:,1],np.full(len(pt),.42),f)
 ind=np.array([(28,i+1,(i+2)%28,i) for i in range(0,28,2)],'i')[:,[0,3,1,2]]
 uv=np.column_stack(((pt[:,0]-220)/640,(370-pt[:,1])/86))
 ob=obj('Headline • yellow slug',v,ind,uv[ind],(2,),None);ob['ephemeral']=1
 return float(tracked.mean())
def start_assets():
 from catalog import load
 import supply
 global bank
 bank={}
 for p in sorted(Path('supply').iterdir()):
  nm=p.stem
  if nm not in ('building-type-b','building-c','car','old_tyre','rusted_wheel_rim_01','metal_toolbox','trashbag','can_rusted','rock_07','metal_office_desk','computerscreen','beddouble','chairdesk','computerkeyboard'):continue
  ob,dim,ml=load(nm)
  for z in ml:z.hide_render=True;z.hide_set(True)
  bank[nm]=(ob,dim,ml)
 ob,dim,ml=load("car")
 for z in ml:z.hide_render=True;z.hide_set(True)
 bank['car2']=(ob,dim,ml)
 print('BANK',list(bank),flush=True)
def collect(n):
 spots=[]
 def add(key,cx,cy,w,h,z,yaw=0,tilt=13):
  spots.append((key,cx,cy,w,h,z,yaw,tilt))
 if 2<=n<11 or 35<=n<41:add('building-type-b',146,220,138,100,14)
 if 78<=n<85:add('building-c',132,223,143,112,12)
 if 199<=n<248 or 262<=n<327:
  f=(n-199)/49 if n<248 else (n-262)/64
  if n<282:
   add('rock_07',109,369+f*35,61,49,1.19,20)
   add('trashbag',67,334+f*29,45,37,1.24)
   add('can_rusted',153,378+f*66,16,19,1.04,39)
   add('old_tyre',42,293+f*12,41,35,1.62,56)
  if n<315:
   add('metal_toolbox',199+f*14,261,43,23,3.29)
   add('rusted_wheel_rim_01',194,252,22,25,3.22,26)
   add('old_tyre',146,220,18,19,7.2,28)
 if 459<=n<475:
  a=(n-459)/15
  add('car',137+9*a,250-6*a,91,15+37*a,5.45,189,10)
 if 475<=n<505:add('car',58+(n-475)*.71,323,208,157,1.88,207,18)
 if 505<=n<531:
  add('car',3-(n-505)*.2,312,204,158,1.78,11,17)
  add('car',243+(n-505)*.23,312,180,143,1.83,-13,17)
 if 531<=n<548:add('car',-52,401,194,125,1.41,-37,22)
 if 548<=n<564:add('beddouble',168,276,217,140,2.54,26,25)
 if 564<=n<581:
  dx=(564-n)*1.1
  add('metal_office_desk',120+dx,296,157,118,3.1,24,16)
  add('computerscreen',108+dx,208,78,61,2.95,22)
  add('computerkeyboard',123+dx,242,47,14,2.25,20,32)
  add('chairdesk',193+dx,279,78,143,2.24,46,16)
 if 581<=n<=587 or n>=597:add('car',194,248,126,78,4.28,-32)
 return spots
def relief():
 mat,node=material('Recovery • original paint + directional relief')
 tree=mat.node_tree
 coord=next(v for v in tree.nodes if v.type=='TEX_COORD')
 tree.links.new(coord.outputs['Window'],node.inputs['Vector'])
 emit=next(v for v in tree.nodes if v.type=='EMISSION')
 N=tree.nodes.new('ShaderNodeNewGeometry');N.location=(-650,-240)
 dot=tree.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
 dot.inputs[1].default_value=(-.42,-.3,.85);dot.location=(-420,-240)
 tree.links.new(N.outputs['Normal'],dot.inputs[0])
 norm=tree.nodes.new('ShaderNodeMath');norm.operation='MULTIPLY_ADD';norm.location=(-185,-240)
 norm.inputs[1].default_value=.047;norm.inputs[2].default_value=.989
 tree.links.new(dot.outputs[1],norm.inputs[0]);tree.links.new(norm.outputs[0],emit.inputs[1])
 mats.append((mat,node))
def populate(n,rev):
 spots=collect(n)
 for z in bank.values():
  for o in z[2]:o.hide_render=True;o.hide_set(True)
 if not spots:return
 f=camob.data.lens*W/36
 # Resample the same independently tracked UV field for wrapped objects. The underlying set remains modelled.
 a=fixed.get(int(data['key'][n]))
 fld=cv.resize(data['uv'][n].astype('f')/16,(W,H))
 fld[:,:,0]+=np.arange(W,dtype='f')[None,:];fld[:,:,1]+=np.arange(H,dtype='f')[:,None]
 view=cv.remap(a,fld,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 dyn=cv.resize(((data['patch'][n]!=0)|(data['mask'][n]!=0)).astype('uint8'),(W,H),interpolation=cv.INTER_NEAREST)
 cv.copyTo(ink.get(n),dyn,view)
 bind(3,view,'Closest' if rev>=2 else 'Linear')
 R=camob.matrix_world.copy()
 carcount=0
 for key,cx,cy,w,h,z,yaw,tilt in spots:
  if key=='car':
   carcount+=1
   if carcount==2:key='car2'
  parent,dimensions,ml=bank[key]
  rot=M.Euler((math.radians(-90+tilt),0,math.radians(yaw)),'XYZ').to_matrix().to_4x4()
  rot=M.Matrix.Rotation(math.radians(90-tilt),4,'X')@M.Matrix.Rotation(math.radians(yaw),4,'Z')
  trans=M.Matrix.Translation(((cx*4-W*.5)*z/f,(H*.5-cy*4)*z/f,-z))
  diag=rot.to_3x3()
  sz=[sum(abs(diag[i][j])*dimensions[j] for j in range(3)) for i in range(3)]
  scales=(w*4*z/(f*sz[0]),h*4*z/(f*sz[1]),min(.38*z/strz if (strz:=sz[2]) else .1,w*4*z/(f*sz[0])))
  parent.matrix_world=R@trans@rot
  # Object transforms decompose scale in local space. Fit largest width & target height.
  parent.scale=(scales[0],min(scales[0],scales[2]),min(scales[1]*1.2,scales[0]*1.8))
  for ob in ml:
   ob.hide_render=False;ob.hide_set(False)
   if not ob.get('wrapped'):
    ob.data.materials.clear();ob.data.materials.append(mats[3][0])
    ob.data.polygons.foreach_set('material_index',np.zeros(len(ob.data.polygons),'i'))
    ob['wrapped']=True
 B.context.view_layer.update()
start_assets()
relief()
def render(n,rev,scale):
 start=time.monotonic()
 portion=make(n,rev,scale)
 if 'populate' in globals():populate(n,rev)
 s.render.filepath=str(Path('still.png').absolute())
 B.ops.render.render(write_still=True)
 im=cv.imread(s.render.filepath)
 print('SHOT',n,'rev',rev,'charts',len(s.objects),'fixed',round(portion,2),'seconds',round(time.monotonic()-start,2),'luma',round(im.mean(),2),flush=True)
 return im
tests=[4,18,43,59,72,82,104,134,146,166,189,193,215,254,267,286,304,336,350,362,377,404,428,437,457,469,496,516,535,555,574,585,588,596,598]
if __name__=='__main__':
 rev,a,b=map(int,sys.argv[1:])
 out=Path('delivery');out.mkdir(exist_ok=True)
 pipe=sp.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-an','-c:v','libx264','-threads','3','-preset','medium','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-g','48','-movflags','+faststart',str(out/f'segment{a:03}.mp4')],stdin=sp.PIPE)
 for n in range(a,b+1):
  im=render(n,rev,100)
  assert im.shape==(1920,1080,3) and im.std()>1
  pipe.stdin.write(im.tobytes())
  if n in (4,18,43,134,215,267,377,469,496,516,535,555,574,585):
   B.ops.file.pack_all()
   B.ops.wm.save_as_mainfile(filepath=str((out/f'Frame_{n:03}.blend').absolute()),compress=True,copy=True)
   for m,node in mats:
    if node.image and node.image.packed_file:node.image.unpack(method='USE_ORIGINAL')
   print('PACKED',n,flush=True)
 pipe.stdin.close()
 assert pipe.wait()==0
