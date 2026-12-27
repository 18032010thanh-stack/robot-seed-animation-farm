import json,subprocess as sp
from pathlib import Path
from timing import schedule
from segments import is3
frames=[149,589,820,1259,1587,1707,2117,2341,2653,3080,3460,3629,3997,4304,4596,5162,5488,5567,6051,6303,6546,7092,7189,7688]
def at(f):
 for i,n,k,a,b,u,v in schedule():
  if a<=f<b:return u+round((f-a)*(v-u)/(b-a))
frames+=list(sorted({a[0] for a in json.load(open('qa/angles.json'))['sign_crossings']}))
sp.run(['./film','384']+list(map(str,frames)),check=True)
for name,fs in [('poses',frames[:24]),('joint',frames[24:])]:
 sp.run(['montage']+['test/%03d.png'%f for f in fs]+['-tile','4x','-geometry','275x155+1+1','qa/'+name+'.jpg'],check=True)
print([at(f) for f in frames[:24]])
