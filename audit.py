import json,cv2 as cv,numpy as np,hashlib,sys,base64,subprocess as sp, imageio_ffmpeg as ff
from pathlib import Path
from qa import quality
D=Path('review');D.mkdir(exist_ok=True)
P=Path('picture/review')
raw=b''.join(p.read_bytes() for p in sorted(P.glob('piece*')))
assert hashlib.sha256(raw).hexdigest()=='3dc692cb0f66cbdce94660e6084b92a419307c9a989ed84a2c36e7b654348ef6'
Path('master.mp4').write_bytes(raw)
source=[cv.imdecode(np.frombuffer(base64.b64decode(line),np.uint8),1) for p in sorted(Path('analysis').glob('samples*.txt')) for line in p.read_text().splitlines()]
assert len(source)==599
def measure(n,img):
 ref=source[n]
 f=cv.resize(img,(90,160),interpolation=cv.INTER_AREA)
 q=quality(cv.resize(ref,(270,480)),cv.resize(f,(270,480)))
 q['rgb']=np.round((f.astype(float)-ref).mean((0,1)),3).tolist()
 q['frame']=n
 return q
def comp(scores):
 return {k:round(float(np.mean([s[k] for s in scores])),5) for k in ('ssim','mae','peak_fraction','bad_title')}|{'count':len(scores),'rgb':np.mean([s['rgb'] for s in scores],0).round(2).tolist(),'worst':[(s['frame'],s['ssim']) for s in sorted(scores,key=lambda s:s['ssim'])[:9]]}
def check(tag,scores):
 print('SCORE',tag,comp(scores))
 (D/(tag+'.json')).write_text(json.dumps(scores))
for tag in ['first','second']:
 scores=[measure(int(p.stem),cv.imread(str(p))) for p in sorted((Path(tag)/'review').glob('[0-9][0-9][0-9].jpg'))]
 check(tag,scores)
def decode(file,tag):
 c=cv.VideoCapture(file)
 assert c.get(cv.CAP_PROP_FPS)==24 and c.get(3)==1080 and c.get(4)==1920
 imgs=[];scores=[]
 for n in range(599):
  ok,f=c.read();assert ok
  scores.append(measure(n,f))
  imgs.append(cv.resize(f,(180,320),interpolation=cv.INTER_AREA))
 assert not c.read()[0];c.release()
 check(tag,scores)
 for k,subset in enumerate([[4,18,43,82,104,146,189,215,254,267,286,336],[362,377,428,437,469,496,516,535,555,574,588,598],[v['frame'] for v in sorted(scores,key=lambda s:s['ssim'])[:12]]]):
  frames=[]
  for n in subset:
   im=np.hstack([cv.resize(source[n],(180,320),interpolation=cv.INTER_CUBIC),imgs[n]])
   im=cv.copyMakeBorder(im,26,0,3,3,cv.BORDER_CONSTANT,value=(20,19,17))
   cv.putText(im,f'F{n:03}  REF   |       CYCLES   {tag}',(11,18),cv.FONT_HERSHEY_SIMPLEX,.49,(156,226,251),1,cv.LINE_AA)
   frames.append(im)
  cv.imwrite(str(D/(tag+str(k)+'.jpg')),np.vstack([np.hstack(frames[i:i+3]) for i in range(0,12,3)]),[1,94])
 return scores
import math
# Fit low-order color transform on sub-sampled pixels across representative shots.
def fit():
 c=cv.VideoCapture('master.mp4'); vals=[];tgts=[]
 for n in range(599):
  ok,f=c.read()
  if n%4==0:
   a=cv.resize(f,(90,160),interpolation=cv.INTER_AREA)
   b=source[n]
   valid=cv.dilate(cv.absdiff(a,b).max(2),np.ones((3,3),np.uint8))<42
   valid[22:32]=False;valid[:3]=False;valid[-3:]=False
   vals.append(a[valid][::3]);tgts.append(b[valid][::3])
 X=np.vstack(vals).astype('f');Y=np.vstack(tgts).astype('f')
 X=np.c_[X,np.ones(len(X))]
 for i in range(4):
  mat=np.linalg.lstsq(X,Y,rcond=None)[0]
  keep=(np.abs(X@mat-Y).max(1)<(14-i*2))
  X=X[keep];Y=Y[keep]
 print('MATRIX',mat.tolist())
 return mat
mat=fit()
def grade(file,crf):
 args=[ff.get_ffmpeg_exe(),'-v','error','-f','rawvideo','-pix_fmt','bgr24','-r','24','-s','1080x1920','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','medium','-threads','4','-crf',str(crf),'-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-video_track_timescale','24000','-y',file]
 pipe=sp.Popen(args,stdin=sp.PIPE)
 c=cv.VideoCapture('master.mp4')
 for n in range(599):
  ok,img=c.read();assert ok
  # Decoding with cv2 uses BT.601 in this build; calibrate inside source ranges
  m=mat.copy()
  m[3]+=np.array([1.8,1.45,2.0])
  out=cv.transform(img,m.T)
  dark=img.max(2)<7
  out[dark]=img[dark]
  if 588<=n<=596:
   out=img.copy()
  out[284:370,220:860]=img[284:370,220:860]
  if n in (4,18,43,81,104,134,146,190,215,254,267,304,335,365,377,421,437,469,496,516,535,555,574,585,588,593,598):cv.imwrite(str(D/f'still{n:03}.jpg'),cv.resize(out,(540,960),interpolation=cv.INTER_AREA),[1,96])
  pipe.stdin.write(out.tobytes())
 pipe.stdin.close();assert pipe.wait()==0;c.release()
def check709(file,tag):
 # Decode explicitly in Rec.709 for a player-accurate comparison. 
 args=[ff.get_ffmpeg_exe(),'-v','error','-i',file,'-vf','scale=90:160:in_color_matrix=bt709:flags=area','-pix_fmt','bgr24','-f','rawvideo','-']
 v=np.frombuffer(sp.check_output(args),np.uint8).reshape(-1,160,90,3);assert len(v)==599
 t=[measure(n,p) for n,p in enumerate(v)]
 check(tag,t)
 diffs=np.mean(abs(np.diff(v.astype('f'),axis=0)),axis=(1,2,3))
 true=np.mean(abs(np.diff(np.array(source,'f'),axis=0)),axis=(1,2,3))
 print('QA temporal',float(np.corrcoef(true,diffs)[0,1]),'flash/cuts',np.where(diffs>36)[0].tolist(),'suspected freezes',np.where((diffs<.15)&(true>2))[0].tolist())
 for i,ns in enumerate([[3,18,41,76,104,141,155,190,215,250,267,282],[334,362,377,421,442,469,496,516,535,555,574,598]]):
  parts=[]
  for n in ns:
   im=np.hstack((source[n],v[n]));im=cv.resize(im,(324,288),interpolation=cv.INTER_CUBIC)
   im=cv.copyMakeBorder(im,26,0,4,4,cv.BORDER_CONSTANT,value=(20,19,17))
   cv.putText(im,f'F{n:03}   REF          CYCLES  {tag}',(9,18),cv.FONT_HERSHEY_SIMPLEX,.48,(178,236,251),1,cv.LINE_AA)
   parts.append(im)
  cv.imwrite(str(D/(tag+str(i)+'.jpg')),np.vstack([np.hstack(parts[j:j+3]) for j in range(0,12,3)]),[1,95])
 return t
check709('master.mp4','base')
# AV1/AVC sample offsets are left relative to the leading mdat so that audio can be added privately.
grade('picture.mp4',18)
t=check709('picture.mp4','R5')
raw=Path('picture.mp4').read_bytes()
sz=675000
for i in range(0,len(raw),sz):(D/f'piece{i//sz:03}').write_bytes(raw[i:i+sz])
(D/'info.json').write_text(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'size':len(raw),'pieces':(len(raw)+sz-1)//sz,'frames':599}))
print('QA size',len(raw))
