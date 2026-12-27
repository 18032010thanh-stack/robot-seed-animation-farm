import sys,subprocess as sp,numpy as np,json
from timing import schedule
p=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','4','-i',sys.argv[1],'-filter_threads','2','-vf','scale=192:108:flags=area,format=gray','-f','rawvideo','-'],stdout=sp.PIPE)
stats=[]
for i,n,k,a,b,u,v in schedule():
 f=np.frombuffer(p.stdout.read(192*108*(v-u)),dtype='uint8').reshape(v-u,108,192)
 y=f.mean(axis=(1,2)); edge=np.maximum.reduce([(f[:,q,:]<10).mean(1) for q in (0,-1)]+[(f[:,:,q]<10).mean(1) for q in (0,-1)])
 motion=np.mean(np.abs(np.diff(f.astype('int16'),axis=0))>8,axis=(1,2))
 stats.append(dict(scene=n,frame=u,count=v-u,black=int((y<10).sum()),edge=int((edge>.9).sum()),motion=round(float(np.median(motion)),5)))
assert not p.stdout.read() and p.wait()==0
print('checked',sum(x['count'] for x in stats),'black',sum(x['black'] for x in stats),'edge',sum(x['edge'] for x in stats))
json.dump(stats,open('qa/measure.json','w'))
