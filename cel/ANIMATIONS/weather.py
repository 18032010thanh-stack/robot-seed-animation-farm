from rig import *
import random
def gait(f,x0,s,step=96,beat=16,count=5):
 # Stance positions are fixed in world coordinates. Each swing moves past the stance foot.
 t=max(0,min(count,f/beat));idx=min(count-1,int(t));u=t-idx;phase=ease(u)
 x=x0+s*step*(idx+u);lift=27*sin(pi*u)**2
 bounce=(4*cos(2*pi*u)-4)*s
 y=475-s*566+bounce
 anchor=x0+s*step*(idx+.5);travel=anchor+s*step*(2*phase-1)
 pts=[(anchor,475-18*s),(travel,475-18*s-lift*s)]
 if idx%2==0:pts.reverse()
 feet=[((a-x)/s,(b-y)/s) for a,b in pts]
 return x,y,feet,cos(pi*t)
def storm(i,t,speed,orbit,cx,cy,collapse):
 r=random.Random(2100+i);x0=r.uniform(-115,1100);y0=r.uniform(-125,590);z=r.random()
 x=x0+speed*1.4*(.46+z);y=(y0+125+speed*14*(.46+z))%715-125
 a=r.uniform(0,2*pi)+t*(.8+z)*.042;rad=85+z*285
 tx=cx+rad*cos(a);ty=cy+rad*.42*sin(a)-.28*rad*cos(a)
 x=mix(x,tx,orbit);y=mix(y,ty,orbit)
 return mix(x,cx,collapse),mix(y,cy,collapse),(.1+.30*z)*(1-collapse),z
