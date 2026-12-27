from pathlib import Path
import json,math
chapters=[]
# Durations are set by the gesture, reading time and reaction beats.
beats={'race':2.14,'jump':2.27,'stop':2.84,'carry':3.7,'phone':3.71,'coil':4.17,'swap':4.55,'talk':3.6,'aim':3.56,'flag':2.01,'cat':2.91,'walk':3.25,'macro':3.42,'close':2.62,'team':3.67,'inspect':3.39,'wind':2.7,'place':3.62,'room':3.81,'sea':3.06,'crowd':3.83,'blackout':2.41,'pull':3.48,'hug':4.96,'offer':3.96,'code':4.21,'ship':4.08}
timing={(0,0):2.34,(0,1):1.93,(0,2):2.47,(0,3):1.88,(0,10):2.38,(0,11):6.3,(1,1):3.68,(1,6):1.96,(1,8):2.51,(1,13):3.15,(3,4):4.14,(4,5):3.82,(5,6):2.38,(5,7):2.19,(5,11):4.8,(6,6):1.96,(6,8):1.93,(6,15):2.74,(7,1):2.25,(7,2):4.41,(7,8):1.54,(7,11):4.19,(9,12):2.12,(11,3):4.17,(12,8):4.42,(13,0):2.86,(13,1):3.83,(13,3):2.08,(13,10):4.38,(13,11):2.55,(13,12):4.83,(13,13):3.44,(14,2):5.14,(14,13):4.18}
for l in Path('script.txt').read_text().splitlines():
 if l.startswith('#'):chapters.append((l[2:],[]));continue
 d,k,m,r,o,line=l.split(' ',5)
 ch=len(chapters)-1;i=len(chapters[-1][1]);weight=beats.get(m,3.85)
 length=timing.get((ch,i),max(.75+len(line)/13.5,weight+max(-.42,(len(line)-31)*.032))+(.93 if '|' in line else 0))
 chapters[-1][1].append((length,k,m,r,o,line))
def timeline():
 w=sum(r[0] for _,rows in chapters for r in rows);cum=0
 for j,(_,rows) in enumerate(chapters):
  for i,(d,*row) in enumerate(rows):
   a=round(22500*cum/w);cum+=d;b=round(22500*cum/w)
   yield [a,b,j,i]+row
if __name__=='__main__':
 data=list(timeline());assert data[-1][1]==22500
 edges=[x[0] for x in data if x[3]==0]+[22500]
 Path('cuts.h').write_text('struct Cut { int a,b,ch,i; string k,act,roles,obj,words; };\nvector<Cut> film={\n'+',\n'.join('{'+','.join(json.dumps(x,ensure_ascii=False) for x in row)+'}' for row in data)+'};\n')
 Path('cuts.json').write_text(json.dumps(data,ensure_ascii=False))
 Path('edges').write_text(''.join('%d %d\n'%t for t in zip(edges,edges[1:])))
 Path('titles.txt').write_text(';FFMETADATA1\ntitle=Mật hiệu của bà • R02\n'+''.join('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%02d  %s\n'%(edges[i]*40,edges[i+1]*40,i+1,t[0]) for i,t in enumerate(chapters)))
 print(len(data),min(b-a for a,b,*r in data),max(b-a for a,b,*r in data),edges)
