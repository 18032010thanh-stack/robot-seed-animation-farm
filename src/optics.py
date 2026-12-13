"""Optical pass on individually generated cels. No footage or external images."""
import numpy as np,cv2
from functools import lru_cache
cv2.setNumThreads(1)
@lru_cache(12)
def rolloff(w,lo,hi,scale):
 v=np.arange(256).astype('float32')
 g=np.clip(v*scale+lo+(hi-lo)*v/255,0,255).astype('uint8')
 return np.stack([g]*3+[v.astype('uint8')],axis=1).reshape(256,1,4)
def optics(a,f,part,w):
 z=w/960
 if f in (1416,1417,1448,1449):
  dark=(46,31,26,255);gold=(170,205,225,255)
  base,ink=(gold,dark) if f%2 else (dark,gold)
  if part=='back':a[:]=base
  if part=='actors':
   edge=cv2.Canny(a,95,215)
   edge=cv2.dilate(edge,np.ones((int(z+1),int(z+1)),np.uint8))
   a[:]=base;a[edge>0]=ink
  return a
 if part=='back':
  if f<54 or 511<=f<526 or 149<=f<160 or 1649<=f<1655 or 1747<=f<1752:
   k=1+2*int((19 if f<54 else 12)*z)
   h=np.zeros((k,k),np.float32)
   cv2.line(h,(0,0 if f<12 else k//3),(k-1,k-1),1,2);h/=h.sum()
   a=cv2.filter2D(a,-1,h)
  if (355<=f<468 or 729<=f<745) and f!=429:
   a=cv2.blur(a,(1+int(z),1+int(z*(6 if f<396 or f>=729 else 2))))
  elif f<309 or 600<=f<670 or 915<=f<985 or 1482<=f<1650:
   a=cv2.GaussianBlur(a,(0,0),.67*z)
  if f in [60,61,62,313,314,315,545,546,547,759,760,761,762]:return a
  lo,hi=(16,3) if f<49 else (9,2) if f<916 else (2,-15) if f<1544 else (8,1)
  a=cv2.LUT(a,rolloff(w,lo,hi,1))
  # Soft halation from lit windows and cloud rims
  y=cv2.resize(a,(240,135),interpolation=cv2.INTER_AREA)
  y=cv2.subtract(y,(128,128,128,255));y=cv2.GaussianBlur(y,(13,13),3.4)
  a=cv2.addWeighted(a,1,cv2.resize(y,(w,w*9//16)),.24,0)
 elif part=='actors':
  if f in [60,61,62,313,314,315,545,546,547,759,760,761,762]:return a
  if 1469<=f<=1480 or 1649<=f<=1653 or f in (11,12,48,155,156,157,509,510):
   a=cv2.blur(a,(1+int(z*8),1+int(z*2)))
  else:a=cv2.GaussianBlur(a,(0,0),max(.25,.36*z))
 return a
