"""Native Blender mesh rendering of contact-driven props. Uses R05 scene/UI style."""
from math import sin,cos,pi,exp,hypot
import random
def draw_prop(ns,p,f,name):
 poly,line,path,ellipse,mix=(ns[k] for k in ('poly','line','path','ellipse','mix'))
 y,w,h,top=p['y'],p['w'],p['h'],p['top'];L=p['left'];kind=p['kind'];z=-.68
 col={'bag':(114,89,68),'metal':(107,112,116),'concrete':(100,99,92)}[kind]
 def edge(yy):return L+p['swing']*((yy-top)/h)+p['dent']*exp(-((yy-p['hit_y'])/40)**2)
 def far(yy):return L+w+p['swing']*((yy-top)/h)+p['dent']*.14*exp(-((yy-p['hit_y'])/50)**2)
 if kind in ('bag','metal'):
  anchor=(L+w/2,top-164);x2=(edge(top)+far(top))/2
  for j in range(12):
   u=j/12;xx=anchor[0]+(x2-anchor[0])*u;yy=anchor[1]+(top-anchor[1])*u
   ellipse(xx,yy,5,8,(120,110,95),z-.02,16);ellipse(xx,yy,2.4,4,(26,25,24),z-.01,12)
  line((anchor[0],anchor[1]),(anchor[0]+48,anchor[1]),9,(65,64,59),-1)
  line((anchor[0]+48,anchor[1]),(anchor[0]+48,1347),10,(48,48,46),-1)
  line((anchor[0]+22,1345),(anchor[0]+73,1345),7,(69,66,60),-1)
 # segmented surface retains mass and shows light wrapping curved material
 bot=top+h
 if p['broken']:bot=1347;top=top+h*.76
 for j in range(20):
  a=j/20;b=(j+1)/20
  q=[(edge(yy)+(far(yy)-edge(yy))*a,yy) for yy in [top+(bot-top)*i/16 for i in range(17)]]
  q += [(edge(yy)+(far(yy)-edge(yy))*b,yy) for yy in [top+(bot-top)*i/16 for i in range(16,-1,-1)]]
  shade=.34+.66*sin(pi*(j+.5)/20)**.7
  c=mix((24,24,25),col,shade)
  if 1<=j<=3:c=mix(c,(155,119,69),.27)
  poly(q,c,z+j*.0001)
 if not p['broken']:
  ellipse((edge(top)+far(top))/2,top,(far(top)-edge(top))/2,10,mix(col,(142,127,103),.3),z+.04)
  if kind=='bag':
   ellipse((edge(bot)+far(bot))/2,bot,(far(bot)-edge(bot))/2,8,mix(col,(23,23,24),.55),z+.04)
   for yy in (top+17,bot-17):
    line((edge(yy)+4,yy),(far(yy)-4,yy),2,(136,118,98),z+.05)
   for j in range(19):
    yy=top+15+j*(h-30)/18
    line((edge(yy)+7,yy),(edge(yy)+13,yy+3),1.5,(146,124,97),z+.06)
  else:
   for yy in range(int(top+35),int(bot),42):
    line((edge(yy),yy),(far(yy),yy),1.5,(62,61,59),z+.04)
 if p['damage']>5:
  # opening leather seam / accumulating permanent metal and concrete fracture.
  y0=p['y']+(p['hit_y']-p['y'])*.3
  rr=random.Random(96+f['day']+len(name))
  q=[(L+w*.20,y0-38)]
  for j in range(min(7,2+int(p['damage']/3))):
   q.append((L+w*(.20+rr.uniform(-.15,.45)),y0-26+j*12))
  path(q,4 if kind=='bag' else 3,(26,23,22),z+.08);path([(x+2,y) for x,y in q],1,(144,117,78),z+.09)
 if p['broken']:
  path([(L,top+10),(L+w*.27,top-9),(L+w*.55,top+20),(L+w,top-7)],5,(44,42,38),z+.1)
 # deterministic debris flight with gravity and floor collision, no random re-seed per frame
 for hit,x,yy,strength in p['pieces']:
  dt=(f['n']-hit)/60
  if dt<0 or dt>2.5:continue
  rr=random.Random(hit*17+len(name))
  for j in range(26 if strength>2 else 5):
   speed=rr.uniform(40,240)*strength;vx=speed*rr.uniform(-.25,1);vy=-speed*rr.uniform(.05,.7)
   xx=x+vx*dt;yt=yy+vy*dt+580*dt*dt
   yy2=min(1342,yt);xx=x+vx*min(dt,.65) if yt>1342 else xx
   size=rr.uniform(3,11)*(1.3 if strength>2 else 1)
   ang=rr.uniform(0,6)+dt*rr.uniform(-10,10)
   q=[(xx+size*cos(ang+i*pi/2),yy2+size*.7*sin(ang+i*pi/2)) for i in range(4)]
   poly(q,mix(col,(160,142,115),.3),.1)
 # short fading directional streaks, concentrated at actual impact point.
 age=(f['n']-p['last'])/60
 if 0<=age<.18:
  rr=random.Random(p['last']+len(name));x=p['hit_x'];y=p['hit_y'];fade=1-age/.18
  for i in range(8 if kind=='bag' else 18):
   a=rr.uniform(-pi,pi);d=rr.uniform(10,80)*age/.18
   start=(x+d*cos(a),y+d*sin(a));end=(start[0]+(9+18*fade)*cos(a),start[1]+(9+18*fade)*sin(a))
   line(start,end,1.6*fade,mix((42,40,37),(211,165,94) if kind!='bag' else (140,130,115),fade),.55)
def warm_environment(ns,day):
 # A few muted fixed amber pools: restrained tone, not a full yellow wash.
 ellipse,poly,line,mix=(ns[k] for k in ('ellipse','poly','line','mix'))
 for x in (170,540,910):
  for i in range(18):
   r=85-i*4;ellipse(x,817,r,r*.67,mix((30,29,29),(87,69,42),i/18),-1.7+i*.0001,32)
  ellipse(x,817,7,4,(178,135,77),-1.65,24)
  # avoid camera glare, low intensity contact light on the floor
  for i in range(10):
   ellipse(x,1350,110-i*8,9-i*.4,mix((40,38,35),(75,59,39),i/10),-1.55+i*.0001,32)
