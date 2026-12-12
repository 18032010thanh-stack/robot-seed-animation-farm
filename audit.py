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
scores=decode('master.mp4','third')
sp.run([ff.get_ffmpeg_exe(),'-v','error','-i','master.mp4','-vf','scale=in_color_matrix=bt709:out_color_matrix=bt709','-c:v','libx264','-crf','17','-preset','slow','-threads','4','-movflags','+faststart','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-pix_fmt','yuv420p','-an','-y','review.mp4'],check=True)
decode('review.mp4','portable')
print('PORTABLE',Path('review.mp4').stat().st_size)
