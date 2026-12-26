# Measure the entire film after H.264 decode.
import subprocess as sp,numpy as np,sys,os,json
from pathlib import Path as P
w,h=256,144
p=sp.Popen(['ffmpeg','-xerror','-nostdin','-v','error','-threads','4','-i',sys.argv[1],'-filter_threads','2','-vf','scale=256:144:flags=area,format=gray','-f','rawvideo','-'],stdout=sp.PIPE)
rows=[]
q=P('qa')
for i in range(24):
 b=np.frombuffer(p.stdout.read(w*h*325),dtype='uint8').reshape(325,h,w)
 runs=0;mx=0;mean=np.mean(b,axis=(1,2))
 score=[]
 for a,c in zip(b,b[1:]):
  u=np.abs(a.astype('int16')-c)
  score.append(float((u>10).mean()))
  runs=runs+1 if (u>10).sum()<6 else 0;mx=max(mx,runs)
 edge=np.maximum.reduce([(b[:,k,:]<12).mean(axis=1) for k in [0,-1]]+[(b[:,:,k]<12).mean(axis=1) for k in [0,-1]])
 rows.append(dict(n=i+1,black_frames=int((mean<10).sum()),edge_frames=int((edge>.85).sum()),max_nearly_static_frames=mx,median_motion_area=round(float(np.median(score)),6)))
assert p.stdout.read()==b'' and p.wait()==0
print('edge',[(r['n'],r['edge_frames']) for r in rows if r['edge_frames']],'black',sum(r['black_frames'] for r in rows),'minimal motion runs',[(r['n'],r['max_nearly_static_frames']) for r in rows if r['max_nearly_static_frames']>13])
(q/'video.json').write_text(json.dumps(rows,indent=2))
