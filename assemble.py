from pathlib import Path
import imageio_ffmpeg as ff,cv2 as cv, numpy as np,subprocess as sp,json,hashlib
d=Path('review');d.mkdir(exist_ok=True)
parts=sorted(Path('parts').glob('segment*.mp4'));assert parts
Path('files.txt').write_text(''.join("file '"+str(p)+"'\n" for p in parts))
master=Path('House_Silent.mp4')
sp.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','concat','-safe','0','-i','files.txt','-c','copy','-movflags','+faststart',str(master)],check=True)
c=cv.VideoCapture(str(master));assert c.get(5)==24
tests=[1,2,3,4,18,39,40,41,42,43,59,72,73,74,75,82,104,134,146,152,155,159,166,184,186,188,189,190,191,192,193,194,195,197,215,248,249,250,251,252,254,267,281,282,283,286,298,299,304,307,334,335,336,338,342,350,357,362,364,365,366,367,377,404,412,413,428,431,432,437,444,445,457,458,459,460,461,462,469,470,471,472,473,474,475,496,504,505,516,530,531,535,547,548,555,563,564,574,580,581,585,587,588,590,591,592,593,594,595,596,597,598];j=0;views=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 assert f.shape==(1920,1080,3) and f.std()>1
 if n in tests:
  v=cv.resize(f,(180,320),interpolation=cv.INTER_AREA)
  v=cv.copyMakeBorder(v,0,22,0,0,cv.BORDER_CONSTANT,value=(19,17,14))
  cv.putText(v,f'{n:03}    {n/24:.3f}',(5,337),cv.FONT_HERSHEY_SIMPLEX,.45,(240,240,240),1,cv.LINE_AA)
  views.append(v)
 n+=1
for i in range(0,len(views),24):
 chunk=views[i:i+24];chunk+=[np.zeros_like(chunk[0])]*((-len(chunk))%6)
 board=np.vstack([np.hstack(chunk[o:o+6]) for o in range(0,len(chunk),6)])
 cv.imwrite(str(d/f'board{i//24}.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,93])
print('MASTER',n,master.stat().st_size)
assert n==599
raw=master.read_bytes();sz=635000
for i in range(0,len(raw),sz):(d/f'piece{i//sz:03}').write_bytes(raw[i:i+sz])
(d/'info.json').write_text(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'size':len(raw),'pieces':(len(raw)+sz-1)//sz,'frames':n}))
