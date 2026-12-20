"""2.5D lighting and character rigs. The workflows own all rendered output."""
import cairo as C
import math
import sys
from pathlib import Path
from functools import lru_cache
from episodes.data import EPISODES
from run import pose as run_pose

W,H,FPS=540,960,60
A=0xffb843;B=0x54e6ef;R=0xff3049;LIGHT=0xf1f5ff;DARK=0x080910
P=complex
Z=(454,745)
def clamp(a):return min(1,max(0,a))
def ramp(t,a,b):return clamp((t-a)/(b-a))
def s(t,a=0,b=1):
 u=ramp(t,a,b)
 return u*u*(3-2*u)
def ler(a,b,u):return a+(b-a)*u
def arc(t,a,b):return math.sin(math.pi*ramp(t,a,b))
def band(t,a,b,c,d):return s(t,a,b)*(1-s(t,c,d))
def key(t,*points):
 if not isinstance(points[0],tuple):points=tuple(zip(points[::2],points[1::2]))
 for (a,x),(b,y) in zip(points,points[1:]):
  if t<=b:return ler(x,y,s(t,a,b))
 return points[-1][1]
def unit(a):return P(math.cos(a),math.sin(a))
@lru_cache(None)
def rgb(col):return tuple((col>>v&255)/255 for v in (16,8,0))
def ink(col,a=1):
 if isinstance(col,int):c.set_source_rgba(*rgb(col),a)
 else:c.set_source(col)
def grad(x,y,u,v,*cols):
 g=C.LinearGradient(x,y,u,v)
 for n,k in enumerate(cols):g.add_color_stop_rgb(n/(len(cols)-1),*rgb(k))
 return g
def rect(x,y,w,h,col,a=1):
 ink(col,a);c.rectangle(x,y,w,h);c.fill()
def line(a,b,w,col,alpha=1):
 ink(col,alpha);c.set_line_width(w);c.move_to(a.real,a.imag);c.line_to(b.real,b.imag);c.stroke()
def dot(z,r,col,alpha=1):
 ink(col,alpha);c.arc(z.real,z.imag,r,0,math.tau);c.fill()
def poly(points,col,a=1):
 ink(col,a);c.move_to(points[0].real,points[0].imag)
 for p in points[1:]:c.line_to(p.real,p.imag)
 c.close_path();c.fill()
def glow(p,w,h,col,alpha):
 c.save();c.translate(p.real,p.imag);c.scale(w,h)
 g=C.RadialGradient(0,0,0,0,0,1)
 for n,v in ((0,1),(.32,.52),(.63,.12),(1,0)):g.add_color_stop_rgba(n,*rgb(col),alpha*v)
 rect(-1,-1,2,2,g);c.restore()
def text(t,x,y,size=18,col=LIGHT,alpha=1,bold=True):
 c.select_font_face('DejaVu Sans',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL)
 c.set_font_size(size);w=c.text_extents(t).x_advance
 ink(col,alpha);c.move_to(x-w/2,y);c.show_text(t)
def box(x,y,w,h,col):
 poly([P(x+6,y),P(x+w-6,y),P(x+w,y+6),P(x+w,y+h-6),P(x+w-6,y+h),P(x+6,y+h),P(x,y+h-6),P(x,y+6)],col)
def bolt(p,glint=0x555965):
 dot(p,3.1,0x0c1017);dot(p-1j,1.3,glint)
def beam(p,w,h,base=0x353948):
 rect(p.real,p.imag,w,h,grad(0,p.imag,0,p.imag+h,base,0x1d2535,0x10141e))
 line(p,p+w,2,0x7d8599,.58)
 for x in range(12,int(w)-4,42):bolt(p+x+6j)
def sign(x,y,col,label=None,power=1):
 box(x-17,y-17,34,34,0x171e2a)
 dot(P(x,y),10,col,.3+power*.7)
 glow(P(x,y),41,41,col,power*.61)
 if label:text(label,x,y-24,10,col)
def flag(x,y,col,on=False):
 line(P(x,y),P(x,y-145),5,0x323942)
 line(P(x-2,y-4),P(x-2,y-141),.9,0x5f6778)
 poly([P(x,y-145),P(x+38,y-135),P(x,y-119)],col,.9 if on else .35)
 sign(x,y-104,col,power=float(on))

def backdrop(t,cx,tint,one=False):
 rect(0,0,W,H,grad(0,0,0,H,0x06080f,tint,0x10151f,0x030509))
 glow(P(282,500),437,474,0x7389a3,.135)
 for depth in range(3):
  y0=206+depth*91
  for k in range(-2,13):
   u=k*79-cx*(depth*.10+.06)
   y=y0+49*math.sin(k*47+depth*32)
   width=49+(k%5)*6
   rect(u,y,width,630,[0x202738,0x151d2c,0x0c111c][depth])
   line(P(u+2,y),P(u+2,y+640),2,0x05080e,.66)
   for j in range(11):
    if (j*6+k*3)%8>2:line(P(u+9,y+16+j*31),P(u+width-14,y+16+j*31),2,0x8c9ab1,.11)
   if k%4==0:dot(P(u+9,y-4),2,R,.55)
 for row in ((592,) if one else Z):
  rect(0,row-268,W,250,grad(0,row-263,0,row-19,0x08101a,0x162338,0x191e28),.9)
  for j in range(-1,8):
   x=j*121-(cx*.42)%121
   rect(x,row-244,12,245,0x0a0d15);line(P(x+11,row-244),P(x+11,row),1,0x536783,.43)
   line(P(x+12,row-204),P(x+120,row-150),4,0x2e3a4b,.64)
   line(P(x+12,row-155),P(x+120,row-207),4,0x2e3a4b,.39)
   l=P(x+61,row-233);line(l-11,l+11,3,0xd2ddf4,.79)
   glow(l,55,43,LIGHT,.26)
   poly([l-8,l+8,l+P(82,228),l+P(-82,228)],0xcbd9ff,.046)
  for j in range(21):
   p=P((j*137.17-cx*.82-t*(3+j%3))%555-5,row-16-(j*43.56+t*6)%211)
   dot(p,.4+j%3*.37,0xe8eefe,.18+.13*math.sin(t+j))
 for v,d in ((0,204),(960,-166)):
  g=C.LinearGradient(0,v,0,v+d);g.add_color_stop_rgba(0,.008,.009,.016,.92);g.add_color_stop_rgba(1,0,0,0,0)
  rect(0,v,540,d,g)

def floor(x,y,w,cut=False):
 beam(P(x,y),w,33)
 line(P(x,y+31),P(x+w,y+31),1,0x666e89,.64)
 for n in range(12,int(w),58):
  u=x+n
  line(P(u,y+4),P(u-3,y+28),1.7,0x0a0e18,.74)
  line(P(u+6,y+11),P(u+26,y+11),1,0x798398,.51)
  if not cut:line(P(u+12,y+21),P(u+28,y+21),1.9,0x3e475b)

def hinge(a,b,l,d):
 v=b-a
 return (a+b)/2+d*1j*v*(max(0,l*l-(abs(v)*.5)**2)**.5)/max(.01,abs(v))

def person(x,y,t,col,*,direction=1,dist=0,walk=0,run=0,crouch=0,lean=0,hands=(),reach=1,pose_feet=None,look=0,light=1):
 # Pose coordinates are in stage space. Support feet follow distance, not frame count.
 hip=P(x,y-63+17*crouch-1.7*walk*math.cos(dist*math.tau/60))
 sh=hip+P(direction*(4+15*lean+13*crouch),-36)
 f=[P(x-13,y-3),P(x+15,y-3)]
 h=[sh+P(direction*-10,50),sh+P(direction*9,50)]
 for n in range(2):
  ph=(dist/32+n)%2
  u=ph if ph<1 else ph-1
  if ph<1:u1,dy=16-32*u,0
  else:u1,dy=-16-32*u+64*s(u),8*math.sin(math.pi*u)**2
  f[n]=ler(f[n],P(x+direction*u1,y-3-dy),walk)
  h[n]+=P(direction*walk*20*math.cos(math.pi*ph),-3*walk*math.sin(math.pi*ph))
 ang=[0,0]
 if run:
  j=run_pose(dist,y,x-dist)
  def mr(p):return P(x+(p.real-x)*direction,p.imag)
  hip=ler(hip,mr(j['hip']),run);sh=ler(sh,mr(j['shoulder']),run)
  for n,k in enumerate(('front_','back_')):
   f[n]=ler(f[n],mr(j[k+'ankle']),run);h[n]=ler(h[n],mr(j[k+'wrist']),run)
   v=j[k+'toe']-j[k+'ankle'];ang[n]=math.atan2(v.imag,v.real)*run
 if pose_feet:f=list(pose_feet)
 for n,p in enumerate(hands):
  if p is None:continue
  v=p-sh;h[n]=ler(h[n],sh+v*min(1,53.9/max(.01,abs(v))),clamp(reach))
 head=sh+P(direction*(5+look*.65),-21+abs(look)*.22)
 def link(a,b,w,k):
  line(a,b,w+2.4,DARK);line(a,b,w,k,light)
 for n in (1,0):
  k=LIGHT if n==0 else 0x9fabbe
  knee=hinge(hip,f[n],34,-direction);el=hinge(sh,h[n],27,direction)
  if n==0:
   link(hip,sh,8.2,k);link(sh,head,5,k)
   dot(head,12.6,DARK);dot(head,11.3,k,light)
   line(head-10-2j,head+10-3j,3.8,col,light)
   glow(head,31,28,col,.36*light)
  link(hip,knee,6.3,k);link(knee,f[n],5.4,k)
  link(f[n],f[n]+direction*10*P(math.cos(ang[n]),math.sin(ang[n])),5,k)
  link(sh,el,5.6,k);link(el,h[n],4.7,k);dot(h[n],3.6,k,light)
 return head,h
def actor(x,y,t,color,**kw):
 glow(P(x,y),39,7,0x01020a,.82)
 return person(x,y,t,color,**kw)
def sparks(p,dt,col=A,n=21):
 if not 0<dt<.6:return
 glow(p,69,38,col,.57*(1-dt/.6))
 for j in range(n):
  v=unit(j*17.77)*(62+(j*17)%178)
  a=p+v*dt+1j*195*dt**2
  line(a-v*.019,a,1.4+j%3*.6,col,1-dt/.6)
def ring(p,r,col,a):
 ink(col,a);c.set_line_width(2.1);c.arc(p.real,p.imag,r,0,math.tau);c.stroke()
def nameplates(x=None,labels=()):
 for i,(y,col,label) in enumerate(zip((207,498),(A,B),labels)):
  box(20,y-23,128,29,0x111724);line(P(21,y+4),P(145,y+4),1.7,col)
  text(label,84,y-4,13,col)
def mask():
 rect(0,0,W,126,grad(0,0,0,126,0x05070c,0x0a111b))
 line(P(39,126),P(501,126),1,0x354258)
 rect(0,869,W,91,grad(0,869,0,960,0x0c111a,0x020306))
def fast_floor(t):
 orange=key(t,0,142,3,153,7.93,383,9.35,505,11.02,511,15.1,514,18.01,569,22.6,580,27.7,630)
 blue=key(t,0,142,3,160,8.9,335,10.74,337,24.0,937,24.46,953,27,1003) if t<10.74 or t>=24 else 338
 jump=0;prepare=0
 for j,start in enumerate((10.74,13.21,15.83,18.24,20.66)):
  x=338+120*j
  if t>=start:
   u=ramp(t,start,start+.84)
   blue=ler(x,x+120,u) if t<24 else blue
   if u<1:jump=4*u*(1-u)*63
  prepare+=.5*arc(t,start-.25,start)+.46*arc(t,start+.84,start+1.12)
 cx=key(t,0,318,5.2,323,8,437,12.9,473,16.4,531,22,777,28.9,791)
 backdrop(t,cx,0x222738)
 c.save();c.translate(270-cx,0)
 for i,y in enumerate(Z):
  col=(A,B)[i]
  floor(26,y,282);floor(909,y,284)
  for j in range(10):
   u=310+j*60
   good=j%2==0
   dt=t-(7.95 if j==1 else 9.35)
   fall=min(115,32*max(0,dt)**2) if i==0 and j in (1,3) else 0
   if fall>101:continue
   c.save();c.translate(u+28,y+fall)
   if fall:c.rotate(min(.8,dt*.72))
   beam(P(-28,0),56,18,0x424f66 if good else 0x2d303c)
   if good:
    line(-21+9j,21+9j,3,0x56adba)
    for k in (-21,21):bolt(P(k,6),0x9df3ef)
   else:
    ps=[-18+1j,-9+9j,-2+3j,4+14j,13+4j,20+9j]
    for p,q in zip(ps,ps[1:]):line(p,q,2,0x05060a)
   c.restore()
  beam(P(314,y+103),563,11,0x232b3a)
  for u in (340,607,845):line(P(u,y+25),P(u,y+105),4,0x1f2530)
  flag(953,y,col,t>23 and i==1)
  if i==0:
   dy=97*s(t,9.38,10.93)*(1-s(t,16.64,18.24))
   cr=.77*band(t,7.82,8.31,8.5,9.06)+.96*band(t,9.34,11,16.17,18.1)
   actor(orange,y+dy,t,col,run=band(t,2.82,3.4,7.9,8.24),dist=orange-151,crouch=cr,lean=.38,walk=band(t,24,24.6,27.24,28)+band(t,15.26,15.64,17.4,18.1)*.8,
         hands=(P(568,y-3),P(590,y-3)),reach=band(t,16.35,16.68,17.95,18.32))
   for at,x in [(7.95,390),(9.35,509),(11,511)]:sparks(P(x,y if at<10 else y+99),t-at,col)
  else:
   land=band(t,22,22.31,26.88,27.5)
   f=(P(blue-16,y-jump-3-jump*.16),P(blue+18,y-jump-3-jump*.33)) if jump>.01 else None
   actor(blue,y-jump,t,col,walk=band(t,3,3.6,8,8.7)+land*.84,dist=blue-142,
        crouch=.24*arc(t,8.3,10.5)+prepare+jump*.009,pose_feet=f,look=8*arc(t,7,11),lean=.22+jump*.004)
   for j,land_time in enumerate((11.58,14.05,16.67,19.08,21.50)):
    sparks(P(458+j*120,y-3),t-land_time,B,n=7)
 c.restore()
 nameplates(labels=('SPEED','PRECISION'))

def gate(x,y,lift,col,armed=False):
 for u in (x-29,x+28):
  rect(u-4,y-239,9,239,0x121723);line(P(u,y-236),P(u,y-6),1,0x687385,.63)
 top=y-202-lift
 rect(x-25,max(y-231,top),50,min(201,201-max(0,y-231-top)),grad(x-25,0,x+25,0,0x505467,0x191f2c,0x383f51))
 edge=y-lift
 for n in range(7):
  v=edge-22-n*25
  if v>y-231:
   line(P(x-25,v),P(x+25,v),3,0x0d1320)
   bolt(P(x+18,v+6))
 beam(P(x-28,edge-16),56,16,0x484a57)
 for j in range(5):
  u=x-26+j*10
  poly([P(u,edge-3),P(u+5,edge-3),P(u+10,edge-13),P(u+5,edge-13)],col,.53)
 line(P(x-27,edge),P(x+27,edge),2,col,.82)
 glow(P(x,edge),60,35,col,.24)
 sign(x,y-216,col,power=float(armed))
def wheel(p,r,t,col=0x667589):
 dot(p,r,0x303a50);dot(p,r*.81,0x161e30)
 for j in range(6):
  v=unit(j*math.tau/6+t)
  line(p+v*5,p+v*(r-2),2.9,col)
 dot(p,6,0x7c8ea9);bolt(p)

def counterweight(t):
 a=key(t,0,72,4,256,7.5,268,9.1,253,12.4,267,15.9,276,20.4,267,23.7,251,28,124)
 b=key(t,0,74,4,253,8.9,253,12.2,125,15.1,123,18.4,120,21.1,252,25.2,433,28.7,480)
 strength=26*arc(t,4.38,9.12)+43*arc(t,11.81,19.45)
 strategy=156*s(t,15.06,18.19)
 backdrop(t,270,0x1e282b)
 for i,y in enumerate(Z):
  col=(A,B)[i];lift=(strength,strategy)[i]
  floor(35,y,470);flag(464,y,col,t>25.5 and i==1)
  gx=321;wx=114
  pr=P(gx-12,y-244);pl=P(wx,y-244)
  load=P(wx,y-201+lift)
  for p,q in [(pr,pl),(pl,load),(pr,P(gx-12,y-173-lift*.38))]:
   line(p,q,4,0x090d13);line(p,q,1.7,0x9097a3)
  rect(wx-35,y-236,4,235,0x3b4655);rect(wx+31,y-236,4,235,0x3b4655)
  wheel(pr,13,lift/22);wheel(pl,13,lift/22)
  box(wx-27,load.imag-25,54,50,0x535d6d)
  line(load-20-14j,load+20-14j,2,0x9ca6b7);line(load-18+15j,load+19+15j,3,0x242d3f)
  pin=P(153,y-85);angle=(.15+1.3*s(t,14.28,15.1)) if i else .13
  grip=pin+34*unit(angle-1.75)
  line(pin,pin+84j,8,0x232e3e);wheel(pin,11,angle);line(pin,grip,5,col);dot(grip,6,col)
  gate(gx,y,lift,col,i==1 and lift>143)
  if i==0:
   push=band(t,4,4.5,9.05,9.48)+band(t,11.66,12.22,19.45,20.05)
   goal=P(gx-28,y-38-lift*.82)
   actor(a,y,t,col,dist=a-72,direction=-1 if t>23.74 else 1,walk=max(band(t,0,.55,3.68,4),band(t,24,24.34,27.2,28.1)),crouch=.76*push,lean=push*.87,
        hands=(goal,goal-18j),reach=push,look=-6*push)
  else:
   facing=-1 if 9.1<t<15.4 else 1
   pointing=band(t,6.7,7.2,10,10.3)
   actor(b,y,t,col,dist=b-74,direction=facing,walk=max(band(t,0,.45,3.61,4.04),band(t,9.2,9.56,11.9,12.21),band(t,18.55,19,26.94,28.04)),
         crouch=.38*arc(t,13,15.5),look=-pointing*15,
         hands=(grip,grip+5j) if t>12 else (P(b-36,y-138),),
         reach=band(t,13.28,13.7,15.18,15.53) if t>12 else pointing)
  sparks(P(gx,y-lift),t-(9.1 if i==0 else 18.2),col)
 nameplates(labels=('STRENGTH','STRATEGY'))

def quiet(t):
 a=key(t,0,62,3.4,83,7.96,321,8.94,358,12.1,361,18.9,360,21.2,392,25.7,498)
 b=key(t,0,62,4.29,83,9.48,140,12.55,191,16.08,269,19.5,363,22.36,465,26.4,503)
 backdrop(t,270,0x1b263c)
 for i,y in enumerate(Z):
  col=(A,B)[i]
  floor(30,y,494)
  shut=band(t,8.16,8.85,20.48,23.95) if i==0 else 0
  flag(486,y,col,t>(25.8 if i==0 else 22.35))
  gate(418,y,143*(1-shut),R if shut>.2 else B,shut<.2)
  for j in range(7):
   x=113+42*j;line(P(x,y-1),P(x+16,y-1),2,0x96b4cc,.45)
  sensor=P(369,y-171)
  line(sensor,sensor+112j,3,0x383e57)
  high=arc(t,6.95,9.13)+arc(t,11.6,12.46)+arc(t,1,1.5) if i==0 else .18*arc(t,9.1,9.45)
  sign(sensor.real,sensor.imag,R if high>.35 else col,power=min(1,.18+high))
  line(P(372,y-176),P(417,y-200),2,0x495375)
  if high>.36:
   poly([sensor-8,sensor+8,P(339,y),P(75,y)],R,.09*min(high,1))
  for at in ((1.11,4.54,5.1,5.68,6.3,6.92,7.49,8.12,12.05) if i==0 else (10.2,12.28,14.1,16.08,18.1,20.12)):
   d=t-at
   if 0<d<.85:
    u=key(at,0,62,3.4,83,7.96,321,8.94,358,12.1,361) if i==0 else key(at,0,62,12.55,191,22.36,465)
    c.save();c.translate(u,y-4);c.scale(1,.31)
    ring(0j,5+d*(93 if i==0 else 44),R if high>.35 and i==0 else col,(.88 if i==0 else .37)*(1-d/.85));c.restore()
  if i==0:
   hit=band(t,11.33,11.94,12.13,12.59)
   actor(a,y,t,col,dist=a-62,run=band(t,3.4,3.89,7.84,8.91),walk=band(t,19.1,19.73,25.13,25.7),crouch=.44*arc(t,8,9.28),lean=.42*band(t,3.8,4.2,8.2,8.7),
         hands=(P(389,y-82),),reach=hit,look=6*arc(t,8.9,10.9))
   sparks(P(413,y),t-8.85,R)
  else:
   crouch=.59*band(t,3.32,4.18,21.7,23.43)
   actor(b,y,t,col,dist=b-62,walk=band(t,4.34,4.95,25.25,26.51),lean=crouch*.62,crouch=crouch,look=9*crouch)
 nameplates(labels=('RUSH','STEALTH'))
def core(P0,level):
 glow(P0,37,36,0xc6e1ff,.64*level);dot(P0,10,0x507fbc,level)
 dot(P0,8,LIGHT,level);dot(P0-3-4j,3.4,0xffffff,level)

def track(t):
 backdrop(t,270,0x222339)
 source=key(t,0,245,6.02,245,9.22,408,29,408)
 for i,y in enumerate(Z):
  col=(A,B)[i]
  floor(30,y,491)
  # The hopper can occupy either end of the same rail.
  beam(P(177,y-207),318,10)
  for x in range(180,490,22):dot(P(x,y-210),1.4,0x8ca2bb)
  box(source-32,y-197,64,43,0x37455d)
  beam(P(source-33,y-162),66,9)
  sign(source,y-176,B,power=.26+arc(t,7.5,10.3)*.49)
  middle=P(326,y-108)
  flip=s(t,21.6,23.1) if i==0 else s(t,14.2,16.0)
  ang=.195-.39*flip
  v=104*unit(ang)
  p,q=middle-v,middle+v
  line(p,q,20,0x171f30);line(p-7j,q-7j,3,0x9aabc4)
  line(p+7j,q+7j,2,col,.67)
  for k in range(9):bolt(p+k*(q-p)/8+1j)
  wheel(middle,14,ang*2)
  bar=P(210,y-54);tip=bar+36*unit(-2.2+1.92*flip)
  line(bar,bar+54j,7,0x434c5e)
  line(bar,tip,5,col);dot(tip,7,col)
  line(bar-10,middle-12j,1.7,col,.56)
  line(middle-9j,middle+26j,5,0x72899f,.8)
  receive=P(326,y-25)
  rect(298,y-48,52,31,grad(298,y,350,y,0x0e121b,0x536479,0x0e121a))
  beam(P(291,y-32),70,31,0x3e4b61)
  binposition=467 if i==0 else 467
  rect(binposition-18,y-29,36,30,0x070c14)
  line(P(binposition-20,y-29),P(binposition+20,y-29),3,R,.55)
  for n in range(2):
   on=t>(4.9 if n==0 else (26 if i==0 else 19.65))
   if n==1 and i==0:on=False
   sign(452+31*n,y-77,col,power=1 if on else 0)
  if t>(19.65 if i==1 else 99):
   glow(receive,70,80,col,.29);line(receive-26j,receive+26j,3,col,.47)
  schedule=[(2.53,4.9,245,True)]
  schedule.extend([(9.33,11.48,408,False),(23.78,26,408,True)] if i==0 else [(17.21,19.65,408,True)])
  for start,end,u,success in schedule:
   if start<=t<=end:
    step=(end-start)*.31
    point=key(t,(start,P(u,y-151)),(start+step,P(u,(p if u<300 else q).imag-12)),
               (end-.58 if success else end-.46,(middle if success else q+38)-10j),
               (end,receive-18j if success else P(binposition,y-23)))
    core(point,min(1,1.9*(end-t)))
   sparks(receive if success else P(binposition,y-21),t-end,col if success else R,n=16)
  x=key(t,0,105,2.1,154,7,157,11,169,13.95,171,16.2,171,23.2,171,27.6,225)
  push=(band(t,1.4,2,5.25,5.96)+band(t,8.9,9.4,11.18,11.89)+band(t,21.1,21.7,23.4,24.2)) if i==0 else (band(t,1.4,2,5.25,5.96)+band(t,13.8,14.2,16.08,16.65))
  actor(x,y,t,col,dist=x-100,walk=max(band(t,0,.35,1.75,2.1),band(t,25.77,26.16,27.24,27.61)),crouch=.31*push,lean=.46*push,
        hands=(tip,tip+7j),reach=push,look=-12*arc(t,6.1,10))
 nameplates(labels=('ROUTINE','ADAPTATION'))

def trust(t):
 y=612
 backdrop(t,270,0x1e2938,one=True)
 floor(19,y,502)
 # The door stays raised after its linked latch seats.
 left=band(t,2.8,3.66,6.8,7.4)+band(t,11.8,12.42,13.38,13.9)+s(t,18.21,18.9)
 right=band(t,6.9,7.4,9.26,10.1)+band(t,13.93,14.35,15.87,16.4)+s(t,18.24,18.9)
 go=s(t,18.9,21.0)
 lift=153*go+31*max(left,right)*(1-go)
 glow(P(270,y-79),161,154,0xd4e4ff,.44*go)
 rect(236,y-249,68,249,grad(236,y,304,y,0x222936,0x939bb4,0x121720))
 rect(245,y-214,50,214,grad(245,y,295,y,0x0a101b,0x2b4663,0x091121))
 rect(245,y-214,50,214,0xd5e4ff,go*.78)
 gate(270,y,lift,B if go>.8 else R,go>.95)
 line(P(239,y-223),P(301,y-223),3,0x98aac1)
 for i,val in enumerate((left,right)):
  side=2*i-1;col=(A,B)[i]
  pivot=P(270+side*126,y-73)
  angle=-math.pi/2-side*1.22*val
  tip=pivot+41*unit(angle)
  box(pivot.real-26,y-90,52,90,0x262f40)
  line(pivot+21j,pivot+61j,4,0x101722)
  wheel(pivot,13,val*2)
  line(pivot,tip,6,col);dot(tip,6,col);glow(tip,27,27,col,.39*val)
  start=pivot+87j
  for p,q in [(start,start-side*108),(start-side*108,P(270+side*18,y-235))]:
   line(p,q,4,0x262f3e)
   line(p,q,2,col,.14+.8*val)
  sign(270+side*18,y-236,col,power=val)
  x=key(t,0,58,2.7,174,17.1,176,21.2,172,26.7,258,28.6,263) if i==0 else key(t,0,482,6.9,371,17.1,367,22,367,24.98,288,28,286)
  lean=.48*val
  pause=band(t,20.93,21.42,29.0,29.98)
  approach=band(t,0,.33,2.58,2.78) if i==0 else band(t,0,.45,6.55,6.93)
  walk=max(approach,band(t,22 if i else 23.3,22.7 if i else 23.8,27.27,28.7))
  gesture=band(t,15.51,16.52,17.61,18.3)
  reach=val*(1-s(t,21.06,21.79))
  if i==1 and 15.68<t<18.14:
   reach=gesture*.7
   hands=(P(x-side*42,y-95),)
  else:hands=(tip,tip+6j)
  depth=s(t,27.32,29.9) if i==0 else s(t,24.22,27.56)
  if depth<.9997:
   c.save()
   c.translate(x,y);scale=1-.42*depth;c.scale(scale,scale);c.translate(-x,-y)
   actor(x,y-9*depth,t,col,direction=-side,dist=abs(x-(58 if i==0 else 482)),
         walk=walk,crouch=val*.47*(1-pause),lean=lean*(1-pause),hands=hands,reach=reach,light=max(.25,1-depth*.73),look=6*gesture)
   c.restore()
 for at in (7.4,10.1,13.9,21):sparks(P(270,y-lift),t-at,B if at==21 else R)
 text('RIVALRY',96,232,13,A)
 text('TRUST',446,232,13,B)
 line(P(113,238),P(162,238),1.4,A,.62);line(P(379,238),P(429,238),1.4,B,.62)

SCENES=(fast_floor,counterweight,quiet,track,trust)
def draw(ep,n):
 global c
 data=EPISODES[ep]
 t=n/FPS
 surface=C.ImageSurface(C.FORMAT_RGB24,W,H)
 c=C.Context(surface);c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
 SCENES[ep-1](t)
 mask()
 text('W I L L F O R G E',270,80,13,0x9fb2ca,.82)
 titles=['THE FAST FLOOR','THE COUNTERWEIGHT','THE QUIET LANE','SWITCH THE TRACK','TWO KEYS · ONE EXIT']
 text(titles[ep-1],270,104,20,LIGHT)
 for i in range(5):
  rect(222+i*21,897,15,2,0x667386 if i==ep-1 else 0x293342)
 text('W I L L F O R G E',270,921,9,0x8190a2,.62,False)
 rect(0,0,W,H,0x05080d,s(t,data['duration']-.29,data['duration']))
 surface.flush()
 return surface

def main():
 import subprocess
 ep=int(sys.argv[1]);mode=sys.argv[2]
 if mode=='board':
  Path('board').mkdir(exist_ok=True)
  for i,x in enumerate(EPISODES[ep]['samples']):
   draw(ep,round(x*FPS)).write_to_png(f'board/{i:02d}.png')
  return
 frames=EPISODES[ep]['duration']*FPS
 start,end=(int(i) for i in sys.argv[3:5])
 if not 0<=start<end<=frames:raise ValueError('frame range')
 command=f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -framerate {FPS} -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -threads 2 -crf 16 -g 60 -an {mode}.mp4'
 with subprocess.Popen(command.split(),stdin=subprocess.PIPE) as encoder:
  for i in range(start,end):encoder.stdin.write(draw(ep,i).get_data())
  encoder.stdin.close()
  if encoder.wait():raise RuntimeError('encoder failed')
if __name__=='__main__':main()
