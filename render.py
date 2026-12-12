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
s.cycles.pixel_filter_type='BOX'
s.render.filter_size=.01;s.render.dither_intensity=0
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
 s.cycles.pixel_filter_type='BOX'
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
 bind(0,a,'Linear');bind(1,b,'Closest' if rev>=2 else 'Linear')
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
 rev=int(sys.argv[1])
 chosen=tests if len(sys.argv)<3 else list(map(int,sys.argv[2].split(',')))
 for n in chosen:
  im=render(n,rev,50 if rev==0 else 100)
  cv.imwrite(str(O/('%03d.jpg'%n)),im,[cv.IMWRITE_JPEG_QUALITY,95])
