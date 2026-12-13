import numpy as np
def optics(a,f,part,w):
 import cv2
 cv2.setNumThreads(1)
 if part=='back' and (f<54 or 511<=f<526 or f in range(149,160) or 1649<=f<1655 or 1747<=f<1752):
  k=1+2*int((19 if f<54 else 12)*w/960)
  h=np.zeros((k,k),np.float32)
  cv2.line(h,(0,0 if f<12 else k//3),(k-1,k-1),1,2);h/=h.sum()
  return cv2.filter2D(a,-1,h)
 return a
