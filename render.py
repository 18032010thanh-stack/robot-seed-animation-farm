"""Native Cairo render for GitHub Actions."""
import subprocess
import sys
from pathlib import Path
from math import pi,sin,cos,tau
import cairo
import wings_art as art
from wings_art import line, rect, grad, poly, dot, haze
from scene import *

AMBER=0xeeb766
RED=0xf33648
WHITE=0xf6f3e9
COAL=0x07080c
STEEL=0x657083

def text(word,p,size,color,alpha=1):
 art.c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
 art.c.set_font_size(size)
 art.ink(color,alpha);art.c.move_to(p.real-art.c.text_extents(word).x_advance/2,p.imag)
 art.c.show_text(word)

def boltz(p):
 dot(p,3,COAL);dot(p-1j,1.25,STEEL)

def cable(a,b,color=0x66727e):
 line(a,b,5,COAL);line(a,b,2.35,color)

def floor():
 for n in range(-10,14):
  x=n*92
  rect(x,0,91,380,grad(0,0,0,234,0x333645,0x141821,0x06070a))
  rect(x+6,41,78,171,0x08090c)
  line(P(x+11,46),P(x+79,195),4,0x171923)
  line(P(x+79,46),P(x+11,195),4,0x171923)
  for j in (9,78):boltz(P(x+j,11))
  line(P(x,0),P(x+91,0),2,0x7e8798)
  line(P(x+13,20),P(x+63,20),1.9,0x4d4f5c)
 line(-940+27j,1310+27j,2,0x3c4358)

def back(t,x,y):
 # City silhouette above and tunnel structure below share one world scale.
 rect(0,0,540,960,grad(0,0,0,960,0x070910,0x303643,0x141820,0x050607))
 p=P(384-.08*x,258-.08*y)
 haze(p,352,334,0xe3e5e9,.20);dot(p,27,0xc8ccd6,.53)
 for d in range(3):
  for i in range(-3,14):
   px=63*i-(.05+d*.055)*x
   py=268+65*d+62*cos((i+d*84)*39.8)-.53*(y+121)
   rect(px,py,62,705,[0x242934,0x1b202c,0x121721][d])
   rect(px,py,7,705,0x0c1019,.66)
   for j in range(8):
    if (j+i)%4:line(P(px+14,py+14+j*22),P(px+42,py+14+j*22),1.1,STEEL,.29)
   if i%3==0:dot(P(px+18,py-1),1.5,RED,.6)
 haze(P(246,415-.21*y),547,118,0xe0cad1,.13)

def tunnel(t):
 for i in range(-8,12):
  x=i*122+61
  rect(x,-303,18,303,0x11141b)
  line(P(x+14,-302),P(x+14,0),1.5,0x4d5260)
  cable(P(x,-217),P(x+121,-303),0x343a47)
  cable(P(x,-303),P(x+121,-221),0x292e3b)
  light=P(x+64,-275)
  line(light-10,light+10,3,0xe1e4ee,.83)
  haze(light,60,47,WHITE,.28)
  poly([light-9,light+9,light+122+264j,light-122+264j],0xf1f2f7,.062)
 for i in range(48):
  p=P(((i*141.67-t*8) % 2071)-801,-7-(i*63.772+t*(8+i%3))%286)
  dot(p,.54+i%4*.31,WHITE,.16+.11*sin(t+i))

def gate(t):
 lift=hoist(t);base=-lift
 # A narrow sectional tower exposes the opening and external stop.
 rect(-15,-397,54,248,grad(-15,0,39,0,0x414756,0x171a23,0x242631))
 for i in range(8):
  py=-382+i*28
  line(P(-15,py),P(39,py),1.4,0x08090c)
  boltz(P(30,py+9))
 for x in (-20,42):
  rect(x,-198,8,199,0x282d38);line(P(x+1,-197),P(x+1,-1),1.2,0x687179,.62)
 rect(-12,-198,52,198+base,grad(-10,0,38,0,0x5f697b,0x353945,0x737989))
 for j in range(9):
  py=base-11-j*22
  if py>-198:
   line(P(-11,py),P(38,py),3,0x292d37)
   boltz(P(29,py+5))
 rect(-17,base-15,63,15,0x1f242b)
 for j in range(5):
  x=-17+j*12
  poly([P(x,base-2),P(x+6,base-2),P(x+12,base-12),P(x+6,base-12)],AMBER,.67)
 locked=s(t,24.06,24.44)
 seen=hold(t,10.7,12.15,15.31,16.07)
 light=WHITE if locked>.55 else AMBER
 haze(P(47,-140),55+22*seen,64,light,.21+.31*seen+.37*locked)
 # The external lever swings a distinct pin underneath the guide shoe.
 pin=P(68,-138)
 rect(41,-153,40,30,0x32343c)
 rect(44,-146,16,12,0x101217)
 bolt=mix(P(66,-140),P(23,-140),locked)
 line(bolt,P(71,-140),8,light,.96)
 dot(bolt,4.1,light)
 lever=pin+31*unit(-.61-2.14*locked)
 line(pin,lever,4,STEEL)
 dot(lever,4.4,light);boltz(pin)
 dot(P(17,-396),4,RED);haze(P(17,-396),39,35,RED,.52)
 if locked>0:
  line(P(-16,base-2),P(42,base-2),2.7,light,locked)
  haze(P(12,-26),66,146,WHITE,.14*locked)

def rope(t):
 lift=hoist(t)
 shoe=P(-11,-57-lift)
 a=P(-24,-226);b=P(-53,-226);d=P(-54,-66)
 for u,v in ((shoe,a),(a,b),(b,d)):
  cable(u,v)
 for p in (a,b,d):
  dot(p,9,0x262b37);dot(p,6,0x64717f);boltz(p)
 start=draw_end(t)-(103*s(t,16.35,17.75) if t<=26.2 else 103)
 slack=s(t,25.95,27.35)
 pts=[mix(start,d,i/16)+1j*(33*slack+10*pulse(t,2.24,3.18)+14*pulse(t,8.09,9.01))*sin(pi*i/16) for i in range(17)]
 for a,b in zip(pts,pts[1:]):cable(a,b,0xa2a7a9 if lift>10 else 0x707580)
 for j in (0,42,96):
  p=draw_end(t)-j
  if p.real>=start.real:line(p-5,p+5,5,AMBER,.46 if slack<.3 else .25)

def figure(p,color,*,wing=None,soft=0):
 c=art.c;hip=p['hip'];sh=p['shoulder'];head=p['head']
 if soft:
  haze(head,36,29,WHITE,soft)
 if wing:
  spread,flap,facing=wing
  root=sh-7+11j
  c.save();c.translate(root.real,root.imag)
  # The close wing banks away from the wall on the far side.
  c.scale(facing*(.7+.29*s(root.imag,-340,-182)),.92)
  art.wing(0j,spread,flap,True,True)
  art.wing(0j,spread,flap,True)
  c.restore()
 def limb(a,b,w,k):
  line(p[a],p[b],w+2.1,COAL);line(p[a],p[b],w,k)
 for b,k in (('back_',0xa3a7ae if wing else 0x6e7686),('front_',color)):
  if b=='front_':
   limb('hip','shoulder',8.3,k);limb('shoulder','head',4.9,k)
   dot(head,12.8,COAL);dot(head,11.1,k);dot(head-3-4j,4.8,WHITE,.23)
  for a,d,w in [('hip',b+'knee',6.3),(b+'knee',b+'ankle',5.4),(b+'ankle',b+'toe',4.7),('shoulder',b+'elbow',5.8),(b+'elbow',b+'wrist',4.6)]:
   limb(a,d,w,k)
  dot(p[b+'wrist'],3.15,k)

def dust(t,x,y,at,metal=False):
 a=t-at
 if not 0<a<.68:return
 for i in range(31):
  speed=78+i%8*17
  v=unit(i*43.1)*(speed*a)+1j*169*a*a
  p=P(x,y)+v
  if p.imag<4:
   line(p-v*.04,p,1+i%4*.36,AMBER if metal else STEEL,(1-a/.68)*.75)
 if metal:haze(P(x,y),96,48,AMBER,.48*(1-a/.68))

def draw(n):
 t=n/FPS;canvas=cairo.ImageSurface(cairo.FORMAT_RGB24,540,960)
 c=art.c=cairo.Context(canvas);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 x,y,z=camera(t)
 for at in (2.65,8.45,24.25):
  a=t-at
  if 0<a<.27:y+=3.3*cos(103*a)*(1-a/.27)**3
 back(t,x,y)
 c.save();c.translate(270,480);c.scale(z,z);c.translate(-x,-y)
 tunnel(t);floor()
 gate(t)
 rope(t)
 lead,peer,last=workers(t)
 for p in (last,peer,lead):
  haze(P(p['hip'].real,1),47,8,COAL,.87)
 figure(peer,0x9197a2);figure(last,0xadb0b8)
 figure(lead,0xd7d7d8,soft=.15*hold(t,10.85,12.27,17.1,18.3))
 pl,spread,flap=flyer(t)
 turn=mix(1,-1,s(t,10.73,14.3))+2*s(t,27.41,28.97)
 figure(pl,WHITE,wing=(spread,flap,turn if abs(turn)>.025 else .025),soft=.20)
 for j,at in enumerate((2.65,8.45,24.25)):
  dust(t,23,-141 if j==2 else 0,at,True)
 dust(t,-181,-1,8.89)
 c.restore()
 for y,d in ((0,192),(960,-204)):
  fog=cairo.LinearGradient(0,y,0,y+d)
  fog.add_color_stop_rgba(0,.005,.007,.012,.83)
  fog.add_color_stop_rgba(1,0,0,0,0)
  rect(0,y,540,d,fog)
 text('W I L L F O R G E',P(270,878),10,WHITE,.45)
 rect(0,0,540,960,COAL,s(t,37.57,38))
 canvas.flush()
 return canvas

if __name__=='__main__':
 if sys.argv[1]=='board':
  Path('board').mkdir(exist_ok=True)
  for i,t in enumerate(SAMPLES):draw(round(t*FPS)).write_to_png(f'board/{i:02d}.png')
 else:
  name,start,end=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
  assert 0<=start<end<=FRAMES
  args=('ffmpeg -nostdin -v error -y -f rawvideo -pixel_format bgr0 -video_size 540x960 -framerate 60 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 16 -threads 2 -preset veryfast -g 60 -an '+name+'.mp4').split()
  with subprocess.Popen(args,stdin=subprocess.PIPE) as p:
   for i in range(start,end):p.stdin.write(draw(i).get_data())
   p.stdin.close()
   if p.wait():raise SystemExit(1)
