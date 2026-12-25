import bpy as b, math as m, random as r, os
from mathutils import Vector as V
from math import sin,cos,pi
r.seed(74)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.max_bounces=3;s.cycles.use_denoising=False
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
if os.getenv("PRODUCTION"):s.render.resolution_x=1920;s.render.resolution_y=1080
s.view_settings.view_transform='AgX' if b.app.version[0]>=4 else 'Filmic';s.view_settings.look='AgX - Medium High Contrast' if b.app.version[0]>=4 else 'Medium High Contrast';s.view_settings.exposure=.35
s.world=b.data.worlds.new("day");s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.84,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.65
def col(c):return tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
mats={}
def mat(c):
 if c in mats:return mats[c]
 a=b.data.materials.new(c);a.diffuse_color=col(c);a.use_nodes=True;p=a.node_tree.nodes.get("Principled BSDF");p.inputs['Base Color'].default_value=col(c);p.inputs['Roughness'].default_value=.69
 mats[c]=a;return a
def ob(c,loc,dim,typ=0,k=.025,rot=(0,0,0)):
 if typ==0:b.ops.mesh.primitive_cube_add(size=1)
 if typ==1:b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.5)
 if typ==2:b.ops.mesh.primitive_cylinder_add(vertices=32,radius=.5,depth=1)
 if typ==3:b.ops.mesh.primitive_cone_add(vertices=32,radius1=.36,radius2=.5,depth=1)
 o=b.context.object;o.location=loc;o.scale=dim;o.rotation_euler=rot;o.data.materials.append(mat(c))
 if typ==1:
  for f in o.data.polygons:f.use_smooth=True
 if k and typ!=1:
  for v in o.data.vertices:v.co=[a*d for a,d in zip(v.co,dim)]
  o.scale=(1,1,1);q=o.modifiers.new("soft","BEVEL");q.width=k;q.segments=3
 return o
def line(c,a,d,th=.024):
 a=V(a);d=V(d);v=d-a;ob(c,(d+a)/2,(th,th,v.length),2,0,v.to_track_quat('Z','Y').to_euler())
def area(x,y,z,t,p,w,clr=(1,.85,.69)):
 D=b.data.lights.new('key','AREA');D.energy=p;D.shape='DISK';D.size=w;D.color=clr;O=b.data.objects.new('key',D);s.collection.objects.link(O);O.location=(x,y,z);O.rotation_euler=(V(t)-O.location).to_track_quat('-Z','Y').to_euler()
cream='fff2d6';pine='c07b45';gold='f1a950';plum='744352';wood='e7ac6a';tea='298679';red='e45c4b';sky='83ccea';navy='38547a';dark='674133'
palette=[tea,red,gold,navy,'88bac6','b55945','ffdf9e',plum]
def pot(x,y,z,l,cc,flower=False):
 ob(cc,(x,y,z+.17*l),(.39*l,.39*l,.34*l),3);ob(cc,(x,y,z+.32*l),(.42*l,.42*l,.07*l),2)
 ob(dark,(x,y,z+.36*l),(.35*l,.35*l,.014),2,0)
 for j in range(12):
  a=j*2.4;h=l*r.uniform(.22,.62);d=l*r.uniform(.09,.41);v=V((cos(a)*d,sin(a)*d,h));A=V((x,y,z+.325*l))
  o=ob(r.choice(['528b46','94bd54','286f56','6ab967']),A+v*.54,(.145*l,.067*l,v.length),1,0,v.to_track_quat('Z','Y').to_euler())
  if flower and j%2==0:
   v.z+=.2*l;line('61854f',A,A+v,.013*l);X,Y,Z=A+v
   for i in range(6):ob([red,gold,cream][j%3],(X+.078*l*cos(i*pi/3),Y,Z+.078*l*sin(i*pi/3)),(.11*l,.074*l,.116*l),1)
   ob(gold,(X,Y-.05*l,Z),(.09*l,.09*l,.09*l),1)
def books(x,y,z,n):
 for i in range(n):
  w=r.uniform(.08,.18);h=r.uniform(.33,.66);cc=r.choice(palette);x+=w*.5
  ob(cc,(x,y,z+h/2),(w,.29,h),0,.009)
  for dz in [.08,h-.07,h-.11]:ob(cream,(x,y-.147,z+dz),(w*.77,.01,.013),0,0)
  x+=w*.5+.008
def poster(x,z,w,h,c):
 ob(pine,(x,2.91,z),(w,.08,h));ob(cream,(x,2.85,z),(w-.08,.05,h-.08));ob(c,(x,2.81,z),(w*.8,.02,h*.8))
 ob('ffd16b',(x+.15*w,2.786,z+h*.12),(.32*w,.02,.32*w),1)
 for i in range(2):ob(['69aea1','277077'][i],(x+(i-.5)*w*.29,2.77-i*.03,z-h*.22),(.53*w,.018,.34*h),1)
for x,w in [(-3.1,6.7),(5.45,3.3)]:ob('f4d6a8',(x,3.12,2.9),(w,.24,6))
for z,h in [(.73,1.46),(5.29,1.52)]:ob('f6d8ad',(2,3.12,z),(3.65,.24,h))
for x in [-5.8,5.8]:ob('ffdfc3',(x,0,2.8),(.2,8,5.6))
for i in range(36):
 x=-5.72+i*.325;ob(r.choice(['90bbb1','98c1b7','9bc6bb']),(x,2.94,.68),(.322,.12,1.36),0,.013)
ob('487c78',(0,2.85,1.35),(11.6,.16,.12));ob('cde5ce',(0,2.82,1.43),(11.6,.19,.075))
for i in range(21):ob(r.choice([wood,'d49c6b','dea573']),(0,2.8-.5*i,-.065),(12,.5,.13))
ob(cream,(2,2.84,1.52),(4,.56,.14));ob(wood,(2,2.89,1.44),(4,.4,.059))
for x in [.25,1.14,2.02,2.91,3.8]:ob(cream,(x,3,3),(.085,.18,3.13))
for z in [1.59,3.57,4.51]:ob(cream,(2,3,z),(3.7,.16,.09))
for sign in [-1,1]:
 for i in range(10):
  x=2+sign*(1.57+i*.064);z=2.91+.067*sin(i*1.7)
  ob(['ffad54','ffb95b','ffcb77'][i%3],(x,2.59+.055*cos(i*2),z),(.25,.19,3.58),1,0,(0,.049*sign,0))
 ob('c97841',(2+1.86*sign,2.59,2.31),(.77,.31,.14))
pot(1.09,2.6,1.59,.81,'ffedcc',True);pot(2.94,2.63,1.59,.55,tea)
for i in range(23):
 x=r.uniform(-3,10);y=r.uniform(6,11)
 ob(r.choice(['97bd6b','a9cb62','5ea978']),(x,y,r.uniform(.35,1.8)),(2,2,r.uniform(1.9,3)),1)
for x in [1.7,4,6,8]:
 ob(cream,(x,9,.9),(2,2,2.8));ob('ce5b40',(x,9,2.3),(1.57,2.2,1.57),0,.02,(0,.785,0))
ob('72c1de',(2,15,3),(32,.1,20));u=mat('72c1de').node_tree.nodes.get('Principled BSDF');u.inputs['Emission Color' if b.app.version[0]>=4 else 'Emission'].default_value=(.23,.67,1,1);u.inputs['Emission Strength'].default_value=2.2
for x,z in [(1.3,4.4),(6,3.8),(7,5.3)]:ob('ffffff',(x,11,z),(2,.7,.62),1)
for z in [2.16,3.32]:
 ob(wood,(-3.05,2.66,z),(3.15,.59,.113))
 for x in [-4.2,-1.8]:ob(pine,(x,2.8,z-.19),(.12,.24,.38))
books(-4.3,2.61,2.222,8);pot(-2.82,2.6,2.22,1.02,'e38351');books(-2.48,2.63,2.22,5)
pot(-3.85,2.58,3.38,1.13,tea,1);books(-3.43,2.67,3.38,7)
for i in range(3):ob([tea,gold,red][i],(-2.08,2.6,3.46+.14*i),(.63-i*.09,.38,.14))
poster(-.78,2.88,.87,1.15,'85cfc9');poster(-4.9,3.45,.93,1.3,'ed976a')
for j in range(11):
 x=-4.98+.47*j;z=4.59-.68*sin(pi*j/10)
 if j:line(dark,prev,(x,2.09,z),.015)
 prev=(x,2.09,z)
 me=b.data.meshes.new('flag');me.from_pydata([(x-.17,2.09,z),(x+.17,2.09,z),(x+.01,2.08,z-.32)],[],[[0,1,2]]);O=b.data.objects.new('flag',me);s.collection.objects.link(O);me.materials.append(mat([red,tea,gold,cream][j%4]))
ob(pine,(-3.02,2.32,.57),(3.46,.89,1.14));ob(wood,(-3.02,2.29,1.19),(3.59,1.01,.12))
for x in [-4.2,-3.03,-1.86]:
 for z in [.34,.85]:ob('ecb373',(x,1.86,z),(1.11,.088,.45));ob(dark,(x,1.77,z),(.11,.105,.11),1)
pot(-3.98,2.26,1.25,1.0,cream);books(-2.57,2.21,1.25,5)
for i in range(3):ob([red,navy,cream][i],(-3.21,2.3,1.302+i*.11),(.7,.43,.105),0,.015,(0,0,i*.09))
pot(3.51,2.28,0,1.76,'f0cf9a')
area(2.45,2.53,3.7,(-1,0,1),330,3)
area(-2,-3,4.25,(0,2.5,1.5),450,5)
D=b.data.lights.new('sun','SUN');D.energy=5.4;D.angle=.115;D.color=(1,.79,.51);O=b.data.objects.new('sun',D);s.collection.objects.link(O);O.rotation_euler=V((-.99,-1,-.68)).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=46
# Wide setup
cam.data.lens=35
cam.location=(1.15,-6.8,2.45);cam.rotation_euler=(V((1.5,1.1,1.54))-cam.location).to_track_quat('-Z','Y').to_euler()
for i in range(6):
 ob(['a34e27','ffdb9c','f88e33','fff3cb','e65b29','f89833'][i],(.93,-.23,.013+.006*i),(5.8-i*.54,4.34-i*.413,.018),2,.005)
for i in range(34):
 a=2*pi*i/34;ob('fff7e3',(.93+2.2*cos(a),-.23+1.63*sin(a),.036),(.096,.096,.015),2,0)
for i in range(11):ob(cream,(1+.17*i,2.58,.76),(.128,.29,1.02),0,.049)
for i in (3.6,5.02):
 for j in (.12,1.92):ob(dark,(i,j,.22),(.18,.17,.42))
ob('cf783c',(4.37,1.04,.49),(1.93,2.41,.39),0,.09)
ob('ffb459',(5.17,1.04,1.14),(.45,2.56,1.57),0,.18)
ob('ffdd99',(4.18,1.04,.81),(1.57,2.35,.35),0,.17)
for j in [-.12,2.18]:
 ob('ee883e',(4.37,j,.93),(1.9,.33,.93),0,.16)
ob('abdbb7',(4.76,1.55,1.29),(.53,.87,.85),0,.2,(.27,.21,0))
s.render.filepath=os.path.abspath('bg/wide.png')
b.ops.render.render(write_still=True)
