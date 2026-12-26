exec(open('wide.py').read().split('for x,w in [(-3.1')[0])
s.cycles.samples=5;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.43,.74,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=1.25
ob('87bb42',(0,0,-.14),(46,70,.26))
for j in range(7):
 for i in range(-6,7):ob(r.choice(['dfb97a','f1c98b','fedca2','fbd599']),((i+.5*(j%2))*1.14,1-j*.84,-.03),(1.133,.828,.075),0,.018)
for i in range(-9,10):
 x=i*1.6
 ob('7caa60',(x,12,r.random()+.3),(5,5,6),1)
 ob('89aece',(x,19,1),(11,8,r.uniform(10,16)),3)
 for k in range(3):ob(r.choice(['719a24','a6cd42','50812f']),(x+r.random(),4+r.random(),r.random()*.5),(2,2,1.7),1)
for x in [-5,-2.65,1.8,6]:
 ob(dark,(x,4,2),(.38,.43,4),2)
 for i in range(19):
  a=i*2.4;ob(r.choice(['b0d347','63a72f','467e35','94cf3c']),(x+cos(a)*r.random()*1.6,4+sin(a),3.62+r.random()*2),(2,2,1.9),1)
for i in range(32):
 x=(i-16)*.44;ob('f4d694',(x,2.73,.55),(.285,.15,1.08),0,.034)
 ob('f4d694',(x,2.73,1.07),(.208,.14,.208),0,.012,(0,pi/4,0))
for h in (.25,.8):ob('c67d42',(0,2.86,h),(16,.12,.14))
for j in range(16):
 x=-6.7+.91*j;z=4.2-.94*sin(j*pi/15)
 if j:line(dark,prev,(x,2.25,z),.013)
 prev=(x,2.25,z)
 me=b.data.meshes.new('flag');me.from_pydata([(x-.25,2.25,z),(x+.25,2.25,z),(x,2.25,z-.55)],[],[[0,1,2]]);obj=b.data.objects.new('flag',me);s.collection.objects.link(obj);me.materials.append(mat([red,gold,tea,cream][j%4]))
for x in [-4.3,-3.5,3.4,4.4]:pot(x,1.92,.01,1.6,'c85631',True)
area(-4,-4,6,(0,0,0),530,6)
D=b.data.lights.new('sun','SUN');D.energy=6;D.angle=.14;D.color=(1,.82,.56);O=b.data.objects.new('sun',D);s.collection.objects.link(O);O.rotation_euler=V((.66,.34,-1)).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=35
cam.location=(.55,-7.45,2.08);cam.rotation_euler=(V((.12,1,1.53))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=os.path.abspath('bg/yard.png');b.ops.render.render(write_still=True)
