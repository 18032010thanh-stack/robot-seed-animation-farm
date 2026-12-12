from pathlib import Path
import subprocess as sp,imageio_ffmpeg as ff,cv2 as cv,hashlib,numpy as np,json
D=Path('review');D.mkdir(exist_ok=True)
src=Path('film.mov')
src.write_bytes(b''.join(f.read_bytes() for f in sorted(Path('cut').glob('film.*'))))
assert src.stat().st_size==22520721
def exe(*args):
 return sp.check_output([ff.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-xerror']+list(args))
def read(name):
 return np.frombuffer(exe('-i',str(name),'-vn','-ac','1','-ar','24000','-f','s16le','-'),np.int16)
def digest(name):
 return hashlib.sha256(exe('-i',str(name),'-map','0:v:0','-c','copy','-bsf:v','h264_mp4toannexb','-f','h264','-')).hexdigest()
a=read(src);assert len(a)==600190
print('AUDIO original samples',len(a))
name=D/'Dream_House.mp4'
exe('-i',str(src),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-c:v','copy','-c:a','aac','-b:a','128k','-ar','24000','-af','volume=-1.5dB','-metadata','title=Every Guy’s Dream House | Blender reconstruction','-metadata','comment=Image-based recreation from mcugfVT5RhY. Car Concept by Eric Chadwick, Darmstadt Graphics Group GmbH, CC BY 4.0, geometry modified and reprojected.','-movflags','+faststart','-y',str(name))
b=read(name)
assert digest(name)==digest(src)
assert abs(len(a)-len(b))<1024
af=a.astype('f');bf=b.astype('f')[:len(a)]
corr=cv.matchTemplate(np.pad(bf,(200,200)).reshape(1,-1),af.reshape(1,-1),cv.TM_CCORR_NORMED).ravel()
lag=int(corr.argmax())-200;print('AUDIO encoded',len(b),'lag',lag,'corr',corr.max(),'peak',np.max(np.abs(bf)))
assert abs(lag)<=1 and max(corr)>.97
cap=cv.VideoCapture(str(name));assert cap.isOpened() and cap.get(5)==24
imgs=[]
for n in range(599):
 ok,f=cap.read();assert ok and f.shape==(1920,1080,3)
 if n in [4,18,43,81,104,134,146,190,215,254,267,304,335,365,377,421,437,469,496,516,535,555,574,585,588,593,598]:
  v=cv.resize(f,(270,480),interpolation=cv.INTER_AREA)
  v=cv.copyMakeBorder(v,0,25,0,0,cv.BORDER_CONSTANT,value=(27,25,22))
  cv.putText(v,f'F{n:03}  /  {n/24:.3f} s',(12,498),cv.FONT_HERSHEY_SIMPLEX,.49,(174,235,255),1,cv.LINE_AA)
  imgs.append(v)
assert not cap.read()[0]
cap.release()
for i in range(3):cv.imwrite(str(D/f'Film_{i+1}.jpg'),np.vstack([np.hstack(imgs[j:j+3]) for j in range(9*i,9*i+9,3)]),[1,95])
report={'frames':599,'fps':24,'video':'1080x1920 AVC','source_audio':'mono 24000 Hz reference excerpt, two contiguous windows, 600190 samples','output_audio':'AAC mono 24 kHz, -1.5 dB','lag_samples':lag,'audio_correlation':float(corr.max()),'audio_decoded_samples':len(b),'max_audio_sample':float(np.max(abs(bf))),'sha256':hashlib.sha256(name.read_bytes()).hexdigest(),'bytes':name.stat().st_size,'video_bitstream':digest(name)}
print('FINAL',json.dumps(report));(D/'validation.json').write_text(json.dumps(report,indent=2))
assert report['bytes']<25000000
