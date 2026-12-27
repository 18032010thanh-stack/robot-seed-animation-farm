exec(open('wide.py').read().split('for x,w in [(-3.1')[0])
s.cycles.samples=7
ob('ffdcad',(0,3.16,2),(15,.25,8))
for j in range(9):
 for k in range(22):
  ob(r.choice(['82c2ae','82bdaf','77b3a5','8ec6ad']),((k-11)*.58+.29*(j%2),2.98,.17+j*.297),(.569,.09,.285),0,.017)
for i in range(4):
 for j in (-1,1):
  x=j*(1.65+i*1.18)
  ob(wood,(x,2.59,3.53),(1.17,.79,1.78),0,.044)
  ob(pine,(x,2.16,3.53),(1.09,.12,1.69),0,.032)
  ob('f6bd85',(x,2.09,3.53),(.98,.076,1.52))
  ob(wood,(x,2.04,3.53),(.82,.07,1.38))
  ob(dark,(x-j*.36,1.97,2.99),(.095,.14,.095),1)
ob(cream,(0,2.19,1.1),(14,1.67,.17))
for i in range(10):
 x=-5+i*1.1;ob('c87c47',(x,2.19,.57),(1.08,1.6,1.07));ob(wood,(x,1.34,.57),(1.04,.12,.99))
 ob(plum,(x,1.22,.88),(.37,.11,.051))
for k in range(6):
 x=-3.94+k*.34;z=r.uniform(.42,.76)
 ob(r.choice(['f57e45','eec26a','a3d6d0',cream]),(x,2.35,1.19+z/2),(.29,.29,z),2)
 ob(dark,(x,2.35,1.19+z),(.31,.31,.09),2)
 ob('ffedcf',(x,2.21,1.22+z/2),(.19,.04,.22))
pot(3.1,2.19,1.19,1.2,cream,1)
ob('ffe2ae',(0,2.4,3.01),(2.82,.79,.125))
books(-.94,2.4,3.08,6);pot(.68,2.4,3.08,.78,tea)
line(dark,(-4.8,2.59,2.46),(4.8,2.59,2.46),.04)
for i in range(4):
 x=1.22+i*.34
 line(dark,(x,2.59,2.46),(x,2.59,1.93),.035)
 ob([wood,plum,tea,red][i],(x,2.59,1.89),(.24,.26,.31),2)
ob('d99e7a',(0,-3,-.115),(24,16,.2))
for j in range(7):
 for i in range(-6,7):
  ob(['ffe3b8','f9d8af','ffe8cd'][(i+j*3)%3],(i*1.28,.85-j*1.28,-.04),(1.271,1.271,.08),0,.012)
ob('986b55',(0,1.35,.051),(11.08,.12,.102))
area(3,-2,4.5,(0,2,2),550,4)
area(-2,-1,4.1,(-2,2,1.7),345,3)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=47
cam.location=(0,-12,4.1);cam.rotation_euler=(V((0,1.34,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=os.path.abspath('bg/kitchen.png');b.ops.render.render(write_still=True)
