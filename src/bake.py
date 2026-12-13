"""Bake premultiplied channels at full resolution for editable Blender image sequences."""
import os,sys,multiprocessing as mp,json,hashlib
from pathlib import Path
try:
 import cairo
 sys.modules['cairocffi']=cairo
except ImportError:pass
from paint import draw
import cv2
import numpy as np
cv2.setNumThreads(1)
def bake(f):
 for part in ['back','actors','front']:
  p=dest/part/('%04d.png'%(f+1))
  if p.exists() and '--resume' in sys.argv:continue
  a=draw(f,width,part)
  if part=='back':a=a[:,:,:3]
  if not cv2.imwrite(str(p),a,[cv2.IMWRITE_PNG_COMPRESSION,2]):raise RuntimeError(p)
 return f
if __name__=='__main__':
 dest=Path(sys.argv[1]);width=int(sys.argv[2])
 for part in ['back','actors','front']:(dest/part).mkdir(parents=True,exist_ok=True)
 start,end=map(int,sys.argv[3:5])
 if sys.platform.startswith('linux'):
  with mp.get_context('fork').Pool(int(os.environ.get('WORKERS',3))) as pool:
   for f in pool.imap_unordered(bake,range(start,end)):
    if f%30==0:print(f,flush=True)
 else:
  for f in range(start,end):bake(f)
