exec(open('wide.py').read().split('def pot')[0])
name=os.environ['PLATE']
s.cycles.samples=7
gym=name=='gym'
stadium=name=='track'
grass='6da043'
if gym:
 ob('ffda95',(0,6,4),(24,.24,8))
 for i in range(-5,6):
  x=i*1.88
  if i%2:
   ob(navy,(x,5.8,4.1),(1.68,.2,2.7))
   ob('c0f4ff',(x,5.66,4.1),(1.52,.1,2.55))
   for z in [3.6,4.6]:ob(cream,(x,5.57,z),(1.53,.14,.05))
   ob(cream,(x,5.54,4.1),(.065,.1,2.62))
  else:
   ob(red,(x,5.67,4.44),(.97,.09,2.5))
   for z in [3.3,5.53]:ob(gold,(x,5.60,z),(.97,.1,.07))
   ob(gold,(x,5.58,4.4),(.63,.06,.62),1)
 for i in range(4):
  ob('b86e42',(0,2.74+i*.72,.26+i*.43),(22,.72,.52+.0),0,.03)
  ob('f8b55b',(0,2.70+i*.72,.50+i*.43),(22,.79,.08))
 for x in range(-8,9):ob(cream,(x,2.34,.27),(.12,.08,.5))
 ob(tea,(0,0,-.07),(22,16,.14))
 for x in [-4.2,4.2]:ob(cream,(x,-1,.008),(.06,6,.012))
 for y in [-2,1.9]:ob(cream,(0,y,.008),(16,.055,.012))
 area(-3,-1,6,(0,3,0),830,5)
else:
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.73,1,1)
 ob(grass,(0,4,-.07),(60,45,.14))
 for i in range(-8,9):
  ob(r.choice(['7ebebe','76a7ae','8198c0']),(i*2.6,15,1),(6,7,r.uniform(8,13)),1)
  x=i*1.7;y=r.uniform(5.4,9.1)
  ob(dark,(x,y,1.15),(.32,.3,2.35),2)
  for j in range(3):ob(r.choice(['539145','467544','8cbb3c','abce4a']),(x+r.uniform(-.75,.75),y,2.45+r.random()*1.46),(2.35,2.55,2.9),1)
 for x in [-5,4.8]:
  ob('ffcf88',(x,4.65,1.65),(4.83,2.9,3.3))
  for i in [-1,1]:
   ob('953c36',(x,4.65+i*.92,3.73),(5.4,2.25,.18),0,.05,(-i*.51,0,0))
  for j in range(4):
   a=x+j*1.18-1.79
   for z in [1.1,2.48]:
    ob(cream,(a,3.16,z),(.86,.16,1.01));ob(navy,(a,3.05,z),(.7,.08,.86));ob(sky,(a,3,z+.06),(.59,.06,.68));ob(cream,(a,2.94,z),(.05,.08,.83))
 if stadium:
  ob('c7654a',(0,-.25,.005),(24,4.9,.02))
  for i in range(6):ob(cream,(0,-2.66+i*.97,.017),(22,.048,.01))
  for i in [-1,1]:ob(cream,(i*3.37,-.25,.019),(.09,4.85,.01))
 else:
  ob('dab37f',(0,-.47,.008),(14,6,.02))
  for i in range(-6,7):
   x=i*.82
   ob(cream,(x,2.71,.6),(.15,.15,1.2));ob(cream,(x,2.71,1.24),(.19,.19,.19),1)
   for j in range(5):
    a=x+r.uniform(-.4,.4);h=r.uniform(.21,.72)
    line(grass,(a,2.41,.01),(a,2.41,h),.044)
    ob(r.choice([red,gold,cream]),(a,2.41,h),(.22,.17,.22),1)
  for z in [.48,.95]:ob(cream,(0,2.72,z),(15,.11,.12))
 light=b.data.lights.new('Sun','SUN');light.energy=2.4;light.angle=.16
 o=b.data.objects.new('Sun',light);s.collection.objects.link(o);o.rotation_euler=(.53,-.63,-.3)
area(2,-4,6,(0,1,1.3),540,5)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=37
cam.location=(.24,-7.5,2.06);cam.rotation_euler=(V((0,1,1.49))-cam.location).to_track_quat('-Z','Y').to_euler()
if os.getenv('TEST'):s.render.resolution_percentage=40;s.cycles.samples=2
s.render.filepath=os.path.abspath('bg/'+name+'.png');b.ops.render.render(write_still=True)
