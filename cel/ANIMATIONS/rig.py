"""Analytic two-link, pole-vector IK solved in the actor's local space."""
from math import *
def sat(x):return max(0,min(1,x))
def ease(t):t=sat(t);return t*t*(3-2*t)
def mix(x,y,t):return x+(y-x)*t
def tween(f,ks):
 for (a,u),(b,v) in zip(ks,ks[1:]):
  if f<=b:return tuple(mix(x,y,ease((f-a)/(b-a))) for x,y in zip(u,v))
 return ks[-1][1]
def solve(a,c,L,side):
 x,y=c[0]-a[0],c[1]-a[1];d=max(.0001,hypot(x,y));v=sqrt(max(0,L*L-(d*.5)**2))*side/d
 return (a[0]+x*.5-v*y,a[1]+y*.5+v*x)
def segment(a,b,base):
 x,y=b[0]-a[0],b[1]-a[1]
 return -atan2(x,y),hypot(x,y)/base
def rotate(p,ang):x,y=p;return x*cos(ang)-y*sin(ang),y*cos(ang)+x*sin(ang)
