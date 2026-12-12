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
 for j in range(12):
  a=j*pi/6+.17;x,y=560,417
  for l in range(r.randint(6,16)):
   a+=r.uniform(-.33,.33);u=x+cos(a)*r.uniform(16,69);v=y+sin(a)*r.uniform(7,31)
   if v<295:break
   p.line([x,y+2,(u,v+2)],'f1c8ad92',3.2);p.line([x,y,(u,v)],'372537',r.uniform(.7,2.8));x,y=u,v
 p.el(579,417,105,28,'3625366a','49303c8b',3)
 p.path([542,404,(271,363),(241,381),(497,414)],'231e354b',None)
 p.el(293,372,90,11,'231e3550',ang=.08);p.glow(544,413,197,27,'1a152aad')
 p.box(*p.b,p.grad((420,302,704),['1d123300','251a3820','0a0d27b9']))
 return p
def diagram():
 p=Pad((-50,-332,460,652),2.5);r=random.Random(265)
 def trace(q):
  p.line(q,'ffecb529',5.2);p.line(q,'fffde8be',1.7)
 trace([35,-56,(22,116,45,71,87,80),(166,83,149,51,153,-53),'Z'])
 for j,k in enumerate([-1,1]):
  x=96+k*18
  trace([x,80,(x+37*k,142),(x+26*k,223),(x+58*k,228),(x+64*k,245),(x,245),(x+8*k,153),(x-11*k,80)])
  trace([96+57*k,-29,(96+129*k,22),(96+145*k,-5),(96+54*k,-56)])
  p.el(96+145*k,14,14,13,None,'fff5d6be',2)
  trace([x+14*k,146,(x+19*k,146),(x+16*k,205),(x+10*k,208),'Z'])
 p.el(94,-118,53,54,None,'ffebc5c6',2)
 for l in range(11):
  for j in range(5):
   x=196+j*12;y=98+l*5;p.line([x,y,(x+r.uniform(4,11),y)],'ffc7777c',1.7)
 return p
def loadmark(n):
 p=Pad((-4,-35,160,76),3);c=p.c
 c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);c.set_font_size(40);c.move_to(1,8);c.text_path('× '+str(n));p.end('fff3d4','403144',1.7)
 for j in range(10):p.box(3+j*12,21,8,5,'ffd48e' if j<n/10 else 'a696a3')
 return p
def suit():
 p=Pad((-38,2,282,193),4)
 p.path([1,57,(61,33),(96,81,124,66,165,100),(205,120),(196,151,185,157,170,179),(95,138,69,146,40,99),(-7,67),'Z'],p.grad((95,63,61,158),['ffcf9f','ada5a5','60596c']),ink,4)
 p.path([37,96,(91,139,105,116,178,169),(191,146),(169,177),(89,136,68,145,37,96)],'534f6882',None)
 p.line([78,71,(116,83,148,93,202,122)],'ffb454',3);p.line([108,92,(83,110)],'6560786e',6);return p
def profile(phase):
 p=Pad((-81,-70,162,142),5)
 if phase=='grit':
  p.line([-60,-8,(-45,1),(-58,6)],ink,4)
  p.box(-52,22,21,11,'f3dbea',ink,3)
  for i in range(2):p.line([-45+6*i,23,(-45+6*i,31)],ink,1.4)
 else:
  p.el(-48,0,6,9,ink);p.line([-57,-5,(-40,-2)],ink,4.5)
  if phase=='breath':p.el(-59,31,6.5,9,ink);p.el(-60,34,3,3,'bd4560')
  else:p.line([-58,26,(-44,26)],ink,3.4)
 p.line([-61,-32,(-41,-26,-39,-26,-32,-22)],ink,4.6)
 p.el(-24,19,16,7,'f4718362')
 return p
def sleeve():
 p=Pad((-26,-20,52,78),4)
 p.path([-17,1,(-13,-18,13,-17,18,3),(18,33),(11,37,-6,38,-17,33),'Z'],p.grad((-15,10,19,27),['e0c9ad','9d949b','5c5869']),ink,3.6)
 p.line([-9,-2,(-6,-6,2,-7,7,-4)],'fff7db',2.4);return p
def palm():
 p=Pad((-68,-32,110,70),4)
 p.path([0,-10,(-21,-7),(-43,4),(-63,15,-54,20,-46,18),(-54,25,-49,25,-39,21),(-42,27,-34,27,-27,22),(-21,23,-9,16,0,9),(15,5,12,-3,10,-9)],p.grad((-18,6,1,15),['dfdeef','8c8ba6']),ink,3.4)
 for i in range(3):p.line([-50+i*9,18+i*2,(-42+i*10,12+i*2),(-34+i*9,9+i*2)],ink,1.5)
 return p
