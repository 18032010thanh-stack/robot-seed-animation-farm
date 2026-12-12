from ink import *
def court():
 p=Pad((-160,-90,1280,720),2);r=random.Random(87)
 p.box(-160,-90,1280,720,p.grad((0,-90,0,595),['1c1926','312e32','181826']))
 for x in range(-100,1150,26):
  y0=-180+(x-570)**2*.00093
  for j in range(15):
   y=y0+j*41;p.box(x,y,21,33,r.choice(['1c1a21','24232a','201e24','1b1a22','232127','28232a','22202a','24242a','1c1a22','342928']))
   if r.random()<.044:p.box(x+5,y+11,10,15,'e4c27b6b')
 p.glow(469,139,486,309,'ffc87228')
 p.path([-160,-70,(340,168),(660,83),(98,-90)],'acbbd31c',None)
 for x,y,a in [(797,379,1),(290,380,.54),(868,410,.64)]:
  p.line([x,y+55,(x+19*a,y-146)],'10101c',21*a)
  for j in range(58):
   u=r.uniform(-146,146)*a;v=r.uniform(-130,18)*a
   p.el(x+u,y-68*a+v+u*u/245,r.uniform(15,52)*a,r.uniform(20,45)*a,r.choice(['0d101cea','0b141cf2','112025ba','162125d9']))
 for x in range(-130,1110,75):p.box(x,346,69,62,'15151f98')
 for i in range(46):
  x=r.uniform(-160,1120);y=r.uniform(407,570)
  p.path([x,y,(x+68,y-20),(x+140,y+15),(x+116,y+129),(x+5,y+100),'Z'],r.choice(['3b2c2a','3c3032','241d22','493735','30242a','2a1e20']),'1d16235f')
 for i in range(15):
  x=r.uniform(-180,1150);y=r.uniform(497,600);p.glow(x,y,75,72,'ff8a272e');p.line([x,y,(x+23,y-22),(x+27,y-35)],'e8b16146',5)
 p.box(-160,-90,1280,720,p.grad((514,225,690),['40293509','19112205','110f1db0']))
 p.glow(51,215,192,240,'ffcb8239')
 return p
def dust(seed=95):
 p=Pad((-160,-90,1280,720),2);r=random.Random(seed)
 for j in range(48):
  x=r.uniform(-160,1120);y=r.uniform(283,610);a=r.uniform(.4,2.5)
  p.el(x,y,a,a*r.uniform(.35,1),'fff0ce'+r.choice(['63','3a','19','24','37']),ang=-.8);p.glow(x,y,a*4,a*4,'ffe8d807')
 return p
def avenue(seed=19,dawn=False):
 p=Pad((-180,-130,1320,800),2.5);r=random.Random(seed)
 p.box(-180,-130,1320,800,p.grad((0,-95,0,523),['11172b','37506b','ebb291'] if dawn else ['191726','41353b','251e30']))
 def quad(a,b,c,d,f,k=None,w=1):p.path([*a,b,c,d,'Z'],f,k,w)
 for x in range(-200,1140,94):
  y=r.uniform(15,234)
  p.box(x,y,88,480-y,'2d2935','353240')
  for i in range(7):
   for j in range(18):
    p.box(x+5+i*12,y+9+j*18,7,12,r.choice(['222433','222337','302b38','ce9c635c']))
 # Architectural perspective. Shopfront base and vertical mullions.
 for x,n,step,vx,vy,tint in [(545,-13,39,9,405,'272331'),(545,12,60,100,367,'201f30')]:
  def pt(i,j):
   u=(i/abs(n));d=1+u*.91 if n>0 else 1-.88*u
   return (x+(1 if n>0 else -1)*i*step*(1+.027*i)-j*1.5,vy+(j*53-301)*d)
  for i in range(abs(n)):
   a,b=pt(i,-5),pt(i+1,-5);c,d=pt(i+1,7),pt(i,7)
   quad(a,b,c,d,tint,ink,2)
   for j in range(-4,7):
    a,b,c,d=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
    quad(a,b,c,d,r.choice(['191a29','1b1b29','222132','242030','111724','242131']),'110f1ed7',2.2)
    p.line([a[0]+3,a[1]+1,(b[0]+3,b[1]+1),(c[0]+3,c[1]+1)],'7a69872f',2.2)
    if r.random()<.083:
     quad(*[(u+(3 if k in (0,3) else -3),v+(10 if k<2 else -5)) for k,(u,v) in enumerate((a,b,c,d))],r.choice(['ffcf8f62','fbe5ba2f','718b9c77']))
    if j in (0,3,5):
     p.line([*a,b],'151226',7);p.line([*a,b],'4539548f',3)
  if n>0:
   for y in (0,7,45,69):p.line([420,165+y,(1130,-135+y)],'18142699',3)
 for x in range(-180,1140,61):
  y=430-(x-540)*.067 if x>470 else 458-(x-290)*.034
  p.box(x,y,62,90,p.grad((x,y,x,y+80),['956e5d','604440','342e38']) if x>=470 else '302434',ink,2.5)
  p.box(x+4,y+8,52,25,'f7cf9751' if x>=480 else 'd8aa7e18')
  p.box(x,y-5,62,5,'973e3e')
  p.line([x,y+1,(x+61,y+1)],'ffc9826a')
  for j in range(2):p.box(x+13+r.uniform(0,32),y+28,8,30,'30213073')
 p.box(-180,497,1320,180,p.grad((0,493,0,613),['29232b','111629','24223a']))
 for _ in range(480):
  x=r.uniform(-180,1110);y=r.uniform(497,650)
  p.line([x,y,(x+r.uniform(2,130),y+r.uniform(-.8,.8))],r.choice(['9ea1d819','ffeab311','0c0c1f67']),r.uniform(.3,2))
 for x,y,m in [(733,501,1),(125,506,.64),(13,492,.49),(1051,510,1)]:
  p.line([x,y,(x-15*m,y-103*m),(x+7*m,y-194*m)],'141325',15*m)
  for j in range(72):
   a=r.uniform(-96,96)*m;b=r.uniform(-98,3)*m
   if abs(a)>25 and j%7==0:p.line([x-10*m,y-105*m,(x+a*.6,y-134*m),(x+a,y+b-144*m)],'151426',8*m)
   p.el(x+a,y-144*m+b+a*.16,r.uniform(14,39)*m,r.uniform(11,33)*m,r.choice(['17182bed','131b29df','192637db','151828da','1c2233e2']),'241b3473',1)
 for x,y in [(18,286),(153,393),(1024,289)]:
  p.line([x-11,510,(x,y),(x+6,y-19,x+35,y-28,x+74,y-16)],'0e1121',5);p.el(x+68,y-18,17,4,'dd9660',ink,2,.14);p.glow(x+68,y-18,64,38,'fcac4655')
 for x in [63,193,643,995]:
  p.line([x,508,(x,437)],'201829',4);p.box(x-5,428,10,23,'131327');p.el(x,442,3,3,'32b89e');p.glow(x,440,27,28,'32fcb83f')
 for i in range(22):
  x=r.uniform(-170,1080);y=r.uniform(485,501);h=r.uniform(15,26)
  p.el(x,y-h,3.2,4,'514652',ink,1.4);p.box(x-4,y-h+4,8,h-11,'403848',ink,1.2)
  for j in (-2,2):p.line([x+j,y-7,(x+j*1.4,y)],'171426',2.7)
 for x,y in [(331,499),(904,503),(127,497)]:
  p.path([x-70,y,(x-68,y-16),(x-40,y-20),(x-26,y-34),(x+30,y-34),(x+54,y-15),(x+66,y-13),(x+67,y),'Z'],'151929',ink,3)
  p.box(x-26,y-31,49,14,'252535',ink,1)
  for j in (-45,43):p.el(x+j,y,11,11,'0d1020');p.el(x+j,y,6,6,'222033')
  p.box(x+54,y-14,11,5,'ad4647');p.glow(x+58,y-12,30,23,'db4b444b')
 p.glow(701,178,185,124,'9ecbff3c');p.glow(229,126,312,366,'f4b88025');p.glow(382,430,168,127,'21cba81c')
 p.box(-180,-130,1320,800,p.grad((473,277,687),['19122300','20152b12','090a1c9e']))
 return p
def pole():
 p=Pad((-85,-493,170,716),3)
 p.c.transform(cairo.Matrix(1,0,-.073,1,0,0))
 p.box(-56,-495,112,724,p.grad((-56,0,56,0),['ac8061','66606a','4c505f','363c4b','253442','3b5660']),'100e20',4)
 for x in [-40,-26,26]:
  p.line([x,-480,(x,219)],'f5deb94b' if x<0 else '99ced338',1.6)
 p.box(-54,-210,108,9,'15112762');p.glow(-52,-68,48,204,'ffbc5922')
 return p
def damage():
 p=Pad((-70,-151,146,298),3);p.glow(-8,-2,66,61,'0d091bc1')
 for a in [[-13,-8,(-35,-53),(-53,-68)],[-18,9,(-44,21),(-55,18)],[-4,25,(-8,48),(-27,64),(-37,92)],[-2,-32,(4,-69),(-4,-112),(2,-135)], [14,-20,(28,-53),(51,-64)], [9,21,(24,66),(49,93)]]:
  p.line(a,'eac49e6a',2.7);p.line(a,'0e0e1f',1.6)
 return p
def shard(i):
 p=Pad((-11,-12,22,24),3)
 p.path([-7,-5,(6,-8),(8,6),(-2,8),'Z'],['ffe3b8','a0a1a6','808591'][i%3],ink,1.2);p.line([-6,-5,(6,-8)],'fff3cd91',1)
 return p
