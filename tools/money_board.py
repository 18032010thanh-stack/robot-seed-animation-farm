import bpy as B, math, os, sys, random
from mathutils import Vector as V
from math import sin,cos,pi,radians,sqrt,atan2
B.ops.wm.read_factory_settings(use_empty=True)
arg=sys.argv[sys.argv.index('--')+1:]; shot=int(arg[0]); res=100
assert 1<=shot<=9
path=os.path.abspath('out')+'/'
os.makedirs(path,exist_ok=True)
s=B.context.scene
s.render.engine='CYCLES'; s.cycles.samples=5 if res<100 else 36; s.cycles.max_bounces=1;s.cycles.sample_clamp_indirect=2.5;s.cycles.sample_clamp_direct=6;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.019; s.cycles.use_denoising=False
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=res;s.render.fps=60
s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG'
s.world=B.data.worlds.new('Night');s.world.color=(0.026,.039,.071)
rand=random.Random(823);u=rand.uniform
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(h,e=0,m=0,r=.4):
 a=B.data.materials.new(h);a.use_nodes=True;
 if hasattr(a.cycles,"emission_sampling"):a.cycles.emission_sampling="NONE"
 nt=a.node_tree;q=nt.nodes.get('Principled BSDF')
 q.inputs['Base Color'].default_value=rgb(h);q.inputs['Roughness'].default_value=r;q.inputs['Metallic'].default_value=m
 if e:
  if e<0:
   b=nt.nodes.new('ShaderNodeEmission');b.inputs[0].default_value=rgb(h);b.inputs[1].default_value=-e;nt.links.new(b.outputs[0],nt.nodes['Material Output'].inputs[0])
  else:(q.inputs.get('Emission Color') or q.inputs['Emission']).default_value=rgb(h);q.inputs['Emission Strength'].default_value=e
 return a
steel=mat('374055',0,.6);dark=mat('161d2b',0,.4);edge=mat('748198',0,.62);panel=mat('242e41',0,.46);black=mat('060913',0,.26);iron=mat('53617a',0,.62);gold=mat('ffa938',.22,.64); brass=mat('b77a33',.06,.65); amber=mat('ffad32',-3); glow=mat('ffca59',-5); blue=mat('3281ff',.35,.25);cyan=mat('6acaff',-2.8);white=mat('f4f7ff',.49,0,.43);far=mat('9ba9c1',.36,.12);joint=mat('67758e',.11,.3);ink=mat('f7faff',-1.15);rope=mat('afb5bb',.12,.18)
def apply(o,a,name,b=0,smooth=False):
 o.name=name;o.data.materials.append(a)
 if smooth:
  for p in o.data.polygons:p.use_smooth=True
 if b:
  k=o.modifiers.new('Machined edge','BEVEL');k.width=b;k.segments=3;k.harden_normals=True
  o.modifiers.new('Weighted','WEIGHTED_NORMAL')
 return o
def mesh(verts,faces,a,name,b=0):
 d=B.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
 o=B.data.objects.new(name,d);s.collection.objects.link(o);return apply(o,a,name,b)
def box(x,y,z,w,d,h,a,b=0,t=0):
 v=[(i*w/2,j*d/2,k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],a,'Plate',b)
 o.location=x,y,z;o.rotation_euler[1]=t
 return o
def prism(points,y,d,a,b=0):
 n=len(points);v=[(x,y+dy,z)for dy in [-d/2,d/2]for x,z in points]
 return mesh(v,[list(range(n)),list(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],a,'Profile',b)
def cut(x,y,z,w,d,h,c,a,b=.012):
 return prism([(x+dx*(w/2-c*k),z+dz*(h/2-c*(1-k)))for dx,dz,order in [(-1,-1,[0,1]),(1,-1,[1,0]),(1,1,[0,1]),(-1,1,[1,0])]for k in order],y,d,a,b)
def cyl(p,q,r,a,b=0,n=24):
 p,q=V(p),V(q);v=q-p
 vtx=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),v.length*j/2)for j in [-1,1] for i in range(n)]
 o=mesh(vtx,[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)],a,'Pin',b)
 o.location=(p+q)/2;o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 return o
import bmesh
base=B.data.meshes.new('UV');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=18,radius=1.);bm.to_mesh(base);bm.free()
def ball(x,y,z,r,a,f=(1,1,1)):
 o=B.data.objects.new('Sphere',base.copy());s.collection.objects.link(o);o.location=x,y,z;o.scale=tuple(k*r for k in f);return apply(o,a,'Ball',0,True)
def line(pts,r,a):
 d=B.data.curves.new('Tube','CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
 k=d.splines.new('BEZIER');k.bezier_points.add(len(pts)-1)
 for v,pt in zip(k.bezier_points,pts):v.co=pt;v.handle_left_type=v.handle_right_type='AUTO'
 o=B.data.objects.new('Cable',d);s.collection.objects.link(o);return apply(o,a,'Cable')
def light(loc,power,color,size=1,target=None):
 d=B.data.lights.new('Light','AREA' if target else 'POINT');d.energy=power;d.color=rgb(color)[:3]
 if target:d.shape='DISK';d.size=size
 else:d.shadow_soft_size=size
 o=B.data.objects.new('Light',d);s.collection.objects.link(o);o.location=loc
 if target:o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
def label(t,x,z,width,y=-1.4,a=ink,sp=1.17,th=0):
 d=B.data.curves.new(t,'FONT'); d.body=t;d.font=font;d.align_x='CENTER';d.align_y='CENTER';d.space_character=sp;d.offset=th
 o=B.data.objects.new(t,d);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler[0]=pi/2;B.context.view_layer.update();o.scale=(width/o.dimensions.x,)*3;apply(o,a,t)
from glob import glob
font=B.data.fonts.load((glob('/usr/share/fonts/**/OpenSans-Bold.ttf',recursive=True)+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])[0])
tilt=.135
cam=B.data.cameras.new('Side view');cam.type='ORTHO';cam.ortho_scale=16
o=B.data.objects.new('Camera',cam);s.collection.objects.link(o);s.camera=o;o.location=(0,-32*cos(tilt),32*sin(tilt));o.rotation_euler=(pi/2-tilt,0,0)
def mist(h,hi):
 a=mat(h,-1);nt=a.node_tree;N=nt.nodes.new;L=nt.links.new
 v=N('ShaderNodeNewGeometry');d=N('ShaderNodeVectorMath');d.operation='DISTANCE';L(v.outputs[0],d.inputs[0]);d.inputs[1].default_value=(1,23,-3.6)
 g=N('ShaderNodeVectorMath');g.operation='MULTIPLY';L(v.outputs[0],g.inputs[0]);g.inputs[1].default_value=(1,0,.66);L(g.outputs[0],d.inputs[0]);d.inputs[1].default_value=(1,0,-2)
 f=N('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=.139;L(d.outputs['Value'],f.inputs[0])
 ramp=N('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=rgb(hi);ramp.color_ramp.elements[1].color=rgb(h);L(f.outputs[0],ramp.inputs[0])
 noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.55;noise.inputs['Detail'].default_value=5;L(v.outputs[0],noise.inputs[0])
 mix=N('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.58;L(noise.outputs[0],mix.inputs[2]);L(ramp.outputs[0],mix.inputs[1]);L(mix.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0]);return a
bg=mist('0b1122','425d81');box(0,23,-3,14,.2,23,bg)
# distant trusses and service decks
def span(x1,z1,x2,z2,y,w,a):
 box((x1+x2)/2,y,(z1+z2)/2,math.hypot(x2-x1,z2-z1),.09,w,a,t=-atan2(z2-z1,x2-x1))
def catwalk(y,z,a):
 box(0,y,z,12,.28,.14,a)
 for dz in [.29,.51]:box(0,y,z+dz,12,.06,.021,a)
 for i in range(-8,9):
  x=i*.68;box(x,y,z+.25,.026,.05,.52,a);span(x,z,x+.68,z-.4,y,.041,a)
 box(0,y,z-.4,12,.1,.06,a)
for i,(y,h,hi,xs) in enumerate([(19,'0a1020','394e6b',[-4,-2.25,-1.5,.85,2.06,3.86]),(13,'090e1d','22334c',[-3.65,-1.9,2.45,4.75]),(8,'070d19','151f32',[-4.2,-2.99,3.47])]):
 a=mist(h,hi);b=mist('080e1c',h);lightpanel=mat(['566582','65768d','495971'][i],-1)
 for x in xs:
  if i==0 and x==.85:x=1.33
  x+= .28*((shot-1)%3);w=u(.27,.96)
  box(x,y,-1,w,.65,25,a);box(x-w*.42,y-.36,-1,.055,.08,25,b);box(x+w*.53,y,-1,.07,.3,25,a)
  for j in range(5):
   z=-10+j*4+u(-.4,.4);box(x,y,z,w+.13,.89,.14,a)
   if j%2==0:
    for k in range(2):box(x+.28*w,y-.38,z+.2+k*.1,.035,.03,.062,lightpanel)
 for z in [-9.5+i,-2.3+3.6*i,4+i]:
  if i<2 and (z>3 or z<-4):catwalk(y-.62,z,a)
 for x in [-3.7,3.65]:
  for z in range(-13,12,5):span(x-.95,z,x+.95,z+3.2,y+.4,.18,a);span(x+.95,z+3.2,x-.95,z+5,y+.4,.18,a)
for x in [-4.38,-3.37,3.7,4.24]:
 for dx in [0,.09]:
  line([(x+dx,4,10),(x*.83+dx,4,5.8),(x*.85+dx,4,2.7),(x*.93+dx,4,-.3),(x*.95+dx,4,-10)],.022,dark)
for sign in [1,-1]:
 x=sign*4.38
 box(x,3.4,0,.53,1,22,dark,.035);box(x-sign*.24,2.85,0,.07,.22,22,steel,.016)
 for z in [-7,-2,3,8]:
  box(x,3,z,.82,1,.35,panel,.03);box(x-sign*.3,2.47,z,.071,.05,.16,amber,.008)
  span(x,z+.22,x-sign*1.2,z+1.86,3.85,.2,panel)
dust=[mat(h,-1) for h in ['42516a','96acc6','617a99']]
vs=[];fs=[]
for i in range(245):
 x,y,z=u(-4.5,4.5),u(1.6,6),u(-9,8);r=u(.003,.014);k=len(vs);vs.extend([(x-r,y,z),(x,y,z-r),(x+r,y,z),(x,y,z+r)]);fs.append([k,k+1,k+2,k+3])
mesh(vs,fs,dust[0],'Dust')
for i in range(21):ball(u(-4.5,4.5),u(1.6,5),u(-9,8),u(.005,.012),dust[1])
light((-3,-4,8),515,'dceaff',6,(0,0,1));light((3,2,6),450,'b4caff',4,(0,0,3));light((1,-4,1),294,'ccdaff',4,(0,0,-3));light((-3,1,0),260,'77aaff',3,(-.7,0,-2))
def dock(side,z,upper):
 i=side;x=i*4.61;d=1.65
 cut(x,0,z-.13,3.4,d,.26,.06,steel,.023)
 for j in range(4):
  box(i*(3.16+.5*j),0,z,.488,d-.03,.045,iron,.012)
 cut(x+i*.06,0,z-.49,3.33,1.52,.58,.13,dark,.03)
 box(x,0,z-.88,3,1.3,.2,black,.03)
 cut(i*4.68,0,z-1.47,2.5,1.4,1.53,.24,panel,.03)
 for j in range(2):box(i*(3.74+.6*j),0,z-2.54,.31,.75,2.5,dark,.03)
 cut(i*3.38,-.83,z-.41,.74,.22,.73,.12,panel)
 cut(i*3.38,-.96,z-.41,.54,.05,.53,.09,dark)
 for j in range(3):box(i*(3.25+j*.13),-1,z-.41,.055,.04,.19,gold if upper else iron,.009,.28)
 for k in [-1,1]:
  for j in [-1,1]:cyl((i*3.38+.284*k,-.94,z-.41+.26*j),(i*3.38+.284*k,-.979,z-.41+.26*j),.027,edge,n=6)
 box(i*4.22,-.843,z-.12,.82,.04,.046,glow if upper else cyan,.012)
 for j in range(3):box(i*(3.9+j*.19),-.79,z-.51,.096,.08,.28,black,.015,-.45)
 box(i*3.17,0,z+.035,.068,d,.03,gold if upper else blue,.005)
 light((i*3.8,-1,z-.12),5,'ffc152' if upper else '518cff',.35)
 for k in [0,.13]:
  line([(i*3.3,0,z-.7),(i*3.16,0,z-1.42-k),(i*3.45,0,z-2.1-k),(i*3.72,0,z-2.32-k)],.034,black)
if shot in (1,2,5):
 for i in [-1,1]:dock(i,1.57,True);dock(i,-3.41,False)
def limb(points,y,a,r=.053):
 pts=[(x,y,z)for x,z in points]
 for p,q in zip(pts,pts[1:]):cyl(p,q,r,a)
 for p in pts:ball(*p,r,a)
def stick(head,sh,hip,legs,arms,band=False):
 x,z=head
 for i in [1,0]:
  a=far if i else white;y=.115 if i else -.115
  limb([hip]+legs[i][:2],y,a,.059);limb(legs[i][1:],y,a,.048)
  limb([sh]+arms[i],y,a,.052)
  ball(arms[i][-1][0],y,arms[i][-1][1],.067,a,(1,1.1,1.06))
 limb([hip,sh],0,white,.084);limb([sh,head],0,joint,.051)
 for p,r in [(sh,.091),(hip,.093)]:cyl((p[0],-.099,p[1]),(p[0],.099,p[1]),r,white,.015)
 ball(x,0,z,.202,white)
 if band:
  bandmat=mat('0056fa',.34,.15)
  c=cyl((x,0,z-.042),(x,0,z+.043),.212,bandmat,.009,64);c.rotation_euler[1]=.18
  ball(x-.207,0,z+.041,.065,blue)
  for i,pts in enumerate([[(-.19,.04),(-.35,.109),(-.53,.142),(-.69,.11),(-.83,.075),(-1.07,.125)],[(-.19,.028),(-.39,-.02),(-.54,-.12),(-.75,-.155),(-.88,-.119)]]):
   verts=[];faces=[]
   for j,(dx,dz) in enumerate(pts):
    w=.056*(1-j*.14)
    for l in [-1,1]:verts.append((x+dx+(.055*l if j==5 else 0),-.02+i*.06+.03*sin(j),z+dz+l*w))
    if j:faces.append((2*j-2,2*j-1,2*j+1,2*j))
   o=mesh(verts,faces,bandmat if not i else blue,'Ribbon');k=o.modifiers.new('Silk','SUBSURF');k.levels=2;k.render_levels=3;k=o.modifiers.new('Hem','SOLIDIFY');k.thickness=.017
def suitcase(x,z):
 y=-.294
 line([(x-.087,y,z-.17),(x-.076,y,z),(x+.076,y,z),(x+.087,y,z-.17)],.021,gold)
 z-=.31
 cut(x,y,z,.72,.253,.441,.045,black,.025);cut(x,y-.126,z,.667,.022,.395,.04,brass,.007);cut(x,y-.145,z,.633,.025,.357,.032,dark,.01)
 for i in [1,-1]:
  for j in [1,-1]:box(x+i*.309,y-.098,z+.169*j,.098,.133,.088,gold,.012)
  box(x+i*.151,y-.086,z+.212,.063,.12,.055,gold,.005)
 label('$',x,z,-.01+.163,y-.163,mat('ffd666',-1.6),1)
def cash(x,z,fly=False):
 if not fly:
  legs=[[(-.093,-1.48),(-.18,-2.045),(-.01,-2.055)],[(.149,-1.499),(.205,-2.045),(.38,-2.055)]]
 else:
  legs=[[(-.035,-1.485),(-.335,-1.95),(-.19,-2.06)],[(.386,-1.36),(.122,-1.86),(.315,-1.92)]]
 def world(arr):return [(x+X,z+Z)for X,Z in arr]
 stick((x+.05,z),(x,z-.319),(x-.034,z-.944),list(map(world,legs)),list(map(world,[[(-.21,-.69),(-.256,-1.04)],[(.176,-.62),(.49,-.458)]])))
 suitcase(x-.256,z-1.04)
 box(x+.532,.12,z-.369,.152,.13,.265,dark,.02,-.32)
 box(x+.533,.043,z-.37,.105,.03,.172,gold,.01,-.32)
 label('MONEY',x,z+.73,1.46)
if shot==1:
 for j in [-1,1]:
  box(0,j*.45,1.49,6.12,.164,.17,dark,.015);box(0,j*.45-.084,1.49,6.1,.018,.045,amber,.003)
  box(0,j*.45,1.58,6.14,.106,.014,gold)
 for i in range(-11,12):
  box(i*.266,0,1.47,.128,.87,.106,steel,.01)
 x=.48
 cut(x,0,1.897,2.13,1.32,.26,.10,brass,.022);cut(x,0,1.931,2.056,1.356,.189,.074,gold)
 cut(x,-.685,1.898,1.98,.032,.122,.053,black)
 for i in range(-3,4):box(x+.245*i,-.708,1.9,.18,.029,.045,glow,.01)
 box(x,0,2.032,1.633,1.18,.047,dark,.014)
 for j in [-1,1]:
  cut(x+.65*j,0,1.74,.48,1.03,.102,.044,glow)
  light((x+.65*j,-.34,1.68),12,'ffae2e',.225)
 cash(x,4.157)
 cut(1.47,0,1.38,.48,1.34,.29,.061,steel);cyl((1.47,-.755,1.364),(1.47,.25,1.364),.108,edge,.012)
 cyl((1.47,-.13,1.48),(1.47,-.13,1.18),.07,steel,.009)
 hand=(-.06,-.65)
 line([(1.47,-.13,1.35),(*[hand[0],-.13,hand[1]],),(-.22,.024,-1.46),(-.106,.24,-2.79),(-.791,.24,-3.74),(-2.05,.24,-4.16)],.038,rope)
 cyl((-2.05,.24,-4.16),(-1.897,.24,-4.145),.052,brass,.007)
 ball(-2.048,.24,-4.16,.054,gold)
 for j in range(4):
  xj=x-.98-.18*j
  box(xj,-.44,1.852,.12+.042*j,.02,.014,amber)
  box(xj-.06,.22,1.793,.076,.02,.014,glow)
 for i in range(4):
  t=i*.041;cyl((1.351-t,-.13,1.191-t*1.31),(1.316-t,-.13,1.145-t*1.31),.057,brass,.005)
 stick((-.862,-1.008),(-.925,-1.305),(-1.085,-1.931),[[(-.55,-2.07),(-.74,-2.605),(-.56,-2.671)],[(-1.502,-2.35),(-2.062,-2.304),(-2.12,-2.47)]],[[(-.435,-1.133),hand],[(-1.228,-1.581),(-1.618,-1.746)]],True)
 label('HARD WORK',-1.535,-.042,2.55)
if shot==5:
 x=.59;z=4.22
 cash(x,z,True)
 # thruster and cowling
 cut(x-.29,.05,z-.643,.414,.56,.865,.119,dark,.026)
 cut(x-.313,-.232,z-.65,.325,.049,.679,.08,brass)
 cut(x-.312,-.27,z-.625,.25,.036,.5,.066,panel)
 for j in range(3):box(x-.31,-.3,z-.53-.092*j,.151,.052,.036,glow,.008)
 for j in range(2):
  xx=x-.33-j*.24;yy=.07+j*.22;zz=z-1.067+j*.084
  cyl((xx,yy,zz),(xx,yy,zz+.521),.14,steel,.02)
  cyl((xx,yy,zz-.045),(xx,yy,zz+.073),.152,gold,.015)
  cyl((xx,yy,zz-.093),(xx,yy,zz-.045),.121,glow,.008)
  for k,a in enumerate([mat('ff7016',-1.85),glow,mat('fff4be',-6)]):
   prism([(xx-.101+.026*k,zz-.086),(xx-.422+k*.08,zz-1.34+k*.29),(xx+.091-.026*k,zz-.086)],yy-.051*k,.045,a,.005)
  light((xx,yy,zz-.21),14,'ff8524',.24)
  for k in range(11):
   zz0=u(-1.75,-.42);xx0=xx+zz0*.34+u(-.125,.125)
   cyl((xx0,yy,zz+zz0),(xx0+.024,yy,zz+zz0+.08),u(.003,.01),amber)
 for i in range(-2,3):
  X=i*1.25-.016;Z=-3.35-.18*abs(i);r=.627
  cyl((X,-.83,Z),(X,.92,Z),r,steel,.032,64)
  for j in range(16):
   t=j*pi/8+i*.16
   box(X+r*sin(t),0,Z+r*cos(t),.19,1.68,.052,iron if j%4 else brass,.012,t)
  for rad,dm,a in [(.573,-.883,dark),(.522,-.898,edge),(.488,-.921,panel),(.381,-.94,black),(.305,-.97,steel),(.187,-1,brass),(.119,-1.04,dark)]:
   cyl((X,dm,Z),(X,-.74,Z),rad,a,.012,48)
  for j in range(8):
   t=j*pi/4+i*.25
   box(X+.44*sin(t),-.933,Z+.44*cos(t),.088,.033,.046,amber if j%4==0 else iron,.007,t)
  box(X,-.74,Z-.595,.264,.326,1.24,dark,.022)
 stick((.293,-.59),(.148,-.886),(-.128,-1.448),[[(-.472,-1.91),(-1.036,-1.781),(-1.122,-1.956)],[(.343,-1.746),(.128,-2.295),(.308,-2.35)]],[[(-.298,-.998),(-.406,-1.398)],[(.384,-1.188),(.742,-.935)]],True)
 label('HARD WORK',.152,.252,2.55)
 cut(0,-.42,-4.852,7.8,.98,.452,.102,panel,.024)
 cut(0,-.916,-4.864,7.33,.068,.208,.046,black)
 for j in range(-2,3):
  cut(j*1.25,-.865,-4.7,.466,.227,.578,.08,steel)
  cyl((j*1.25,-1,-4.783),(j*1.25,-.923,-4.783),.104,dark,.012,8)
  cyl((j*1.25,-1.024,-4.783),(j*1.25,-.986,-4.783),.06,iron,.006,6)
 for j in range(-2,2):
  box(j*1.25+.625,-.97,-4.86,.47,.041,.035,cyan,.009)
  span(j*1.25,-4.99,j*1.25+1.25,-3.75,-.12,.101,dark)
def track(x,z,w,a):
 cut(x,0,z-.17,w,1.5,.34,.08,steel)
 cut(x,0,z-.47,w-.15,1.15,.43,.12,dark)
 box(x,-.766,z-.154,w-.25,.023,.033,a)
 for i in range(int(w/.53)):
  box(x-w*.5+.25+.53*i,0,z+.006,.49,1.48,.028,iron,.008)
def hub(x,z,r=.18):
 for f,y,m in [(1,-.34,dark),(.79,-.4,edge),(.59,-.43,panel),(.31,-.47,gold)]:
  cyl((x,y,z),(x,.1,z),r*f,m,.008,40)
def sparks(x,z,n=22):
 for j in range(n):
  a=u(0,pi*2);r=u(.11,.69)
  p=V((x,-.55,z));v=V((cos(a),0,sin(a)))
  cyl(p+v*r,p+v*(r+u(.02,.14)),u(.004,.012),glow if j%2 else amber,n=6)
 light((x,-.65,z),15,'ffb02a',.26)
def ring(x,z,r=.184):
 B.ops.mesh.primitive_torus_add(location=(x,-.12,z),rotation=(pi/2,0,0),major_radius=r,minor_radius=.034,major_segments=40,minor_segments=12)
 apply(B.context.object,gold,'Grip',smooth=True)
def rope2(*p,r=.032,a=rope,y=.06):
 line([(x,y,z) for x,z in p],r,a)
def hero(root,head,sh,hip,leg,arm,name,band=True):
 x,z=root
 def pt(p):return (x+p[0],z+p[1])
 stick(pt(head),pt(sh),pt(hip),[[pt(p)for p in limb]for limb in leg],[[pt(p)for p in limb]for limb in arm],band)
 label('HARD WORK' if band else 'MONEY',*pt(name),2.43 if band else 1.42)
if shot==2:
 # Traveling hoist and failed link
 box(0,0,5.58,9.4,.91,.21,steel,.037);box(0,-.46,5.58,9,.04,.052,amber)
 cut(.83,0,5.34,1.16,.87,.37,.1,gold);hub(.46,5.38);hub(1.2,5.38)
 for x in [.44,1.21]:rope2((x,5.25),(x,.0+2.08),y=.37,a=brass)
 track(.83,2.08,1.89,glow);cash(.81,4.2)
 box(0,0,1.33,9,.47,.16,panel,.025)
 for x,z in [(-2.49,-.24),(-1.02,-.19),(.74,-.15),(2.35,-.34)]:
  hub(x,1.32,.14)
  if x< -1.5:
   rope2((x,1.32),(x+.21,.42));sparks(x+.21,.42)
   ring(x+.36,-.89);rope2((x+.36,-.71),(x+.66,-.51))
  else:
   ring(x,z);rope2((x,1.32),(x,z+.18))
 hero((0,0),(-.64,-.94),(-.76,-1.24),(-.96,-1.82),[[(-.42,-2),(-.56,-2.55),(-.4,-2.62)],[(-1.36,-2.23),(-1.92,-2.18),(-1.98,-2.33)]],[[(-1.01,-.83),(-1.02,-.37)],[(-.26,-1.08),(.115,-.76)]],(-.39,.74))
if shot in (3,4):
 # Upper gate opened by payment, lower operated by the rope
 for idx,z in enumerate([1.58,-3.57]):
  track(0,z,9.5,cyan if idx else glow)
  x=.78
  lift=2.55 if not idx else (1.52 if shot==3 else .89)
  for dx in [-.37,.37]:
   box(x+dx,.78,z+1.85,.12,.18,3.68,steel,.02)
   box(x+dx,.679,z+1.85,.034,.02,3.65,gold if not idx else blue)
  cut(x,0,z+lift+1.23,.73,1.14,2.46,.1,panel,.026)
  for j in range(5):
   cut(x,-.602,z+lift+.29+j*.458,.65,.1,.41,.049,steel)
   box(x,-.657,z+lift+.29+j*.458,.34,.022,.025,iron)
  box(x,-.61,z+lift+.093,.625,.069,.105,glow if not idx else amber)
  cut(x,-.09,z+3.48,1.15,1.4,.46,.09,dark);hub(x,z+3.49)
 cash(1.76 if shot==3 else 2.65,3.697)
 cut(-.38,0,2.09,.46,.5,1,.055,panel);box(-.38,-.26,2.39,.28,.04,.055,glow)
 label('$',-.38,2.09,.21,-.3,glow,1)
 hub(-.51,-.078,.19)
 grip=-2.21 if shot==3 else -1.58
 rope2((-.51,grip),(-.51,-.18),(-.43,.086),(.71,.086),(.912,-.01),(.93,-.23),y=-.22)
 ball(-.51,-.22,grip,.071,gold)
 if shot==3:
  hero((-1.16,-3.55),(-.09,1.76),(-.13,1.45),(.06,.87),[[(.55,.64),(.48,.06),(.65,.06)],[(-.16,.43),(-.58,.055),(-.42,.055)]],[[ (.22,1.19),(.65,1.45)],[(.26,1.63),(.65,1.94)]],(-.81,2.47))
 else:
  hero((.46,-3.56),(.86,.54),(.56,.52),(-.02,.282),[[(-.55,.47),(-1.075,.21),(-1.17,.07)],[(-.56,.1),(-1.12,.055),(-1.27,.07)]],[[(.91,.19),(1.31,.08)],[(.96,.63),(1.42,.63)]],(-1.49,1.09))
  sparks(1.11,-2.7,12)
if shot>=6:
 # Vertical race, two separate cables and a shared exit
 red=mat('ff3620',-3);warm=mat('fff2ca',-3.4)
 def climber(x,z,success=True):
  rope2((x,5.75),(x,-9),r=.043,y=.02)
  for j in range(-7,6):
   cyl((x,.02,j),(x,.02,j+.07),.053,brass,.005)
  hero((x,z),(-.366,.403),(-.49,.12),(-.655,-.48),[[(-.136,-.701),(-.207,-1.24),(-.016,-1.2)],[(-.504,-1.008),(-.834,-1.48),(-.681,-1.575)]],[[(-.198,.482),(0,.91)],[(-.197,-.17),(0,.236)]],(-.64,1.56),success)
 def winch(z,fail):
  x=-1.62
  for dx in [-.66,.66]:
   box(x+dx,.31,-3.63,.146,.26,12.6,steel,.026)
   box(x+dx,.16,-3.63,.041,.05,12.53,amber if not fail else brass)
   cut(x+dx,0,2.65,.32,.51,.32,.065,dark)
   box(x+dx,-.27,2.65,.2,.05,.1,red if fail else glow)
  track(x,z,2.06,red if fail else glow)
  for dx in [-.7,.7]:hub(x+dx,z-.28)
  if fail:sparks(x-.74,z-.14,16)
 def summit(z):
  track(2.49,z,4.43,glow)
  for i in range(3):
   cut(2.51,1+i*.095,z+1.78,2.25-i*.23,.12,3.74-.2*i,.22,[steel,brass,warm][i])
  for dx in [-1.015,1.015]:
   box(2.51+dx,.89,z+1.73,.056,.05,3.07,glow)
  box(2.51,.92,z+3.418,1.765,.06,.064,glow)
  cut(2.51,.876,z+1.683,1.78,.048,3.33,.157,warm,.004)
  light((2.5,.2,z+1.4),385,'ffd48a',1.45)
 if shot in (6,7,8):
  for x in [-1.62,1.86]:
   hub(x,5.71,.225)
  box(0,.52,5.73,10,.54,.25,steel)
  z={6:.66,7:.77,8:-2.82}[shot]
  winch(z,shot!=6)
  if shot==6:
   cash(-1.62,z+2.12)
   rope2((-1.62,5.72),(-1.62,z),y=.39)
   climber(1.86,-2.18)
   track(1.89,-4.46,4.86,cyan)
  elif shot==7:
   climber(-1.62,2.39,False)
   suitcase(-2.31,z+.63)
   for i in range(6):
    cut(-.87+u(-.25,.32),-.43,z+.67+i*.293,.39,.02,.163,.013,mat('7fa86e',.33),.005).rotation_euler[1]=u(-.16,.16)
   climber(1.86,-1.07)
  else:
   climber(1.86,2.03)
   rope2((-1.62,5.71),(-1.62,-2.76),y=.33)
   hero((-2.13,z),(.23,1.53),(.09,1.267),(-.095,.674),[[ (.433,.519),(.26,.068),(.412,.068)],[(-.35,.195),(-.849,.06),(-.727,.057)]],[[ (.375,1.576),(.51,2.015)],[(.411,.984),(.515,.601)]],(-.04,2.636),False)
   suitcase(-1.065,z+.623)
   sparks(-1.62,z+2.11,10)
 else:
  summit(1.78)
  # The winner steps into the light
  hero((1.36,1.8),(.153,2.001),(.073,1.69),(-.058,1.063),[[ (.327,.621),(.445,.065),(.624,.065)],[(-.22,.538),(-.645,.173),(-.53,.067)]],[[(-.184,1.318),(-.421,.932)],[(.406,1.418),(.8,1.534)]],(-.6,2.776))
  track(-2.25,-3.17,4.67,brass)
  rope2((.298,1.65),(.037,.1),(.075,-2.9),(-.122,-5.62))
  hero((-2.045,-3.146),(.62,1.128),(.352,1.226),(-.067,.784),[[ (.281,.396),(.063,.064),(.242,.06)],[(-.114,.195),(-.659,.062),(-.828,.067)]],[[ (.522,.836),(.382,.424)],[(.722,.931),(.813,.508)]],(.12,2.047),False)
  suitcase(-.827,-2.534)
  for i in range(46):
   ball(u(.16,3.85),u(-.9,-.45),u(1.95,6.04),u(.006,.021),glow)
label('W I L L F O R G E',0,-5.881,1.62,a=mat('788498',-1),sp=1.04)
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
layers=nt.nodes.new('CompositorNodeRLayers');last=layers
if res==100:
 n=nt.nodes.new("CompositorNodeBlur");n.filter_type="GAUSS";n.size_x=2;n.size_y=2;nt.links.new(last.outputs[0],n.inputs[0]);last=n
for size,fac,thr in [(7,-.58,1.19),(9,-.43,1.40)]:
 n=nt.nodes.new('CompositorNodeGlare');n.glare_type='FOG_GLOW';n.quality='HIGH';n.threshold=thr;n.size=size if res==100 else size-1;n.mix=fac;nt.links.new(last.outputs[0],n.inputs[0]);last=n
comp=nt.nodes.new('CompositorNodeComposite');nt.links.new(last.outputs[0],comp.inputs[0])

title=['swing','broken-ring','lift','escape','rotors','ascent','limit','overtake','light'][shot-1]
s.render.filepath=path+f'{shot:02d}-{title}.png'
if '--check' not in arg:
 B.ops.render.render(write_still=True)
