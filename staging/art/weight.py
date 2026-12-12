from tools2 import *
from room import chamber
def bone(p,a,b,w=6,opacity=1,split=0,flash=0):
 x,y=a;d=hypot(b[0]-x,b[1]-y)
 with tx(p,x,y,1,atan2(b[1]-y,b[0]-x)):
  p.c.push_group()
  if flash:p.glow(d*.5,0,d*.7,10*w,'f1ffff'+('%02x'%int(flash*220)))
  q=[0,0,(-w*1.3,-w*2,0,-w*2.6,1.2*w,-w*1.7),(.28*d,-.56*w,.79*d,-.66*w,d-w,-1.6*w),(d+w,-2.55*w,d+w*2,-2*w,d+.65*w,0),(d+2*w,1.5*w,d+w,2.76*w,d-w,1.7*w),(.79*d,w*.82,.34*d,w*.61,w*1.1,1.6*w),(-w*.33,w*2.9,-w*1.3,1.7*w,0,0)]
  p.path(q,'e0ffff30','edf7ff',min(2.7,w*.27))
  if w>=3.7:
   for i in range(-4,5):
    t=i*.25*w;p.line([1,t,(d*.37,t*.26,.58*d,t*.47,d,t)],'ecffff63',.9)
  if split:
   p.line([d*.52,-w*2.5,(.53*d,-w*.33),(.49*d,.24*w),(.5*d,w*2.3)],'f5fcfa',1.1+flash*3)
  p.c.pop_group_to_source();p.c.paint_with_alpha(clip(opacity))
def room(p,cache,blue):
 if not 'room' in cache:cache['room']=chamber(236)
 z=cache['room'];p.box(-1500,-900,4000,2400,'24203a')
 with tx(p,992 if blue else -24,0,-1 if blue else 1,0,1):
  with tx(p,*z.b[:2],1/z.z):
   p.c.set_source_surface(z.s,0,0);p.c.paint()
  for r,c in [(181,'252541'),(172,'252442')]:
   p.el(1043,131,r,1.14*r,None,c,5)
  for i in range(-4,6):
   with tx(p,1043,131,1,i*.23):
    poly(p,[(174,-18),(174,6),(187,18),(187,-6)],'db8d26',None)
  for i in range(12):p.el(1043+92*cos(i*pi/6),131+104*sin(i*pi/6),4,4,'343457',K,1.1)
  p.box(1025,109,59,46,'252648',K,2);p.box(1033,121,44,11,'484059',K,1.2)
  for i in range(2):p.line([901,40+7*i,(1174,3+6*i)],'1b1b33',3)
  for x in [-214,-180,-160,84]:
   p.box(x,-220,10,516,'282338',K,2);p.box(x+1,-220,3,510,'b98c6470')
  p.line([-340,203,(-35,214),(64,184)],'302744',7)
  p.line([-340,251,(-35,262),(64,232)],'302744',7)
  if blue:
   p.box(499,57,102,94,'343249','141329',7);p.box(506,65,86,76,p.grad((511,74,578,148),['6c667d','bd9676']),K,2)
   p.line([536,66,(576,137)],'e4dddc42',7);p.box(515,7,64,22,'211c36')
   for i in range(13):
    for j in range(11):p.el(637+8*i,135+10*j,3,2,'bcbde2a2')
   p.box(7,12,199,81,'254440',K,7)
   p.box(-380,-520,1940,1500,p.grad((548,344,549),['242a50ae','080e32c8','090b26ee']))
   p.glow(550,351,354,145,'91c6ff86');p.glow(650,164,239,168,'4b91ef46')
  else:
   p.glow(273,174,327,286,'ef932156')
def child_layout(f):
 a,b,m=at(f,(4396,340,175,79),(4413,345,170,78),(4443,329,131,91),(4486,331,142,89),(4501,419,177,69),(4516,480,232,51),(4541,498,246,43))
 zoom=at(f,(4396,1),(4444,1.1),(4486,1.08),(4501,.81),(4516,.61),(4541,.52))[0]
 x,y=at(f,(4396,475,389),(4445,490,405),(4486,489,410),(4501,551,398),(4516,563,389),(4541,571,384))
 if 4542<=f<4567 or f>=4596:
  v=at(f,(4542,3.39,266),(4566,3.7,213),(4596,3.8,209),(4610,3.94,184));zoom,x=v;y=382
 if 4567<=f<4596:
  zoom=1.94;x,y=718,713;a,b,m=425,218,156
 cx=480+(480-x)/zoom;cy=405+(270-y)/zoom
 h=(480+(a-x)/zoom,405+(b-y)/zoom,m/zoom)
 if 4542<=f<4567 or f>=4596:h=(344,163,83)
 if f<4542:
  h=(h[0],h[1],h[2]*1.04)
 return [cx,cy,960/zoom,0,0],{'Skull':h,'Knee':(480,405,1),'Heel':(570,403,1),'Palm':(424-4*ease((f-4400)/56),409,1),'FarPalm':(382+35*ease((f-4483)/25),409,1)}
def palm(p,x,y,r):
 with tx(p,x,y,r):
  p.path([-9,-13,(-14,-8,-19,-6,-27,-1),(-30,4,-22,7,-16,4),(4,4),(13,3,14,-7,10,-15)],'d4cede',K,2.6)
  for i in range(4):
   a=i*5.2;p.line([-24+a,3,(-23+a,0,-19+a,-3,-16+a,-4)],'33293c',1.6)
def chalk(p,f):
 with tx(p,-71+137*ease((f-4500)/32),114,1.15+.035*sin(f*.17)):
  p.c.push_group()
  def mark(q):p.line(q,'ffd88746',6);p.line(q,'fffbe6bf',1.9)
  mark([-30,-59,(-44,0,-54,55,-7,51),(49,51,42,-4,33,-62),'Z'])
  mark([-30,-53,(-88,-119)]);mark([32,-40,(66,-15,64,7,76,12)])
  for x,y,r in [(-96,-126,10),(79,23,11),(0,-93,42),(16,-90,28)]:p.el(x,y,r,r,None,'fffbe6c9',2)
  mark([-23,47,(-67,107),(-50,163),(-17,163),(-17,152),(-38,145),(-40,112),(-6,56)])
  mark([6,52,(34,117),(26,182),(56,182),(56,170),(44,170),(51,118),(27,48)])
  mark([-10,-30,(19,-30),(19,-4),(-10,-4),'Z'])
  mark([-91,-59,(-154,-131,-92,100,-320,21)])
  bone(p,(40+43*ease((f-4521)/16),122),(33+40*ease((f-4521)/16),169),4)
  p.c.pop_group_to_source();p.c.paint_with_alpha(ease((f-4489)/10))
def crawl(p,f,S):
 hx,hy,r=S['Skull'];x,y,_=S['Knee'];u,v,_=S['Heel']
 close=4567<=f<4596
 if close:
  p.box(-1400,-500,2600,1700,'21193154')
 arm=[S[g][:2] for g in ('FarPalm','Palm')]
 r*=1+.006*sin(f*.61)
 pulse=sin(.4*f)
 shoulder=(hx+83,hy+79+2*pulse)
 ax,ay=shoulder
 hip=(x+47,y-92)
 for a,b,w,h in [(481,418,143,19),(384,411,69,7),(589,416,45,7)]:
  p.el(a,b,w,h,'251e3382');p.glow(a,b,w*1.08,h*1.44,'1e18259e')
 p.path([489,421,(251,376),(228,353,269,357,341,367),(492,408)],'21182d5b',None)
 with tx(p,510,399,.96):p.el(0,0,77,19,'363049',K,4)
 with tx(p,u,v):
  p.path([-15,-17,(1,-14,10,-22,14,-19),(46,-9),(73,1,65,16,54,11),(37,8,25,7,-8,14),'Z'],'d7c7cb',K,3.7)
  p.path([-4,6,(28,0,49,3,61,7),(62,15,43,6,-8,14)],'8f8196',None)
  p.line([0,-15,(10,-18),(57,0)],'ffc264',1.9)
  for j in range(3):p.line([47+5*j,5,(49+5*j,1)],'938796',1.2)
 with tx(p,x,y):
  p.path([26,-113,(-12,-28),(-30,-4,-19,18,4,18),(89,16),(94,14,94,-16,90,-19),(23,-20),(69,-80),(76,-102,64,-119,47,-123),'Z'],p.grad((19,-110,40,13),['b8997d','958478','6b6471']),K,4)
  p.line([58,-74,(24,-19),(89,-18)],'ffbd62',1.8);p.line([1,13,(85,12)],'403746',3.1)
  for g in range(4):p.line([84,-12+7*g,(84,-9+7*g)],'423a43',1.2)
 def hand(n):
  a,b=arm[n];pt=(ax+(-56 if n==0 else 13),ay+6)
  elbow=V(pt,(a,b),.55);elbow=(elbow[0]+(6+n*5)*pulse,elbow[1])
  joint(p,pt,elbow,(a,b-7),[14,11,9],'c9c6d6' if n else '9895af','787590','efbd90' if n else None,3,True)
  palm(p,a,b,1)
  with tx(p,*pt,1,.12 if n else -.22):
   p.path([-16,23,(-22,-6,-17,-17,-1,-23),(25,-25,22,0,18,26),'Z'],p.grad((-13,-4,9,23),['b6a599','716e7e']),K,3.6)
   p.line([-16,18,(17,21)],'373244',1.8);p.line([3,-20,(18,-21,20,3,18,15)],'ffbf65',2)
 hand(0)
 p.path([ax-49,ay-36,(ax-24,ay-22,ax+10,ay-32,ax+22,ay-14),(540,293),(559,302,546,329,535,347),(ax+8,ay+53),(ax-44,ay+37,ax-77,ay-1,ax-49,ay-36)],p.grad((ax,ay-27,ax-35,ay+51),['bba696','91848a','565674']),K,4)
 p.line([ax-20,ay-23,(ax+21,ay-13),(540,295)],'ffb44c',3);p.line([ax+20,ay+20,(517,318),(534,332)],'5c566c',2.4)
 p.path([hx+19,hy+42,(ax-43,ay-26),(ax-27,ay-19,ax-8,ay-14,ax-15,ay+2),(ax-31,ay+26,ax-62,ay+5,ax-66,ay-8),(hx-17,hy+40)],'d6c8ca',K,2.7)
 p.line([ax-47,ay+7,(ax-29,ay+3)],'75647c',1.2)
 hand(1)
 ex='grit' if close else 'hurt' if 4416<=f<4467 else 'pant' if 4467<=f<4518 else 'calm'
 head(p,hx,hy,r,-.595,ex,.04 if close else .11,'right','kid',4410<f<4596)
 mark=ease((f-4412)/32)
 if mark>0:
  flash=exp(-((f-4559)/3.5)**2)
  p.box(-900,-800,2300,2200,'070c24%02x'%int(183*flash))
  bone(p,(x+1,y-2),(u-20,v+5),4,mark,f>=4559,flash)
def weight(p,f,S,cx,cy,z,cache):
 with tx(p,480,270,1000/z):
  with tx(p,-cx,-cy):
   if f<7000:
    zoom=1000/z
    p.box(cx-z,cy-z,2*z,2*z,'25253e')
    with tx(p,cx,cy,1/zoom):
     if 4542<=f<4567 or f>=4596:
      with tx(p,-912,-796,2.4):room(p,cache,False)
     elif 4567<=f<4596:
      with tx(p,-750,-237,1.48):room(p,cache,False)
     else:
      t=ease((f-4461)/45)
      with tx(p,-910+577*t,-286+15*t,1.14-.2*t):room(p,cache,False)
   else:room(p,cache,True)
   if f<7000:
    rgen=random.Random(951)
    for i in range(12):
     x,y=492,416;a=i*pi/6
     for j in range(7):
      a+=rgen.uniform(-.5,.5);xx,yy=x+cos(a)*rgen.uniform(17,44),y+sin(a)*rgen.uniform(4,27)
      p.line([x,y+1,(xx,yy+1)],'ffc79e86',1.8);p.line([x,y,(xx,yy)],'2a172bba',rgen.uniform(.5,2.2));x,y=xx,yy
    p.glow(248,260,410,296,'ffab4638');p.glow(579,383,364,126,'ffcc9e35')
    if 4487<f<4542:chalk(p,f)
    crawl(p,f,S)
   else:press(p,f,S)
 if 4567<=f<4596:p.box(-2,0,972,25,'070616');p.box(-2,518,972,26,'070616')
