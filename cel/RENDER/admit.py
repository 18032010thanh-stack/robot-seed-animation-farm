"""Check before committing a request. Run again on the assigned worker."""
from pathlib import Path
import json,os,math,sys
def check(r):
 mode=r.get('mode');assert mode in ['off','canary','motion','voice','all']
 if mode=='off':return mode,0
 cost=330
 if mode in ('canary','motion','all'):
  assert r.get('canary') is True and 1<=len(r['shots'])<=4
  for shot,f,t in r['shots']:
   assert shot in 'portrait impact load reaction still touch conduct wilt release bloom walk'.split() and type(f)==int and 1<=f<=1000 and 0<t*1.35<120
   cost+=t*1.35
 if mode in ('motion','all'):
  chunk=(r['p75']*60+12)*1.35
  assert r['motion']=='impact' and 0<r['p75'] and chunk<235
  cost+=chunk
 if mode in ('voice','all'):cost+=285
 assert math.isfinite(cost) and cost<900,'Batch over job limit including setup, transfer and safety factor'
 return mode,math.ceil(cost)
if __name__=='__main__':
 mode,cost=check(json.loads(Path('request.json').read_text()))
 print('mode='+mode)
 if 'GITHUB_OUTPUT' in os.environ:print('mode='+mode,file=open(os.environ['GITHUB_OUTPUT'],'a'))
 print('Reserved seconds',cost)
