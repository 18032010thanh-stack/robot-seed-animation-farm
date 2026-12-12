"""Vector cel workshop. Coordinates in paint units, y down. No source stills needed."""
import math, random, cairo, os
from math import sin,cos,pi
from PIL import Image,ImageFilter
ink='171329'
def rgba(color):
 if isinstance(color,str):
  c=bytes.fromhex(color.lstrip('#'));return tuple(x/255 for x in c)+((1.,) if len(c)==3 else ())
 return color
class Pad:
 def __init__(s,b,scale=3):
  s.b=b; x,y,w,h=b;s.z=scale
  s.s=cairo.ImageSurface(cairo.FORMAT_ARGB32,round(w*scale),round(h*scale))
  s.c=cairo.Context(s.s);s.c.scale(scale,scale);s.c.translate(-x,-y);s.c.set_line_join(cairo.LINE_JOIN_ROUND);s.c.set_line_cap(cairo.LINE_CAP_ROUND)
 def col(s,a):
  if isinstance(a,cairo.Pattern):s.c.set_source(a)
  else:s.c.set_source_rgba(*rgba(a))
 def grad(s,xy,colors):
  g=cairo.LinearGradient(*xy) if len(xy)==4 else cairo.RadialGradient(xy[0],xy[1],0,*xy)
  for i,a in enumerate(colors):
   t=i/(len(colors)-1)
   if type(a)==tuple:t,a=a
   g.add_color_stop_rgba(t,*rgba(a))
  return g
 def end(s,f,k,w):
  if f:s.col(f);s.c.fill_preserve()
  if k:s.col(k);s.c.set_line_width(w);s.c.stroke()
  s.c.new_path()
 def path(s,q,f=None,k=ink,w=2):
  s.c.move_to(*q[:2])
  for a in q[2:]:
   if a=='Z':s.c.close_path()
   elif len(a)==6:s.c.curve_to(*a)
   else:s.c.line_to(*a)
  s.end(f,k,w)
 def line(s,q,k=ink,w=2):s.path(q,None,k,w)
 def el(s,x,y,a,b,f,k=None,w=2,ang=0):
  c=s.c;c.save();c.translate(x,y);c.rotate(ang);c.scale(a,b);c.arc(0,0,1,0,2*pi);c.restore();s.end(f,k,w)
 def box(s,x,y,w,h,f,k=None,d=1):
  s.c.rectangle(x,y,w,h);s.end(f,k,d)
 def glow(s,x,y,a,b,c):
  s.c.save();s.c.translate(x,y);s.c.scale(a,b);s.el(0,0,1,1,s.grad((0,0,1),[c,c[:6]+'00']));s.c.restore()
 def save(s,p,blur=0):
  s.s.write_to_png(p)
  if blur:
   with Image.open(p) as im: im.filter(ImageFilter.GaussianBlur(blur*s.z)).save(p,compress_level=1)
