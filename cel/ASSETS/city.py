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
 for j in range(92):
  x=r.uniform(-160,1120);y=r.uniform(283,610);a=r.uniform(.4,2.5)
  p.el(x,y,a,a*r.uniform(.35,1),'fff0ce'+r.choice(['63','3a','19','24','37']),ang=-.8);p.glow(x,y,a*4,a*4,'ffe8d80c')
 return p
