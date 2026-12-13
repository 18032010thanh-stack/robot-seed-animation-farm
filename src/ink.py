"""Drawing units = 1/960 of frame width. #RRGGBB[AA] or cairo.Pattern."""
import cairocffi as cairo
import math
from functools import lru_cache
@lru_cache(None)
def rgba(col):
 s=col.strip('#')
 if len(s) in (3,4): s=''.join(c*2 for c in s)
 if len(s)==6:s+='ff'
 return tuple(int(s[i:i+2],16)/255 for i in (0,2,4,6))
def color(c,col,a=1):
 if isinstance(col,str):
  r,g,b,v=rgba(col); c.set_source_rgba(r,g,b,v*a)
 else:c.set_source(col)
def lin(x,y,X,Y,*cols):
 o=cairo.LinearGradient(x,y,X,Y)
 for i,col in enumerate(cols):o.add_color_stop_rgba(i/(len(cols)-1),*rgba(col))
 return o
def rad(x,y,r,*cols):
 o=cairo.RadialGradient(x,y,0,x,y,r)
 for i,col in enumerate(cols):o.add_color_stop_rgba(i/(len(cols)-1),*rgba(col))
 return o
def finish(c,fill,stroke=None,w=1):
 if fill:color(c,fill);c.fill_preserve()
 if stroke and w:color(c,stroke);c.set_line_width(w);c.stroke()
 else:c.new_path()
def poly(c,pts,fill,stroke=None,w=1):
 c.new_path();c.move_to(*pts[0])
 for p in pts[1:]:
  if len(p)==2:c.line_to(*p)
  else:c.curve_to(*p)
 c.close_path();finish(c,fill,stroke,w)
def line(c,pts,col,w=1):
 c.new_path();c.move_to(*pts[0])
 for p in pts[1:]:
  if len(p)==2:c.line_to(*p)
  else:c.curve_to(*p)
 finish(c,None,col,w)
def ell(c,x,y,rx,ry,fill,stroke=None,w=1):
 if rx==0 or ry==0:return
 c.new_path();c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,math.tau);c.close_path();c.restore();finish(c,fill,stroke,w)
def rect(c,x,y,W,H,fill,stroke=None,w=1):
 c.new_path();c.rectangle(x,y,W,H);finish(c,fill,stroke,w)
def glow(c,x,y,r,col,a=0.6):
 p=cairo.RadialGradient(x,y,0,x,y,r)
 red,g,b,v=rgba(col)
 for k,A in [(0,a),(.35,a*.46),(1,0)]:p.add_color_stop_rgba(k,red,g,b,v*A)
 rect(c,x-r,y-r,2*r,2*r,p)
