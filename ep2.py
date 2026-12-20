from actors import *
duration=32
samples=[.12,.84,1.5,3.2,5.3,6.76,8.2,9.33,10.54,11.6,12.88,14,15.72,17.94,19.63,20.55,21.24,22.63,23.13,24.69,26.3,28.8,30,31.51]
Y=561
def sky(t,cx):
 rect(0,0,540,960,grad(0,0,0,960,0x080d23,0x613b53,0xf29256,0x3b4057,0x0c142a))
 sun=P(347-cx*.09,324-t*1.35)
 glow(sun,256,0xffc250,.55);dot(sun,70,0xffcf88);dot(sun,66,0xffde9f)
 for i in range(5):
  y=311+i*14
  line(P(sun.real-75,y),P(sun.real+75,y),1+i,0xce7956,.5)
 for j,col in enumerate([0x774451,0x4a354c,0x292539,0x141829]):
  pts=[P(-60,985)]
  for i in range(-6,32):
   x=i*27-cx*(.12+.05*j)
   y=403+j*90+62*sin(i*.51+j*13)+21*sin(46*i+j*31)-65*cos(j+i*.14)
   pts.append(P(x,y))
  poly(pts+[P(650,985)],col)
  glow(P(220,487+j*91),500,0xff9c6b,.15,.16)
 for j in range(13):
  a=P((400+j*129-t*(27+j))%640-45,256+sin(j*51)*60+4*sin(3*t+j))
  curve(a-7-3j,a-2-3j,a-1j,a,1.4,0x20152d)
  line(a,a+P(6,-4*cos(5*t+j)),1,0x20152d)
def island(s,t):
 x=s*240
 poly([P(x,Y),P(x+s*510,Y),P(x+s*510,1190),P(x+s*45,1190),P(x+s*14,753)],grad(x,0,x+160*s,0,0x392638,0x0d1425))
 for j in range(8):
  u=x+s*(13+j*33)
  line(P(u,Y+28),P(u+s*41,990),11,0x191a2b)
 floor(min(x,x+470*s),max(x,x+470*s),Y,45,B if s>0 else A)
 col=B if s>0 else A
 a=P(x+93*s,Y-180)
 line(a,a+175j,4,0x13152a)
 dot(a,5,col);glow(a,25,col)
 poly([a,a+P(48*s,8+8*sin(t*6)),a+30j],col)
def path(t,j):
 if not j:return keys(t,(0,-206),(1.03,-138),(2.1,-174),(3.77,-104),(5.01,-31),(6.07,-37),(7.59,-66),(9.5,-127),(10.92,-145),(12.4,-47),(14,-49),(15.68,-45),(18.6,-44),(20.65,-77),(21.62,-75),(22.13,-63),(23.41,73),(26.37,201),(27.25,263),(28.85,311),(32,335))
 return keys(t,(0,255),(1.27,249),(2.65,155),(4,105),(5,34),(6.11,37),(7.15,147),(8.48,210),(9.07,217),(11.05,124),(12.35,44),(14.69,72),(17.72,44),(18.6,44),(20.65,77),(21.62,75),(22.13,63),(23.41,-73),(26.37,-201),(27.25,-263),(28.85,-311),(32,-335))
def angle(t):
 a=path(t,0);b=path(t,1)
 tilt=(a+(b if b<224 else 0))/336
 if t<2.7:tilt=-.6*(1-sm(t,1.42,2.7))*sm(t,0,.94)
 return (tilt+.09*sin(t*5)*arc(t,1.69,4.52)+.23*arc(t,7.15,9.84)-.19*arc(t,10,12.83))*(1-sm(t,15,18.7))
def draw(t):
 x0,x1=path(t,0),path(t,1);a=angle(t)
 opening=1-sm(t,1.23,3.38)
 focus=sm(t,6,7.9)*(1-sm(t,10.25,12.32))
 zoom=.98+.47*opening+.56*focus+.58*sm(t,12.34,14)*(1-sm(t,18.62,21.64))-.31*sm(t,23.41,28.1)
 cx=-133*opening+143*focus
 cy=477-140*a*opening+124*focus
 sky(t,cx)
 c=r.c;c.save();view(cx,cy,zoom)
 for s in [-1,1]:island(s,t)
 for s in [-1,1]:
  line(P(s*56,1010),P(s*12,Y+4),20,0x1a192b)
  line(P(s*53,986),P(s*9,Y+4),3,0x77545a)
 for j in range(6):
  line(P(-13-7*j,Y+52+68*j),P(18+7*j,Y+115+68*j),6,0x17162b)
 # Suspended balance deck with a mechanical latch at its centre.
 c.save();c.translate(0,Y);c.rotate(a)
 plate(-231,-4,462,23,grad(0,-4,0,19,0x9f7769,0x423346,0x16192e))
 for i in range(-224,225,16):
  line(P(i,1),P(i+9,1),2,0xf7b97a,.53)
  dot(P(i,12),1.55,0x05091a)
 for s in [-1,1]:
  beam(P(s*187,7),P(s*227,7),B if t>18.5 else R,2.8)
 c.restore()
 hub(P(0,Y+10),21)
 good=sm(t,17.74,18.5)
 for j in range(9):
  v=P(0,Y+10)+46*vec(.56+j*.25)
  dot(v,3,B if good>j/10 else R)
 if t>=18.5:
  spark(P(0,Y+13),t-18.5,24,5,B,112)
  glow(P(0,Y+19),85,B,.48)
 for s in [-1,1]:
  q=sm(t,18,18.5)
  line(P(s*16,Y+68),P(s*(16+171*q),Y+68-50*q),9,0x212135)
  line(P(s*16,Y+68),P(s*(16+171*q),Y+68-50*q),2,B if q==1 else 0x74505a)
 # Blue and amber. A rush, a slip, a helping hand, then a synchronized pass.
 for j in (1,0):
  d=1-2*j;x=path(t,j);col=A if j else B
  u=sm(t,1.18,2.66) if j else 1
  tilt=a*u
  c.save();c.translate(0,Y);c.rotate(tilt)
  face=d
  p=k.walk(x,0,x*d+15)
  if j:p=mirror(p,x)
  for v,b in [(5.04,5.98),(12.24,18.71),(20.69,21.8),(28.9,33)]:
   st=rest(x,0,t,4)
   if j:st=mirror(st,x)
   p=blendpose(p,st,sm(t,v,v+.29)*(1-sm(t,b-.29,b)))
  if j and 1.2<t<2.73:
   v=ramp(t,1.2,2.73)
   p=mirror(k.leap(k.walk(x,0,x),k.walk(x,0,x),v,65),x)
  if 4.33<t<6.8:
   for q in (0,1):
    p=blendpose(p,pullarm(p,P(0,-92-q*9),q),sm(t,4.33,5.05)*(1-sm(t,6.1,6.8)))
  if j:
   h=P(x-1,-16);sh=h+34-14j
   skid=h,sh,[h-64+11j,h-59+7j],[sh+36+26j,sh-44-12j],[pi,pi]
   w=sm(t,6.44,7.72)*(1-sm(t,9.17,10.69))
   p=blendpose(p,skid,w)
   if 7.3<t<8.7:spark(h+5j,.06+t%.12,7,int(t*12))
  if 11.77<t<19.13:
   hand=P(0,-91+6*sin(3*t))
   p=blendpose(p,pullarm(p,hand),sm(t,11.77,12.81)*(1-sm(t,13.44,14.39)))
   p=blendpose(p,pullarm(p,P(0,-94)),sm(t,16.3,17.92)*(1-sm(t,18.52,19.13)))
   if not j:
    p=blendpose(p,pullarm(p,P(-6,-32),1),arc(t,14.04,16.62))
  if 21.73<t<23.86:
   q=ramp(t,21.73,23.86)
   if j:
    h=P(x,-36);sh=h-33-16j
    p=blendpose(p,(h,sh,[h-44+32j,h+53+30j],[sh-20+49j,sh+28+44j],[pi,pi-.37]),sm(q,0,.33)*(1-sm(q,.66,1)))
   else:
    p=k.leap(k.sprint(x,0),k.sprint(x,0),q,116)
  if t>29:
   p=blendpose(p,pullarm(p,p[1]+P(-14*d+13*cos(t*10),-49)),sm(t,29.3,30.3))
  shadow(P(x,1),37,sat((p[0].imag+126)/65)*.62)
  person(p,band=col,face=face,scarf=True)
  c.restore()
 for s in [-1,1]:
  spark(P(s*259,Y-5),t-27.24,12,5,B if s>0 else A)
 c.restore()
 dust(t,cx,0xffcd85);flash(t,18.5,0xffe4a4)
