exec(open('wide.py').read().split('for x,w in [(-3.1')[0])
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.17,.27,.58,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.44
s.cycles.samples=6
def emit(c,v):
 p=mat(c).node_tree.nodes.get('Principled BSDF')
 p.inputs['Emission Color' if b.app.version[0]>=4 else 'Emission'].default_value=col(c);p.inputs['Emission Strength'].default_value=v
ob('618cc0',(0,3.14,3),(13,.26,6.2))
for n in range(32):
 ob('b5c1de',(-5.9+n*.38,2.97,.57),(.377,.09,1.16))
 ob(r.choice(['bf8161','b57254','b07156']),(0,2.94-n*.45,-.051),(14,.45,.1),0,.009)
ob('d9dbff',(0,2.9,1.16),(13,.17,.12));ob(cream,(0,2.9,.08),(13,.19,.16))
ob(navy,(-2.24,2.94,2.92),(3.4,.12,2.84))
ob('132474',(-2.24,2.83,2.92),(3.23,.12,2.66))
emit('132474',.56);emit('effcfa',3);emit('ffe5a2',3.9)
for i in range(45):
 x=r.uniform(-3.75,-.72);z=r.uniform(1.7,4.16);d=r.uniform(.012,.041)
 ob('effcfa',(x,2.73,z),(d,d,d),1)
ob('effcfa',(-1.57,2.72,3.45),(.69,.05,.69),1)
ob('132474',(-1.42,2.68,3.57),(.55,.05,.55),1)
for x in [-3.94,-2.24,-.54]:ob(cream,(x,2.6,2.92),(.09,.18,2.86))
for z in [1.55,2.94,4.32]:ob(cream,(-2.24,2.6,z),(3.5,.18,.105))
for j in [-1,1]:
 for n in range(7):
  ob('9e8cca',(-2.24+j*(1.57+n*.093),2.5+sin(n*2)*.064,2.79),(.23,.21,3.5),1,0,(0,-.066*j,0))
ob('b5b6cb',(-2.24,2.45,1.54),(4.16,.55,.12))
ob('9c7390',(0,2.4,.55),(1.91,.86,1.1),0,.06)
for i in range(3):
 ob('ebae8f',(0,1.93,.26+.32*i),(1.72,.10,.285))
 for j in [-1,1]:ob(gold,(j*.49,1.85,.26+.32*i),(.12,.1,.12),1)
books(.04,2.35,1.105,6)
ob(wood,(-.56,2.24,1.39),(.12,.12,.55),2)
ob('ffe5a2',(-.56,2.24,1.76),(.79,.79,.58),3,.02,(pi,0,0))
area(-.55,2.1,1.62,(-.65,2,0),40,.73,(1,.52,.27))
for j in [-1,1]:
 ob(wood,(2.83+j*1.35,1.86,.83),(.16,1.8,1.66))
 ob('ffda9a',(2.83+j*1.36,1.04,1.73),(.23,.23,.23),1)
ob(cream,(2.83,1.96,.61),(2.76,1.72,.32),0,.13)
ob('d29ebb',(3,1.92,.81),(2.03,1.37,.29),0,.14)
for i in range(12):ob(wood,(1.6+.22*i,1.05,.94),(.056,.065,1.14),2)
for z in [.4,1.47]:ob(wood,(2.83,1.05,z),(2.8,.13,.12))
for i in range(24):
 x=-5+i*.42;z=3.61+.4*cos(1.68*x)
 if i:line(dark,(x,2.33,z),(x-.42,2.33,last))
 last=z
 ob('ffe5a2',(x,2.33,z-.04),(.089,.083,.109),1)
for i in range(4):
 ob(palette[i],(-3.75+i*.36,1,.18),(.33,.33,.36),0,.04,(0,0,i*.5))
ob(gold,(-3.04,1,.54),(.31,.31,.36),0,.04)
ob('638ab2',(0,.75,.014),(6,3.4,.028),2,.01)
ob('95bece',(0,.75,.03),(5.68,3.08,.018),2,.004)
area(-2.1,1.91,3.16,(0,-1,0),480,2.2,(.26,.55,1))
area(0,-3,4,(0,2,1),230,5,(.67,.71,1))
area(3,1.4,3,(3,1.4,0),48,2,(1,.6,.29))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=43
cam.location=(0,-9,2.12);cam.rotation_euler=(V((0,2,1.59))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=os.path.abspath('bg/night.png');b.ops.render.render(write_still=True)
