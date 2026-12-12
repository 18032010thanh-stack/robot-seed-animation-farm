from ink import *
def chamber(seed):
 p=Pad((-340,-232,1640,940),2);r=random.Random(seed)
 p.box(*p.b,p.grad((0,-100,0,392),['13162c','363359','262442']))
 for i in range(-5,11):
  x=105+148*i
  for j in range(4):
   y=-315+147*j
   p.box(x,y,147,146,r.choice(['45426270','292b4470','171f3f57']),'14152b',2)
   for s in [6,142]:
    p.el(x+s,y+6,3.5,3,'514564','1a1835',1.2)
   for l in range(12):
    a=x+r.uniform(0,146);b=y+r.uniform(0,146)
    p.path([a,b,(a+3,b+7),(a-2,b+17),(a+11,b+4)],'9394ab15',None)
  if i%2==0:p.box(x-7,-235,14,526,'282841','13152e',1.5)
 p.box(-350,269,1680,28,'201e39','15142d',2);p.box(-350,272,1670,4,'474057')
 p.glow(171,260,525,330,'ffad4acd')
 for i in range(2500):
  x=r.uniform(-225,1040);y=r.uniform(-110,265)
  if i%3==0:x=105+r.randint(-3,6)*148+r.uniform(-5,4)
  if i%5==0:y=r.choice([126,267,-21])+r.uniform(-4,4)
  p.line([x,y,(x+r.uniform(-6,6),y+r.uniform(-2,2))],r.choice(['ffcc7757','ffbf8a81','211b352b']) if ((x-200)/440)**2+((y-225)/216)**2<1 else 'b9b3d022',r.uniform(.5,2.7))
 for i in range(4):
  p.box(852,15+65*i,97,41,'28283f',ink,3);p.line([859,24+65*i,(923,24+65*i)],'a6a6bc3a',3)
 for rad,c in [(181,'1c1d37'),(168,'976039'),(162,'26284b'),(129,'343559'),(110,'19203b')]:p.el(1043,131,rad,rad*1.14,c,ink,3)
 for j in range(24):
  a=j*pi/12;p.el(1043+145*cos(a),131+167*sin(a),5,5,'595577',ink,1.7)
 p.line([906,137,(1188,137)],ink,3)
 p.box(-340,294,1640,414,p.grad((0,293,0,652),['50445b','9a7770','55404c','2e283e']))
 for y in [299,319,350,400,482,615]:p.line([-344,y,(1310,y)],'fbd4bf32',1.35)
 for i in range(-18,19):
  p.line([468+50*i,294,(468+i*292,700)],'ffcfa52c',2.2)
 for a,b in [(322,112),(198,72),(72,31)]:p.el(527,449,a,b,None,'fac3935c',3)
 p.glow(532,395,568,159,'ffcfab47');p.glow(217,361,380,47,'89c4f73e')
 for i in range(145):
  a=r.random()*pi*2;u=r.random()**.55
  p.el(427+92*cos(a)*u,467+37*sin(a)*u, r.uniform(2,9),r.uniform(2,4),'2c1d2bb5','cca29085',1.5)
 r=random.Random(seed+2)
 for j in range(0):
  a=j*pi/6+.17;x,y=560,417
  for l in range(r.randint(6,16)):
   a+=r.uniform(-.33,.33);u=x+cos(a)*r.uniform(16,69);v=y+sin(a)*r.uniform(7,31)
   if v<295:break
   p.line([x,y+2,(u,v+2)],'f1c8ad92',3.2);p.line([x,y,(u,v)],'372537',r.uniform(.7,2.8));x,y=u,v
 p.box(*p.b,p.grad((420,302,704),['1d123300','251a3820','19274853']))
 return p
