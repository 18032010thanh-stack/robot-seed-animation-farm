exec(open("wide.py").read().split("def pot")[0])
s.cycles.samples=10
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.34,.69,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.38
for i in range(26):
 ob(r.choice(['b4785f','995347','ad695a','b47555']),(0,4.0-i*.37,-.04),(16,.367,.08),0,.009)
for i in range(-10,11):
 ob(r.choice(['2c4857','16475b','325566']),(i*.96,7,r.uniform(1,2.9)),(2.2,2,4.1),1)
 if i==0:
  for z in [.1,1.18]:ob('fee2b6',(0,2.85,z),(15,.12,.12))
 ob('f8cea6',(i*.56,2.91,.59),(.16,.15,1.26))
 for j in range(2):ob(r.choice(['32807e','347670','218478']),(i*.64,2.32+j*.48,.12),(.9,.9,r.uniform(.42,1.0)),1)
 for j in range(4):ob(r.choice(['ffa375','f8be66','ff888c']),(i*.64+r.uniform(-.29,.29),2.13,r.uniform(.31,.58)),(.115,.135,.119),1)
for d in (-1,1):
 x=d*3.42
 ob('905441',(x,1.75,1.88),(.16,.17,3.8))
 for i in range(12):
  a=i*2.395;h=1.36+i*.171
  pos=(x+.48*cos(a),1.35+.2*sin(a),h)
  line('e7a67e',(x,1.4,.18),pos,.012)
  ob(['d94a61','21bbbb','fcc14a','f79f90','faf3cb'][i%5],pos,(.57,.63,.74),1)
 area(x,-.18,3,(x,1.7,1.4),131,3,(1,.54,.29))
for x in [-5,5]:
 ob('864755',(x,4.6,1.91),(3.7,2.5,4))
 for t in [-1,1]:
  for z in [1.3,2.88]:
   ob('e0a472',(x+t*.89,3.2,z),(1.2,.23,1.37));ob('ffd593',(x+t*.89,3,z),(1.06,.2,1.2))
area(-2,-3,4,(0,1,.1),350,4,(1,.68,.49))
area(0,3.2,4,(0,3,1),296,4,(.23,.49,1))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=37
cam.location=(0,-7.5,2.16);cam.rotation_euler=(V((0,1,1.53))-cam.location).to_track_quat('-Z','Y').to_euler()
if os.getenv('TEST'):s.render.resolution_percentage=40;s.cycles.samples=2
s.render.filepath=os.path.abspath('bg/p.png');b.ops.render.render(write_still=True)
