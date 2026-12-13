"""Procedural cel sheets for the Blender stage. No input images."""
import sys,os
import numpy as np
from ink import *
def plate(f,layer):
 if f<820:
  from action import action
  return action
 if f<1471:
  from story import story
  return story
 if 1707<=f<1765:
  from ending import mural
  return lambda c,f,l:mural(c,f) if l=='back' else None
 from ending import ending
 return ending

def draw(f,width,part):
 height=width*9//16
 s=cairo.ImageSurface(cairo.FORMAT_ARGB32,width,height)
 c=cairo.Context(s);c.scale(width/960,width/960);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 if part=='back':
  rect(c,0,0,960,540,'191931')
  if (f<820 or 854<=f<=984 or 1497<=f<=1676):
   from city import city
   c.save();city(c,f);c.restore()
 c.save();plate(f,part)(c,f,part);c.restore()
 s.flush()
 from optics import optics
 # The lifetime of a Cairo CFFI buffer ends with its owning surface.
 a=optics(np.frombuffer(s.get_data(),np.uint8).reshape((height,width,4)),f,part,width)
 return a.copy()

def check(f,w,filename):
 from PIL import Image
 a=draw(f,w,'back').astype('float32')
 for part in ['actors','front']:
  b=draw(f,w,part)
  a*=(1-b[:,:,3:]/255.)
  a+=b
 Image.fromarray(a.clip(0,255).astype('uint8')[:,:,2::-1]).save(filename)
if __name__=='__main__':
 out=sys.argv[1];os.makedirs(out,exist_ok=True)
 for f in map(int,sys.argv[3:]):check(f,int(sys.argv[2]),os.path.join(out,'%04d.png'%f))
