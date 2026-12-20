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
 tower=C.ImageSurface.create_from_png(str(Path(__file__).resolve().parents[1]/'out/tower.png'));atlas=C.ImageSurface.create_from_png(str(Path(__file__).resolve().parents[1]/'out/atlas.png'))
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
 if stage==0 and not m:
  for t0,t1 in [(7.43,8.46),(30.9,31.87)]:
   a*=1-sm(T,t0-.24,t0)*(1-sm(T,t1,t1+.24))
  dx-=96*sm(T,17.36,17.98)*(1-sm(T,18.74,19.38))
  a*=1-.89*sm(T,18.58,18.91)*(1-sm(T,19.72,20.05))
 name='MONEY' if m else 'HARD WORK'
 x,y=xy(p)
 x=min(260-(55 if m else 85),max(-260+(55 if m else 85),(x+dx-CX)*ZOOM))+270
 lift=43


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
 sf=.68;dx=(CX+max(0,stage)*362)*.39;dy=CY*.52
 c.translate(270-dx,480-dy);c.scale(sf,sf)
 q=C.SurfacePattern(tower);q.set_extend(C.EXTEND_REFLECT);q.set_matrix(C.Matrix(x0=432,y0=768));c.set_source(q);c.paint();c.restore()
 rect(0,0,540,960,0x070913,.64 if stage<=0 else .36)
 for i in range(27):
  p=P((i*137.74-dx*1.37-T*(2+i%6))%550-5,(i*i*5.732-dy*1.19-T*(4+i%12))%964-3)
  dot(p,.46+i%3*.25,0xd0e5ff,.26+.16*sin(i+T*3))
def joint(a,b,L,sign):
 v=b-a;return (a+b)*.5+v*1j*sign*sqrt(max(0,L*L-abs(v)**2*.25))/max(.00001,abs(v))
def rod(a,b,width,far=False):
 width*=.82
 v=b-a;n=1j*v*width*.53/max(.01,abs(v));g=grad(*xy(a-n),*xy(a+n),*([0x869dbd,0xd1dcf5,0x9caccd] if far else [0xc6dbff,0xffffff,0xf9feff]))
 line(a,b,width+1.9,0x17233b,.61);line(a,b,width,g)
def scarf(p,tilt):
 c.save();c.translate(*xy(p));c.rotate(tilt)
 for i in (1,0):
  pts=[]
  for j in range(17):
   f=j/16
   u=P(-10-(29+9*i)*f,-1+(i*11-4)*f+(3+f*3)*sin(7*f-T*12+i*2)*f)
   pts.append((u,(3.2-1.95*f)*1j))
  poly([p+w for p,w in pts]+[p-w for p,w in pts[::-1]],0x226eff if i else 0x084deb)
 dot(-11+0j,3.8,0x257aff);c.restore()
def body(hip,should,feet,hands,m=False,bag=False,off=0,tilt=0,bends=(-1,1),slant=(0,0),nam=1,dx=0,elbows=None,knees=None,bow=None,cover=0):
 headpos=should+(P(3+off,-19+abs(off)*.28) if bow is None else down(bow,19))
 if not m:
  energy=globals().get("shot_energy",0) if stage==-1 else sm(T,29.72,30.24)*(1-sm(T,56.83,58.79))
  glow(should,76+28*energy,0x007fff,.04+.24*energy,1.27)
  glow(headpos,38,0x41cfff,.12+.24*energy)
  scarf(headpos,tilt-.12)
 glow(headpos,35,0xbcd3ff,.24)
 for i in [1,0]:
  f=feet[i];w=hands[i];k=joint(hip,f,34,-1) if knees is None else knees[i]
  b=joint(should,w,27,bends[i]) if elbows is None else elbows[i]
  rod(hip,k,7,i);rod(k,f,6.6,i);rod(f,f+10*vec(slant[i]),5.4,i)
  if i==0:
   rod(should,headpos,5);rod(hip,should,10)
  rod(should,b,6.7,i);rod(b,w,6.1,i);dot(w,4.05,0xc4d4f0 if i else 0xffffff)
 spr(head,headpos,.439)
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
 a=-14-46*cos(pi*phase)
 return sh+swing(a,a+74+12*sin(pi*phase-.55))
def gait(x,y,stride=72,h=0,origin=0):
 phase=((x-origin)/stride)%2
 z=phase%1;walk=sm(68-stride,5,27)
 load=(cos(tau*(z-.205))+1)*.5
 rise=5.45*(1-load)
 hip=P(x,y-60.65-rise-h-walk*2)
 sh=hip+down(163+13*walk+2*sin(phase*tau),37)
 feet=[];sl=[];hands=[]
 contact=52/stride
 lead=contact*stride*.49
 for i in [0,1]:
  u=(phase+i)%2
  if u<contact:
   angle=ler(.58,.35,walk)*sm(u/contact,.7,1)
   pt=P(lead-u*stride,-3-10*sin(angle))
  else:
   v=(u-contact)/(2-contact)
   # Toe leaves the ground, heel folds behind, knee drives and shin opens.
   A=P(lead-contact*stride,-3-10*sin(ler(.58,.35,walk)))
   B=P(lead,-3)
   # Keep the heel close to the ground. Match velocity at toe off,
   # at the passing pose, and on contact with the next support.
   running=bez(A,A-26-20j,-7-36j,18-21j,v/.66) if v<.66 else bez(18-21j,30.88-13.27j,B+14,B,(v-.66)/.34)
   walking=bez(A,A-9-16j,B+9-8j,B,v)
   pt=ler(running,walking,walk)
   angle=ler(ler(.58,.35,walk),0,sm(v,.26,.9))+(.53-.34*walk)*sin(pi*v)**2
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
Y=682
D=180
def pos(t):
 if t<=24:return D*(t-24)
 if t<30:return -175*(1-(1-ramp(t,24,25.34))**2)
 u=t-30
 return -175+(130*u*u if u<1 else 260*(u-.5))
def express(t):
 if t<=24:return pos(t)+34+36*sin(t*.87)
 if t<31.5:return ler(34+36*sin(24*.87),194,sm(t,24.5,31.5))
 return pos(t)+109-106*sm(t,31.5,43)
def deck(a,b,y,paid=False):
 a=max(a,CX-355);b=min(b,CX+355)
 if b-a<3:return
 h=41 if paid else 172
 rect(a,y,b-a,h,grad(0,y,0,y+h,0x171b28,0x0c0e18,0x080913))
 rect(a,y-5,b-a,17,grad(0,y-6,0,y+12,0x333644,0x47495c))
 line(P(a,y+12),P(b,y+12),1,0x8b91ae)
 for i in range(ceil(a/78),ceil(b/78)):
  x=i*78
  line(P(x,y-4),P(x,y+11),1,0x1a1b29)
  if paid:line(P(x,y+22),P(x+5,y+22),2,gold)
  else:line(P(x,y+15),P(x,y+h),1,0x202131,.46)
def walker(x,y,phase,bag=False):
 # Contact phase is tied to ground distance or the moving walkway.
 hip=P(x,y-68.45-2*sin(pi*phase)**2)
 sh=hip+down(178+1.2*sin(phase*pi),37)
 feet=[];hands=[];sl=[]
 for i in (0,1):
  u=(phase+i)%2
  k=max(0,u-1)
  ang=.41*sin(k*pi)**2
  feet.append(P(x+18-36*u+72*sm(k),y-3-8*sin(k*pi)**2))
  sl.append(ang)
  a=-6-18*cos(u*pi-.14)
  hands.append(sh+swing(a,a+15+4*sin(pi*u)))
 if bag:hands[0]=sh+swing(-16-6*cos(phase*pi),-3)
 return hip,sh,feet,hands,sl
def pend(t):
 pivot=P(pos(18.85),394)
 a=-.99*cos((t-17.84)*1.555)
 grip=pivot+P(166*sin(a),166*cos(a))
 return pivot,grip
def hang(t):
 pivot,g=pend(t)
 u=sm(t,17.96,19.74)
 sh=g+down(-18+35*u,53)
 hip=sh+down(-19+33*u,37)
 feet=[hip+flex(35+31*u,-26+22*u),hip+flex(-16+43*u,-49+28*u)]
 return hip,sh,feet,[g,sh+swing(-35+89*u,12+100*u)],[.42,.85]
def pose6(t):
 x=pos(t)
 speed=94 if t<30 else 109
 def jog(v):return gait(pos(v),Y,speed,origin=-175)
 p=jog(t)
 if 17.17<=t<20.53:
  if t<17.98:return airpose(jog(17.17),hang(17.98),ramp(t,17.17,17.98),40)
  if t<19.72:return hang(t)
  return airpose(hang(19.72),jog(20.53),ramp(t,19.72,20.53),31)
 # The first pass ends in a shoulder hit. Slide to rest, push up, set and drive.
 if 24<=t<30.52:
  def shape(h,a,l,r,w,v,fl):
   hip=P(x,Y)+h;sh=hip+down(a,37)
   return hip,sh,[hip+l,hip+r],[sh+w,sh+v],fl
  hit=shape(-54j,228,47+42j,14+48j,29-39j,47-8j,[.24,.09])
  flat=shape(-12j,266,64+8j,59+2j,-38+11j,15-14j,[.01,.13])
  sit=shape(-18j,211,63+14j,45+14j,-25+46j,44+26j,[0,0])
  tuck=shape(-28j,124,47+24j,-54+18j,26+44j,13+45j,[0,.72])
  setp=shape(-44j,116,31+40j,-51+36j,24+46j,-44+20j,[0,.42])
  if t<24.49:return airpose(jog(24),hit,ramp(t,24,24.49),37)
  if t<25:return blendpose(hit,flat,sm(t,24.49,24.99))
  p=blendpose(flat,sit,sm(t,25.57,26.74))
  p=blendpose(p,tuck,sm(t,27.01,28.33))
  p=blendpose(p,setp,sm(t,28.74,29.85))
  return blendpose(p,jog(t),sm(t,30,30.52))
 for a,b,h in jumps:
  if a<=t<b:return launch(jog(a),jog(b),ramp(t,a,b),h)
  if b<=t<b+.22:
   p=list(p);k=arc(t,b,b+.22);p[0]+=8j*k;p[1]+=k*(6+11j)
 for a,b in [(7.12,8.65),(30.66,32.08)]:
  if a<t<b:
   hip=P(x,Y-16);sh=hip-34-14j
   slide=hip,sh,[hip+65+12j,hip+59+9j],[sh-38+26j,sh+48-6j],[0,.15]
   p=blendpose(p,slide,sm(t,a,a+.36)*(1-sm(t,b-.39,b)))
   if a+.3<t<b-.32:spark(hip-19+13j,.04+t%.1,5,int(t*18))
 return p
jumps=[(1.07,2.51,116),(3.03,4.49,107),(5.04,6.23,99),(10.03,11.35,116),(12.12,13.62,131),(15.44,16.74,99),(17.17,20.53,139),(21.49,22.84,100),(32.48,33.68,100),(34.23,35.78,151),(36.53,37.83,117),(39.72,41.02,118),(41.36,42.86,146),(43.2,44.62,127)]
def course(t):
 x=pos(t);m=express(t);y=Y
 # Breakaway piers over the shaft. Purchases lay a bridge on the parallel track.
 gaps=[]
 for j,(a,b,h) in enumerate(jumps):
  v=pos(a);w=pos(b);mid=(v+w)/2
  if j in (2,3,5,7,8,10):
   if abs(mid-CX)<421:
    if j in (2,5,8):
     blade(P(mid,y-12),41,-t*5)
    else:
     dy=38*sm(t,a-.42,a+.21)
     plate(mid-20,y-dy-27,40,dy+28,grad(mid-20,0,mid+20,0,0x262539,0x626580,0x151727))
     beam(P(mid-17,y-dy-25),P(mid+17,y-dy-25),red,2.1)
   continue
  gaps.append((v+32,w-32,a,b))
 last=-6000
 for l,r,a,b in gaps+[(4200,4600,99,100)]:
  if l>CX-370 and last<CX+370:
   age=max(0,t-a-.03)
   fall=min(500,530*age**2) if min(l-last,999)<185 else 0
   deck(last,l,y+fall)
   if 0<fall<280:spark(P(l,y+4),age,11)
  last=r
  if abs((l+r)/2-CX)<720:
   for u in (l,r):glow(P(u,y+17),29,red,.3)
   for u in range(int(l)+33,int(r),73):
    if a!=17.17 and a<40:blade(P(u,y+100),38,4*t)
    else:line(P(u,y+125),P(u+11,y+110),1.6,red,.5)
 pivot,g=pend(t)
 if abs(pivot.real-CX)<530:
  wire(pivot,g,4);hub(pivot,10);dot(g,5,gold)
  curve(g,g+26j,g-32+44j,g+P(12*sin(5*t),80),3,0x9098ad)
 for at in [8.01,9.39,14.77,38.94]:
  xx=pos(at)- (0 if at==8.01 else 87)
  if abs(xx-CX)<425:
   z=t-at
   gap=(76+113*(1-sm(z,-1.15,-.64)) if at==8.01 else 190)*(1-ramp(z,-.19,0)**2)
   if at==8.01:gap=76+113*(1-sm(z,-1.15,-.64))-76*ramp(z,.53,.75)**2;z-=.75
   piston(xx,y,gap)
   if -.6<z<0:glow(P(xx,y-6),60,red,.73,.23)
   crash(P(xx,y-4),z,9)
 # Counterweighted hammer, same path on both attempts.
 if abs(CX)<560:
  pivot=P(51,397)
  theta=-1.02*sin((t-24)*tau/7.37)
  q=pivot+down(degrees(theta),175)
  wire(pivot,q,8);hub(pivot,15)
  c.save();c.translate(*xy(q));c.rotate(-theta)
  plate(-40,-27,80,54,grad(-40,0,40,0,0x242432,0x656a7f,0x131823),6)
  for i in (-1,1):beam(P(i*36,-21),P(i*36,21),red,3.2)
  hub(0j,12);c.restore()
  spark(P(13,575),t-24,21,8);crash(P(-155,679),t-24.99,3)
 # Escalator gates and drawbridges unlock one by one for Money.
 last=-6000
 for f in [1.13,5.05,7.89,10.28,12.45,15.45,19.03,21.6,24.35,32.7,34.44,36.68,39.78,41.41,43.25,55]:
  xx=pos(f) if f!=24.35 else 79
  if f in (5.05,7.89,10.28,15.45,19.03,21.6,24.35,32.7,36.68,39.78,43.25):
   if abs(xx-CX)>425:continue
   a=P(xx,346)
   k=sm(m,xx-161,xx-53)
   if f in (7.89,15.45,24.35,36.68,43.25):
    for side in (-1,1):
     u=xx+side*18
     rect(u-2,91,4,258,0x424359)
    yy=346-153*k
    plate(xx-17,yy-155,34,155,grad(xx-17,0,xx+17,0,0x27283a,0x474b63,0x202336))
    for i in range(6):line(P(xx-15,yy-11-i*23),P(xx+15,yy-11-i*23),2,0x161b29)
    beam(P(xx-14,yy-4),P(xx+14,yy-4),gold if k>.91 else red,2)
    hub(P(xx,164),10)
   else:
    for i in range(4):
     z=xx+i*24
     h=98*(1-sm(m,xx-179+16*i,xx-50+16*i))
     if h>1:
      rect(z,346-h,21,h,grad(z,0,z+21,0,0x202238,0x55576a,0x1d2231))
      beam(P(z+1,346-h),P(z+18,346-h),red if k<.8 else gold,2)
   for j in range(4):
    u=ramp(m,xx-218+j*9,xx-133+j*9)
    if 0<u<1:bill(ler(P(m+34,267),a-84j,u)-24j*sin(pi*u),3*u)
   glow(a-72j,58,gold,.5*arc(m,xx-161,xx-58))
   continue
  if last<CX+355 and xx>CX-355:deck(last,xx,346,True)
  last=xx+170
  if abs(xx-CX)>510:continue
  reach=sm(m,xx-213,xx-72)
  a=P(xx,347);e=a+170*vec(-pi*.5*(1-reach))
  line(a,e,16,0x302c30);line(a-4j,e-4j,3,gold if reach>.95 else red)
  hub(a,9)
  for j in range(5):
   u=ramp(m,xx-218+j*9,xx-113+j*9)
   if 0<u<1:bill(ler(P(m+29,274),a-34j,u)-32j*sin(pi*u),3*u)
  glow(a,54,gold,.57*arc(m,xx-147,xx-57))
  if -214<m-xx<-69:beam(a-3-11j,a-3-48j,gold,2)
 # Money walks on the powered lane, arm extended only while paying.
 # Treads move at the difference between the walkway and walking speeds.
 phase=(m+4400)/85
 for j in range(-6,7):
  z=m-36*phase%39+j*39
  line(P(z-5,356),P(z,352),1.4,0xa49970,.52)
  line(P(z-5,348),P(z,352),1.4,0xa49970,.52)
 p=walker(m,346,phase,True)
 reach=max(arc(m,pos(f)-232,pos(f)-61) for f in [1.13,5.05,7.89,10.28,12.45,15.45,19.03,21.6,24,32.7,34.44,36.68,39.78,41.41,43.25])
 p[3][1]=ler(p[3][1],p[1]+46+9j,reach)
 shadow(P(m,346));drawpose(p,m=True,bag=True)
 p=pose6(t)
 bent=sm(t,24.3,25)*(1-sm(t,28.5,29.78))
 if t>30.36:
  for i in range(5):
   k=(t*3.6+i*.23)%1
   a=p[1]-33-117*k+1j*(i*15-16)
   line(a,a-26,1.2,ice,(1-k)*.67)
 if abs(p[0].imag-y)<80 and not 17.24<t<20.5:shadow(P(x,y),39,.57)
 for a,b,h in jumps:spark(P(pos(b),Y-4),t-b,9,3,ice,69)
 drawpose(p,off=4+9*bent,tilt=.15+.25*bent,bow=keys(t,(0,164),(24,164),(24.8,232),(25.4,234),(26.71,143),(28.39,101),(29.88,157),(31,168)))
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
cuts=(0,45.75,63)
def frame(n):
 global T,stage,CX,CY,ZOOM,labels,c
 T=n/60;stage=4 if T>=45.75 else 0;t=T-45.75 if stage else T
 labels=[];ZOOM=1;CY=0
 CX=pos(t)+69 if not stage else 0
 if not stage:
  CX+=max(0,express(t)-pos(t)-145)*.53
  focus=sm(t,24.53,26.45)*(1-sm(t,29.55,31.05))
  CX=ler(CX,pos(t)+63,focus);CY=131*focus;ZOOM=1+.36*focus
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
  ZOOM=1+.06*arc(t,5.25,9.75)+close*(1.04+.32*sm(t,9.71,12.41))+win*(.94+.26*sm(t,14.93,17.24))
 for at in (8.76,9.39,14.77,24,25,38.94,51,55.18):
  dt=T-at
  if 0<=dt<.35:
   CX+=3*sin(dt*100)*exp(-dt*9);CY+=5*sin(dt*79)*exp(-dt*9)
 surf=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(surf)
 c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
 background()
 c.save();c.translate(270,480);c.scale(ZOOM,ZOOM);c.translate(-CX,-480-CY)
 (tower_race if stage else course)(t)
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
 if abs(T-30)<.23:rect(0,0,540,960,0xb5faff,.08*max(0,1-abs(T-30)/.23))
 if abs(T-51)<.22:rect(0,0,540,960,0xffdb93,.26*max(0,1-abs(T-51)/.18))
 if T>62.69:rect(0,0,540,960,0x040712,sm(T,62.69,63.01))
 surf.flush()
 return surf
if __name__=='__main__':
 assets()
 if sys.argv[1]=='test':
  os.makedirs('review',exist_ok=True)
  for i in [round(60*j) for j in (.4,1.74,3.6,5.66,7.93,9.44,11.3,16.15,17.77,18.24,18.85,19.62,20.07,21,24,24.43,25.5,26.9,28.3,29.87,30.54,30.7,30.85,31.05,31.37,33.09,35,40,44,49,58,61)]:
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
