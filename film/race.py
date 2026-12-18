"""Animated 2.5D pass over the Blender set. All dynamics use absolute seconds."""
import cairo as C, os, sys, random, subprocess, hashlib, json
from pathlib import Path
from math import *
from functools import lru_cache
W,H=540,960
P=complex
def vec(a):return P(cos(a),sin(a))
def xy(p):return p.real,p.imag
def sat(t):return min(1,max(t,0))
def ler(a,b,t):return a+(b-a)*t
def ramp(t,a,b):return sat((t-a)/(b-a))
def sm(t,a=0,b=1):
 q=ramp(t,a,b);return q*q*(3-2*q)
def arc(t,a,b):return sin(pi*ramp(t,a,b))
def keys(t,*seq):
 for (ta,a),(tb,b) in zip(seq,seq[1:]):
  if t<tb:return ler(a,b,sm(t,ta,tb))
 return seq[-1][1]
@lru_cache(None)
def color(h):return ((h>>16)/255,(h>>8&255)/255,(h&255)/255)
def ink(h,a=1):
 if type(h)==int:c.set_source_rgba(*color(h),a)
 else:c.set_source(h)
def grad(x,y,X,Y,*cols):
 q=C.LinearGradient(x,y,X,Y)
 for i,h in enumerate(cols):q.add_color_stop_rgb(i/(len(cols)-1),*color(h))
 return q
def rect(x,y,w,h,k,a=1):
 ink(k,a);c.rectangle(x,y,w,h);c.fill()
def poly(pts,k,a=1):
 ink(k,a);c.move_to(*xy(pts[0]))
 for p in pts[1:]:c.line_to(*xy(p))
 c.close_path();c.fill()
def plate(x,y,w,h,k,r=4):
 r=min(w/2,h/2,r)
 poly([P(x+r,y),P(x+w-r,y),P(x+w,y+r),P(x+w,y+h-r),P(x+w-r,y+h),P(x+r,y+h),P(x,y+h-r),P(x,y+r)],k)
def line(p,q,w,h,a=1):
 ink(h,a);c.set_line_width(w);c.move_to(*xy(p));c.line_to(*xy(q));c.stroke()
def curve(p,b,d,e,w,h,a=1):
 ink(h,a);c.set_line_width(w);c.move_to(*xy(p));c.curve_to(*xy(b),*xy(d),*xy(e));c.stroke()
def dot(p,r,h,a=1,w=0):
 ink(h,a);c.arc(*xy(p),r,0,tau)
 if w:c.set_line_width(w);c.stroke()
 else:c.fill()
def glow(p,r,h,a=.4,ratio=1):
 c.save();c.translate(*xy(p));c.scale(1,ratio);q=C.RadialGradient(0,0,0,0,0,r)
 for t,f in [(0,1),(.21,.58),(.57,.14),(1,0)]:q.add_color_stop_rgba(t,*color(h),a*f)
 rect(-r,-r,r*2,r*2,q);c.restore()
def beam(p,q,k=0xffc34b,w=2):
 for i,a in [(8,.043),(4,.11),(2,.24),(1,1)]:line(p,q,w*i,k,a)
 line(p,q,w*.52,0xfffbe1,.8)
def spr(s,p,scale=.5,angle=0,alpha=1,anchor=None):
 c.save();c.translate(*xy(p));c.rotate(angle);c.scale(scale,scale)
 x,y=anchor or (s.get_width()/2,s.get_height()/2)
 c.set_source_surface(s,-x,-y);c.get_source().set_filter(C.FILTER_BILINEAR);c.paint_with_alpha(sat(alpha));c.restore()
def assets():
 global atlas,tower,case,skid,head,wheel,jet,ends
 tower=C.ImageSurface.create_from_png('out/tower.png');atlas=C.ImageSurface.create_from_png('out/atlas.png')
 def crop(x,y,w,h):
  s=C.ImageSurface(C.FORMAT_ARGB32,w,h);a=C.Context(s);a.set_source_surface(atlas,-x,-y);a.paint();return s
 case=crop(365,559,110,101);skid=crop(448,698,300,96);head=crop(632,1051,56,56)
 wheel=crop(442,1263,196,196);jet=crop(616,405,139,169)
 ends=[[crop(k,yy,212,399)for k in [0,868]] for yy in [742,1334]]
def hub(p,r=10):
 for f,h in [(1.1,0x070c14),(1,0x637189),(.85,0x212d45),(.62,0x11192a),(.36,0xf8af3b)]:dot(p,r*f,h)
def label(p,m=False,a=1,dx=0):
 if stage==4:
  a*=1-sm(abs((p.real-CX)*ZOOM),172,257)
  a*=1-sm(abs((p.imag-CY-480)*ZOOM),324,421)
 if m:a*=sm((p.imag-CY-523)*ZOOM+480,66,113)
 if a<=0:return
 name='MONEY' if m else 'HARD WORK'
 x,y=xy(p)
 x=min(260-(55 if m else 85),max(-260+(55 if m else 85),(x+dx-CX)*ZOOM))+270
 lift=43
 if not m and stage==1:lift=80
 if not m and stage==0:lift+=16*arc(T,.72,3.64)
 if not m and stage==4:lift=ler(43,32,sm(T,59,60.8))
 y=max(72,min(815,(y-CY-lift-480)*ZOOM+480))
 labels.append((name,x,y,a))
def txt(name,x,y,a=1,size=20,space=2,shade=True):
 c.select_font_face('Open Sans',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD);c.set_font_size(size)
 widths=[c.text_extents(ch)[4]+space for ch in name];x-=(sum(widths)-space)/2
 for ch,w in zip(name,widths):
  c.move_to(x,y+size*.36);c.text_path(ch);x+=w
 if shade:ink(0x010612,a*.82);c.set_line_width(3.5);c.stroke_preserve()
 ink(0xf9fbff,a);c.fill()
gold=0xffb436;ice=0x41c4ff;red=0xff482d
def spark(p,t,n=19,seed=0,h=gold,amount=110):
 if not 0<=t<.87:return
 rnd=random.Random(seed)
 glow(p,87,h,.65*max(0,1-t*4))
 for i in range(n):
  v=vec(rnd.uniform(-pi,pi))*amount*rnd.uniform(.3,1.65)-58j
  a=sat(1-t/rnd.uniform(.26,.85))
  if a:
   q=p+v*t+244j*t*t;line(q,q-(v+488j*t)*.043,rnd.uniform(.7,2.5),h,a);dot(q,1,0xfffbe5,a)
def bill(p,ang,a=1):
 c.save();c.translate(*xy(p));c.rotate(ang)
 rect(-10,-5,20,10,0xd0ffa6,a);rect(-9,-4,18,8,0x399965,a);dot(0j,3,0xcfef97,a);c.restore()
def pay(p,t,count=5):
 for j in range(count):
  q=(t-.065*j)/.56
  if 0<=q<=1:bill(p+P(88*q,-49*sin(pi*q)+21*q+j*2),q*4+j*.64,1-sm(q,.69,1))
def floor(x,X,y,m=0):
 if X<CX-330 or x>CX+330 or X<=x:return
 k=gold if m else ice
 plate(x,y-6,X-x,52,grad(0,y,0,y+58,0x414963,0x1b2335,0x0b101a),7)
 rect(x+2,y-6,X-x-4,12,grad(0,y-6,0,y+6,0x2b354b,0x55617a,0x364057))
 for z in range(0,int(X-x),37):line(P(x+z,y-6),P(x+z-2,y+6),1,0x131b2b)
 rect(x+2,y+9,X-x-4,8,0x090f1d);beam(P(x+7,y+13),P(X-7,y+13),k)
 for z in range(20,int(X-x)-5,48):dot(P(x+z,y+32),2,0x64718b)
def bank(x,y,side,m):
 floor(x-400 if side<0 else x+18,x-18 if side<0 else x+400,y,m)
 spr(ends[1-m][int(side>0)],P(x,y),.5,anchor=(189 if side<0 else 23,32 if m else 33))
 glow(P(x+side*44,y+13),42,gold if m else ice,.23,.52)
def platform(x,y):
 spr(skid,P(x,y),.5,anchor=(150,19));glow(P(x,y+18),88,gold,.31,.29)
def shadow(p,w=39,a=.68):glow(p,w,0x020514,a,.12)
def background():
 c.set_source_rgb(.025,.047,.085);c.paint()
 c.save();c.translate(0,0)
 sf=.68;dx=(CX+stage*362)*.39;dy=CY*.52
 c.translate(270-dx,480-dy);c.scale(sf,sf)
 q=C.SurfacePattern(tower);q.set_extend(C.EXTEND_REFLECT);q.set_matrix(C.Matrix(x0=432,y0=768));c.set_source(q);c.paint();c.restore()
 glow(P(281,442),353,0x577caa,.14,1.74)
 for i in range(98):
  p=P((i*137.74-dx*1.37-T*(2+i%6))%550-5,(i*i*5.732-dy*1.19-T*(4+i%12))%964-3)
  dot(p,.46+i%3*.25,0xd0e5ff,.26+.16*sin(i+T*3))
def joint(a,b,L,sign):
 v=b-a;return (a+b)*.5+v*1j*sign*sqrt(max(0,L*L-abs(v)**2*.25))/max(.00001,abs(v))
def rod(a,b,width,far=False):
 v=b-a;n=1j*v*width*.53/max(.01,abs(v));g=grad(*xy(a-n),*xy(a+n),*([0x869dbd,0xd1dcf5,0x9caccd] if far else [0xc6dbff,0xffffff,0xf9feff]))
 line(a,b,width+1.9,0x17233b,.61);line(a,b,width,g)
def scarf(p,tilt):
 c.save();c.translate(*xy(p));c.rotate(tilt)
 for i in (1,0):
  pts=[]
  for j in range(17):
   f=j/16
   u=P(-10-(44+11*i)*f,-1+(i*11-4)*f+(3+f*3)*sin(7*f-T*12+i*2)*f)
   pts.append((u,(3.2-1.95*f)*1j))
  poly([p+w for p,w in pts]+[p-w for p,w in pts[::-1]],0x226eff if i else 0x084deb)
 dot(-11+0j,3.8,0x257aff);c.restore()
def body(hip,should,feet,hands,m=False,bag=False,off=0,tilt=0,bends=(-1,1),slant=(0,0),nam=1,dx=0,elbows=None,knees=None,bow=None,cover=0):
 headpos=should+(P(3+off,-19+abs(off)*.28) if bow is None else down(bow,19))
 if not m:
  energy=sm(T,27.5,30.07)*(1-sm(T,56.83,58.79))
  glow(should,76+28*energy,0x007fff,.19+.39*energy,1.27)
  glow(headpos,38,0x41cfff,.27+.27*energy)
  if energy:
   for a,b in [(should,headpos),(hip,should)]+[(p,q) for i in range(2) for p,q in [(hip,joint(hip,feet[i],34,-1)),(joint(hip,feet[i],34,-1),feet[i]),(should,joint(should,hands[i],27,bends[i])),(joint(should,hands[i],27,bends[i]),hands[i])]]:
    line(a,b,15,0x008fff,.13*energy);line(a,b,9.3,0x60faff,.58*energy)
  scarf(headpos,tilt-.12)
 glow(headpos,35,0xbcd3ff,.24)
 for i in [1,0]:
  f=feet[i];w=hands[i];k=joint(hip,f,34,-1) if knees is None else knees[i]
  b=joint(should,w,27,bends[i]) if elbows is None else elbows[i]
  rod(hip,k,7,i);rod(k,f,6.6,i);rod(f,f+10*vec(slant[i]),5.4,i)
  if i==0:
   rod(should,headpos,5);rod(hip,should,10)
  rod(should,b,6.7,i);rod(b,w,6.1,i);dot(w,4.05,0xc4d4f0 if i else 0xffffff)
 spr(head,headpos,.48)
 if not m:
  c.save();c.translate(*xy(headpos));c.rotate(tilt-.12);curve(-11.4-1.1j,-4+1.4j,6+1j,11.4-.65j,4.65,0x135cf8);c.restore()
 if cover:
  for i in [1,0]:
   line(elbows[i],hands[i],6,0xc4d4f0 if i else 0xffffff,cover)
   dot(hands[i],4.7,0xd7e3fc if i else 0xffffff,cover)
 if bag:spr(case,hands[0]-2j,.5,.046*sin(T*7),anchor=(55,22))
 label(headpos,m,nam,dx)
def idle(x,y,t,flight=0,reach=0,walk=None):
 hip=P(x,y-67-.65*sin(t*4));sh=hip+P(1,-37)
 feet=[P(x-12,y-3),P(x+10,y-3)]
 if walk!=None:
  hip,sh,feet,_,_=gait(x,y,41,origin=-109)
 hands=[sh+P(-11+3*sin(3*t),51),sh+P(30+reach*21,8+3*sin(t*4)-reach*12)]
 if flight:
  feet=[ler(feet[0],hip+flex(-2+9*sin(4*t),-48+6*sin(4*t-1)),flight),ler(feet[1],hip+flex(42-11*sin(4*t),-29-8*sin(4*t-1)),flight)]
 if not flight:shadow(P(x,y+1))
 body(hip,sh,feet,hands,True,True,bends=(1,1),slant=(.98*flight,.47*flight))
 p=hands[1]-6j
 c.save();c.translate(*xy(p));c.rotate(-.31+reach*.5);rect(-4.5,-8,10,16,0x030912);rect(-3.5,-6,8,12,gold);c.restore()
 return hands[1]
# Pose controls. Angles measure forward swing from the downward vertical.
def down(deg,n):
 a=radians(deg);return P(n*sin(a),n*cos(a))
def flex(thigh,shin):
 return down(thigh,34)+down(shin,34)
def swing(a,b):
 return down(a,27)+down(b,27)
def bez(a,b,c,d,t):
 u=1-t
 return u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d
def stride_arm(sh,phase):
 # The elbow leads and the hand follows a smaller arc towards the chest.
 a=-13-50*cos(pi*phase)
 return sh+swing(a,a+74+12*sin(pi*phase-.55))
def gait(x,y,stride=72,h=0,origin=0):
 phase=((x-origin)/stride)%2
 z=phase%1;walk=sm(68-stride,5,27)
 load=(cos(tau*(z-.205))+1)*.5
 rise=ler(5.2,3,walk)*(1-load)
 hip=P(x,y-59-rise-h-walk*2)
 sh=hip+down(163+13*walk+2*sin(phase*tau),37)
 feet=[];sl=[];hands=[]
 contact=ler(.665,1.02,walk)
 lead=contact*stride*.49
 for i in [0,1]:
  u=(phase+i)%2
  if u<contact:
   angle=ler(.40,.35,walk)*sm(u/contact,.7,1)
   pt=P(lead-u*stride,-3-10*sin(angle))
  else:
   v=(u-contact)/(2-contact)
   # Toe leaves the ground, heel folds behind, knee drives and shin opens.
   A=P(lead-contact*stride,-3-10*sin(ler(.40,.35,walk)))
   B=P(lead,-3)
   # Keep the heel close to the ground. Match velocity at toe off,
   # at the passing pose, and on contact with the next support.
   running=bez(A,A-21-17j,-5-30j,17-17j,v/.66) if v<.66 else bez(17-17j,28.33-10.303j,B+10.9,B,(v-.66)/.34)
   walking=bez(A,A-9-16j,B+9-8j,B,v)
   pt=ler(running,walking,walk)
   angle=ler(ler(.40,.35,walk),0,sm(v,.26,.9))+(.53-.34*walk)*sin(pi*v)**2
  feet.append(P(x,y-h)+pt);sl.append(angle)
  hands.append(ler(stride_arm(sh,u-.08),sh+swing(-6-21*cos(pi*u),17-22*cos(pi*u-.26)),walk))
 return hip,sh,feet,hands,sl
def run(x,y,stride=72,h=0,nam=1,origin=0,**kw):
 pose=gait(x,y,stride,h,origin)
 shadow(P(x,y+1),43,.64*max(0,1-h/66))
 drawpose(pose,off=3,bends=(1,1),tilt=.09,nam=nam,**kw)
def blendpose(a,b,k):
 return tuple([ler(x,y,k) for x,y in zip(p,q)] if type(p)==list else ler(p,q,k) for p,q in zip(a,b))
def drawpose(p,**kw):
 kw.setdefault('bends',(1,1))
 body(*p[:4],slant=p[4],**kw)
def airpose(a,b,q,height):
 # Center of mass follows a projectile, shoulders and feet keep their offsets.
 p=blendpose(a,b,sm(q))
 root=ler(a[0],b[0],q)-4j*q*(1-q)*height
 return root,root+p[1]-p[0],[root+v-p[0] for v in p[2]],[root+v-p[0] for v in p[3]],p[4]
def launch(a,b,q,height):
 p=airpose(a,b,q,height)
 r=sin(pi*q)**2
 hip,sh,ft,ha,sl=p
 return hip,sh,[ler(ft[0],hip+flex(56,-11),r),ler(ft[1],hip+flex(-3,-60),r)],ha,[ler(sl[0],.45,r),ler(sl[1],1.23,r)]
def wire(p,q,w=4):
 line(p,q,w+1.85,0x121828);line(p,q,w,0x7486a5);line(p-.6,q-.6,w*.53,0xddedff)
def blade(p,r,ang):
 glow(p,1.85*r,0xff2609,.4)
 c.save();c.translate(*xy(p));c.rotate(ang)
 for j in range(20):
  a=j*pi/10
  poly([.74*r*vec(a),r*vec(a+.24),.82*r*vec(a+.26),.76*r*vec(a+.34)],0xabb8c9)
  line(.8*r*vec(a),r*vec(a+.24),1.6,0xff6632)
 dot(0j,.81*r,0x101727)
 dot(0j,.765*r,0xff4820,1,2)
 spr(wheel,0j,r*.0075)
 for i in range(6):dot(vec(i*pi/3)*r*.53,2.5,0xff7116)
 hub(0j,9);c.restore()
def trench(t,y):
 for i in range(-2,3):
  p=P(i*78,y+4*cos(t*4+i))
  blade(p,42,t*(5.42+i*.21))
  if i!=2:spark(p+38-9j,(t*.87+i*.34)%1,9,i,0xff6320,62)
def scene1(t):
 trench(t,807)
 for i in [-1,1]:
  bank(221*i,380,i,1);bank(186*i,688,i,0)
 # launch and accelerating rail
 end=-217+435*sm(t,.22,1.29)
 if end>-216:
  rect(-221,370,end+221,18,0x131b2b)
  for i in range(-220,int(end),15):rect(i,370,7,16,0x94642d)
  for y in [371,382]:beam(P(-225,y),P(end,y),gold,2.75)
  glow(P(end,377),46,gold,.85)
  if t<1.3:spark(P(end,377),.06+(t%.10),12,int(t*9))
 x=keys(t,(0,-232),(1.02,-164),(3.93,200),(5.55,314))
 y=380-33*sm(t,.18,.87)+33*sm(t,3.94,5.3)-1.65*sin(6*t)
 platform(x,y)
 idle(x,y,t,reach=arc(t,0,.67))
 pay(P(-196,258),t-.028)
 for j in range(5):
  if 1.04<t<4.28:line(P(x-70-j*9,y+14+j%3*5),P(x-79-j*10,y+14+j%3*5),1.3,gold,.8-.15*j)
 a,b=.98,3.25
 pivot=P(0,390)
 def hold(f):
  # Pendulum; release before the apex so momentum carries into the landing.
  th=-.766*cos((f-.91)*1.215)
  if f<a:th=-.766*cos((a-.91)*1.215)+.36*(1-cos((a-f)*1.85))
  if f>b:th=.766*cos((f-b-.143)*1.78)
  return pivot+P(205*sin(th),205*cos(th))
 g=hold(t);v=(g-hold(t-.01))*35
 wire(pivot,g,4.5);hub(pivot,12);line(pivot+(g-pivot)*.08,pivot+(g-pivot)*.135,6,gold)
 tail=g+P(-19-v.real*1.23+18*sin(4*t),164-abs(v.real)*.37)
 curve(g,g+P(-v.real*.24,69),tail+P(42,-28),tail,4,0xa4b2c8);dot(tail,4,gold)
 def pose(f):
  grip=hold(f);q=ramp(f,a,b)
  th=keys(q,(0,-41),(.46,-19),(.83,16),(1,26))
  sh=grip+down(th,53.6)
  hip=sh+down(-22+48*sm(q,.28,.9),37)
  drive=sm(q,.22,.81)
  legs=[hip+flex(44+34*drive,-28+33*drive),hip+flex(-11+44*drive,-54+17*drive)]
  free=sh+swing(-63+92*sm(q,.38,1),-26+123*sm(q,.28,1))
  return hip,sh,legs,[grip,free],[.53-.26*drive,1.14-.42*drive]
 if t<.55:run(-310+200*t,688,origin=-221)
 elif t<a:
  q=ramp(t,.55,a)
  drawpose(launch(gait(-200,688,origin=-221),pose(a),q,30),dx=-33*sm(q))
 elif t<b:
  p=pose(t)
  drawpose(p,dx=-42+76*sm(t,2.19,3.1),bends=(cos(pi*ramp(t,1.85,2.77)),1))
 elif t<3.85:
  q=ramp(t,b,3.85)
  p=launch(pose(b),gait(206,688,origin=206),q,29)
  drawpose(p,dx=34*(1-q),bends=(-1+2*sm(q,.12,.48),1))
 else:
  x=206+103*(t-3.85)
  run(x,688,h=-5*arc(t,3.85,4.1),origin=206)
 spark(P(210,687),t-3.86,13,9,ice,78)
def scene2(t):
 trench(t,774)
 for i in [-1,1]:
  bank(229*i,363,i,1);bank(228*i,690,i,0)
 x=-272+569*(.35*ramp(t,0,6)+.65*sm(t,-.15,5.85))
 for y in [136,147]:beam(P(-555,y),P(555,y),gold,2.55)
 plate(x-38,134,76,26,0x9d6224);hub(P(x-21,141));hub(P(x+21,141))
 y=355+4*sin(4*t)
 for dx in [-36,36]:wire(P(x+dx,154),P(x+dx,y),2.1)
 platform(x,y);idle(x,y,t)
 for k in range(4):line(P(x-50-k*7,144+5*(k%3)),P(x-61-k*7,144+5*(k%3)),1.4,0xffb550)
 rect(-246,401,496,11,0x202d45);rect(-246,401,496,2,0x617491)
 for k in [-1,1]:line(P(229*k,362),P(175*k,407),8,0x293549)
 def grip(i,t):
  x0=-168+84*i
  ang=.073*sin((t-.59-i*.89)*3.53-1.57)
  return P(x0+106*sin(ang),407+106*cos(ang)+2*cos(i*pi)+12)
 for i in range(5):
  o=P(-168+84*i,406);p=grip(i,t);q=p-12j
  if i==1 and t>2.48:
   age=t-2.48;wire(o,o+P(4*sin(age*8),22));spark(o+22j,age,27,7)
   q+=P(-65*age,480*age*age)
   wire(q-12j,q-P(42*sin(age*8),66))
  else:wire(o,q-11j)
  hub(o,8);dot(q,12,0x101930,1,5.4);dot(q,12,gold,1,3.2);glow(q,24,gold,.13)
 def traverse(t):
  # Only release a ring once the other hand has taken the load.
  p=max(0,(t-.59)/.89);i=min(4,int(p));q=p-i
  if i==4:q=ramp(t,4.15,4.74)
  a=grip(i,t);prev=grip(i-1,t) if i else a-76
  b=grip(i+1,t) if i<4 else a+76
  if i==2 and t>2.48:
   prev=grip(1,2.48)+P(-65*(t-2.48),480*(t-2.48)**2)
  rad=53.8
  def half(k):
   return (k+a)/2+1j*sqrt(max(1,rad**2-abs(k-a)**2*.25))
  start=half(grip(i-1,t) if i else a-76)
  end=half(b)
  th0=atan2((start-a).real,(start-a).imag)
  th1=atan2((end-a).real,(end-a).imag)
  th=ler(th0,th1,.75*q+.25*sm(q))
  dip=arc(t,2.48,3.12)
  sh=a+P(sin(th),cos(th))*(rad-2.1*sin(pi*q)**2)
  hip=sh+down(-13*cos(pi*(p-.09))-6*dip,37)
  # The free arm draws a lower arc through release, recovery and catch.
  if i==0:prev=sh+swing(-68,-27)
  if i==4:b=sh+swing(32,95)
  r=ramp(q,.055,.965)
  if i==2:r=ramp(q,.14,.975)
  low=sh+swing(-33,43)
  if r<.48:
   z=r/.48
   free=bez(prev,sh-58+4j,sh-36+43j,low,z)
  else:
   z=(r-.48)/.52
   free=bez(low,sh+29+38j,sh+54+11j,b,z)
  narrow=sh+(free-sh)*min(1,53.9/max(.01,abs(free-sh)))
  hands=[a,narrow];elbows=[joint(sh,a,27,cos(q*pi)),joint(sh,narrow,27,-1+2*sm(r,.08,.21))]
  if i%2:hands.reverse();elbows.reverse()
  # Knees travel with the pendulum. They do not pedal as on the ground.
  drive=sin(t*3.53-1.68)
  feet=[hip+flex(43+17*drive+9*dip,-21+13*drive),hip+flex(16+14*drive,-44+11*drive)]
  return (hip,sh,feet,hands,[.32+.19*drive,.98+.16*drive]),elbows
 if t<.59:
  q=t/.59
  p=launch(gait(-271,690,origin=-293),traverse(.59)[0],q,26)
  drawpose(p,dx=-12,bends=(1,1-2*sm(q,.78,1)))
 elif t<4.74:
  p,el=traverse(t)
  drawpose(p,dx=10*sin(t*4),elbows=el)
 elif t<5.39:
  q=(t-4.74)/.65
  p=launch(traverse(4.74)[0],gait(248,690,origin=248),q,32)
  drawpose(p,bends=(-1+2*sm(q,.09,.48),1))
 else:run(248+114*(t-5.39),690,h=-6*arc(t,5.39,5.63),origin=248)
 spark(P(248,689),t-5.39,12,8,ice)
# Two-stage pneumatic presses and a telescoping dose cartridge.
def crash(p,u,seed=1):
 if not 0<=u<.72:return
 x,y=xy(p)
 glow(p,178,0xff8d27,.95*(1-sm(u,0,.25)),.41)
 rnd=random.Random(seed)
 for side in (-1,1):
  spark(p+side*19,u,28,seed+side,0xffb02f,178)
  for i in range(18):
   v=P(side*rnd.uniform(48,338),-rnd.uniform(65,230))
   q=p+side*20+v*u+380j*u*u
   if q.imag<y:line(q,q-.042*(v+760j*u),rnd.uniform(1,2.5),0xffedac,1-sm(u,.08,.47))
  for i in range(12):
   q=p+side*(22+u*rnd.uniform(52,218))-1j*(7+u*rnd.uniform(5,85))
   glow(q,(10+u*58)*rnd.uniform(.7,1.3),0xc1cede,.28*(1-sm(u,.05,.69)),.52)
  line(p+side*27,p+side*(30+180*sm(u,0,.28)),2,0xffefe3,1-sm(u,0,.28))
def piston(x,y,gap,w=74):
 yy=y-gap
 for s in (-1,1):
  xx=x+s*w*.28
  rect(xx-7,y-277,14,yy-y+243,grad(xx-7,0,xx+7,0,0x273249,0xb7c7d4,0x24354e))
  line(P(xx,y-271),P(xx,y-226),20,0x202a40)
  line(P(xx,y-262),P(xx,y-228),4,0x637591)
 plate(x-w*.61,y-289,w*1.22,30,0x131b2c)
 for j in (-1,1):hub(P(x+j*w*.42,y-274),9)
 plate(x-w/2,yy-49,w,48,grad(0,yy-49,0,yy,0x65768a,0x29364b,0x121a2f),5)
 rect(x-w/2+2,yy-30,w-4,16,0x090f18)
 for k in range(int(w/14)-1):
  v=P(x-w/2+4+14*k,yy-15)
  poly([v,v+7,v+15-14j,v+8-14j],0xffae30)
 beam(P(x-w/2+4,yy-6),P(x+w/2-4,yy-6),red,3)
 for j in (-1,1):dot(P(x+j*(w/2-8),yy-39),2,0xbfccda)
def chase_x(t):
 return -175*(1-sm(t,-.48,1.68))+222*(max(0,t-7.35)-.32*sm(t,7.35,7.99)) if t<7.35 else (222*(t-7.35)**2/1.28 if t<7.99 else 222*(t-7.67))
def injector(sh,t):
 # Hinged service arm swings the cartridge into the upper arm.
 k=sm(t,2.32,4.29)*(1-sm(t,6.86,7.53))
 push=sm(t,4.92,6.74)
 tip=sh-1+6j-P(82,39)*(1-k)
 angle=-.11+.39*(1-k)
 a=tip-44*vec(angle)
 b=-157+680j
 elbow=joint(b,a,81,1)
 for p,q in [(b,elbow),(elbow,a)]:
  line(p,q,13,0x0a1427);line(p,q,9,0x485970);line(p,q,4,0x223045)
 for p in (b,elbow,a):hub(p,9)
 c.save();c.translate(*xy(tip));c.rotate(angle)
 line(-15+0j,0j,1.38,0xe2f8ff)
 plate(-21,-3,9,6,0x91accc,1)
 plate(-53,-7,34,14,0xd6f7ff,2)
 rect(-52,-5,32,10,0x081831)
 rect(-51+29*push,-5,30-29*push,10,0x00d3ff)
 beam(P(-50+29*push,0),-21+0j,0x00cfff,2)
 for j in range(7):rect(-24-4*j,-6,.7,2+j%2,0x203353)
 rect(-56,-10,4,20,0x6c849f);rect(-76+29*push,-2,25,4,0xaabfdd)
 rect(-51+29*push,-5,3,10,0x607390);plate(-79+29*push,-8,4,16,0xff573a,1)
 c.restore()
 if k>.93:glow(tip,17,ice,.4+.48*sin(t*17)**2)
def pulse(p,t):
 for u in (t-4.31,t-5.51,t-6.75,t-7.5):
  if 0<=u<.75:
   k=1-sm(u,0,.75)
   dot(p,5+u*(91 if t<6.75 else 420),0x67ecff,k*.91,1+2*k)
   glow(p,122,ice,.79*k)
 if 6.75<=t<7.8:
  r=random.Random(67)
  for j in range(44):
   v=vec(j*tau/44)
   a=(t-6.75)*r.uniform(97,389)
   line(p+v*a,p+v*(a*1.4+8),1.2,0xd5fdff,1-sm(t,6.75,7.69))
def boost(t):
 x=chase_x(t);y=694
 # Upper lane. Money rides an automatic express rail.
 z=x+104+53*sin(t*.69)-110*sm(t,16,21)
 floor(int(x//48)*48-480,int(x//48)*48+528,370,1)
 for i in range(int(x//240)-2,int(x//240)+3):
  for j in range(3):
   a=P(i*240+j*13,399)
   line(a-6j,a+6,2.4,gold);line(a+6j,a+6,2.4,gold)
 platform(z,342);idle(z,342,t)
 for j in range(5):
  v=P(z-72,342+j*3)
  line(v,v-30-26*sin(j*71+t*15),1,gold,.58)
 A=chase_x(13.44);B=chase_x(14.48)
 floor(int(x//48)*48-480,min(A,int(x//48)*48+528),y)
 floor(max(B,int(x//48)*48-480),int(x//48)*48+528,y)
 if abs(x-A)<560:
  for a in (A,B):
   rect(a-5,y+3,10,234,0x1c2940);beam(P(a,y+9),P(a,y+161),red)
  for i in range(3):
   v=P(A+46+i*69,722)
   blade(v,39,-t*5.5);glow(v,51,red,.42)
 for at in [9.55,11.09,12.65,17.28,21.93]:
  xx=chase_x(at)-77
  if abs(x-xx)>480:continue
  u=t-at
  gap=187*(1-ramp(u,-.19,0)**2)+8*arc(u,0,.13)
  piston(xx,y,gap)
  if -.79<u<0:
   glow(P(xx,y-6),65,red,.68+.24*sin(u*32),.32)
   beam(P(xx-31,y-7),P(xx+31,y-7),red,2.2)
  crash(P(xx,y-5),u,int(at*9))
 xx=chase_x(16.12)
 if abs(xx-x)<460:
  piston(xx,y,70+117*(1-sm(t,15.28,15.66)),88)
  spark(P(xx-41,y-71),t-15.66,16)
 for at in (18.58,20.42):
  xx=chase_x(at)
  if abs(xx-x)<460:
   blade(P(xx,y-8),52,-t*6)
   glow(P(xx,y-15),65,red,.49)
   spark(P(xx-48,y-8),t-at+.21,12)
 if t<8:
  plate(-178,661,40,33,0x232f47)
  beam(-173+667j,-144+667j,ice)
  hip=P(-9,y-34+2*sin(5*t))
  sh=hip+down(127+37*sm(t,2.1,4.1)+15*sm(t,5.6,6.85)-43*sm(t,6.86,7.39),37)
  knee=(hip,sh,[P(35,y-4),P(-56,y-10)],[sh+swing(2,63),P(42,y-6)],[.02,.74])
  knee[3][1]=ler(knee[3][1],sh+swing(23,77),sm(t,1.95,3.05)*(1-sm(t,6.84,7.35)))
  p=blendpose(gait(x,y),knee,sm(t,.79,1.69)*(1-sm(t,7.28,7.99)))
  if 1.35<t<7.97:
   c.push_group()
   injector(sh,t);c.pop_group_to_source();c.paint_with_alpha(sm(t,1.35,2)*(1-sm(t,7.25,7.97)))
   glow(sh,96,ice,.52*sm(t,4.25,6.8))
  shadow(P(x,y),56)
  drawpose(p,off=12*sm(t,1.1,1.75)*(1-sm(t,5.6,6.78)),tilt=.28*(1-sm(t,2.35,4.5)),nam=1-sm(t,1.8,2.78)+sm(t,7.48,8))
  if 1.7<t<7.55:
   f=sm(t,4.33,6.75)
   line(sh,ler(sh,hip,f),2.7,0x13d9ff,f)
   glow(sh-1+5j,16,0x4feeff,f)
   pulse(sh,t)
  if t>7.35:spark(-33+686j,t-7.39,25,8,ice)
  return
 h=0
 p=gait(x,y)
 for a,b,high in [(13.32,14.6,151),(18.05,19.11,117),(19.89,20.95,117)]:
  if a<=t<=b:
   q=ramp(t,a,b)
   h=high*4*q*(1-q)
   p=launch(gait(chase_x(a),y),gait(chase_x(b),y),q,high)
  spark(P(chase_x(b),y-6),t-b,18,5,ice)
 slide=sm(t,15.22,15.74)*(1-sm(t,16.61,17.02))
 if slide:
  hip=P(x,y-15);sh=hip-33-15j
  p=blendpose(p,(hip,sh,[hip+64+10j,hip+61+7j],[sh-34+26j,sh+43-4j],[.1,.25]),slide)
  if slide>.92:spark(hip-23+9j,.055+t%.09,14,int(t*20))
 if not A<x<B:shadow(P(x,y),44,.65*max(0,1-h/80))
 sh=p[1]
 glow(sh,102,0x1a94ff,.38)
 for i in range(11):
  k=(t*2.75+i*.127)%1
  v=sh-25-k*224+1j*(i*9-31+4*sin(t*13+i))
  line(v,v-43,1.5,ice,.55*(1-k))
 drawpose(p,off=4,tilt=.1,dx=-80*slide,nam=1-.9*slide)

def gate(x,y,gap,m):
 col=gold if m else ice
 for dx in [-25,25]:
  rect(x+dx-4,y-213,9,210,0x111827);line(P(x+dx,y-211),P(x+dx,y),1.3,col,.6)
 yy=y-gap
 plate(x-23,yy-150,46,150,grad(x-23,0,x+23,0,0x44536e,0x192337,0x374561),5)
 for j in range(5):plate(x-18,yy-32-j*28,36,25,grad(0,yy-32-j*28,0,yy-7-j*28,0x42506a,0x1a2134))
 beam(P(x-17,yy-5),P(x+17,yy-5),gold if gap>70 or m else red,3)
 plate(x-37,y-224,74,31,0x11192c,7)
 for dx in [-31,31]:dot(P(x+dx,y-208),2.5,0x697890)
 hub(P(x,y-213),13)
def scene3(t):
 y=698
 floor(-520,540,364,1);floor(-530,541,y)
 gap=172*sm(t,.72,1.42)*(1-sm(t,4.29,4.76))
 gate(49,364,gap,1)
 crash(49+360j,t-4.76,33)
 plate(-57,303,32,61,0x172034);beam(P(-52,312),P(-30,312))
 txt('$',-41,333,1,17,0)
 x=keys(t,(0,-222),(.83,-108),(1.16,-101),(5.91,312))
 idle(x,364,t,reach=arc(t,.38,1.2),walk=sin(x/13))
 pay(-68+251j,t-.44,4);spark(P(-42,308),t-.84,13)
 h=keys(t,(0,0),(1.13,0),(1.8,33),(2.07,20),(2.67,65),(2.93,55),(3.51,108),(4.04,106),(4.53,83),(4.79,0),(4.87,6),(4.95,0))
 gate(49,y,h,0)
 crash(49+694j,t-4.79,53)
 grip=keys(t,(0,592),(1.1,592),(1.8,627),(2.07,592),(2.67,625),(2.93,592),(3.51,632),(3.72,632),(4.4,536))
 wire(P(-33,grip),P(-33,y-215));curve(P(-33,y-215),P(-28,y-241),P(44,y-241),P(49,y-215),4,0xa4b4ce)
 hub(P(-33,y-215),10);dot(P(-33,grip),5,gold)
 for time in [1.79,2.69,3.48,4.78]:spark(P(48,y-h-4),t-time,15,2)
 def pull(t):
  f=(min(632,max(grip,592))-592)/40
  hip=P(-73-7*f,y-57+9*f);sh=hip+down(160+33*f,37)
  return hip,sh,[-105+695j,-49+695j],[P(-33,max(592,grip)-5),P(-33,max(592,grip)-24)],[0,0]
 if t<1.1:
  p=blendpose(gait(-233+149*t,y,origin=-74),pull(t),sm(t,.68,1.1))
  drawpose(p,dx=-31)
 elif t<3.67:drawpose(pull(t),dx=-31)
 elif t<4.99:
  q=ramp(t,3.67,4.99)
  x=ler(-80,174,q**1.18)
  hip=P(x,y-16);sh=hip+35-11j
  # Reach forward and brace, slide on the forearms, tuck one knee for the recovery.
  dive=hip,sh,[hip-65+8j,hip-59-8j],[sh+42+23j,sh+50-6j],[.38,1.3]
  p=blendpose(pull(3.67),dive,sm(t,3.67,4.09))
  tuck=(P(x,y-35),P(x+33,y-53),[P(x+16,y-4),P(x-49,y-9)],[P(x+49,y-4),P(x+77,y-49)],[0,.72])
  p=blendpose(p,tuck,sm(t,4.48,4.76))
  p=blendpose(p,gait(x,y,origin=173),sm(t,4.74,4.99))
  shadow(P(x,y),68);drawpose(p,off=14*arc(t,3.66,4.99),dx=-47+69*sm(t,4.3,4.64),tilt=.29)
  if 4<t<4.69:spark(hip-42+15j,.06+t%.08,7,int(t*20))
 else:run(174+132*(t-4.99),y,origin=173)
def scene4(t):
 for sgn in [-1,1]:
  bank(223*sgn,368,sgn,1);bank(205*sgn,692,sgn,0)
 x=ler(-265,281,sm(t,-.49,6.02));power=sm(t,0,.59)*(1-sm(t,4.89,5.66))
 y=368-power*(53+19*sin(t*3.14)+5*sin(t*5.16))
 spr(jet,P(x-21,y-83),.51)
 for j in range(2):
  p=P(x-34+13*j,y-58+3*j)
  length=power*(60+17*sin(t*31+j)+10*sin(t*62))
  if length>1:
   for f,k in [(1,0xff6e16),(.81,0xffc951),(.56,0xfffede)]:
    v=P(-.38,1)*length
    poly([p-5*f,p+v*f,p+6*f],k)
   glow(p+P(-7,18),50,gold,.57)
   for i in range(6):
    q=(i*.174+t*3)%1
    line(p+v*q*1.65-3*sin(i*8),p+v*(q*1.65+.07),1.4,gold,1-q)
 idle(x,y,t,flight=power)
 floor(-225,225,755)
 top=[(-235,692),(-151,648),(-76,634),(0,622),(76,634),(151,648),(235,692)]
 for j,(xx,yy) in enumerate(top[1:-1]):
  rect(xx-9,yy+36,18,99,0x10192b)
  line(P(xx,yy+43),P(xx+63,755),6,0x121b2f)
  hub(P(xx,758),8)
  P0=P(xx,yy+45)
  spr(wheel,P0,.512,-t*(3.1+j*.4)-.5*sin(4*t+j))
  for k in range(4):
   q=P0+27*vec(k*pi/2-t*(3.1+j*.4)-.5*sin(4*t+j))
   glow(q,11,gold,.49)
 ts=[.42,1.09,1.79,2.53,4.03,4.78,5.58]
 def plant(idx,phase):
  # Point of support travels backwards over the rotating cylinder before toe-off.
  xx,yy=top[idx]
  r=sm(phase,0,1)
  drop=sin(pi*phase)**1.22
  drift=0 if idx in (0,6) else 10-20*r
  pos=P(xx+drift,yy-3+drift**2/87)
  hip=P(xx-13+26*phase,yy-63+14*drop-1*r)
  sh=hip+down(166-12*drop,37)
  legs=[pos,hip+flex(6+36*r,-53+33*r)]
  hands=[stride_arm(sh,.14+.56*r),stride_arm(sh,1.14+.56*r)]
  sl=[.24*r,.81-.50*r]
  if idx%2:legs.reverse();hands.reverse();sl.reverse()
  return hip,sh,legs,hands,sl
 def bound(idx,q):
  a=plant(idx,1);b=plant(idx+1,0)
  h=24+(.46*abs(top[idx][1]-top[idx+1][1]))
  hip=ler(a[0],b[0],q)-4j*h*q*(1-q)
  sh=hip+down(166-6*sin(pi*q),37)
  legs=[];hands=[];sl=[]
  for j in (0,1):
   lead=(j!=idx%2)
   v=a[2][j]-a[0];w=b[2][j]-b[0]
   legs.append(hip+(bez(v,flex(53,-21),flex(41,0),w,q) if lead else bez(v,flex(-11,-43),flex(-4,-70),w,q)))
   aa=a[3][j]-a[1];bb=b[3][j]-b[1]
   hands.append(sh+bez(aa,swing(-61,6) if lead else swing(47,129),swing(-60,14) if lead else swing(38,120),bb,q))
   sl.append(ler(a[4][j],b[4][j],q)+(.08 if lead else .42)*sin(pi*q))
  return hip,sh,legs,hands,sl
 def skid(u):
  # Heel slips, free leg shoots forward, then the runner compresses for takeoff.
  drift=keys(u,(0,10),(.39,-24),(.68,-15),(1,-10))
  drop=sin(pi*u)**2
  hip=P(-13+26*u-22*drop,622-63+28*drop)
  sh=hip+down(166+55*drop,37)
  legs=[hip+flex(32+47*drop,-40+60*drop),P(drift,619+drift*drift/88)]
  hands=[sh+swing(50,107),sh+swing(-85,-37)]
  return blendpose(plant(3,u),(hip,sh,legs,hands,[.03,.2]),sm(u,0,.39)*(1-sm(u,.69,1)))
 if t<ts[0]:
  x=-310+62*t/.42
  drawpose(blendpose(gait(x,692,origin=-248),plant(0,0),sm(t,.21,.42)))
  return
 if t>=ts[-1]:
  x=222+(t-ts[-1])*162
  drawpose(blendpose(plant(6,ramp(t,5.58,5.85)),gait(x,692,origin=222),sm(t,5.62,5.88)))
  return
 i=sum(t>=a for a in ts)-1
 x0,y0=top[i]
 a,b=ts[i:i+2]
 toe=a+(.85 if i==3 else .212)
 if t<toe:
  u=ramp(t,a,toe)
  pose=skid(u) if i==3 else plant(i,u)
  if i==3:spark(P(-15,626),t-2.72,20,1)
 else:pose=bound(i,ramp(t,toe,b))
 shadow(P(x0,y0),26,.56*(1-sm(t,toe-.04,toe+.12)))
 drawpose(pose,off=4,tilt=.1,bends=(1,1))
 spark(P(x0,y0),t-a,10,i,glowcolor(i),66)
def glowcolor(i):return ice if i%2 else gold
def climb(x,y,dist,m=False,phase0=0,loss=0,pose=False):
 # Hand-over-hand rope lock. The upper grip stays at a constant world height
 # for a complete transfer. The foot travels 18 to 59 px below the pelvis.
 span=42
 ph=dist/span+phase0
 shift=sin(ph*pi)
 sh=P(x-27+3*shift-loss*9,y-96+1.7*cos(ph*tau)+loss*6)
 hip=sh+down(-14-6*cos(ph*pi),37)
 hands=[];feet=[]
 for i in range(2):
  u=(ph+i)%2
  reach=span*(u-sm(u,1,2)*2)-39
  hands.append(P(x-10*arc(u,1,2)**2,y-96+reach))
  k=(ph+i+.13)%2
  feet.append(P(x-9-12*arc(k,1,2)**2,y-60+span*(k-2*sm(k,1,2))+17))
 if loss:hands[1]=ler(hands[1],sh-29+39j,loss)
 if pose:return hip,sh,feet,hands,[.34,.28]
 body(hip,sh,feet,hands,m,False,off=1,dx=-18,bends=(1,1),tilt=.055*shift,slant=[.34,.28])
def elevator(y,stopped):
 x=-114
 col=red if stopped else gold
 for j in [-1,1]:
  xx=x+j*46
  rect(xx-6,-330,12,1112,0x090f1c);rect(xx-5,-330,4,1100,0x5a647b)
  for k in range(18):rect(xx-6,-326+k*64,12,8,0x353d53)
  beam(P(xx,-324),P(xx,676),col,1.82)
  plate(xx-10,-340,20,24,0x141c2e);beam(P(xx-5,-333),P(xx+5,-333),col,4)
  glow(P(xx,-333),32,col,.34+.23*sin(16*T))
 wire(P(x,-709),P(x,y-5))
 floor(x-66,x+66,y,1)
 if stopped:beam(P(x-57,y+13),P(x+57,y+13),red,3.5)
 for j in [-1,1]:hub(P(x+j*47,y+21),11)
def summit(u):
 x=105;y=-612
 floor(x,540,y,1)
 rect(110,y+44,22,205,0x0c1220)
 line(P(116,y+159),P(232,y+48),11,0x1e2b42)
 p=P(194,y-94)
 k=sm(u,13.14,14.98)
 plate(126,y-211,143,215,grad(126,0,270,0,0x85592c,0xb9b5aa,0x583e29),14)
 plate(132,y-205,131,208,0x0d1526,12)
 for j in [-1,1]:
  xx=197+j*60
  beam(P(xx,y-7),P(xx,y-191),gold,3)
  for m in range(4):rect(xx+j*6-3,y-42-m*43,5,20,0x252b33)
 beam(P(143,y-196),P(251,y-196),gold,3)
 plate(141,y-193,112,192,0x242d40,7)
 for j in [-1,1]:
  xx=197+j*24
  rect(xx-18,y-181,36,170,0x151c29)
 beam(P(197,y-189),P(197,y-5),gold,2)
 if k>0:
  rect(197-56*k,y-190,112*k,191,grad(0,y-190,0,y,0xffc863,0xfff5c3,0xffffff))
  glow(p,166,0xffbc57,k*.54,1.6)
  glow(P(174,y),124,0xffd06a,k*.8,.23)
  for i in range(34):
   a=(u*.57+i*.613)%1
   dot(P(193+sin(i*56)*85,y-a*220),.6+i%3*.38,0xffebad,k*(1-a))
def breakdown(t,y):
 # Feet always stay on the lift after the fall. A weight shift onto both
 # knees frees the hands to reach for the bag, then cradle the head.
 settle=sm(t,9.42,9.91)
 reach=arc(t,9.52,10.63)
 look=sm(t,10.23,10.94)*(1-sm(t,11.18,12.01))
 cover=sm(t,10.97,11.77)
 bow=sm(t,11.47,12.68)
 shiver=(2.8*arc(t,12.81,13.13)+2.25*arc(t,13.23,13.52)+1.4*arc(t,13.79,14.06))
 knock=arc(t,9.43,9.83)
 hip=P(-125-10*settle+12*reach-5*bow,y-35+8*settle+6*knock-6*look+6*bow)
 angle=136-20*knock-16*reach+34*look-17*bow+4*shiver
 sh=hip+down(angle,37)
 head_angle=143-35*knock-20*reach+36*look-71*bow
 skull=sh+down(head_angle,19)
 feet=[P(-149,y-4),P(-166,y-5)]
 knees=[P(-114,y-4),P(-132,y-5)]
 palms=[P(-69+33*reach,y-4-23*reach),P(-94,y-4)]
 palms[0]=ler(palms[0],sh+swing(40,72),look)
 palms[1]=ler(palms[1],sh+swing(-14,26),look)
 # Realise the lead is gone, lift both hands on arcs and fold forward.
 goal=[skull+down(head_angle+34,12),skull+down(head_angle-55,12)]
 arms=[];elbows=[]
 for i in range(2):
  k=sm(t,10.99+.20*i,11.69+.2*i)
  v=bez(palms[i],sh+47+17j,sh+42-18j,goal[i],k)
  hand=sh+(v-sh)*min(1,53.7/max(.1,abs(v-sh)))
  arms.append(hand)
  el=joint(sh,hand,27,1)
  folded=sh+down(75-45*i-31*bow,27)
  elbows.append(ler(el,folded,k))
 return (hip,sh,feet,arms,[.0,.0]),knees,elbows,head_angle,cover

def defeat(t,y):
 throw=sm(t,5.64,6.19);drop=max(t-9.62,0)
 bag=P(-125+55*throw,y-55+22*throw-23*arc(t,5.63,6.14)-7*arc(t,6.15,6.33))
 # The case gets knocked off the lift. He reaches a fraction too late.
 bag+=P(119*min(1.2,drop),-12*arc(drop,0,.29)+552*max(0,drop-.2)**2)
 if drop<1.48:
  spr(case,bag,.5,.28*arc(t,5.6,6.17)+drop*3.9,anchor=(55,22))
 for j in range(10):
  v=t-5.68-j*.038
  if 0<v<1.88:bill(P(-91+v*(54+9*j),y-89-v*(194-8*j)+v*v*191+sin(v*9+j)*7),v*5+j,sat(1.88-v))
  v=drop-.19-j*.014
  if 0<v<1.14:bill(P(-42+v*(69+11*j),y-15-v*(132-26*j)+v*v*413),v*7+j,sat(1.13-v))
 # Lighter banknotes flutter after the heavy case has fallen clear.
 for j in range(13):
  u=t-9.68-j*.038
  if 0<u<3.48:
   px=-58-(18+j*4+26*sin(j*3.7))*u+17*sin(4*u+j*.8)
   py=y-19-(137+j*9+28*sin(7*j))*u+(74+j*3.2)*u*u+8*sin(6*u+j)
   if py>y-7 and -177<px<-53:py=y-7
   bill(P(px,py),.47*sin(4*u+j)+u*(1+j%4),1-sm(u,2.48,3.47))
 spark(P(-73,y-6),t-6.18,11)
 spark(P(-119,y-4),t-9.43,28,3)
 spark(P(-49,y-7),drop-.14,12,6)
 if t<6.36:
  p=sm(t,5.68,6.21)
  hip=P(-114-23*p,y-67+14*arc(t,5.67,6.22));sh=hip+down(178-26*arc(t,5.68,6.21),37)
  right=bez(sh+30+5j,sh+41-28j,sh+36+4j,P(-114,y-132),p)
  grip=ler(bag,sh+21+16j,sm(t,5.82,6.15))
  pos=(hip,sh,[P(-126,y-3),P(-104,y-3)],[grip,right],[0,0])
  drawpose(blendpose(pos,climb(-114,y,0,True,pose=True),sm(t,6.01,6.36)),m=True,dx=-18*p,bends=(1,1))
  return
 # Grip fails twice. Keep the feet scrambling while the whole body slides.
 def effort(u):
  height=keys(u,(6.36,0),(6.81,56),(7.02,63),(7.44,111),(7.54,111),(7.89,26),(8.27,64),(8.42,65),(8.74,87),(8.88,87))
  phase=keys(u,(6.36,0),(6.81,56),(7.02,63),(7.44,111),(7.89,111),(8.27,149),(8.42,150),(8.74,172))
  p=climb(-114,y-height,phase,True,pose=True)
  shake=arc(u,7.28,7.75)+arc(u,8.33,8.96)
  hip,sh,feet,hands,sl=p
  hip+=shake*P(2*sin(u*57),2*cos(u*50))
  sh+=shake*P(1.82*cos(u*57),1.48*sin(u*50))
  fail=arc(u,7.43,7.99)
  feet[0]=ler(feet[0],hip+flex(-13,-60),fail)
  feet[1]=ler(feet[1],hip+flex(39,-1),fail)
  hands[1]=ler(hands[1],sh+swing(-46,25),fail)+27*sin(pi*fail)
  return hip,sh,feet,hands,sl
 spark(P(-114,y-221),t-7.46,12)
 spark(P(-114,y-203),t-8.85,17)
 if t<8.8:
  drawpose(effort(t),m=True,dx=-18)
 elif t<9.43:
  u=ramp(t,8.8,9.43)
  start=effort(8.8);end=breakdown(9.43,y)[0]
  # Lose one hand, then both. Knees hit first and the palms brace.
  p=blendpose(start,end,u*u)
  hip,sh,feet,hands,sl=p
  for i in (0,1):
   a=sm(u,.04*i,.49+.07*i)*(1-sm(u,.62,.99))
   w=sh+(swing(94,154) if not i else swing(-95,-43))
   hands[i]=ler(hands[i],w,a)
   feet[i]=ler(feet[i],hip+(flex(21,-32) if i==0 else flex(-5,-62)),a)
  drawpose(p,m=True,dx=-18,bow=171-29*u)
 else:
  p,k,e,b,h=breakdown(t,y)
  drawpose(p,m=True,bow=b,cover=h,dx=-18,elbows=e,knees=k)

def tower_race(t):
 # Absolute height, common camera. The lift stops on the first bass hit.
 y=442-732*sm(t,-.12,5.25)+18*arc(t,5.25,5.56)-7*arc(t,5.56,5.83)
 floor(-363,5,446,1)
 floor(19,395,715)
 summit(t)
 beam(P(-302,-708),P(110,-708),0x67778b,6)
 wire(P(105,-611),P(105,723),4)
 for k in range(-9,11):line(P(105,k*66),P(105,k*66+5),5,0x6b5237)
 hub(P(105,-608),11)
 elevator(y,t>=5.25)
 spark(P(-157,-321),t-5.25,36,4,red,158);spark(P(-69,-322),t-5.25,32)
 if t<5.68:
  idle(-114,y,t,reach=arc(t,4.67,5.54))
  for i in range(8):
   k=(t*2.3+i*.125)%1
   if t<5.25:line(P(-178-i*3,y+60+k*92),P(-178-i*3,y+69+k*117),1.4,gold,(1-k)*.74)
 else:
  defeat(t,y)
 # Pull up, plant a knee, stand, then enter the doorway
 if t<10.22:
  base=715-594*(.23*ramp(t,0,5.25)+.77*sm(t,-.44,6.25)/sm(5.25,-.44,6.25)) if t<5.25 else 121-607*(.53*ramp(t,5.25,10.22)+.47*sm(t,5.25,10.22))
  climb(105,base,715-base)
 else:
  q=sm(t,10.22,10.7);a=sm(t,10.67,11.28)
  hip=ler(P(68,-545),P(89,-602),q);hip=ler(hip,P(124,-673),a)
  sh=ler(hip+P(9,-36),hip+P(30,-22),arc(t,10.21,11.29))
  feet=[ler(hip+23+54j,P(141,-615),sm(t,10.56,11.18)),ler(hip-18+47j,P(105,-615),a)]
  hands=[ler(P(133,-613),sh+29+34j,a),ler(P(148,-613),sh-17+47j,a)]
  p=blendpose(climb(105,-486,1201,pose=True),(hip,sh,feet,hands,[0,.36*(1-a)]),sm(t,10.22,10.61))
  # Rest, lower both arms, walk heel to toe into the open lift.
  x=124+96*sm(t,13.52,16.91)
  rest=1-sm(t,13.39,14.04)
  # A quiet three-step walk. Straight support at midstance,
  # a small heel lift on the free foot and relaxed pendulum arms.
  phase=(x-124)/32
  hip=P(x,-612-68.4-2.15*sin(phase*pi)**2-.42*rest*sin(5*t))
  sh=hip+down(179-2*(1-rest),37)
  feet=[];hands=[];sl=[]
  for i in (0,1):
   q=(phase+i)%2
   if q<=1:
    foot=P(x+16-32*q,-615);angle=0
   else:
    u=q-1
    angle=.36*sin(pi*u)**2
    foot=P(x-16-32*u+64*sm(u),-615-6*sin(pi*u)**2)
   feet.append(foot);sl.append(angle)
   swingAngle=-5+(1-rest)*(-17*cos(q*pi))+(i-.5)*6
   hands.append(sh+swing(swingAngle,swingAngle+13+4*sin(pi*q)))
  pose=hip,sh,feet,hands,sl
  p=blendpose(p,pose,sm(t,11.25,11.87))
  c.push_group();drawpose(p,dx=-5,nam=1-sm(t,15.55,16.14));c.pop_group_to_source();c.paint_with_alpha(1-sm(t,15.87,16.87))
  glow(P(199,-697),134,0xfff3ca,.82*sm(t,15.32,17.02),1.3)
cuts=(0,5.25,11.25,17.25,23.25,45.75,63)
def frame(n):
 global T,stage,CX,CY,ZOOM,labels,c
 T=n/60;stage=sum(T>=t for t in cuts)-1;t=T-cuts[stage];dur=cuts[stage+1]-cuts[stage]
 if stage>=4:stage=9-stage
 labels=[]
 target=[(146,166),(149,154),(95,160),(140,152),(0,0),(0,0)][stage]
 CX=ler(-target[0],target[1],.44*ramp(t,0,dur)+.56*sm(t,0,dur))
 CY=0;ZOOM=1+.038*sin(pi*t/dur)**2
 if stage==4:
  CY=keys(t,(0,0),(.65,-9),(5.25,-554),(8.98,-874),(10.92,-988),(14.25,-988))
  CX=keys(t,(0,0),(6,0),(9.81,2),(12.9,34))
  # Track the fall. Hold on both hands, widen to connect the two
  # elevations, then pass the frame to the winner, following his walk.
  close=sm(t,8.25,9.86)*(1-sm(t,12.39,13.52))
  win=sm(t,13.54,14.97)
  CX=ler(ler(CX,14,sm(t,8,10)), -91-22*sm(t,10,12.1), close)
  CY=ler(CY,-902+77*sm(t,8.87,9.6),close)
  CX=ler(CX,147+39*sm(t,14.31,16.81),win)
  CY=ler(CY,-1174,win)
  ZOOM=1+.06*arc(t,5.25,9.75)+close*(1.25+.59*sm(t,9.71,12.41))+win*(1.31+.33*sm(t,14.93,17.24))
 if stage==5:
  close=sm(t,1.33,3.85)*(1-sm(t,6.77,8.12))
  CX=chase_x(t)+ler(53,-22,close)
  CY=close*(128+14*sm(t,3.2,5.5))-29*arc(t,13.28,14.69)
  ZOOM=1+close*(1.56+.57*sm(t,3.3,6.6))
 # Camera follows the action, then restores the split composition.
 def dolly(k,x,y,z):
  global CX,CY,ZOOM
  CX=ler(CX,x,k);CY=ler(CY,y-480,k);ZOOM=ler(ZOOM,z,k)
 def window(a,b,d,e):return sm(t,a,b)*(1-sm(t,d,e))
 if stage==0:
  dolly(window(.75,1.85,2.74,3.94),-139*cos((t-.91)*1.215)+18,580,1.37)
 if stage==1:
  dolly(window(1.35,2.45,2.88,4.23),-180+88*(t-.59),551,1.64)
 if stage==2:
  dolly(window(1.34,3.42,4.81,5.74),-33+105*sm(t,3.62,4.96),619,1.69)
 if stage==3:
  dolly(window(1.58,2.76,3.15,4.52),-19+52*sm(t,2.9,3.82),582,1.52)
 if stage==5:
  dolly(window(8.52,9.5,10.84,12.68),chase_x(t)+19,593,1.39)
  dolly(window(14.62,15.93,16.49,17.94),chase_x(t)+12,623,1.83)
  dolly(window(18.19,19.5,20.06,21.84),chase_x(t)+23,569,1.36)
 if stage==4:
  dolly(window(.35,2.37,2.65,4.48),74,624-594*(.23*ramp(t,0,5.25)+.77*sm(t,-.44,6.25)/sm(5.25,-.44,6.25)),1.39)
 for at in (1.02,3.85,7.73,16.03,19.78,30,30.75,32.8,34.34,35.9,37.85,38.91,40.53,42.36,44.2,45.18,51,55.18,57):
  dt=T-at
  if 0<=dt<.4:
   scale=1.79 if at in (16.03,30,32.8,34.34,35.9,40.53,45.18,51) else .68
   CX+=scale*2.7*sin(dt*100)*exp(-dt*9);CY+=scale*3.9*sin(dt*79)*exp(-dt*9)
   ZOOM+=.022*scale*arc(dt,0,.31)
 surf=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(surf)
 c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
 background()
 c.save();c.translate(270,480);c.scale(ZOOM,ZOOM);c.translate(-CX,-480-CY)
 [scene1,scene2,scene3,scene4,tower_race,boost][stage](t)
 c.restore()
 for name,x,y,a in labels:txt(name,x,y,a)
 for edge in [0,960]:
  g=C.LinearGradient(0,edge,0,edge+(197 if not edge else -197))
  g.add_color_stop_rgba(0,.001,.009,.032,.78);g.add_color_stop_rgba(1,.008,.019,.039,0);rect(0,0,540,960,g)
 txt('WILLFORGE',270,841,.44,11,3.4,False)
 for at in cuts[1:-1]:
  if abs(T-at)<.175:
   x=270-(T-at)*4420
   rect(x-309,0,618,960,grad(x-309,0,x+309,0,0x1d2a40,0x0b1323,0x070e1c,0x182134))
   for dx in [-302,-270,271,302]:
    rect(x+dx,0,6,960,0x394760 if abs(dx)>300 else 0x060c16)
    for yy in [254,739]:beam(P(x+dx,yy),P(x+dx,yy+35),gold if yy<500 else ice)
 if abs(T-30)<.23:rect(0,0,540,960,0xb5faff,.49*max(0,1-abs(T-30)/.23))
 if abs(T-51)<.22:rect(0,0,540,960,0xffdb93,.26*max(0,1-abs(T-51)/.18))
 if T>62.69:rect(0,0,540,960,0x040712,sm(T,62.69,63.01))
 surf.flush()
 return surf
if __name__=='__main__':
 assets()
 if sys.argv[1]=='test':
  os.makedirs('review',exist_ok=True)
  for i in [round(60*j) for j in (54.25,54.83,55.23,55.72,56.1,56.54,57.05,57.67,58.07,58.43,58.94,59.27,59.81,60.48,61.10,61.6,62.11,62.63)]:
   frame(i).write_to_png('review/%04d.png'%i)
 else:
  start,end=map(int,sys.argv[1:3]);part=f'part{start:04d}'
  pipe=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','540x960','-framerate','60','-i','-','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-g','60','-fps_mode','cfr',part+'.mp4'],stdin=subprocess.PIPE)
  hashes=[]
  for n in range(start,end):
   s=frame(n);a=s.get_data();hashes.append(hashlib.blake2s(a,digest_size=10).hexdigest());pipe.stdin.write(a)
  pipe.stdin.close()
  assert pipe.wait()==0 and len(hashes)==end-start
  Path(part+'.json').write_text(json.dumps(dict(first=start,stop=end,commit=os.environ.get('GITHUB_SHA'),raw=hashes)))
