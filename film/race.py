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
 if a<=0:return
 name='MONEY' if m else 'HARD WORK'
 x,y=xy(p)
 x=min(260-(55 if m else 85),max(-260+(55 if m else 85),(x+dx-CX)*ZOOM))+270
 lift=43
 if not m and stage==1:lift=80
 if not m and stage==0:lift+=16*arc(T,.72,3.64)
 if not m and stage==4 and T>33:x=ler(x,min(x,270+(112-CX)*ZOOM-79),sm(T,33,34.4))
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
def body(hip,should,feet,hands,m=False,bag=False,off=0,tilt=0,bends=(-1,1),slant=(0,0),nam=1,dx=0,elbows=None,knees=None):
 headpos=should+P(3+off,-19+abs(off)*.28)
 if not m:scarf(headpos,tilt-.12)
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
 if bag:spr(case,hands[0]-2j,.5,.046*sin(T*7),anchor=(55,22))
 label(headpos,m,nam,dx)
def idle(x,y,t,flight=0,reach=0,walk=None):
 hip=P(x,y-68-1.15*sin(t*4));sh=hip+P(1,-37)
 feet=[P(x-12,y-3),P(x+10,y-3)]
 if walk!=None:
  hip=P(x,y-62-2*sin(pi*x/41)**2)
  sh=hip+P(3,-37)
  feet=[]
  for i in range(2):
   q=(x/41+i+.5)%2
   feet.append(P(x+(.5-q+2*sm(q,1,2))*41,y-3-14*arc(q,1,2)))
 hands=[sh+P(-13+4*sin(3*t),48),sh+P(29+reach*22,6+4*sin(t*4)-reach*12)]
 if flight:
  feet=[ler(feet[0],hip-23+57j,flight),ler(feet[1],hip+9+53j,flight)]
 if not flight:shadow(P(x,y+1))
 body(hip,sh,feet,hands,True,True,bends=(1,1))
 p=hands[1]-6j
 c.save();c.translate(*xy(p));c.rotate(-.31+reach*.5);rect(-4.5,-8,10,16,0x030912);rect(-3.5,-6,8,12,gold);c.restore()
 return hands[1]
def gait(x,y,stride=72,h=0):
 # Phase by distance, feet locked to successive contacts
 phase=(x/stride)%2
 lift=sin(pi*phase)**2
 hip=P(x,y-61-7*lift-h);sh=hip+P(14,-35)
 feet=[];sl=[];hands=[]
 for j in [0,1]:
  q=(phase+j+.29)%2
  if q<.58:feet.append(P(x+(.29-q)*stride,y-3-h));sl.append(0)
  else:
   f=(q-.58)/1.42
   feet.append(P(x+stride*(-.29+.58*sm(f)) -16*sin(tau*f),y-3-h-38*sin(pi*f)**1.6*(1.24-.65*f)))
   sl.append(1.17*sin(pi*f)**1.4)
  sw=cos(pi*(phase+j));hands.append(sh+P(-39*sw,16+12*sw+11*(1-abs(sw))))
 return hip,sh,feet,hands,sl
def run(x,y,stride=72,h=0,nam=1,**kw):
 hip,sh,feet,hands,sl=gait(x,y,stride,h)
 shadow(P(x,y+1),43,.64*max(0,1-h/66))
 body(hip,sh,feet,hands,slant=sl,off=3,bends=(1,1),tilt=.09,nam=nam,**kw)
def blendpose(a,b,k):
 return tuple([ler(x,y,k) for x,y in zip(p,q)] if type(p)==list else ler(p,q,k) for p,q in zip(a,b))
def drawpose(p,**kw):body(*p[:4],slant=p[4],**kw)
def hanging(hand,d,phase,other=None):
 sh=hand+P(-d,52*sqrt(max(0,1-(d/53)**2)))
 hip=sh+P(-9-7*sin(phase),35)
 foot=[hip+P(19+9*sin(phase),52+6*cos(phase)),hip+P(-51+14*cos(phase),25+11*sin(phase))]
 arms=[hand,other if other!=None else sh+P(-41+6*sin(phase),20+13*cos(phase))]
 return hip,sh,foot,arms,[.21,1.29]
def wire(p,q,w=4):
 line(p,q,w+1.85,0x121828);line(p,q,w,0x7486a5);line(p-.6,q-.6,w*.53,0xddedff)
def scene1(t):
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
 a,b=.99,3.14
 pivot=P(0,390)
 def hold(f):
  th=-.759*cos(pi*ramp(f,a,b))
  if f<=a:th+=.24*(1-cos((a-f)*2.2))
  if f>=b:th-=.76*(1-cos((f-b)*2.07))
  return pivot+P(206*sin(th),206*cos(th))
 g=hold(t);v=(g-hold(t-.01))*35
 wire(pivot,g,4.5);hub(pivot,12);line(pivot+(g-pivot)*.08,pivot+(g-pivot)*.135,6,gold)
 tail=g+P(-32-v.real*1.36+23*sin(5*t),164-abs(v.real)*.34)
 curve(g,g+P(-v.real*.08,69),tail+P(64,-21),tail,4,0xa4b2c8);dot(tail,4,gold)
 def pose(f):
  return hanging(hold(f),36-62*sm(f,1.84,3.22),f*4.5)
 if t<.56:
  run(-308+197*t,688)
 elif t<a:
  u=(t-.56)/(a-.56);p=blendpose(gait(-197.68,688),pose(a),u)
  drawpose(tuple(([v-31j*sin(pi*u)for v in q]if type(q)==list else q-31j*sin(pi*u))if i<4 else q for i,q in enumerate(p)),dx=-33)
 elif t<b:drawpose(pose(t),dx=-42+76*sm(t,2.19,3.1))
 elif t<3.85:
  q=(t-b)/.71
  p=blendpose(pose(b),gait(209,688),q)
  drawpose(tuple(([v-42j*sin(pi*q)for v in k]if type(k)==list else k-42j*sin(pi*q))if i<4 else k for i,k in enumerate(p)),dx=34*(1-q))
 else:
  x=209+98*(t-3.85)
  run(x,688,h=-14*arc(t,3.85,4.13))
 spark(P(210,687),t-3.86,13,9,ice,78)
def scene2(t):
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
  x0=-177+88.5*i
  ang=(.118 if i<4 else .08)*sin((t-.73-i*.88)*3.13-.71)
  return P(x0+106*sin(ang),407+106*cos(ang)+7*cos(i*3.14)+12)
 for i in range(5):
  o=P(-177+88.5*i,406);p=grip(i,t);q=p-12j
  if i==1 and t>2.48:
   age=t-2.48;wire(o,o+P(4*sin(age*8),22));spark(o+22j,age,27,7)
   q+=P(-65*age,480*age*age)
   wire(q-12j,q-P(42*sin(age*8),66))
  else:wire(o,q-11j)
  hub(o,8);dot(q,12,0x101930,1,5.4);dot(q,12,gold,1,3.2);glow(q,24,gold,.13)
 def traverse(t):
  p=max(0,(t-.59)/.89);i=min(4,int(p));q=p-i
  if i==4:q=ramp(t,4.15,4.74)
  a=grip(i,t);prev=grip(i-1,t) if i else a-77
  b=grip(i+1,t) if i<4 else a+73
  dip=arc(t,2.48,3.16)
  sh=ler((a+prev)/2,(a+b)/2,q)+P(0,25+21*sin(pi*q)+4*dip)
  hip=sh+P(-10*cos(p*pi),35)
  feet=[hip+P(-43*cos(pi*p),39+10*sin(p*tau)),hip+P(36*cos(pi*p),40-12*sin(p*tau))]
  if i==0:prev=a-78+31j
  if i==4:b=a+74-3j
  free=ler(prev,sh+P(-14,31),sm(q,0,.42))
  free=ler(free,b,sm(q,.42,1))
  hands=[a,free] if i%2==0 else [free,a]
  hands=[sh+(w-sh)*min(1,54/max(.1,abs(w-sh))) for w in hands]
  return hip,sh,feet,hands,[.32,.76]
 if t<.59:
  q=t/.59;p=blendpose(gait(-292+71*q,690),traverse(.59),q)
  drawpose(p,dx=-12)
 elif t<4.74:drawpose(traverse(t),dx=14*sin(t*4))
 elif t<5.39:
  q=(t-4.74)/.65;p=blendpose(traverse(4.74),gait(253,690),q)
  drawpose(tuple(([v-37j*sin(pi*q)for v in k]if type(k)==list else k-37j*sin(pi*q))if i<4 else k for i,k in enumerate(p)))
 else:run(253+114*(t-5.39),690)
 spark(P(248,689),t-5.39,12,8,ice)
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
 plate(-57,303,32,61,0x172034);beam(P(-52,312),P(-30,312))
 txt('$',-41,333,1,17,0)
 x=keys(t,(0,-222),(.83,-108),(1.16,-101),(5.91,312))
 idle(x,364,t,reach=arc(t,.38,1.2),walk=sin(x/13))
 pay(-68+251j,t-.44,4);spark(P(-42,308),t-.84,13)
 h=keys(t,(0,0),(1.13,0),(1.8,33),(2.07,20),(2.67,65),(2.93,55),(3.51,108),(4.04,106),(4.57,43),(4.79,0))
 gate(49,y,h,0)
 grip=keys(t,(0,592),(1.1,592),(1.8,627),(2.07,592),(2.67,625),(2.93,592),(3.51,632),(3.72,632),(4.4,536))
 wire(P(-33,grip),P(-33,y-215));curve(P(-33,y-215),P(-28,y-241),P(44,y-241),P(49,y-215),4,0xa4b4ce)
 hub(P(-33,y-215),10);dot(P(-33,grip),5,gold)
 for time in [1.79,2.69,3.48,4.78]:spark(P(48,y-h-4),t-time,15,2)
 def pull(t):
  f=(min(632,max(grip,592))-592)/40
  hip=P(-68-6*f,y-60+12*f);sh=hip+P(12-20*f,-36+3*f)
  return hip,sh,[-108+695j,-48+695j],[P(-33,max(592,grip)-6),P(-33,max(592,grip)-26)],[0,0]
 if t<1.1:
  p=blendpose(gait(-233+149*t,y),pull(t),sm(t,.67,1.1))
  drawpose(p,dx=-31)
 elif t<3.67:drawpose(pull(t),dx=-31)
 elif t<4.99:
  x=ler(-78,174,ramp(t,3.67,4.99)**1.22)
  hip=P(x,y-17);sh=hip+33-13j
  dive=hip,sh,[hip-62+12j,hip-59-4j],[sh+45+24j,sh+51-6j],[.08,.22]
  p=blendpose(pull(3.67),dive,sm(t,3.67,4.08));p=blendpose(p,gait(x,y),sm(t,4.59,4.99))
  shadow(P(x,y),68);drawpose(p,off=14,dx=-52+74*sm(t,4.3,4.64),tilt=.29)
  if 4<t<4.84:spark(hip-42+15j,.06+t%.08,7,int(t*20))
 else:run(174+132*(t-4.99),y)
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
 if t<ts[0]:run(-310+75*t/.42,692);return
 if t>=ts[-1]:run(235+(t-ts[-1])*147,692);return
 i=sum(t>=a for a in ts)-1
 x0,y0=top[i];x1,y1=top[i+1]
 a,b=ts[i:i+2]
 if i==3:a=3.36
 q=ramp(t,a,b);x=ler(x0,x1,q);y=ler(y0,y1,q)
 h=sin(pi*q)*(43 if i!=3 else 57)
 def step(u,idx,x,y,h):
  hip=P(x,y-61-h);sh=hip+P(16,-34)
  sw=cos(pi*(idx+u))
  hands=[sh+P(-37*sw,13+16*sw+17*abs(sin(pi*u))),sh+P(37*sw,13-16*sw+17*abs(sin(pi*u)))]
  legs=[hip+P(-43*sin(pi*u)-3*sw,58-33*sin(pi*u)),hip+P(26*sin(pi*u)+3*sw,58-16*sin(pi*u))]
  sl=[1.25*sin(pi*u),.15]
  if idx%2:legs.reverse();sl.reverse()
  return hip,sh,legs,hands,sl
 if i==3 and t<3.36:
  u=ramp(t,2.53,3.36)
  x=-25*sin(pi*u);y=622+7*sin(pi*u);p=sin(pi*u)
  hip=P(x,y-60+31*p);sh=hip+P(14-45*p,-34+19*p)
  feet=[P(x+4,y-3),P(x-14+42*p,y-11-39*p)]
  hands=[sh+P(38,-36*p),sh+P(-39,-25*p)]
  pose=blendpose(step(0,3,0,622,0),(hip,sh,feet,hands,[0,0]),sm(p,0,.64))
  drawpose(pose,off=4-2*p,tilt=-.53*p,bends=(1,-1));spark(P(x,624),t-2.53,18)
 else:
  h-=7*arc(q,0,.22)
  pose=step(q,i,x,y,h)
  if i==0:pose=blendpose(gait(x,y,h=h),pose,sm(q,0,.42))
  if i==5:pose=blendpose(pose,gait(x,y,h=h),sm(q,.6,1))
  drawpose(pose,off=4,tilt=.1,bends=(1,1))
  spark(P(x0,y0),t-a,10,i,glowcolor(i),66)
def glowcolor(i):return ice if i%2 else gold
def climb(x,y,dist,m=False,phase0=0,loss=0,pose=False):
 # Every hand stays fixed at its rung through the loaded half-cycle
 ph=dist/64+phase0
 shift=sin(ph*pi)
 sh=P(x-26+4*shift-loss*19,y-93+3*cos(ph*tau)+loss*11)
 hip=sh+P(-8-6*cos(ph*pi),35)
 hands=[];feet=[]
 for i in range(2):
  u=(ph+i)%2
  reach=64*(u-sm(u,1,2)*2)-42
  hands.append(P(x-17*arc(u,1,2),y-93+reach))
  k=(ph+i+.28)%2
  feet.append(P(x-8-19*arc(k,1,2),y-59+64*(k-2*sm(k,1,2))-7))
 if loss: hands[1]=ler(hands[1],sh-34+25j,loss)
 hands=[sh+(w-sh)*min(1,55/max(.1,abs(w-sh))) for w in hands]
 if pose:return hip,sh,feet,hands,[.36,.26]
 body(hip,sh,feet,hands,m,False,off=1,dx=-18,bends=(1,1),tilt=.08*shift,slant=[.36,.26])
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
 k=sm(u,10.88,12.36)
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
  p=sm(t,5.68,6.2);bag=P(-127+48*p,y-46+14*p-24*arc(t,5.68,6.2))
  spr(case,bag,.5,.15*arc(t,5.68,6.25),anchor=(55,22))
  for j in range(9):
   v=(t-5.63-j*.068)
   if 0<v<2.17:bill(P(-84+v*(50+7*j),y-104-v*(172-9*j)+v*v*159+sin(v*9+j)*9),v*4+j,sat(2.1-v))
  if t<6.23:
   hip=P(-114-24*p,y-67);sh=hip+P(4,-37)
   grip=ler(bag,sh-7+23j,sm(t,5.91,6.1))
   pose=(hip,sh,[hip-14+64j,hip+10+64j],[grip,ler(sh+26+7j,P(-114,y-134),p)],[0,0])
   drawpose(blendpose(pose,climb(-114,y,0,True,pose=True),sm(t,5.94,6.23)),m=True,dx=-18*p,bends=(1,1))
  elif t<9.31:
   climb_amt=keys(t,(6.23,0),(7.44,111),(7.87,26),(8.72,91),(9.31,0))
   climb(-114,y-climb_amt,climb_amt,True,0,arc(t,8.8,9.42))
   spark(P(-114,y-climb_amt-112),t-7.46,11);spark(P(-114,y-climb_amt-112),t-8.76,15)
  else:
   p=sm(t,9.31,9.68)
   q=sm(t,10.18,11.53)
   hip=P(-145,y-62+p*23);sh=hip+P(9+15*p+11*q,-35+6*p+16*q+sin(t*5)*1.8)
   f1=P(-114,y-4);f2=P(-165,y-3)
   arms=[ler(P(-114,y-105),P(-110,y-18),p),ler(P(-114,y-128),P(-75,y-26),p)]
   end=(hip,sh,[f1,f2],arms,[0,0])
   start=climb(-114,y,0,True,loss=.45,pose=True)
   pose=blendpose(start,end,p)
   knees=[ler(joint(start[0],start[2][i],34,-1),z,p)for i,z in enumerate([P(-119,y-32),P(-138,y-6)])]
   drawpose(pose,m=True,off=q*11,dx=-25,knees=knees,bends=(1,1))
   spark(P(-135,y-3),t-9.48,22,1)
 # Pull up, plant a knee, stand, then enter the doorway
 if t<10.22:
  base=715-594*(.23*ramp(t,0,5.25)+.77*sm(t,-.44,6.25)/sm(5.25,-.44,6.25)) if t<5.25 else 121-607*(.53*ramp(t,5.25,10.22)+.47*sm(t,5.25,10.22))
  climb(105,base,715-base)
 else:
  q=sm(t,10.22,10.7);a=sm(t,10.67,11.28)
  hip=ler(P(68,-545),P(89,-602),q);hip=ler(hip,P(124,-673),a)
  sh=ler(hip+P(9,-36),hip+P(30,-22),arc(t,10.21,11.29))
  feet=[ler(hip+23+54j,P(141,-615),sm(t,10.56,11.18)),ler(hip-18+47j,P(105,-615),a)]
  hands=[ler(P(106,-613),sh+29+34j,a),ler(P(118,-613),sh-17+47j,a)]
  p=blendpose(climb(105,-486,1201,pose=True),(hip,sh,feet,hands,[0,.36*(1-a)]),sm(t,10.22,10.61))
  x=124+91*sm(t,11.34,13.89)
  p=blendpose(p,gait(x,-612,40),sm(t,11.33,11.73))
  c.push_group();drawpose(p,dx=-48,nam=1-sm(t,12.54,13.19));c.pop_group_to_source();c.paint_with_alpha(1-sm(t,12.67,13.83))
  glow(P(199,-697),124,0xfff3ca,.78*sm(t,12.3,13.94),1.3)
cuts=(0,5.25,11.25,17.25,23.25,37.5)
def frame(n):
 global T,stage,CX,CY,ZOOM,labels,c
 T=n/60;stage=sum(T>=t for t in cuts)-1;t=T-cuts[stage];dur=cuts[stage+1]-cuts[stage]
 labels=[]
 target=[(146,166),(149,154),(95,160),(140,152),(0,0)][stage]
 CX=ler(-target[0],target[1],.44*ramp(t,0,dur)+.56*sm(t,0,dur))
 CY=0;ZOOM=1+.038*sin(pi*t/dur)**2
 if stage==4:
  CY=keys(t,(0,0),(.65,-9),(5.25,-554),(8.98,-874),(10.92,-988),(14.25,-988))
  CX=keys(t,(0,0),(6,0),(9.81,2),(12.9,34))
  ZOOM=1+.076*arc(t,5.25,9.75)+.06*sm(t,11.48,14.25)
 for at in (1.02,3.85,7.73,16.03,19.78,28.5,32.73,34.5):
  dt=T-at
  if 0<=dt<.4:
   scale=1 if at!=28.5 else 2.4
   CX+=scale*2.7*sin(dt*100)*exp(-dt*9);CY+=scale*3.9*sin(dt*79)*exp(-dt*9)
   ZOOM+=.022*scale*arc(dt,0,.31)
 surf=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(surf)
 c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
 background()
 c.save();c.translate(270,480);c.scale(ZOOM,ZOOM);c.translate(-CX,-480-CY)
 [scene1,scene2,scene3,scene4,tower_race][stage](t)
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
 if abs(T-28.5)<.22:rect(0,0,540,960,0xffdb93,.26*max(0,1-abs(T-28.5)/.18))
 if T>37.19:rect(0,0,540,960,0x040712,sm(T,37.19,37.51))
 surf.flush()
 return surf
if __name__=='__main__':
 assets()
 if sys.argv[1]=='test':
  os.makedirs('review',exist_ok=True)
  for i in (6,65,166,338,455,508,746,858,925,958,1116,1208,1320,1440,1600,1708,1825,1912,2008,2076,2138,2200):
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
