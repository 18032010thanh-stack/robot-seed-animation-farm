from actors import *
duration=40
samples=[.08,.78,1.29,2.65,4,5.1,6.95,7.47,8.67,10.5,12.4,14.92,16.32,17.19,18.85,20.2,21.4,23.9,24.55,25.57,27.25,28.4,29.94,30.85,31.75,33.55,34.38,35.6,37.31,39.4]
red=0xff273e
milk=0xe5edf9
coal=0x07080c
def K(t,*v):return keys(t,*zip(v[::2],v[1::2]))
def win(t,a,b,c,d):return sm(t,a,b)*(1-sm(t,c,d))
def size(p,x,s):
 h,sh,f,a,l=p
 def sc(z):return x+(z-x)*s
 return sc(h),sc(sh),list(map(sc,f)),list(map(sc,a)),l
def pose(x,t,d=1,step=0,run=0,scale=1,low=0,nod=0):
 p=rest(0,0,t,nod)
 if step:
  w=k.walk(0,0,d*x/scale)
  if run:w=blendpose(w,r.gait(0,0,69,origin=-d*x/scale),run)
  p=blendpose(p,w,step)
 if low:
  h=P(-5,-33);s=h+P(22,-29)
  kneel=h,s,[-34-3j,26-3j],[s+P(17,42),s+P(-20,46)],[.73,0]
  p=blendpose(p,kneel,low)
 if d<0:p=mirror(p,0)
 return size((p[0]+x,p[1]+x,[a+x for a in p[2]],[a+x for a in p[3]],p[4]),x,scale)
def hand(p,to,w,i=0,rad=53):
 h,s,f,a,l=p;a=a.copy()
 a[i]=ler(a[i],s+(to-s)*min(1,rad/max(.01,abs(to-s))),w)
 return h,s,f,a,l
def translate(p,v):return (p[0]+v,p[1]+v,[z+v for z in p[2]],[z+v for z in p[3]],p[4])
def actor(p,d=1,col=W,kid=False,nod=0):
 h,s,f,a,l=p
 z=.655 if kid else 1
 shadow(P(h.real,2),37*z,.93)
 if kid:
  neck=s-4j
  wave=sin(9*r.T)*2
  end=neck+P(-d*(26+3*sin(r.T*4)),13+wave)
  curve(neck,neck-d*17+4j,end+d*11-wave*1j,end,4.5,red)
  curve(neck,neck-d*8+2j,end+d*16+3j,end+d*6+8j,3,0xb51123)
  glow(neck,24,red,.32)
  line(neck-6,neck+5,5,red)
  r.c.save();r.c.scale(z,z);person(size(p,0,1/z),col,face=d,tilt=nod);r.c.restore()
  line(neck-4,neck+5,4.5,red)
 else:person(p,col,face=d,tilt=nod)
def positions(t):
 x=K(t,0,-264,1.85,-101,5.14,-101,6.88,-182,16,-182,17.24,-49,17.52,-58,18.26,-50,19.84,-53,34.9,-53,35.8,-28,38.93,147)
 y=K(t,0,-129,.96,-42,8.56,-42,10.48,90,11.37,98,14.53,342,18.41,398,19.72,425,20.32,425,22.93,105,23.43,106,24.24,154,25.05,154,25.34,150,30.61,150,31.6,96,33.17,13,35.23,13,38.72,194)
 z=K(t,25.45,438,27.55,224,27.96,224,29,224,29.4,238,30.46,200,37.33,200,37.91,237,40,384)
 return x,y,z
def poses(t):
 x,y,z=positions(t)
 a=pose(x,t,1,win(t,-1,0,1.48,1.84)+win(t,5.18,5.5,6.45,6.92)+win(t,15.99,16.21,17,17.22)+win(t,35.12,35.58,38.47,38.95),win(t,-1,0,1.06,1.72)+win(t,16,16.41,16.97,17.23),low=win(t,1.98,2.63,4.08,5.08)+win(t,18.43,19.98,34.05,35.25),nod=6*arc(t,14.96,16))
 a=hand(a,P(-45,-94),win(t,7.33,8.16,8.79,9.67))
 a=hand(a,P(-17,-82),win(t,16.79,17.16,18.52,19.93))
 a=hand(a,P(-17,-111),win(t,16.96,17.22,17.74,18.8),1)
 # The child's weight goes down before each push off.
 d=-1 if 1.32<t<8.43 or 19.99<t<23.1 or 30.67<t<35.39 else 1
 step=win(t,-1,0,.39,.83)+win(t,8.56,8.94,10.2,10.55)+win(t,11.35,11.8,19.2,19.7)+win(t,20.33,20.57,22.55,22.97)+win(t,30.65,31.24,32.82,33.2)+win(t,35.38,35.8,38.4,38.82)
 low=win(t,.36,.88,3.94,4.88)+.69*arc(t,23.14,23.61)+win(t,24.14,24.34,24.53,24.95)+.57*arc(t,25,26.64)
 b=pose(y,t,d,step,1-sm(t,32,35),.655,low)
 b=hand(b,P(y+d*40,-100),win(t,23.24,23.65,23.92,24.24),0,35)
 b=hand(b,P(y+d*53,-15),win(t,.47,.74,1.32,1.98),1,35)
 q=ramp(t,23.56,24.24)
 b=translate(b,-4j*57*q*(1-q))
 # Reprise the open palm on opposite sides of the shutter.
 for m,n,o,v in [(2.51,3.57,5.01,5.55),(32.06,33.45,35.11,35.56)]:
  if m<t<v:
   mid=ler(a[1],b[1],.61)
   mid+=7j*(1-sm(t,n,o))
   for j in range(4):
    for p,lim in ((a,53),(b,35)):
     mid=p[1]+(mid-p[1])*min(1,lim/max(.01,abs(mid-p[1])))
   a=hand(a,mid,win(t,m+(m>10)*.63,n,o,v))
   b=hand(b,mid,win(t,m+(m<10)*.57,n,o,v),0,35)
 # The helper feels a tug and turns.
 e=1 if t>37.29 else -1
 c=pose(z,t,e,win(t,25.58,26.53,27.26,27.77)+win(t,28.97,29.22,30.19,30.56)+win(t,37.1,37.7,42,43),1-sm(t,26.4,27.5),nod=13*arc(t,27.71,29.34))
 if 24.24<t<30.08:b=translate(b,-6j*win(t,24.55,24.87,29.76,30.08))
 if 26.83<t<29.3:
  at=ler(c[1],b[1],.61)+2j*sin(11*t)
  c=hand(c,at,win(t,26.92,27.5,28.68,29.25))
  b=hand(b,at,win(t,26.83,27.42,28.68,29.3),0,35)
 b=hand(b,P(205,-13),win(t,28.62,29.16,29.9,30.55),1,35)
 return a,b,c,d,e
def camera(t):
 # Hard cuts motivated by the gaze or a change of side.
 if t<2.12:return K(t,0,-75,1.9,-58),-69,2.22
 if t<5.5:return -68,K(t,2,-64,4,-56,5.4,-78),2.74
 if t<16.03:return K(t,5.5,-113,7.3,-99,10.32,-55,12,-62,15.95,-84),-83,1.47-.38*win(t,9.53,12.57,14.19,15.94)
 if t<19.98:return K(t,16,-125,17.28,-26),K(t,18,-77,19.9,-52),K(t,16,1.72,17.32,2.08,19.98,2.7)
 if t<22.87:return positions(t)[1]-48,-71,2.17
 if t<31.64:return K(t,22.87,76,25.38,70,27.77,139,29,133,31.6,60),-74,K(t,22.87,1.6,25.45,1.66,27.6,2.26,28.6,2.26,31.6,1.4)
 if t<35.43:return -16,K(t,31.64,-75,33.34,-60,35.4,-75),K(t,31.64,2,33.28,2.77)
 return K(t,35.43,33,39.71,187),-81,1.66
def hall(t,cx):
 # Shafts, overhead rails, a glass wall and a receding run of emergency lamps.
 rect(-610,-650,1890,770,grad(0,-540,0,60,0x030405,0x090a0d,0x19191e,0x383a41,0x111216))
 for i in range(-7,17):
  x=i*84+cx*.42
  top=-152-109*abs(sin(i*35.8))
  rect(x,top,70,306,0x14151a)
  rect(x,top,10,306,0x101015)
  line(P(x+9,top),P(x+9,top-19),1,coal)
  dot(P(x+9,top-19),1.3,red);glow(P(x+9,top-19),13,red,.4)
  for j in range(4):
   line(P(x+17,top+13+j*8),P(x+44,top+13+j*8),1,0x5b5c62,.32)
 glow(P(cx,-91),496,0xa2acbb,.15,.32)
 for i in range(-3,6):
  x=49+i*278+cx*.18
  rect(x,-568,29,555,0x08090d)
  rect(x+21,-561,3,558,0x15151a)
  for j in range(3):line(P(x+24,-368+j*11),P(x+278,-336+j*11),4,0x090a0e)
  l=P(x+135,-308)
  line(l-10,l+10,3,0xbac4d4)
  glow(l,52,milk,.24)
  poly([l-8,l+8,l+139+320j,l-139+320j],0xcddafa,.046)
  glow(l+233j,127,0xbdc5d6,.12,1.95)
  curve(P(x,-298),P(x+45,-220),P(x+206,-210),P(x+290,-312),2,coal)
  for j in range(3):dot(P(x+10,-156+j*8),1.5,red,.8)
 rect(-600,-39,1810,60,grad(0,-39,0,12,0x111117,0x34363e,0x111216))
 for j in range(-10,23):
  u=56*j+cx*.12
  line(P(u,-39),P(u+(u-cx)*.18,0),.85,0x08090c,.64)
 for y in [-37,-27,-16,-3]:
  line(P(-600,y),P(1210,y),.6,0x49494e)
 rect(-602,0,1812,500,grad(0,0,0,262,0x1e1f23,0x0d0f12,0x040407))
 for i in range(-8,15):
  x=i*81
  line(P(x,0),P(x,151),1.4,0x09090a)
  for j in [6,74]:dot(P(x+j,14),1.8,coal)
  line(P(x+6,32),P(x+76,32),2,0x191a1c)
  line(P(x+6,35),P(x+76,35),1,0x050506)
 line(-600+0j,1200+0j,3,0x777982)
def crowd(t,cx):
 if t<7.15 or t>28:return
 for j in range(5):
  s=.56+.084*j
  for i in range(17):
   st=8.39+.42*i+.13*sin(i*97+j*9)+.24*j
   v=136+28*sin(j*14+i*11)
   x=(t-st)*v
   if abs(x-cx)>326 or (j==4 and i%3==0):continue
   if x>800:continue
   y=-36+j*6
   c=r.c;c.save();c.translate(x,y);c.scale(s,s)
   p=r.gait(0,0,62,origin=-x/s)
   person(p,[0x373740,0x42434b,0x565862,0x6b6c78,0x838690][j],dim=True)
   c.restore()
def plate5(t,side,w):
 x=side*179
 y=-7*(1-w)
 col=red if w<.9 else milk
 rect(x-46,y,92,9,0x333339)
 line(P(x-44,y),P(x+44,y),3,col)
 for j in range(4):
  line(P(x-30+j*19,y+5),P(x-26+j*19,y+2),2,0x0a0a0d)
 plate(x-18,8,36,18,0x08090d)
 for i in (-1,1):
  a=P(x+i*7,15)
  line(a-4,a+3j,1.8,col);line(a+3j,a+4,1.8,col)
 glow(P(x,0),89,col,.3,.21)
 for j in range(10):
  q=side*(125-j*11)
  e=(t-(6.59 if side<0 else (24.17 if t<28 else 29.91)))*24
  on=min(w,sm(e,j,j+1))
  line(P(q-3,19),P(q+3,19),2,0x393a3e)
  if on:line(P(q-3,19),P(q+3,19),2,milk,on)
def door(t):
 h=K(t,0,174,.28,157,.86,0,.94,4,1.06,0,7,0,8.04,179,16.38,179,17.18,0,17.26,3,17.34,0,24.25,0,24.55,32,24.99,0,30.5,0,31.56,182)
 y=-h
 for j in [-1,1]:
  x=23*j
  line(P(x,-720),P(x,-230),6,0x25262b)
  line(P(x,-720),P(x,-230),1,0x54565e)
 rect(-20,-740,40,y+740,grad(-20,0,20,0,0x45444b,0x1d1d21,0x0b0b0e,0x28292b,0x49494c))
 for i in range(11):
  v=y-42-i*47
  rect(-19,v,38,4,0x060709)
  for u in (-13,13):dot(P(u,v+10),1.4,0x626064)
 for i in (-12,12):line(P(i,y-29),P(i,y-420),1.3,0x050609)
 plate(-26,y-37,52,35,0x0c0c0f)
 for j in range(5):
  x=-22+9*j
  poly([P(x,y-7),P(x+6,y-7),P(x+11,y-17),P(x+5,y-17)],0x953138)
 col=red if h<145 else milk
 line(P(-24,y-2),P(24,y-2),3,col)
 line(P(-20,y-29),P(20,y-29),1,0x5e595b)
 glow(P(0,y),68,col,.42,.59)
 for k1 in [0,1]:
  v=P(0,y-68-10*k1)
  line(v-6,v+4j,2,col);line(v+4j,v+6,2,col)
 for k1 in [.86,17.18,24.99]:
  spark(0j,t-k1,24,8,0xffb687,92)
  if 0<t-k1<.6:glow(0j,163,red,.5*(1-(t-k1)/.6),.25)
def draw(t):
 cx,cy,z=camera(t)
 for at in [.86,8.04,17.18,24.99,31.56]:
  q=t-at
  if 0<q<.32:cy+=4*cos(q*105)*exp(-12*q)
 c=r.c;c.save();view(cx,cy,z)
 hall(t,cx);crowd(t,cx)
 plate5(t,-1,win(t,6.32,6.61,16.23,16.43))
 plate5(t,1,win(t,24.16,24.26,24.55,24.87)+sm(t,29.76,30.08))
 door(t)
 a,b,helper,d,e=poses(t)
 if t>25.44:
  c.save()
  actor(helper,e,0xb9bcc6,nod=5*arc(t,27.5,30))
  c.restore()
 actor(a,nod=6*win(t,1.44,2.13,4.4,5.53)+11*win(t,17.9,19.76,31.33,32.65))
 actor(b,d,0xe5e6eb,True,4*arc(t,24.83,26.57))
 c.restore()
 for j in range(44):
  x=(j*127.13-t*(2+j%7)-cx*.57)%560-10
  y=(j*81.889+t*9)%880
  dot(P(x,y),.4+.34*(j%3),milk,.14+.13*sin(t*1.9+j))
 for at in [.86,17.18,24.99]:flash(t,at,red,.09)
 flash(t,31.56,milk,.12)
