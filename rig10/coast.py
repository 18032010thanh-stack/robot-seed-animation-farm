exec(open('wide.py').read().split('def pot')[0])
key=os.environ['LOC']
night=key in 'ndlhc'
s.cycles.samples=8
s.view_settings.exposure=.2
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.045,.11,.27,1) if night else (.37,.75,1.,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.65 if night else .87
def lamp(x,y,z,h,pow=2.4):
 m=mat(h)
 bs=m.node_tree.nodes.get('Principled BSDF')
 (bs.inputs.get('Emission Color') or bs.inputs.get('Emission')).default_value=col(h)
 bs.inputs['Emission Strength'].default_value=pow
 ob(h,(x,y,z),(.155,.155,.18),1)
def plank(x,y,z,w=12):
 for j in range(25):
  ob(r.choice(['ce895b','d49b67','bb8056','d99e77']),(x,y-j*.328,z-.071),(w,.323,.14),0,.008)
def sea():
 ob('167590' if night else '33adc0',(0,8,-.56),(160,95,.24))
 for i in range(-9,10):
  ob(r.choice(['548a96','85aaa7','649e92']),(i*3,24+r.uniform(-2,2),-.5),(10,7,2+r.random()*4.3),1)
 for i in range(57):ob('98edf1',(r.uniform(-15,15),r.uniform(4,17),-.429),(r.uniform(.11,1.6),.075,.012))
def tower(x,y):
 ob(cream,(x,y,1.96),(2.15,2.15,4.85),2)
 for i in range(3):ob(red,(x,y,1.08+1.28*i),(2.18,2.18,.54),2)
 ob(navy,(x,y,4.35),(2.86,2.86,.24),2)
 ob('ffe9a1',(x,y,5.04),(1.82,1.82,1.36),2)
 for i in range(8):
  a=i*pi/4;ob(navy,(x+.87*cos(a),y+.87*sin(a),5.03),(.08,.08,1.48))
 b.ops.mesh.primitive_cone_add(vertices=32,radius1=1.37,radius2=.12,depth=.94,location=(x,y,6.13));b.context.object.data.materials.append(mat(red))
 ob(navy,(x,y,6.66),(.31,.31,.31),1)
def fence(y,h):
 for i in range(-5,6):
  x=i*1.2
  ob(dark,(x,y,h*.44),(.18,.18,h*1.35));ob(cream,(x,y,h),(.22,.22,.12))
  for z in [.39,.83]:line('f9ce88',(x,y,z*h),(x+1.2,y,z*h),.047)
def crate(x,y,z,w):
 ob(pine,(x,y,z+w/2),(w,w,w))
 for i in [-1,1]:
  ob(dark,(x+i*.406*w,y-.51*w,z+.5*w),(.08*w,.07*w,w))
  ob(gold,(x,y-.51*w,z+.5*w+i*w*.43),(w,.06*w,.08*w))
 ob(wood,(x,y-.54*w,z+w/2),(.13*w,.07*w,1.11*w),0,.01,(0,.77,0))
def windows(x,y,z,w,h):
 ob(cream,(x,y,z),(w+.21,.21,h+.22));ob('325278',(x,y-.11,z),(w,.12,h))
 ob('fed494' if night else '9ae2e3',(x,y-.19,z),(w-.11,.04,h-.11))
 ob(cream,(x,y-.21,z),(.07,.06,h));ob(cream,(x,y-.22,z),(w,.06,.064))
if key in 'bnfh':
 sea();plank(0,2.15,0)
 if key in 'bn':tower(3.42,10.7)
 else:tower(-3.77,11.5)
 for i in range(6):
  x=-8.0+1.43*i if key in 'bn' else 1.5+1.43*i
  y=6.74+.6*r.random()
  ob(r.choice([red,'fac37a','86c7b9','ed9264']),(x,y,.6),(1.4,2.,2.11))
  for j in [-1,1]:ob(navy,(x+.43*j,y,1.94),(1.11,2.34,.15),0,.025,(0,.63*j,0))
  windows(x,y-1,.94,.72,.72)
 fence(2.24,1.08)
 if key in 'bn':
  crate(-3.44,1.33,0,1.04);crate(-2.68,1.37,0,.65);crate(-3.62,1.27,1.03,.62)
 else:
  for i in [-1,1]:
   x=3.52*i
   ob(dark,(x,1.63,2),(.16,.16,4))
   for j in range(10):
    h=.4+j*.27
    ob(r.choice(['e66145','fbc546','50cbbc']),(x+.3*sin(j*7),1.51,h),(.42,.42,.53),1)
   area(x,-.5,2.6,(x,1.55,1.4),218,2,(1,.54,.21))
elif key in 'al':
 sea();plank(0,2.94,0)
 for i in range(4):
  y=2.63-i*.28;ob(pine,(0,y,.12*(4-i)),(11,.33,.19))
 fence(3.2,1.17)
 for i in [-1,1]:
  x=i*3.43
  ob('e8ae6b',(x,3.23,1.83),(2.02,1,3.72))
  windows(x,2.64,2.31,1.32,1.37)
  ob('b64c54',(x,2.45,3.36),(2.4,1.43,.12),0,.02,(.27,0,0))
elif key in 'sd':
 plank(0,3.15,0);ob('dbb07f',(0,3.26,2.93),(13,.22,6))
 for i in range(-5,6):ob(pine,(i,3.12,1.95),(.064,.11,4.1))
 windows(-1.73,2.91,2.2,2.63,2.19)
 for j in range(3):
  z=.96+j*.94
  ob(dark,(2.15,2.52,z),(3.91,.61,.11))
  for i in range(9):
   x=.5+i*.398;h=r.uniform(.16,.67);c=r.choice(palette)
   ob(c,(x,2.58,z+h*.5+.05),(.31,.33,h),2);ob(navy,(x,2.58,z+h+.07),(.32,.35,.064),2)
   ob(cream,(x,2.4,z+.2),(.21,.026,.12))
 crate(3.28,1.26,0,.79);crate(-3.26,1.4,0,.83)
 for i in [-1,1]:
  x=3.31*i
  line(navy,(x,1.8,5),(x,1.8,3.04),.05)
  lamp(x,1.8,2.98,'ffd579');area(x,1.4,2.91,(x,1.62,0),190,1.72,(1,.62,.28))
elif key in 'rc':
 sea();plank(0,3.24,0)
 for i in range(-4,5):
  ob('215069',(i*1.27,3.16,2.33),(.17,.21,4.82))
 for z in [.18,1.07,3.47]:ob(dark,(0,3.24,z),(13,.2,.18))
 for i in range(-2,3):
  ob(tea,(i*1.86,3,.5),(1.81,.46,.96));ob(gold,(i*1.86,2.72,.48),(.12,.08,.12),1)
 if key=='c':
  for i in [-1,1]:crate(3.4*i,1.42,0,.92)
else:raise ValueError(key)
if not night:
 L=b.data.lights.new('sun','SUN');L.energy=1.77;L.angle=.15;O=b.data.objects.new('sun',L);s.collection.objects.link(O);O.rotation_euler=(.68,-.44,-.76)
else:area(-1,-3,5,(0,1,0),508,4,(.33,.56,1))
area(-2,-3,6,(0,1,1),590 if not night else 222,5)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=37
cam.location=(0,-7.5,2.24);cam.rotation_euler=(V((0,1,1.57))-cam.location).to_track_quat('-Z','Y').to_euler()
if os.getenv('TEST'):s.render.resolution_percentage=35;s.cycles.samples=2
s.render.filepath=os.path.abspath('bg/'+key+'.png');b.ops.render.render(write_still=True)
