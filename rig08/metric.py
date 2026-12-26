from segments import runs,is3
import csv,numpy as np,math,json
from collections import defaultdict
group=defaultdict(list);prev={}
def angle(a,b):
 return np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
for row in csv.reader(open('qa/log.csv')):
 f,i=map(int,row[:2]);sx,sy,ex,ey,ez,wx,wy,wz,z,g,pro=map(float,row[2:])
 n=f//325+1;t=f%325
 cut=(n,i, (103<=t<229) if n==3 else (100<t<200) if n==7 else t>255 if n==5 else True)
 a=np.array([sx,sy,0]);b=np.array([ex,ey,ez]);c=np.array([wx,wy,wz])
 u=(a-b)/z;v=(c-b)/z
 ds=0;turn=0
 if cut in prev and prev[cut][0]==f-1:
  _,e,eu,ev=prev[cut]
  ds=np.linalg.norm(e-b)/z;turn=max(angle(u,eu),angle(v,ev))
 prev[cut]=(f,b,u,v)
 group[n].append([f,i,angle(u,v),angle(u[:2],v[:2]),abs(np.linalg.norm(u)-70),abs(np.linalg.norm(v)-65),ds,turn,pro,np.linalg.norm(v[:2])])
assert {r[0] for rows in group.values() for r in rows}=={f for f in range(7800) if not is3(f) and not (4875<=f<4963 or 7400<=f<7475)}
result=[]
for n,g in group.items():
 v=np.array(g)
 summary=dict(scene=n,frames=len(set(v[:,0])),samples=len(v),min_angle=v[:,2].min(),max_angle=v[:,2].max(),min_screen_angle=v[:,3].min(),max_length_error=v[:,4:6].max(),max_step=v[:,6].max(),max_turn=v[:,7].max(),max_forward=v[:,8].max(),min_screen_forearm=v[:,9].min())
 result.append({k:round(x,7) for k,x in summary.items()})
 print(n,*np.round([v[:,2].min(),v[:,2].max(),v[:,3].min(),v[:,6].max(),v[:,7].max(),v[v[:,7].argmax(),0],v[:,9].min()],2))
json.dump(result,open('qa/metrics.json','w'),indent=2)
print('Error',max(r['max_length_error'] for r in result))
