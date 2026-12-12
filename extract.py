"""Extract the cel library, tracked texture keys and displacement field. No rendering here."""
from pathlib import Path
import sys, cv2 as cv, numpy as np, subprocess as sp, hashlib, json, os, math
cv.setNumThreads(2)
W,H=1080,1920
S=8
NX,NY=W//S,H//S
X,Y=np.meshgrid(np.arange(NX)*S+4,np.arange(NY)*S+4)
BASE=Path('plates'); BASE.mkdir(exist_ok=True)
cuts=[0,11,35,53,68,85,117,140,151,161,184,191,199,248,262,282,299,307,327,335,338,346,357,366,367,413,432,445,475,505,531,548,564,581,588,591,593,594,596,597,599]
def keys():
 ks=set()
 for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
  step= {0:4,11:23,35:4,53:14,68:1,85:24,117:4,140:3,151:2,161:10,184:1,191:2,199:4,248:3,262:4,282:4,299:2,307:3,327:2,335:2,338:2,346:2,357:1,366:1,367:12,413:20,432:13,445:3,475:6,505:8,531:4,548:8,564:5,581:3,588:2,591:2,593:1,594:2,596:1,597:2}[a]
  ks.update(range(a,b,step))
  if b-a>2 and step<b-a and step<12:ks.add(b-1)
 return sorted(ks.union([1,2,3,38,39,40,41,42,74,75,76,77,78,80,149,150,157,181,182,183,193,194,195,196,197,250,251,252,273,278,281,283,285,289,293,295,297,301,305,311,315,319,322,325,330,332,334,337,339,341,344,345,347,351,353,354,355,356,365,587,590,598]))
K=keys()
def nearest(n):
 a,b=next((a,b) for a,b in zip(cuts,cuts[1:]) if a<=n<b)
 return min((k for k in K if a<=k<b),key=lambda k:abs(k-n))
def regions(n):
 # normalized 270 x 480, boxes and head lines used as search gates for contour tracking
 if n<11:return [(0,168,103,480,261)]
 if n<35:return [(18,133,252,480,277)]
 if n<39:return [(0,172,114,480,256)]
 if n<41:return [(0,210,117,480,293)]
 if n<53:return [(0,237,125,480,322)]
 if n<68:return [(10,133,252,480,272)]
 if n<85:return [(0,233,132,480,326)]
 if n<117:return [(0,144,270,480,280)]
 if n<140:return []
 if n<184:return [(40,137,227,480,278)]
 if n<191:return [(34,147,230,480,267)]
 if n<199:return [(8,107,256,480,267)]
 if n<248:return []
 if n<262:return [(22,83,207,430,213)]
 if n<366:return []
 if n<413:return [(0,160,145,480,265),(149,163,265,480,266)]
 if n<432:return [(17,202,105,385,268),(86,167,223,366,233)]
 if n<445:return [(62,142,270,480,259)]
 if n<475:return [(225,166,270,301,220)]
 if 505<=n<531:return [(102,200,165,282,228)]
 if 581<=n<588 or n>=597:return [(45,144,203,367,223)]
 return []
def shape(n,tiny,prev=None):
 a=np.zeros((NY,NX),np.uint8)
 b,g,r=tiny.astype(np.int16).transpose(2,0,1)
 ink=(r<46)&(g<41)&(b<41)
 skin=(r>94)&(r>g*1.13)&(g>b*1.03)&(r>b*1.26)
 red=(r>90)&(r>g*1.66)&(r>b*1.47)
 olive=(g>r*1.06)&(g>1.7*b)&(g>40)
 for j,(x,y,u,v,neck) in enumerate(regions(n)):
  l,h,e,d=x//2,y//2,(u+1)//2,(v+1)//2
  window=np.s_[h:d,l:e]
  fg=(ink|skin|red|(olive if 366<=n<432 or n>=505 else False))[window].astype(np.uint8)
  # select inked silhouette components with painted interiors
  fg=cv.morphologyEx(fg,cv.MORPH_CLOSE,np.ones((4,4),'uint8'))
  fg=np.pad(fg,((0,1),(1,1)))
  if v==480:
   cols=np.where(fg[-3:].max(axis=0)>0)[0]
   if len(cols):fg[-1,cols.min():cols.max()+1]=1
  if x==0 or u==270:
   col=1 if not x else -2; rows=np.where(fg[:,col])[0]
   if len(rows):fg[rows.min():rows.max()+1,col]=1
  contours,_=cv.findContours(fg,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
  mask=np.zeros_like(fg)
  for cont in contours:
   if cv.contourArea(cont)>max(3,.012*fg.size):cv.drawContours(mask,[cont],0,1,-1)
  mask=cv.dilate(mask[:-1,1:-1],np.ones((5,5),'uint8'))
  if 140<=n<=149 or 184<=n<=198 or 248<=n<262 or 68<=n<78 or 581<=n:
   mask[:]=1
  if 367<=n<432 or n in [366] or 445<=n<475 or 505<=n<531:mask[:]=1
  if n<11 or 35<=n<53 or 68<=n<85:mask[-38:,:]=1
  # painted head, upper body and legs get separate mesh islands
  sl=a[window]; yy=Y[window]/4
  tag=1+3*j
  sl[mask>0]=np.where(yy<neck,tag,np.where(yy>neck+0.64*(v-neck),tag+2,tag+1))[mask>0]
 if 262<=n<366:
  q=(red & (Y>=400) & (Y<=1510)).astype('uint8')
  m,_,stats,cen=cv.connectedComponentsWithStats(q)
  if m>1:
   ix=1+stats[1:,4].argmax()
   if stats[ix,4]>=2:
    x,y=cen[ix];w=19 if n<284 else 12
    zone=(abs(X/8-x)<w)&(abs(Y/8-y)<w*1.64)
    a[zone]=np.where(Y[zone]<8*(y-w*.4),1,2)
 if (11<=n<36 or 53<=n<68 or 85<=n<117 or 160<=n<=180 or 199<=n<265 or 365<=n<432):
  width=330 if 366<=n<432 else 225
  a[(abs(X-540)<width)&(abs(Y-1288)<44)]=7
 # If the silhouette extends beyond the search region, track extremities by hue.
 if n<117 or 149<=n<199 or 367<=n<445:
  q=(red & (Y>532)).astype('uint8')
  q=cv.dilate(q,np.ones((7,7),'uint8'))
  a[(q>0)&(a==0)]=2
 return a
def video_pipe(exe,name,w,h,quality):
 return sp.Popen([exe,'-hide_banner','-loglevel','error','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','bgr24','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf',str(quality),'-pix_fmt','yuv420p','-g','80','-movflags','+faststart','-y',str(BASE/name)],stdin=sp.PIPE)
def track(cur,anc,mask,ancmask):
 # subpixel optical flow from view to the nearest atlas key, in units of 1/16 native pixel
 z=cv.resize(cur,(540,960),interpolation=cv.INTER_AREA)
 f=cv.cvtColor(z,cv.COLOR_BGR2GRAY)
 g=cv.cvtColor(anc,cv.COLOR_BGR2GRAY)
 f[140:187,107:433]=g[140:187,107:433]=115
 dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
 dis.setFinestScale(0)
 field=dis.calc(f,g,None)
 field=cv.GaussianBlur(field,(7,7),1.3)
 field=cv.resize(field,(NX+1,NY+1))
 return np.clip(np.round(32*field),-32000,32000).astype('int16')
def run(p,exe):
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='edf32e522b2791bbf5b9ebe9f69cda1f0f50ab259db08e43feaff5dbadce7ac4'
 c=cv.VideoCapture(str(p))
 # 4 quadrants in non-screen order. Black areas in the animated atlas are never sampled.
 keysink=video_pipe(exe,'surfaces.mp4',W,H,15)
 celsink=video_pipe(exe,'ink.mp4',W,H,15)
 def tiles(f):
  p,q=np.split(f,2)
  a,b=np.split(p,2,1);c,d=np.split(q,2,1)
  return np.vstack((np.hstack((c,b)),np.hstack((d,a))))
 def clean(im):
  # remove fixed graphic prior to projection
  im[284:370,220:860]=cv.resize(im[280:284,220:860],(640,86))
  return im
 keyidx=[]; flows=[];masks=[];camera=[];alts=[];qmaps=[]; light=[]
 frames={};lastk=-1;latest=-1
 for n in range(599):
  k=nearest(n)
  while latest<max(n,k):
   ok,fr=c.read();assert ok
   latest+=1;frames[latest]=fr
  im=frames[n]
  if n==0:
   cv.imwrite(str(BASE/'letter.png'),im[284:370,220:860])
  light.append(float(im[287:290,260:830,0].mean()))
  tiny=cv.resize(im,(NX,NY),interpolation=cv.INTER_AREA)
  mask=shape(n,tiny)
  if k!=lastk:
   lastk=k;keyidx.append(k)
   base=frames[k].copy()
   sm=cv.resize(base,(540,960),interpolation=cv.INTER_AREA)
   km=shape(k,cv.resize(base,(NX,NY),interpolation=cv.INTER_AREA))
   # erase main painted regions from fixed sets by normalized diffusion. Animated regions restore the actual silhouettes.
   clean(base)
   st=cv.resize(base,(270,480),interpolation=cv.INTER_AREA)
   holes=cv.resize(km,(270,480),interpolation=cv.INTER_NEAREST)>0
   if holes.any():
    st=cv.inpaint(st,holes.astype('uint8'),3,cv.INPAINT_NS)
    base[cv.resize(km,(W,H),interpolation=cv.INTER_NEAREST)>0]=cv.resize(st,(W,H))[cv.resize(km,(W,H),interpolation=cv.INTER_NEAREST)>0]
   keysink.stdin.write(tiles(base).tobytes())
  alts.append(len(keyidx)-1)
  field=track(im,sm,mask,km) if k!=n else np.zeros((NY+1,NX+1,2),'int16')
  # detect parallax, disocclusions, variable lighting and moving highlights in each tracked square
  xf,yf=np.meshgrid(np.arange(540,dtype='f'),np.arange(960,dtype='f'))
  flow=cv.resize(field.astype('f')/32,(540,960))
  estimate=cv.remap(cv.resize(base,(540,960),interpolation=cv.INTER_AREA),xf+flow[:,:,0],yf+flow[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  delta=cv.absdiff(estimate,cv.resize(im,(540,960),interpolation=cv.INTER_AREA))
  errors=cv.resize(delta,(NX,NY),interpolation=cv.INTER_AREA).max(2)
  peak=delta.reshape(NY,4,NX,4,3).max((1,3,4))
  update=((errors>9)|(peak>43)) & (mask==0)
  update=cv.morphologyEx(update.astype('uint8'),cv.MORPH_CLOSE,np.ones((3,3),'uint8'))
  update=cv.dilate(update,np.ones((3,3),'uint8'))
  update[mask>0]=0
  update[(X>224)&(X<856)&(Y>288)&(Y<368)]=0
  # remove peripheral flow crossings
  update[(X<=12)|(Y<=12)|(X>=1068)|(Y>=1908)]=1
  active=((mask>0)|(update>0)).astype('uint8')
  pad=cv.dilate(active,np.ones((3,3),'uint8'))
  cel=cv.bitwise_and(im,im,mask=cv.resize(pad,(W,H),interpolation=cv.INTER_NEAREST))
  clean(cel);celsink.stdin.write(tiles(cel).tobytes())
  qmaps.append(update);flows.append(field);masks.append(mask)
  camera.append([float(x) for x in np.median(field.reshape(-1,2),axis=0)/16])
  for j in list(frames):
   if j<n and j!=k:del frames[j]
  if n%50==0:print(n,k,len(keyidx),round(active.mean(),3),flush=True)
 for stream in [keysink,celsink]:
  stream.stdin.close();assert stream.wait()==0
 np.savez_compressed(BASE/'tracks.npz',mask=masks,patch=qmaps,uv=flows,key=alts,origin=keyidx,cuts=cuts,tint=light)
 print(len(keyidx),np.mean(qmaps),np.mean(np.array(masks)>0))
if __name__=='__main__':
 run(Path(sys.argv[1]),sys.argv[2])
