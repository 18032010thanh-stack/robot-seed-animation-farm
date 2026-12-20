from wings import *
import cairo, random, subprocess, sys
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def rgb(n):return (n>>16&255)/255,(n>>8&255)/255,(n&255)/255
def ink(h,a=1):
 if isinstance(h,int):c.set_source_rgba(*rgb(h),a)
 else:c.set_source(h)
def grad(x,y,u,v,*cols):
 g=cairo.LinearGradient(x,y,u,v)
 for j,h in enumerate(cols):g.add_color_stop_rgb(j/(len(cols)-1),*rgb(h))
 return g
def xy(p):return p.real,p.imag
def rect(x,y,w,h,color,a=1):
 ink(color,a);c.rectangle(x,y,w,h);c.fill()
def line(p,q,w,col,a=1):
 ink(col,a);c.set_line_width(w);c.move_to(*xy(p));c.line_to(*xy(q));c.stroke()
def poly(ps,col,a=1):
 ink(col,a);c.move_to(*xy(ps[0]))
 for p in ps[1:]:c.line_to(*xy(p))
 c.close_path();c.fill()
def dot(p,r,col,a=1):
 ink(col,a);c.arc(*xy(p),r,0,tau);c.fill()
def haze(p,w,h,col,a):
 c.save();c.translate(*xy(p));c.scale(w,h)
 g=cairo.RadialGradient(0,0,0,0,0,1)
 for i,factor in [(0,1),(.32,.56),(.66,.14),(1,0)]:g.add_color_stop_rgba(i,*rgb(col),a*factor)
 rect(-1,-1,2,2,g);c.restore()
def plume(p,end,width,col,edge=INK,shade=.48):
 v=end-p;n=1j*v/max(1,abs(v))*width
 c.move_to(*xy(p))
 c.curve_to(*xy(p+.22*v+n*.81),*xy(p+.83*v+n),*xy(end))
 c.curve_to(*xy(p+.79*v-n*.24),*xy(p+.34*v-n*.95),*xy(p))
 ink(col);c.fill_preserve();ink(edge,shade);c.set_line_width(.85);c.stroke()
 line(p,mix(p,end,.83)+n*.18,.68,edge,.27)
def wing(root,spread,flap,white,far=False,small=False):
 c.save();c.translate(*xy(root))
 if far:c.scale(1-.18*spread,1);c.translate(9,-5)
 # Sweep the leading edge and fan the primaries about the carpal joint.
 if far and spread>.001:
  # As the flyer turns parallel to the tower, foreshorten the far wing.
  reach=min(1,max(.09,(130-root.real)/195))
  reach=mix(reach,1,s(-root.imag,838,949))
  width=1-(1+.83*reach)*spread
  c.scale(width if abs(width)>.01 else .01,1)
 c.rotate(spread*(.29+.74*flap))
 if small:c.scale(.7,.7)
 a=P(-32-18*spread,-55+39*spread)
 b=P(-75-26*spread,-90+50*spread)
 fill=(0xa0a9bd if far else 0xf6f7fc) if white else (0x393d49 if far else 0x888d9b)
 shade=(0x5e667a if far else 0xa7b1c4) if white else (0x262931 if far else 0x515565)
 poly([0j,a,b,b-10+47j,a+56j,22j],shade)
 for j in range(12):
  v=j/11
  start=mix(b,0j,v)+P(-4,-9*sin(pi*v))
  end=mix(P(-88+68*v-19*sin(pi*v),49+29*sin(pi*v)-20*v),P(-209+176*v,-56+98*v+36*sin(pi*v)),spread)
  plume(start,end,13+4*spread,shade if j%3==2 else fill)
 for j in range(9):
  v=j/9
  start=mix(b,0j,v)-sin(pi*v)*9j
  end=start+P(-10-43*spread,55-33*spread)
  plume(start,end,13,fill,shade,.91)
 line(0j,a,10,fill);line(a,b,8,fill)
 c.restore()
def feather(t,p,angle,length=27,white=False):
 u=length*unit(angle);line(p-u*.13,p+u,.95,0xbbc0cf)
 plume(p,p+u,length*.24,WHITE if white else 0x989cac,0x393948)
def actor(t,i):
 j=body(t,i);white=i==2;root=j['shoulder']-6+9j
 folded=i<2 and t>=CUT[i]
 base=19.1 if white else 31.54+(i-3)*.64
 sp=s(t,16.4,17.97) if white else (s(t,base-.78,base+.03) if i>=3 else 0)
 flap=.48+.24*sin(3*t) if t<base-.65 else cos((t-base+.06)*3.06)*(.99-.67*s(t,25,27) if white else .93)
 if white and 17.95<t<18.6:flap=mix(.48+.24*sin(3*t),cos((t-base+.06)*3.06),s(t,17.95,18.6))
 if not folded:
  wing(root,sp,flap,white,True)
  # Keep the leading silhouette and knees legible through the downstroke.
  if flight_age(t,i)>=0:wing(root,sp,flap,white)
 col=WHITE if white else 0x9398a5
 if white:haze(j['shoulder'],84,101,0xc6d8fc,.16)
 for b,clr in [('back_',0xaeb7c7 if white else 0x505461),('front_',col)]:
  def stroke(a,d,w):
   line(j[a],j[d],w+2.3,INK);line(j[a],j[d],w,clr)
  if b=='front_':
   stroke('hip','shoulder',9);stroke('shoulder','head',5)
   dot(j['head'],13,INK);dot(j['head'],11.6,clr)
   dot(j['head']-3-4j,6,WHITE,.07 if not white else .4)
  stroke('hip',b+'knee',6.1);stroke(b+'knee',b+'ankle',5.3);stroke(b+'ankle',b+'toe',5.2)
  stroke('shoulder',b+'elbow',5.7);stroke(b+'elbow',b+'wrist',4.9)
  dot(j[b+'wrist'],3.6,clr)
 if not folded and flight_age(t,i)<0:wing(root,sp,flap,white)
 if white and 6.58<t<11.33:
  side=j['front_wrist']
  path=mix(P(-104,-180)+P(-43,-7)*sin(2.3*(t-6.58)),side,s(t,6.58,8.69))
  if t>9.07:path+=P(52*(t-9.07),32*(t-9.07)**2)
  feather(t,path,-1.08+.57*sin(5*t),27)
def dove(t):
 p=bird(t)
 q=s(t,9.1,9.6)*(1-s(t,10.89,11.18))
 v=cos(13.9*t)*(1-q)
 c.save();c.translate(*xy(p));c.rotate(-.42*pulse(t,11,14)+.22*pulse(t,8.13,9.59))
 haze(0j,49,39,WHITE,.28)
 poly([-25-5j,-9-9j,6-12j,9-7j,1-2j,-8-4j,-16-3j],WHITE)
 dot(6-11j,5,WHITE);dot(7.4-12j,.86,INK)
 poly([10-12j,16-10j,10-9j],WHITE)
 for j in range(5):
  end=P(-18-j*3.5,-5-32*v+j*2)
  plume(-3-7j,mix(end,-14-7j,q),5.8,WHITE,0xafb2bd,.5)
 if q>.5:line(-2-4j,-2+0j,1,WHITE)
 c.restore()
def sky(t,x,y,z):
 # Distant skyline is in camera space with a small parallax shift.
 dawn=s(-y,400,920)
 rect(0,0,540,960,grad(0,0,0,960,0x06070b,0x11121a,0x2e303c,0x13141b,0x050607))
 if dawn:
  c.save();c.set_source(grad(0,0,0,960,0x080b14,0x363e51,0xbabecd,0x2e343f,0x090b11));c.paint_with_alpha(dawn);c.restore()
  sun=P(405-x*.12,403+(y+880)*-.15)
  haze(sun,283,258,WHITE,.58*dawn);dot(sun,57,WHITE,dawn*.88)
 for row in range(3):
  for n in range(-4,20):
   k=n+31*row
   u=n*55-x*(.052+row*.051)
   v=302+row*91+96*cos(k*42.8)-.32*(y+130)
   rect(u,v,54,800,[0x1f222d,0x171923,0x101117][row])
   rect(u,v,7,785,0x060711,.43)
   line(P(u+12,v),P(u+12,v-27),1.1,INK)
   dot(P(u+12,v-27),1.2,RED,.72)
   for j in range(5):
    if (j+k)%3:line(P(u+18,v+9+8*j),P(u+40,v+9+8*j),.92,milk,.13)
 haze(P(281,448-.32*(y+112)),680,139,0xbac0cc,.19)
milk=0xe5e8ee
def mill(t,x,y,z):
 lo=x-315/z;hi=x+315/z
 for n in range(-11,5):
  u=330*n+76+.19*x
  if lo-427<u<hi+100:
   rect(u,-374,26,340,0x0b0b10);rect(u+22,-372,2,340,0x303139)
   for a in [0,8]:
    c.move_to(u,-340+a);c.curve_to(u+122,-269+a,u+251,-281+a,u+330,-343+a);ink(0x090a0d);c.set_line_width(2);c.stroke()
   line(P(u,-365),P(u+330,-365),14,0x09090d)
   for j in [0,1]:
    l=P(u+90+153*j,-351)
    poly([l-6,l+6,l+134+360j,l-134+360j],0xc9d2ea,.043)
    line(l-11,l+11,3,0xb0b5c2);haze(l,53,45,milk,.23)
    haze(l+244j,122,171,0xc0cee9,.08)
   for j in range(3):dot(P(u+13,-230+j*8),1.5,RED,.66)
 # Background factory lanes below the light rig.
 if y>-580:
  for j in range(3):
   v=-44+15*j
   rect(lo,v,hi-lo,17,0x121319+j*0x050506)
   for n in range(-30,12):
    u=n*99+(belt(t)*.57+31*j)%99
    if lo-42<u<min(hi+42,100):
     line(P(u,v),P(u+11,v-59),2,0x41424c,.55)
     dot(P(u+13,v-64),5,0x53545e,.57)
     poly([P(u+6,v-47),P(u-27,v-82),P(u-21,v-19)],0x373945,.76)
 for n in range(-17,6):
  u=n*191+5
  if lo-210<u<hi:
   rect(u,0,192,560,grad(0,0,0,335,0x292a33,0x0d0e11,0x040408))
   rect(u,40,184,300,0x08090d)
   line(P(u,43),P(u+181,230),8,0x111217)
   line(P(u,230),P(u+181,43),8,0x111217)
   for j in range(6):dot(P(u+20+j*14,23),2,0x464653)
   line(P(u,32),P(u+185,32),2,0x36363d)
 rect(lo,0,hi-lo,13,0x292931)
 for n in range(int(lo/32)-2,int(hi/32)+1):
  u=n*32+belt(t)%32
  line(P(u,1),P(u-4,11),2,INK)
  dot(P(u+13,6),1.4,0x626575)
 line(P(lo,0),P(hi,0),1.7,0x8c8e98)
 for n in range(-28,10):
  u=91*n
  if lo<u<hi:
   for j in range(2):
    a=P(u+j*9,24)
    line(a-5-4j,a,2,RED,.64);line(a-5+4j,a,2,RED,.64)
def tower(t):
 x=138
 rect(x,-652,110,508,grad(x,0,x+110,0,0x585864,0x22232a,0x121217,0x0b0c11,0x21222c))
 for j in range(9):
  y=-640+54*j
  rect(x,y,106,4,0x090a0b)
  for n in [9,93]:dot(P(x+n,y+10),2,0x61616c)
  for n in range(4):line(P(x+29,y+11+6*n),P(x+69,y+11+6*n),3,0x08090d)
 rect(x-8,-174,126,29,0x0d0e14)
 for n in range(10):
  u=x-8+n*12
  poly([P(u,-150),P(u+7,-150),P(u+13,-165),P(u+6,-165)],0x77303b)
 line(P(x-9,-145),P(x+117,-145),2.7,RED)
 haze(P(x+38,-144),122,51,RED,.24)
 for j in [0,1]:
  u=x+10+90*j
  rect(u-4,-678,8,26,INK)
  dot(P(u,-679),4,RED);haze(P(u,-679),34,34,RED,.48+.24*sin(t*6))
 line(P(139,-649),P(139,-173),2,0x797984)
 for n in range(6):
  p=P(125,-578+n*77)
  line(p,p+13,2,INK);line(p-9j,p+9j,2,RED);haze(p,20,40,RED,.32)
def wound(t,i):
 q=t-CUT[i]
 if q<0 or q>4.3:return
 j=body(t,i)
 root=j['shoulder']-7+8j
 fade=1-s(q,2.8,4.3)
 dark=0x960d22
 dot(root,5,dark,fade)
 dot(root-1,3.2,0xff3146,fade)
 trail=mix(root,j['hip']-5,.95*s(q,0,.66))
 line(root,trail,3.3,0xcd0f2b,fade)
 dot(trail,2.35,RED,fade)
 # Short arc from the detached wing, then slower drops off the moving back.
 for n in range(19):
  a=q-(n%4)*.017
  if 0<a<.85:
   p=P(-13,-91)+P(-62-(n*47)%232,-131+(n*79)%241)*a+334j*a*a
   if p.imag<0:
    v=P(-112-(n*47)%187,-113+(n*79)%241+668*a)
    line(p-v*.031,p,2+n%4,0xec1231 if n%3 else dark,1-s(a,.46,.83))
 for n in range(7):
  start=.21+n*.188
  a=q-start
  if not 0<=a<1.44:continue
  h=body(CUT[i]+start,i)
  at=mix(h['shoulder']-8+10j,h['hip']-5,s(start,0,.66))
  ground=(-at.imag/369)**.5
  x=at.real-23*min(a,ground)+belt(t)-belt(t-min(a,ground))
  if a<ground:
   p=P(x,at.imag+369*a*a)
   line(p-6j,p,3.6,RED);dot(p,2.5,dark)
  else:
   v=a-ground
   line(P(x-6,-1),P(x+4,-1),3.5,dark,1-s(v,.36,.95))
   dot(P(x,-1),2.1,RED,1-s(v,.36,.95))

def knife(t):
 at=min(CUT,key=lambda k:abs(k-t))
 q=t-at
 alarm=s(q,-1.15,-.37)*(1-s(q,.12,.56))
 height=143*s(q,-.21,.08)*(1-s(q,.22,.64))
 rect(-41,3,44,50,0x090a0c)
 for i in range(3):
  a=P(-32+13*i,28)
  dot(a,3,RED,.3+.7*alarm)
 rect(-27,-height,14,height+3,grad(-27,0,-13,0,0x73727a,0x17181c,0x43434c))
 for i in range(3):
  a=P(-21,-height+8+17*i)
  if a.imag<1:line(a-4,a+4,2,RED)
 line(P(-31,-height+1),P(-9,-height-5),3.6,RED)
 haze(P(-20,-height),49,57,RED,.44+.32*alarm)
 if alarm:line(-20+0j,-20-160j,1.1,RED,.76*alarm)
 if 0<=q<.79:
  haze(-18-99j,85,99,RED,.58*exp(-7*q))
  for i in range(28):
   a=unit(i*43)*(112+97*cos(i))*q
   v=-18-96j+a+352j*q*q
   if v.imag<0:line(v,v-a*.125,1.2,0xffac89,1-q/.79)
 for at in CUT[:2]:
  v=t-at
  if 0<=v<3.7:
   if v<1.25:
    p=P(-9-81*v,-94+235*v*v)
    c.save();c.translate(*xy(p));c.rotate(-1.31*v);wing(0j,.08,0,False);c.restore()
   for i in range(34):
    p=P(-33-51*cos(3*i),-149+58*sin(i*17))+v*P(119*sin(i*43)-53,-86*cos(i*5))+P(17*sin(4*v+i),v*v*(41+i*1.97))
    feather(t,p,sin(i*47+v*4)+v*1.46,8+i%19)
def draw(frame):
 global c
 t=frame/60
 surface=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920)
 c=cairo.Context(surface);c.scale(2,2);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 x,y,z=camera(t)
 for ct in CUT:
  if ct<t<ct+.29:y+=4.5*exp(-11*(t-ct))*cos((t-ct)*108)
 sky(t,x,y,z)
 c.save();c.translate(270,480);c.scale(z,z);c.translate(-x,-y)
 mill(t,x,y,z);tower(t)
 for i in range(12):
  p=center(t,i)
  if abs(p.real-x)<301/z+241 and abs(p.imag-y)<550/z+223:
   if p.imag> -100:haze(p.real+0j,55,7,INK,.84)
   actor(t,i)
 if 8.04<t<30.16:dove(t)
 knife(t)
 for i in range(2):wound(t,i)
 c.restore()
 for i in range(59):
  p=P((i*303.7-.29*x-7*t)%550-5,(i*67.48-.41*y+8*t)%990-2)
  dot(p,.4+.47*(i%3),WHITE,.15+.10*sin(1.7*t+i))
 for v,d in ((0,241),(960,-218)):
  g=cairo.LinearGradient(0,v,0,v+d)
  g.add_color_stop_rgba(0,.005,.006,.011,.89);g.add_color_stop_rgba(1,.01,.01,.02,0)
  rect(0,v,540,d,g)
 c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL);c.set_font_size(9)
 ink(WHITE,.28)
 for i,ch in enumerate('WILLFORGE'):c.move_to(222+11*i,843);c.show_text(ch)
 rect(0,0,540,960,INK,s(t,37.43,38))
 surface.flush()
 return surface
if __name__=='__main__':
 if sys.argv[1]=='board':
  Path('board').mkdir(exist_ok=True)
  for n,t in enumerate(STILLS):draw(round(t*60)).write_to_png(f'board/{n:02}.png')
 else:
  i=int(sys.argv[1])
  proc=subprocess.Popen(('ffmpeg -nostdin -v error -y -f rawvideo -pixel_format bgra -video_size 1080x1920 -framerate 60 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -threads 2 -crf 16 -g 60 part%d.mp4'%i).split(),stdin=subprocess.PIPE)
  for n in range(i*FRAMES//2,(i+1)*FRAMES//2):
   surf=draw(n);proc.stdin.write(surf.get_data())
  proc.stdin.close()
  if proc.wait():raise SystemExit(1)
