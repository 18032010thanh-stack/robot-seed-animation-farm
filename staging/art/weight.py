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
 with tx(p,1082 if blue else -24,0,-1 if blue else 1,0,1):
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
   p.box(-380,-520,1940,1500,p.grad((548,344,549),['242a5095','080e3282','090b2698']))
   p.glow(550,351,354,145,'91c6ff63');p.glow(650,164,239,168,'4b91ef46')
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
   else:
    with tx(p,0,4):room(p,cache,True)
    p.glow(296,171,348,216,'8878b221')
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
def rise_layout(f):
 # Skeletal controls: cranium, hips, knees and foot pivots independently keyed at contacts.
 h=at(f,(8058,526,179,56),(8074,533,198,56),(8087,542,205,56),(8117,535,221,55),(8145,552,211,56),(8178,518,157,61),(8203,506,125,62),(8226,499,100,64),(8237,500,109,64),(8246,502,116,64),(8251,486,163,66),(8265,507,164,65))
 x,y,l,u,r,v=at(f,(8058,444,294,399,299,522,282),(8072,440,300,387,282,518,295),(8117,430,302,380,279,514,298),(8144,434,299,385,279,521,296),(8178,449,275,390,321,534,319),(8204,459,246,407,313,536,310),(8236,463,245,411,312,532,312),(8246,464,245,411,312,532,312),(8251,467,307,446,362,537,317),(8265,468,307,449,365,535,317))
 j=ease((f-8245)/6);a=350+25*j
 q=ease((f-8152)/50)
 a+=28*q
 y-=22*q*(1-j)
 l+=9*q
 if 8118<=f<8144:
  m=ease((f-8120)/21);y-=24*m;l-=5*m;r+=12*m;u+=7*m;v-=13*m
 if f>=8144 and f<8178:y-=24*(1-ease((f-8144)/34))
 w,cx,cy=at(f,(8058,960,480,270),(8117,996,481,266),(8144,954,480,250),(8188,929,479,209),(8210,967,483,231),(8238,918,487,233),(8253,905,487,194))
 cy=at(f,(8058,270),(8117,261),(8144,265),(8178,271),(8220,262),(8246,244),(8253,214))[0]
 if 8118<=f<8144:w,cx,cy=at(f,(8118,250,445,311),(8143,211,443,307))
 if 8250<=f<=8255:cy+=sin(f*3.8)*3
 return (cx,cy,w,0,0),{'Skull':h,'Hip':(x,y,1),'KneeL':(l,u,1),'KneeR':(r,v,1),'FootL':(407-18*j,a,1),'FootR':(489,a,1)}
def press(p,f,S):
 hx,hy,r=S['Skull'];x,y=S['Hip'][:2];j=ease((f-8245)/6)
 ash='b1a5aa';shadow='746d8a';rim='f5c48b';pt=(hx-20,hy+67);a,b=pt
 p.glow(464,S['FootR'][1],211,71,'ebe3ce59');p.glow(448,S['FootL'][1],114,23,"1a1731b7")
 for i in range(8):
  angle=i*2*pi/8;xx=449;yy=353+j*17
  for k in range(4):
   xx1=xx+cos(angle)*37;yy1=yy+sin(angle)*14
   p.line([xx,yy,(xx1,yy1)],'1420389b',1.7);xx,yy=xx1,yy1;angle+=.45*sin(k*3+i)
 legs=[]
 for side,i in [('L',-1),('R',1)]:
  knee=S['Knee'+side][:2];foot=S['Foot'+side][:2];base=(x+12*i,y);legs.append((base,knee))
  tx0,ty=foot;flop=i==-1 and j>.6
  p.el(tx0+4,ty,19,4,'1c172ac7')
  with tx(p,tx0,ty,-1 if flop else 1,0,1):
   p.path([-7,-18,(-10,-5),(-11,1,-5,2,-4,1),(16,2),(29,0,22,-6,11,-11),(8,-19)],p.grad((3,-14,8,3),['dcc7b7','898298']),K,3)
   p.line([10,-12,(21,-5)],rim,1.8)
   for k in range(3):p.line([11+k*3,-2,(9+k*3,-5)],'3a3248',1)
  joint(p,base,knee,(tx0,ty-15),[21,15.3,12],'484450','222236',None if i<0 and f<8160 else rim,3.4,True)
  p.line([tx0-11,ty-17,(tx0+10,ty-16)],'222239',1.6)
 p.path([a-28,b-7,(a+3,b-17,a+23,b-11,a+37,b+9),(x+26,y-9),(x+18,y+16,x-18,y+22,x-30,y-1),(a-47,b+12),(a-47,b-7,a-37,b-2,a-28,b-7)],p.grad((a+17,b-9,x-26,y),['b9a899','6c6375','31334e']),K,4)
 p.line([a-29,b+2,(x-15,y-25)],'36354798',4)
 for k in range(6):p.line([a-5+k*4,b+32,(a-12+k*4,b+43)],'393145cd',1.2)
 p.path([hx-23,hy+28,(a-22,b+3),(a-11,b+18,a+14,b+24,a+23,b+3),(hx+11,hy+39)],ash,K,3)
 effort=ease((f-8143)/35)
 for side,i in [('L',-1),('R',1)]:
  shoulder=a+32*i,b+4;knee=S['Knee'+side][:2]
  hand=V((386,270) if i<0 else (470,272),(knee[0]-7*i,knee[1]-8 if i>0 else min(knee[1],y+46)),effort)
  if 8118<=f<8144:hand=(hand[0],hand[1]-ease((f-8118)/12)*48)
  elbow=V((424,250) if i<0 else (573,295),(a+57*i,b+62),effort)
  if i<0:
   shoulder=V((477,238),shoulder,effort)
   elbow=V((437,248),elbow,effort)
  if i>0 and effort<.97:
   joint(p,shoulder,V(shoulder,elbow,.55),elbow,[15,15,12],ash,shadow,rim,2.7)
   joint(p,elbow,V(elbow,hand,.55),hand,[12,12,9],ash,shadow,rim,2.7,True)
  else:joint(p,shoulder,elbow,hand,[14,11,9],ash if i>0 else '877f93',shadow,rim,3.2,True)
  with tx(p,*shoulder,1,atan2(elbow[1]-shoulder[1],elbow[0]-shoulder[0])-pi/2):
   p.path([-15,19,(-16,-6,-13,-18,-2,-17),(15,-16,17,0,16,20),'Z'],'847785',K,3)
   p.line([14,19,(12,3,15,-13,1,-15)],rim,1.8)
  with tx(p,*hand,1,.35*i):
   p.el(0,0,9,9,ash,K,2.8)
   for n in range(4):p.line([-5+n*3,-6,(-6+n*3,1)],K,1.1)
 ex='pant' if f<=8066 or 8165<f<8197 else 'grit' if f<8166 or 8197<=f<8226 or f>=8248 else 'pain' if f<8234 else 'fear'
 head(p,hx,hy,r,.27 if f<8152 else .19,ex,.09 if f<8070 else -.08,'right','night',f<8120 or f>8220)
 if f>=8077:p.el(hx-r*.61,hy-r*.52,4,4,'d65966',K,1)
 if 8233<=f<8248:
  for i in (-1,1):p.line([hx+9+23*i,hy+4,(hx+9+17*i,hy+39)],'81d3eece',4)
 if f>=8083:
  for h,k in legs:
   bone(p,h,k,4,ease((f-8083)/9),f>=8244,exp(-((f-8242)/4)**2))
   p.el(h[0],h[1]-7,4.2,4.2,'454354','fff7dd',1.55)
 if 8098<=f<8220 and not 8118<=f<8144:
  xx=min(x-17,hx-117);yy=hy+10+effort*52
  lettering(p,xx,yy,'×50',34)
  p.line([xx+9,yy+18,(xx+7,yy+63),(xx+2,yy+56)],'fffbf4cb',2)
 if 8169<=f<=8222:
  with tx(p,705,225,ease((f-8167)/9)):
   bone(p,(0,0),(5,146),7.4);p.el(-22,-8,13,12,'23213c','eee6e9',2.3)
   p.line([-10,-4,(0,6)],'e9effa',2.3)
   if f>=8200:lettering(p,27,1,'×30',24)
 if j>.4:p.glow(450,375,133,25,'e6d5c430')
