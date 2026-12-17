"""Native Blender background plates and animated RGBA actor/FX atlas.
UI and final compositing are performed after native rendering."""
import bpy,sys,os,json,math,random
from pathlib import Path
from argparse import ArgumentParser
root=Path.cwd();sys.path.insert(0,str(root))
from src.ep05_r05_video import state,prop_state,FINAL
p=ArgumentParser();p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--samples',type=int,default=4)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
# Reuse exactly the approved R05 geometry, material and environment functions.
source=(root/'tools/ep05_r05_storyboard.py').read_text()
prefix=source[:source.index('P=argparse.ArgumentParser')]
setup=source[source.index('bpy.ops.wm.read_factory_settings'):source.index('def draw(')]
class A: samples=a.samples
ns={'args':A(),'__name__':'ep05_visual'}
exec(compile(prefix+setup,'ep05_r05_visual','exec'),ns)
s=ns['s'];cam=ns['cam'];s.render.threads=4;s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=10;s.cycles.samples=a.samples
V=[];C=[];ns['V']=V;ns['C']=C
def reset():
 global V,C
 V=[];C=[];ns['V']=V;ns['C']=C
 for ob in list(s.objects):
  if ob!=cam:
   mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
   if isinstance(mesh,bpy.types.Mesh) and mesh.users==0:bpy.data.meshes.remove(mesh)
def mesh(v,c):
 verts=[];faces=[]
 for q in v:
  off=len(verts);verts.extend(q);faces.append(tuple(range(off,off+len(q))))
 me=bpy.data.meshes.new('R05 Frame geometry');me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new('EP05 R05',me);s.collection.objects.link(ob)
 colors=list(dict.fromkeys(c));idx={x:i for i,x in enumerate(colors)}
 for x in colors:me.materials.append(ns['mat'](x))
 for f,x in zip(me.polygons,c):f.material_index=idx[x]
def plate(day,st):
 reset();mode={'torn':'TEAR','dent':'DENT','broken':'END' if day==365 else 'WALLBREAK' if day==100 else 'METALBREAK'}.get(st,'START')
 ns['environment'](day,random.Random(730+day),'START')
 rect,line,bag=map(ns.get,('rect','line','bag'))
 # Exactly fixed freestanding supports; shared left bag stays intact.
 for bx,top in [(315,818)]+([(640,795),(995,818)] if day==1 else [(605,775),(965,775)] if day==30 else []):
  xx=bx+47 if bx<980 else bx-48;rect(xx-6,top-28,12,1347-(top-28),(67,68,72),-1.45);line((xx,top-23),(bx,top-23),10,(77,78,80),-1.44);line((bx,top-23),(bx,top+2),6,(90,91,94),-1.44);rect(xx-28,1339,56,8,(75,76,79),-1.43)
 bag(315,1088,'bag',False,random.Random(501),False)
 for name in ('discipline','obsession'):
  if day==365 and name=='obsession':continue
  k='bag' if day==1 else ('heavy' if name=='discipline' else 'metal') if day==30 else 'concrete' if day==100 else 'pillar'
  bx=({1:640,30:605,100:608,365:604}[day] if name=='discipline' else {1:995,30:965,100:955}[day])
  broken=st in ('broken','torn') and (name=='obsession' or day==365)
  bag(bx,1132 if k=='pillar' else 1207 if k=='concrete' else 1088,k,broken,random.Random(592+day+(name=='obsession')),st=='dent' and name=='obsession',settled=broken)
 if day==365 and st=='broken':
  cr=random.Random(151)
  for j in range(9):
   x=760+j*26;q=[(x,1350),(x+cr.randrange(-60,60),1400),(x+cr.randrange(-100,100),1500+cr.randrange(5,180))];ns['path'](q,3,(126,69,67),-.7);ns['path'](q,1,(36,24,31),-.69)
 mesh(V,C);s.render.film_transparent=False;s.render.resolution_x=540;s.render.resolution_y=960;cam.data.ortho_scale=19.2;s.render.filepath=str(out/f'plate_{day}_{st}.png');bpy.ops.render.render(write_still=True)
# clip all projected polygons to a tile before packing
def clip(q,x0,x1,y0,y1):
 for axis,bound,sgn in [(0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)]:
  if not q:return []
  res=[];b=q[-1];ib=(b[axis]-bound)*sgn>=0
  for c in q:
   ic=(c[axis]-bound)*sgn>=0
   if ic!=ib:
    u=(bound-b[axis])/(c[axis]-b[axis]);res.append(tuple(x+(y-x)*u for x,y in zip(b,c)))
   if ic:res.append(c)
   b,ib=c,ic
  q=res
 return q
# foreground crop includes all actor/VFX, no screen header. High effects reach y550.
TOP=490;H=1060;W=1080
def foreground(f):
 reset();actors=f['actors'];day=f['day'];t=f['t'];r=random.Random(7000+int(t*6))
 poly,ellipse,rect,fx=map(ns.get,('poly','ellipse','rect','fx'))
 for actor in actors:
  points=actor['points'];x=(points['ankle_l'][0]+points['ankle_r'][0])/2
  ellipse(x,1348,45,8,(15,17,23),-.9)
  if actor.get('impact') and actor['name']=='obsession' and day!=365:
   w=max([points['wrist_l'],points['wrist_r']],key=lambda x:x[0]);fx(w[0]+12,w[1]-224,r,2 if day==100 else 1)
 for pts,c,z in ns['shapes'](dict(actors=actors,day=day)):poly([(x,y-224) for x,y in pts],c,z)
 for actor in actors:
  pts=actor['points'];hx,hy=pts['head'];hy-=224
  if abs(math.cos(actor['head_yaw']))>.18:ellipse(hx+math.cos(actor['head_yaw'])*32,hy+4,7,5,(242,242,242),.345,16)
  if actor['phone']['visible']:
   x,y=pts['wrist_r'];x+=math.cos(actor['torso_yaw'])*7;y-=234;rect(x-12,y-22,26,44,(28,35,44),.42);rect(x-9,y-18,20,32,(93,157,178),.43)
 if day==365:
  ob=next(x for x in actors if x['name']=='obsession');w=max([ob['points']['wrist_l'],ob['points']['wrist_r']],key=lambda x:x[0])
  if (ob.get('impact') and t>39) or t>=49.16:
   if t<49.6:fx(w[0],w[1]-224,r,3)
  if t>=FINAL:
   ns['rift'](random.Random(1773),t<49.58,t<49.42)
   if t<49.56:
    for j in range(3):
     yy=1050;cx=920;rx=70+j*40;ry=95+j*48;q=[(cx+rx*math.cos(k*math.pi/40),yy+ry*math.sin(k*math.pi/40)) for k in range(22,59)]
     ns['path'](q,3,ns['mix']((88,83,84),(218,213,210),1-j/3),-.12+j*.001)
 return V,C
frames=[state(n) for n in range(a.start,a.end)]
plates=sorted({(f['day'],prop_state(f['day'],f['t'])) for f in frames})
for d,st in plates:plate(d,st)
records=[]
for start in range(0,len(frames),16):
 batch=frames[start:start+16];cols=min(4,len(batch));rows=math.ceil(len(batch)/cols);tw=cols*W;th=rows*H
 av=[];ac=[]
 for i,f in enumerate(batch):
  v,c=foreground(f);col=i%cols;row=i//cols
  for q,color in zip(v,c):
   # approved R05 pt() put positions into world units already.
   pts=[(x*100+540,960-y*100,z) for x,y,z in q];pts=clip(pts,0,W,TOP,TOP+H)
   if len(pts)<3:continue
   av.append([((col*W+x-tw/2)*.01,(th/2-(row*H+y-TOP))*.01,z) for x,y,z in pts]);ac.append(color)
 reset();mesh(av,ac);s.render.film_transparent=True;s.render.resolution_x=tw//2;s.render.resolution_y=th//2;cam.data.ortho_scale=max(tw,th)*.01
 fname=f'atlas_{start:04d}.png';s.render.filepath=str(out/fname);bpy.ops.render.render(write_still=True)
 for i,f in enumerate(batch):
  records.append(dict(n=f['n'],atlas=fname,box=[i%cols*540,i//cols*(H//2),(i%cols+1)*540,(i//cols+1)*(H//2)]))
 print('ATLAS',start+len(batch),len(frames),flush=True)
(out/'atlas.json').write_text(json.dumps(dict(top=TOP//2,frames=records,blender=bpy.app.version_string,samples=a.samples)))
