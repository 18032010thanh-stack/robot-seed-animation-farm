"""Night exterior, three depth planes, rain and flower cels."""
from ink import *
def skyline(seed):
 p=Pad((-230,-185,1420,855),2.5);r=random.Random(seed)
 p.box(*p.b,p.grad((0,-110,0,469),['0b1026','222341','39517b','d29783','f4af72']))
 for j in range(240):
  x=r.uniform(-150,1120);y=r.uniform(-120,239);a=r.uniform(.28,1.25)
  p.el(x,y,a,a,'ffede57c')
 for x,y,k in [(150,48,.82),(556,144,.67),(830,-43,1.25),(-29,199,.67)]:
  for i in range(20):
   u=r.uniform(-170,118)*k;v=r.uniform(-14,12)*k
   p.el(x+u,y+v,max(34,109-i*3)*k,r.uniform(6,31)*k,'29284481',ang=-.07)
  p.line([x-178*k,y+31*k,(x-42*k,y+32*k),(x+34*k,y+24*k),(x+190*k,y+25*k)],'ffc6af37',1.8)
 p.glow(669,77,169,165,'abdafa52');p.el(669,77,32,32,'ffefd9');p.el(659,68,31,31,'374266')
 p.glow(519,292,434,272,'ffb17942')
 for layer,(low,high,wid,haze) in enumerate([(181,281,32,'78749e6d'),(189,328,57,'51477656'),(230,358,89,'0f153535')]):
  x=-245
  while x<1220:
   w=r.uniform(.63,1.37)*wid;y=r.uniform(low,high)-max(0,abs(x-519)-259)*.29
   c=r.choice(['26314d','303252','22304d','332d48','20233c'])
   p.box(x,y,w,640-y,c,'24243d',1.3)
   p.box(x+w*.72,y,w*.28,636-y,'131930a2')
   p.box(x+4,y-4,w*.54,5,c)
   if r.random()<.28:
    p.line([x+w*.31,y,(x+w*.31,y-24)],c,1.65)
    p.glow(x+w*.31,y-23,9,9,'ff547ba0');p.el(x+w*.31,y-23,1.8,1.8,'fb6674')
   a=4+layer*2
   for j in range(1,int(w/a)-1):
    for l in range(int((479-y)/(a*1.75))):
     xx=x+j*a;yy=y+5+l*a*1.75
     light=r.choice(['ffca87','ffebc6','addaff','f0948a'])
     p.box(xx,yy,a*.47,a*.96,light+r.choice(['98','92','ee','7b']) if r.random()<.24 else '141d3485')
     if r.random()<.026:p.glow(xx,yy,a*2.9,a*2.6,'ffc89457')
   p.box(x,y,w,560-y,haze);x+=w+r.uniform(1,8)
 p.glow(580,330,410,158,'acbaf74c');p.glow(856,134,137,235,'f37d8f1a')
 return p
def terrace(seed):
 p=Pad((-190,59,1340,620),2.5);r=random.Random(seed)
 # Left clocktower. The dial is a practical time cue.
 p.box(11,167,156,265,'212539',ink,3);p.box(124,167,43,252,'13182b',ink,2)
 for y in range(269,392,33):
  for x in range(21,152,20):
   p.box(x,y,11,20,r.choice(['42405a','edac6a','373552','171e31']),'161729',1.5)
 p.path([2,166,(36,146),(64,82),(89,145),(130,166),(174,166),(125,143),(64,82),(36,146)],'333653',ink,2)
 p.line([64,109,(64,65)],ink,3)
 for y in [164,254,356]:p.box(3,y,175,7,'453d4b',ink,1.7)
 p.glow(70,211,82,82,'ffbd5754');p.el(70,211,38,38,'ca9153',ink,4);p.el(70,211,31,31,'ffd193','3f2a2d',2)
 for j in range(12):
  a=j*pi/6;p.line([70+25*sin(a),211-25*cos(a),(70+29*sin(a),211-29*cos(a))],'54312d',2)
 p.line([70,211,(70,188)],'382437',3);p.el(70,211,3,3,ink)
 p.box(-190,411,1340,275,p.grad((0,411,0,618),['4e4761','313656','1e243b','12172c']))
 for i in range(-18,19):
  p.line([480+i*55,411,(480+i*155,680)],'121932',1.5)
  p.line([481+i*55,411,(482+i*155,680)],'a2c6eb34',1.1)
 for y in [421,447,493,562,661]:
  p.line([-188,y,(1148,y)],'13182b',2);p.line([-188,y+1.7,(1148,y+1.7)],'adc5f045',1)
 for _ in range(680):
  x=r.uniform(-186,1143);y=r.uniform(417,632);w=r.uniform(1,44)
  p.line([x,y,(x+w,y-.1)],r.choice(['ffe2bf22','7793b72f','10172c59','dbdbfe27']),r.uniform(.4,2))
 for x in [34,275,742,939]:
  p.glow(x,461,67,138,'ffa75b45')
  for j in range(56):
   y=r.uniform(438,586);a=r.gauss(0,15);p.box(x+a,y,r.uniform(2,28),r.uniform(1,3),'ffb36536')
 p.box(-190,385,1340,36,'202338',ink,2);p.box(-190,384,1340,6,'756371',ink,2)
 for x in range(-176,1152,85):
  p.box(x,310,6,78,'22233a',ink,2);p.line([x+1,312,(x+1,383)],'e88a795b',1)
 for y in [309,348,372]:
  p.box(-190,y,1340,6 if y==309 else 3,'26243d',ink,2);p.line([-190,y,(1148,y)],'e5ada088',1.65)
 for x in [205,945]:
  p.box(x-5,130,10,268,'262239',ink,3);p.box(x-12,355,24,44,'363244',ink,2)
  p.line([x+3,130,(x+3,380)],'a97559',1.4)
  p.path([x-16,102,(x+16,102),(x+11,134),(x-11,134),'Z'],'fff2c7',ink,3)
  p.path([x-21,102,(x,87),(x+21,102),'Z'],'37314a',ink,3);p.line([x,93,(x,83)],ink,3)
  p.glow(x,118,87,96,'ffa64799');p.glow(x,118,41,39,'ffcd68e8')
  p.el(x,118,6,11,'fff4c4')
 return p
def shadow():
 p=Pad((-151,-29,302,58),2)
 p.el(0,0,149,24,p.grad((0,0,149),['080a1ba3','0c102558','14112600']));p.el(0,0,103,10,'0c0b1f72')
 return p
def drop(special=False):
 p=Pad((-36,-46,72,90),3)
 p.glow(0,1,35,39,'7ffaff96' if special else '91dfff3c')
 p.path([0,-17,(-3,-11,-12,0,-9,6),(-7,14,7,14,9,6),(11,0,4,-11,0,-17)],p.grad((-7,-12,4,13),['c9ffffbd','5499dcbc','5e96ceaf','d9fffeee']),'b2f5ffee',1.55)
 p.el(-4,-2,1.8,4.3,'ffffffef',ang=.34);p.line([1,9,(3,9,6,7,6,4)],'dbffff',1.75)
 return p
def sparkle():
 p=Pad((-32,-32,64,64),3);p.glow(0,0,32,32,'6deefeb5')
 p.path([0,-21,(2,-2),(16,0),(2,2),(0,21),(-2,2),(-16,0),(-2,-2)],'f7fffc',None);return p
def hoop():
 p=Pad((-138,-138,276,276),2)
 p.el(0,0,102,102,None,'48caff26',8);p.el(0,0,100,100,None,'bfffffca',1.7)
 for j in range(4):
  a=j*pi*.5;p.c.arc(0,0,111,a,a+.84);p.end(None,'91fbff86',1.4)
 return p
def planter():
 p=Pad((-93,-108,186,126),3)
 p.path([-62,-77,(-45,-5),(-26,6,30,6,45,-5),(62,-77),'Z'],p.grad((-60,-35,64,-33),['e9986d','b65e4c','7b3e47','392841']),ink,3)
 p.el(0,-10,43,6,'44243b9c')
 p.path([-67,-86,(-65,-65),(-16,-53,33,-54,65,-65),(68,-86)],'bd715b',ink,3)
 p.el(0,-85,68,12,'ea9267',ink,3);p.el(0,-85,60,8,'392939',ink,2)
 p.line([-40,-48,(-33,-19)],'ffd5a563',4)
 for j in range(7):p.el(18+j*5,-53,1,1,'ffe9d58a')
 return p
def stem():
 p=Pad((-28,-163,55,175),3);p.line([0,0,(-18,-67,19,-99,0,-149)],ink,11);p.line([0,0,(-18,-67,19,-99,0,-149)],'56b9a0',6)
 return p
def leaf():
 p=Pad((-7,-39,109,76),3)
 p.path([0,0,(18,-38,65,-35,93,-18),(66,-2,54,32,0,0)],p.grad((26,-29,36,13),['aae5a6','49b292','22637a']),ink,3)
 p.line([3,-1,(38,-12,62,-17,84,-18)],'19526b',1.5)
 return p
def petal():
 p=Pad((-42,-102,84,113),3)
 p.path([0,0,(-54,-41,-22,-91,-3,-91),(16,-99,47,-45,0,0)],p.grad((0,-89,0,0),['fff5ba','ffb457','f56e44','be464f']),'61304a',2.4)
 p.line([0,-12,(-6,-37,-8,-45,-3,-65)],'ffe193a2',2)
 return p
def core():
 p=Pad((-81,-81,162,162),3)
 p.glow(0,0,80,80,'ffc9577d');p.el(0,0,25,25,p.grad((-6,-11,34),['ffe969','ea9231','a04c35']),'63364a',2.5)
 for j in range(18):
  a=j*2.4;r=4*math.sqrt(j);p.el(r*sin(a),r*cos(a),1.6,1.6,'fff6a6')
 return p
