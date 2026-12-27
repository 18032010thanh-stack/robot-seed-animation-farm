from functools import lru_cache
from segments import runs
import sys
# Retain 3D shots verbatim. Retime each acting shot individually in source time.
delta=[0,-1,-2,0,-1,1,-2,1,1,-1,0,0,1,2,0,1,-1,1,0,-1,1,0,-1,1]
def schedule():
    out=0
    all_runs=list(runs())
    for idx,(kept,start,end) in enumerate(runs()):
        scene=start//325+1
        count=sum(1 for c,a,b in all_runs if not c and a//325+1==scene)
        size=end-start+(0 if kept else (delta[scene-1]*25//count + (delta[scene-1]*25%count if start%325==0 else 0)))
        yield idx,scene,kept,start,end,out,out+size
        out+=size
    assert out==7800,out
if __name__=='__main__':
 import re,json
 data=list(schedule())
 title=[s.split('=',1)[1] for s in open('chapters.txt').read().splitlines() if s.startswith('title=')][1:]
 with open('edit.txt','w') as f:
  print(';FFMETADATA1\ntitle=Xưởng chuyển động R09',file=f)
  for n in range(1,25):
   shots=[s for s in data if s[1]==n]
   print('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s'%(shots[0][-2]*40,shots[-1][-1]*40,title[n-1]),file=f)
 if len(sys.argv)>1:
  for i,n,k,a,b,c,d in data:
   if not k and int(sys.argv[1])==(n-1)%3:print(a,b,c,d)
