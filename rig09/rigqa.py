import csv,math,json
rows=list(csv.reader(open("qa/check")));prev={};jumps=[];error=0;flips=[]
for r in rows:
 assert len(r)==13,r
 f,j=map(int,r[:2]);sx,sy,x,y,z,wx,wy,wz,k,g,p=map(float,r[2:])
 error=max(error,abs(math.dist((sx,sy,0),(x,y,z))/k-70),abs(math.dist((wx,wy,wz),(x,y,z))/k-65))
 sign=(x-sx)*(wy-sy)-(y-sy)*(wx-sx)
 if j in prev:
  a,b,c,d,e,h,last=prev[j]
  if a+1==f and a//325==f//325 and f not in [753,879,1748,1863,5125]:
   m=math.hypot(b-x,c-y)
   if sign*last<0:flips.append([f,j,round(m,1)])
   jumps.append((round(m,1),f,j,round(math.hypot(d-wx,e-wy)),round(abs(h-sx))))
 prev[j]=f,x,y,wx,wy,sx,sign
result=dict(samples=len(rows),max_error=error,max_jumps=sorted(jumps,reverse=True)[:8],sign_crossings=flips)
print(error,result['max_jumps'],len(flips))
json.dump(result,open('qa/angles.json','w'))
