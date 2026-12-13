"""Procedural backplates, in logical frame coordinates. No raster source assets."""
from ink import *
from random import Random
from math import sin, cos, pi
def P(c,m,*q,s=None,w=1):poly(c,list(zip(q[::2],q[1::2])),m,s,w)
def L(c,m,w,*q):line(c,list(zip(q[::2],q[1::2])),m,w)
def T(c,x=0,y=0,k=1,ang=0,v=1):
 c.save();c.translate(x,y);c.rotate(ang);c.scale(k,k*v)
def zoom(c,k,x=480,y=270):
 c.translate(x*(1-k),y*(1-k));c.scale(k,k)
def sky(c,h=480):
 rect(c,-1500,-1000,4000,3000,lin(0,0,0,h,'182337','2b4056','677d8c'))
 R=Random(56)
 for i in range(26):
  x=R.uniform(-400,1100); y=R.uniform(-150,h+30)
  poly(c,[(x,y)]+[(x+15*j,y-R.uniform(0,28)-j*3) for j in range(28)]+[(x+330,y-38),(x+155,y+4)],R.choice(['93a4c50c','0e162e26']))
def cloud(c,x,y,k):
 T(c,x,y,k)
 R=Random(12);p=[(-40,0)]
 for i in range(7):
  x=i*64;y=-115+abs(i-3)**1.8*10+R.uniform(-10,10)
  p.append((x-44,y+2,x-12,y-20,x+26,y+3))
 p.append((465,-95,475,0,475,0))
 poly(c,p,lin(0,-125,0,0,'24334b','3b475b','6c646d'))
 line(c,p,'b7c6de',2.4)
 for i in range(20):
  x=R.random()*407; y=R.uniform(-83,-28)+abs(x-208)*.11;a=R.uniform(13,47)
  for u,m in enumerate(['526178','cb9279af']):
   b=a*(1-u*.31); t=y+u*8
   poly(c,[(x-b,t),(x-b*1.3,t-b*.6,x+b*.45,t-b*.8,x+b,t+b*.22),(x+b*.28,t,x-b*.62,t+b*.7,x-b,t)],m)
 c.restore()
def face(c,pts,n,m,p=.18,sty=0,seed=4):
 # projected curtain wall, four corners clockwise from upper left
 R=Random(seed)
 a,b,d,e,g,h,i,j=pts
 base=['3c455f','30293f','4a4854','2c304a','241f32','5e5562','31394a','272d40'][sty]
 trim=['62718b','644250','928879','505578','514759','8b8082','475564','383955'][sty]
 P(c,base,*pts,s='1c1b35',w=1)
 def uv(x,y):
  return ((a+(d-a)*x)*(1-y)+(i+(g-i)*x)*y,(b+(e-b)*x)*(1-y)+(j+(h-j)*x)*y)
 pad=.2 if sty in [0,1,2] else .068
 for r in range(m):
  A,B,C,D=uv(0,(r+pad)/m),uv(1,(r+pad)/m),uv(1,(r+1-pad)/m),uv(0,(r+1-pad)/m)
  if min(A[1],B[1])>950 or max(C[1],D[1])<-300: continue
  def M(u,v,z):return (u[0]+(v[0]-u[0])*z,u[1]+(v[1]-u[1])*z)
  for s in range(n):
   x=(s+pad)/n;X=(s+1-pad)/n
   z=R.random()
   col=R.choice(['ffd499','fff1bf','f2c298','b8c7e4','f7e6d3']) if z<p else R.choice(['080921af','0d0e2480','809ac71a','150f235e','0f101d67'])
   poly(c,[M(A,B,x),M(A,B,X),M(D,C,X),M(D,C,x)],col)
  line(c,[A,B],trim,.55)
 for r in range(n+1):line(c,[uv(r/n,0),uv(r/n,1)],trim,.52)
def tower(c,x,y,w,h,n,p=.25,sty=0,slope=-.14):
 m=max(1,int(h*n/w*.74))
 face(c,(x,y,x+w,y+w*slope,x+w,y+h+w*slope,x,y+h),n,m,p,sty,int(x))
 face(c,(x+w,y+w*slope,x+1.32*w,y+w*(slope+.23),x+1.32*w,y+h+w*(slope+.23),x+w,y+h+w*slope),max(2,n//3),m,p*.55,sty,int(y))
 P(c,'52546b',x,y,x+.4*w,y-.13*w,x+.89*w,y+w*(slope-.09),x+w,y+w*slope)
 rect(c,x+.28*w,y-w*.125,w*.37,w*.09,'4c4961')
 L(c,'838797',.8,x,y,x+w,y+w*slope,x+w*1.32,y+w*(slope+.23))
def cyl(c,x,y,w=80,h=570):
 R=Random(121)
 c.save();c.translate(x,y)
 ell(c,0,0,w/2,10,'51667d')
 rect(c,-w/2,0,w,h,lin(-w/2,0,w/2,0,'24344b','47607a','24344e'))
 for i in range(13):
  X=cos(pi*i/13)*w*.5
  L(c,'889aba6c',.5,X,0,X,h)
  for j in range(int(h/7)):
   if R.random()<.29:rect(c,X,j*7+3,2.7,4,R.choice(['ffdfaa','87bec8','a3918a']))
 for j in range(0,int(h),35):
  line(c,[(-w*.5,j+8),(-w*.25,j-5,w*.25,j-5,w*.5,j+8)],'9ff7ff' if j==35 else '263145',1.5)
 c.restore()
def skyline(c,y=260):
 R=Random(2)
 for i in range(16):
  w=R.randint(44,109);x=-70+i*77;t=y+R.randint(-77,85)
  tower(c,x,t,w,min(660-t,365),R.randint(6,10),R.choice([.07,.22,.35]),R.choice([0,3,6]),R.uniform(-.07,.07))
 rect(c,-70,y-100,1300,570,lin(0,y-80,0,590,'7e99ad00','6b809e4f','1f28484c'))
def grit(c,x,y,w,h,n=650):
 R=Random(12)
 for i in range(n):
  X=x+R.random()*w;Y=y+R.random()*h
  ell(c,X,Y,R.random()**4*9+1,R.random()*1.8,R.choice(['11112738','b69a9423','10133240','92807825']))
def fracture(c,x,y,k):
 R=Random(46);T(c,x,y,k)
 for i in range(11):
  X=Y=0;a=i*.57
  for j in range(R.randint(3,7)):
   b=a+R.uniform(-.42,.42);U=X+cos(b)*R.randint(20,80);V=Y+sin(b)*R.randint(20,54)
   z=18/(1+j*.55)
   P(c,'171427',X,Y,U,V,U,V+z,X-z,Y+z)
   P(c,'685261',X,Y+z,U,V+z,U-10,V+z*1.7,X-6,Y+z*1.3)
   X=U;Y=V
 for i in range(44):
  X=R.uniform(-200,180);Y=R.uniform(-90,90);z=R.uniform(2,15)
  ell(c,X+7,Y+z/2,z*1.25,z*.45,'121022a0')
  P(c,'776674',X-z,Y,X-.4*z,Y-z,X+z,Y-z*.4,X+.5*z,Y+.45*z,s='242238')
  P(c,'423a50',X-.4*z,Y-z,X+.5*z,Y+.45*z,X+z,Y-z*.4)
 c.restore()
def roof(c,f):
 if f<79:
  sky(c,380);skyline(c,25);tower(c,100,-48,226,640,20,.36,6)
  T(c,10*(f-78),0)
  glow(c,690,58,410,'ffd09b',.4)
  face(c,(200,139,513,560,488,1100,200,630),32,17,.04,3)
  P(c,lin(460,100,700,490,'8c7a76','444052','282938'),200,136,1050,66,1150,650,620,650)
  for i in range(9):L(c,'231c2a85',1,200+44*i,135-i*4,620+i*85,630)
  for i in range(7):L(c,'231c2a72',1,214+i*61,152+i*72,1100,84+94*i)
  grit(c,330,128,810,426)
  P(c,'565470',200,136,260,134,628,630,596,630,s='1a1d33',w=2)
  L(c,'171a36',2,220,136,620,620)
  fracture(c,490,382,.92);c.restore();return
 if f<89:
  sky(c);cloud(c,680,138,.8);skyline(c,233);tower(c,614,215,217,448,17,.14,0,-.11);return
 if f<113:
  P(c,'344156',-5,-5,965,-5,965,545,-5,545)
  street(c,-10,-10,555,600)
  P(c,'434859',535,-5,965,-5,965,545,410,545)
  for i in range(9):L(c,'29253d',1,520,i*73,980,i*78)
  fracture(c,545,317,1)
  P(c,'676c7d',486,-10,541,-10,456,550,402,550,s='1e2137')
  L(c,'eeac87',3,537,0,453,550)
  for i in range(10):
   x=110+i*33;y=30+180*abs(cos(i))
   line(c,[(x-15,y),(x-8,y-4,x-5,y-1,x,y+6),(x+4,y-1,x+8,y-4,x+14,y-1)],'0f162d',2)
  return
 if f<155:
  t=max(0,f-149)
  T(c,0,t*16)
  rect(c,-500,-500,2000,1500,lin(0,-50,10,550,'2e3448','444657','343648'))
  grit(c,-10,-300,1000,900,1800)
  fracture(c,881,166,2.8)
  P(c,'504858',-200,-380,340,600,-200,600)
  L(c,'201c2a',4,-180,-380,342,600)
  P(c,lin(150,268,221,230,'ffb89691','ffdaab00'),-201,-400,360,600,450,600,-111,-400)
  c.restore();return
 if f<179:
  sky(c);cloud(c,392,325,.82);cloud(c,741,346,.38);skyline(c,550)
  P(c,'282639',652,470,981,422,981,580,652,580)
  L(c,'fff1c0',10,652,471,981,426)
  return
 zoom(c,1+max(0,f-184)*.0078,490,287)
 sky(c,313);cloud(c,52,186,1.44);cloud(c,745,201,.26)
 skyline(c,312);cyl(c,-43,-97,254,688)
 tower(c,229,197,127,450,14,.11,6,-.03)
 tower(c,162,342,154,280,11,.11,1,-.04)
 tower(c,127,382,191,258,13,.12,1,-.02)
 tower(c,89,449,217,206,14,.12,1,-.01)
 face(c,(879,235,1044,198,1044,397,879,412),12,7,.1,1)
 L(c,'fff5b4',4,877,236,1020,202)
 P(c,'363a4b',462,293,1000,278,1000,580,352,580)
 for i in range(9):
  L(c,'15142692',.8,535+44*i,290,447+174*i,600)
  L(c,'171527a0',.8,480-i*15,290+i*i*4,1000,280+i*i*4.8)
 grit(c,439,290,600,310);fracture(c,709,483,1)
 P(c,'515669',461,285,515,285,458,600,321,600,s='14162b',w=1.2)
 L(c,'d0a387',2,515,285,457,590)
 P(c,'292b42',461,285,330,600,299,600,460,285)
 for i in range(7):L(c,'131427',1,460-i*i*3.3,286+i*i*7,515-i*i*1.3,286+i*i*7)
def street(c,x,y,w,h):
 T(c,x,y,w/530,0,h/w)
 rect(c,0,0,530,530,lin(0,0,0,530,'303951','425069','24283b'))
 R=Random(682)
 for i in range(5):
  X=i*149+28;Y=276+205*(i%2)
  glow(c,X,Y,170,'e79f68',.6)
  for j in range(62):
   u=R.gauss(X,70);v=R.gauss(Y,13+6*(i%2))
   ell(c,u,v,R.uniform(4,62),R.uniform(.6,5),R.choice(['121d3888','192132af','f2ad7a85','fba9606c']))
  if i%2==0:
   L(c,'273049',3,X,Y+7,X,Y-165,X+22,Y-165)
   glow(c,X+22,Y-165,32,'ffdb98');ell(c,X+22,Y-165,6,3,'ffe4b3')
 for i in range(42):L(c,'e0dfc0a2',.9,160-4*i,i*14,157-4*i,i*14+10)
 c.restore()
def flag(c,x,y,h,f):
 T(c,x,y,h/130)
 L(c,'16142a',3,0,130,0,-6)
 L(c,'a88b8c',.9,1,130,1,-6)
 ell(c,0,-6,3,3,'baafa3')
 for j in range(3):
  def edge(k):
   return [(u,k*17+5*sin(u*.103-f*.15)+.065*u) for u in range(0,100,3)]
  poly(c,edge(j)+edge(j+1)[::-1],lin(0,0,99,0,*(['a07746','f4d677','c28942','fadc7d'] if j==1 else ['202349','4055a0','1a2855','405386'])),'19142a',1)
 c.restore()
def hero(c,x,y,k,ang=0):
 # Tower seen from below
 T(c,x,y,k,ang)
 face(c,(-400,0,200,0,280,870,-675,870),34,38,.004,4)
 face(c,(200,0,420,0,670,870,280,870),16,39,.92,4)
 face(c,(-398,-107,420,-107,420,0,-400,0),45,2,.03,3)
 P(c,lin(0,-102,0,0,'140e2641','0f0e24c0','8291b2a8'),-398,-107,420,-107,420,0,-400,0)
 for u in range(-380,420,38):
  L(c,'434459',2,u,-105,u,-98)
  L(c,'242237',.8,u,-105,u,-113)
 L(c,'ecfaff57',19,-399,-105,419,-105)
 L(c,'fcffff',9,-399,-106,419,-106)
 L(c,'433e52',11,197,0,277,868)
 L(c,'50485e',10,-400,0,422,0)
 glow(c,410,81,303,'ffb04b',.25)
 glow(c,-230,74,315,'6979cd',.18)
 c.restore()
def ascent(c,f):
 if f<250:
  t=(f-231)/18;z=1+t*.38
  sky(c,394);cloud(c,-287,290,.96);cloud(c,250,295,.25);cloud(c,560,287,1.02)
  skyline(c,466);zoom(c,z,470,465)
  face(c,(453,331,604,313,604,463,460,454),10,6,.24,1)
  face(c,(604,313,798,331,777,449,604,463),8,5,.06,3)
  L(c,'fff6c7',8,454,331,604,313,791,326)
  P(c,'3e4152',-120,435,1100,397,1100,590,230,600)
  grit(c,0,420,1050,160)
  fracture(c,681,512,.77)
  P(c,'585971',-200,426,95,430,762,588,466,570,s='201c2b')
  P(c,'252537',-120,445,689,611,-150,710)
  flag(c,670-91*t,192,232,f)
  L(c,'0e1123',23,743+410*t,-166,848+415*t,701)
  return
 sky(c,1100)
 if f<267:
  t=(f-248)/17
  face(c,(-280,400*t,98,85+t*565,417,890,-90,850),14,19,.58,3)
  P(c,lin(686,281,963,540,'bd927e','262840'),600,138+510*t,1010,98+472*t,1071,794,701,734,s='282237')
  L(c,'ceccdb',14,-23,27+555*t,170,202+555*t)
  return
 j=f-269
 x=471-2*j+min(0,301-f)*29
 y=623-5.8*j-min(0,298-f)**2*2.8
 k=1+.006*j+max(0,f-299)*.074
 hero(c,x,y,k,.069-j*.0039)
def ceiling(c,level,fx):
 P(c,lin(0,0,0,271,'6e6874','635e66','1c2041'),-240,-80,1190,-80,1057,268,682,256,-120,24,s='282338')
 if level==1: P(c,'645f70',-70,-30,1140,-30,575,249,337,248)
 for x in range(-2,15):L(c,'584b4b75',.8,x*98,-70,711 if level!=1 else 470,275)
 for i in range(6):
  t=1-.7**i
  L(c,'5444478f',.8,-80+710*t,10+239*t,1250-505*t,-4+257*t)
 for i in range(8 if level==1 else 5):
  j=i//2 if level==1 else i;k=.63**j
  x=(480+((i%2)*2-1)*225*k) if level==1 else 765-377*k
  y=244-258*k
  ell(c,x,y,159*k,63*k,'c5d3ff33')
  P(c,'fffef7' if fx or j<2 else '7d7896',x-106*k,y-38*k,x+54*k,y-35*k,x+103*k,y+22*k,x-21*k,y+28*k,s='2e2b43',w=1.2)
  if fx:glow(c,x,y,360*k,'ffcf79',.4)
def screen(c,x,y,k):
 T(c,x,y,k)
 rect(c,-12,3,121,9,'554652','201c32')
 rect(c,29,-68,15,73,'998788','1c1932')
 rect(c,0,-107,106,79,lin(0,-75,109,-68,'604955','ad8e76'),'272038',2)
 rect(c,43,-56,15,43,'aa9188','262234')
 c.restore()
def lamp(c,x,y,k):
 T(c,x,y,k);rect(c,-29,-4,57,10,'756775','221b30',1.7)
 L(c,'302634',10,0,-2,0,-97,66,-97,66,-86)
 L(c,'877375',5,0,-2,0,-97,66,-97,66,-86)
 P(c,'80747c',43,-84,86,-84,106,-44,21,-44,s='2a2135',w=2)
 for i in range(6):L(c,'31293c',.7,44+8*i,-84,28+14*i,-45)
 ell(c,68,3,56,14,'ffe6ac49')
 c.restore()
def office(c,f):
 level=0 if f<324 else 1 if f<338 else 2
 t=max(0,min(1,(f-[309,326,340][level])/13))
 fx=f in [313,314,315,316,317,318,333,334,335,336,337,352,353,354]
 end=733 if level!=1 else 468
 rect(c,-300,-300,1600,1200,'23274b')
 sky(c,342);cloud(c,-143,236,.65);skyline(c,402)
 P(c,lin(0,286,0,535,'413958','8b6d64','676277'),-160,640,end-85,273,end+105,273,1120,600)
 P(c,'1a1836',-40,426,end-73,270,-200,745)
 for j in range(7):L(c,'4f4047',.7,end,276,-200+j*229,560)
 a=689 if level!=1 else 365
 L(c,'2b2340',25,-50,425,a,268);L(c,'8f7f78',19,-50,425,a,268)
 for i in range(12):
  z=.753**(i-t*1.5)
  x=a-(a+54)*z; y=244-246*z
  u=x-50*z
  P(c,lin(x,0,x+23*z,0,'645866','b29883','695462'),x,y,x+18*z,y,u+18*z,267+399*z,u,267+389*z,s='221c37')
 ceiling(c,level,fx)
 if level==1:
  P(c,'56556c',594,199,795,199,1033,68,1041,570,792,355,596,348,s='27233b',w=1.2)
  rect(c,609,227,130,89,'534255','252035',2)
  c.select_font_face("DejaVu Sans",0,1);c.set_font_size(68);color(c,'9b94a1');c.move_to(626,296);c.show_text("40")
  for i in (0,1):
   x=290-i*182-150*t
   P(c,'685b65',x,119-i*74,x+63,131-i*67,x+63,401+i*99,x,433+i*121,s='231c32')
   P(c,'574f60',x+63,131-i*67,x+82,147-i*68,x+82,383+i*101,x+63,401+i*99,s='252034')
  P(c,'93858e',590,346,759,347,1011,450,983,496,s='2b2335')
  for i in range(5):
   k=.23*1.5**i;screen(c,582+k*279,313+k*101,k*.74)
  if t<.65:
   T(c,-101*t,12*t)
   rect(c,134,460,65,80,'53404a','32233b')
   for i in range(10):
    x=54+21*i
    P(c,'849667',157,473,x,390+18*sin(i),x+23,389+33*sin(i),164,487,s='181a31')
   c.restore()
 else:
  for i in range(4):
   k=.7**(i-2.1*t)
   x=675-130*k
   if level==2:x-=120
   P(c,'65585d' if not fx else 'f0d89b',x,230-44*k,x+62*k,226-44*k,x+62*k,318+86*k,x,318+121*k,s='211e35')
   P(c,'33314a',x+63*k,226-44*k,x+78*k,242-44*k,x+78*k,320+73*k,x+62*k,318+86*k,s='201d33')
 # work surfaces and partitions
 for i in range(6):
  k=1.43**(i-5+1.82*t);x=end-(326 if level!=1 else 157)*k;y=291+191*k
  P(c,'494052',x,y,x+353*k,y+72*k,x+353*k,y+198*k,x,y+136*k,s='201c37')
  P(c,lin(x,y,x+370*k,y,'eedede','a98682','c0a49c'),x,y,x+97*k,y-62*k,x+339*k,y-55*k,x+353*k,y+72*k,s='272036')
  screen(c,x+36*k,y-23*k,k*.92)
  lamp(c,x+287*k,y+9*k,k*.79)
  P(c,lin(x+149*k,y,x+230*k,y,'978ca5','d49983'),x+148*k,y+32*k,x+148*k,y-58*k,x+208*k,y-135*k,x+208*k,y-62*k,s='292337')
  rect(c,x+161*k,y-48*k,11*k,21*k,'b2a2a6','372940')
 if fx:glow(c,372,310,350,'ffd77e',.35)
 if f in [323,324,325,337,338,339]:
  Y=284-180*((f-323)%14)
  rect(c,0,Y,970,147,'14131e','393241',6)
  for i in range(12):L(c,'292331',.7,i*81,Y,i*81,Y+147)
  for i in range(7):rect(c,38+i*142,Y+131,74,9,'c7bca9')
def wall(c,f):
 if f<396:
  q=f-355; sky(c,820);cloud(c,728,421,.64)
  if q>23:skyline(c,551-(q-23)*10)
  X=876-q*4.4;u=492+q*.77
  face(c,(-196,-420+q*14%205,u-140,-470+q*14%205,X+118,840+q*14%205,-237,1310+q*14%205),6,8,0,4)
  P(c,lin(19,0,X,30,'191d39d0','5447588f','241e31dc'),-370,-20,u,-20,X,600,-320,600)
  glow(c,345,402,356,'df9468',.31)
 elif f<413:
  q=f-396
  T(c,380-q*7,35-3*q,.68,-.34,1.14);plaza(c,550,False);c.restore()
  face(c,(-480,-460+q*14,701,-308+q*14,373,807+q*14,-290,1411+q*14),12,8,0,3)
  P(c,lin(60,0,590,0,'14152b82','77699f24','080919ce'),-89,-40,704,-40,408,773,-410,740)
  L(c,'0e0d21',27,641+q*2.8,-57,451+q*3,565)
  glow(c,433,640,420,'fa9f64',.41)
 elif f<429:
  sky(c,960);cloud(c,433,232,.86);skyline(c,252)
  tower(c,628,315,310,370,29,.35,1,.25)
  P(c,lin(0,0,450,0,'211e29','3f3541','17131f'),-61,-70,579,-70,358,641,-70,650)
  for i in range(9):L(c,'14111d',2,92*i,-45,92*i-111,593)
  rect(c,0,0,960,540,'100c1d47')
 else:
  t=(f-429)/38
  for i in range(-1,4):
   x=i*328-t*67;X=x+(i-1)*51+t*23
   for j in range(-1,3):
    y=390*j+72+t*337+x*(.11-t*.2)
    m=lin(x,y,x+199,y+300,'161727','343344','615b62') if (i+j)%2 else lin(x,y,x+90,y+390,'333751','4c577a','242538')
    P(c,m,x,y,x+331,y+38-t*52,X+342,y+430-t*52,X,y+393,s='191726',w=15)
   L(c,'342d3a',12,x,0,X,556)
  glow(c,537,320,452,'c49264',.25)
