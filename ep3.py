from actors import *
duration=35
samples=[.2,1.4,2.5,4.1,5.48,6.7,8.2,10.2,11.75,13.55,14.48,15.23,16.6,17.5,18.9,20.31,21.4,22.9,24,26.4,27.2,29.6,31,34]
def draw(t):
 y=keys(t,(0,600),(.75,600),(1,586),(5.4,192),(8.2,192),(8.46,184),(11.7,600),(11.97,608),(12.3,600),(20.32,600),(21,614),(23.15,340),(23.53,369),(27.2,-362),(27.6,-350),(30.5,-760),(30.85,-754),(31.22,-760))
 lava=keys(t,(0,984),(5,848),(14,823),(18,790),(19.3,766),(20.7,706),(23.6,448),(27.25,-206),(30,-334))
 close=sm(t,5.6,6.94)*(1-sm(t,8.27,9.9))
 grip=sm(t,13.9,15.6)*(1-sm(t,19.9,22.2))
 cy=ler((y+600)*.5-75,y-74,max(close,sm(t,12,13)))+grip*88
 cx=247-97*close+18*grip-66*sm(t,20,23)
 z=1.01+.77*close+.48*grip+.22*sm(t,23,30)-.17*arc(t,2,6)
 dawn=sm(t,27.4,30.5)
 rect(0,0,540,960,grad(0,0,0,960,0x031421,0x144253,0x1f2431,0x190e1c))
 if dawn:
  r.c.set_source(grad(0,0,0,960,0x0c2043,0x5ba8b5,0xffd98e,0xe08354));r.c.paint_with_alpha(dawn)
 glow(P(388,445),233,0xffc866,dawn);dot(P(388,445),48,0xfff8d6,dawn)
 c=r.c;c.save();view(cx,cy,z)
 for side in [-1,1]:
  for j in range(-10,11):
   x=180+side*(209+36*sin(j*75));v=j*108
   a=P(x,v);b=a+side*300
   poly([a-90j,b-90j,b+180j,a+143j,a-side*33+23j],0x0b1c2a)
   poly([a-90j,a+side*97+47j,a+143j,a-side*33+23j],0x183043)
   line(a-side*33+23j,a+123j,3,0x227389)
   if j%2:glow(a,63,B,.18)
 for x in [75,248]:
  line(P(x,-1100),P(x,1020),10,0x0d1927)
  for j in range(-10,11):
   v=P(x,105*j)
   line(v-6,v+6,4,0x406176)
   dot(v,2,B);glow(v,15,B,.32)
  wire(P(x,-1110),P(x,y-9),3)
 floor(259,660,-760)
 # Falling ledge
 d=1300*sat((t-14)/2)**2
 for j in range(4):
  x=347+65*j;v=600+d*(1+.25*j)+sm(t,5.48,5.77)*(6-j*2)
  poly([P(x,v),P(x+65,v),P(x+55,v+70),P(x+13,v+131),P(x-4,v+56)],grad(x,v,x+62,v+98,0x716561,0x342f36,0x141b2a))
  line(P(x,v),P(x+61,v),5,0xcd9971)
  if t>5.48:line(P(x,v),P(x+12,v+50),2,0xff5b1a)
 for j in range(14):
  q=(t*.47+j*.31)%1
  a=P(292+(j*71)%150,cy-540+1160*q*q)
  poly([a-6,a-9j,a+5,a+6j],0x0c1623,.74)
 rect(-300,lava,1150,900,grad(0,lava,0,lava+200,0xffe88a,0xff4d04,0x8b0b10,0x25071b))
 glow(P(210,lava),630,0xff5917,.67,.31)
 for i in range(53):
  a=P(i*13-92,lava+4*sin(i*.7+7*t))
  dot(a,8,0xffb12a);dot(a-4j,6,0xfff8a7)
  dot(a-1j*((t*113+i*57)%149),1+i%3,0xff8c25,.78)
 floor(53,259,y,34,A)
 for j in range(10):
  x=63+19*j
  line(P(x,y+25),P(x+7,y+15),5,A)
 knob=P(168,y-93+37*sm(t,7.75,8.2))
 line(P(168,y),P(168,y-115),8,0x0c1523)
 line(P(168,y-93),P(168,y-56),4,0x5e687c)
 col=R if t<8.2 else B
 dot(knob,9,col);glow(knob,31,col,.63)
 x=keys(t,(0,114),(4,132),(6,125),(8.3,124),(11.7,192),(14,209),(15.2,218),(17.65,213),(20.31,119),(23,110),(30.6,113),(33.4,160))
 h=rest(x,y,t,11*arc(t,3,6))
 if 11.7<t<14:h=blendpose(h,k.walk(x,y,x-192),arc(t,11.7,14))
 if 8.3<t<11.7:h=blendpose(h,k.walk(x,y,x-124),arc(t,8.3,11.7))
 h=blendpose(h,pullarm(h,knob),sm(t,6.81,7.7)*(1-sm(t,8.35,8.9)))
 bend=sm(t,13,15.2)*(1-sm(t,17.8,20.3))
 hip,sh,f,a,l=h
 h=blendpose(h,(P(x-10,y-40),P(x+24,y-26),f,[P(x+52,y+13),P(x+31,y-5)],l),bend)
 catch=P(271,y+12)
 u=sm(t,17.8,20.31)
 hand=ler(catch,P(161,y-86),u)+18*sin(pi*u)
 hold=sm(t,14,15.18)*(1-sm(t,20.31,21.31))
 h=blendpose(h,pullarm(h,hand),hold)
 bx=keys(t,(0,515),(2.4,368),(5,381),(7,398),(11,403),(13,437),(14,367))
 b=mirror(rest(bx,600+6*sm(t,5.48,5.77),t),bx)
 if t<2.4 or 13<t<14:b=blendpose(b,mirror(k.sprint(bx,600+6*sm(t,5.48,5.77),556),bx),max(1-sm(t,1.85,2.4),sm(t,13,13.31)))
 b=blendpose(b,pullarm(b,P(279,421+20*sin(t*10))),sm(t,2,2.5)*(1-sm(t,9,11)))
 hung=k.hanging(catch,.8+.14*sin(t*5))
 if t>=14:
  b=k.leap(mirror(k.sprint(367,606,556),367),hung,ramp(t,14,15.23),136)
  b=blendpose(b,mirror(rest(204,y,t),204),u)
  if 0<u<1:
   hip,sh,ft,ha,sl=b
   b=(hip+28*sin(pi*u),sh+20*sin(pi*u),[v+P(54,-55)*sin(pi*u) for v in ft],ha,sl)
  b=blendpose(b,pullarm(b,hand),hold)
  if 0<u<1:
   for _ in range(12):
    hand=pullarm(b,pullarm(h,hand)[3][0])[3][0]
   h=pullarm(h,hand);b=pullarm(b,hand)
 if t>30.6:
  bx=204+133*sm(t,30.6,33.5)
  b=blendpose(mirror(rest(204,y,t),204),k.walk(bx,y,bx-204),sm(t,30.6,30.97))
  b=blendpose(b,mirror(rest(bx,y,t),bx),sm(t,33,33.6))
  h=blendpose(h,k.walk(x,y,x-113),arc(t,30.6,33.4))
 h=blendpose(h,pullarm(h,P(226,y-158)),sm(t,32.55,33.5))
 b=blendpose(b,pullarm(b,P(280,y-158)),sm(t,33,33.7))
 person(b,band=A,face=1 if 30.76<t<33.36 else -1,scarf=True)
 person(h,band=B,scarf=True,tilt=6*arc(t,2,6))
 if 15.23<t<19.95:glow(hand,26,A,.6)
 for at in [.86,8.2,11.7,14,15.23,20.31,23.15,27.2,30.5]:
  if 0<=t-at<.71:spark(knob if at==8.2 else P(366 if at==14 else 249,y),t-at)
 c.restore();dust(t,0,A)
 for at in [5.48,8.2,14,15.23,23.15,30.5]:flash(t,at,A)
