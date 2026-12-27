import json,math
from pathlib import Path
chapters=[]
for l in Path('script.txt').read_text().splitlines():
 if l.startswith('#'):chapters.append((l[2:],[]));continue
 d,k,act,roles,o,line=l.split(' ',5)
 text=len(line)
 quick=act in ['jump','race','stop','flag','wind','blackout','cat']
 duration=.4*float(d)+.041*text+(.69 if quick else 1.21 if act in ['close','inspect','macro'] else 1.73)+.44*math.sin(len(chapters[-1][1])*2.43+len(chapters))
 if '|' in line:duration+=1
 chapters[-1][1].append((duration,k,act,roles,o,line))
def timeline():
 for j,(title,rows) in enumerate(chapters):
  w=sum(r[0] for r in rows);cum=0
  for i,(d,*row) in enumerate(rows):
   a=1500*j+round(1500*cum/w);cum+=d;b=1500*j+round(1500*cum/w)
   yield [a,b,j,i]+row
if __name__=='__main__':
 data=list(timeline());assert data[-1][1]==22500
 Path('cuts.h').write_text('struct Cut { int a,b,ch,i; string k,act,roles,obj,words; };\nvector<Cut> film={\n'+',\n'.join('{'+','.join(json.dumps(x,ensure_ascii=False) for x in row)+'}' for row in data)+'};\n')
 Path('cuts.json').write_text(json.dumps(data,ensure_ascii=False))
 Path('titles.txt').write_text(';FFMETADATA1\ntitle=Mật hiệu của bà\n'+''.join('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%02d  %s\n'%(i*60000,(i+1)*60000,i+1,t[0]) for i,t in enumerate(chapters)))
 print(len(data),min(b-a for a,b,*r in data),max(b-a for a,b,*r in data))
