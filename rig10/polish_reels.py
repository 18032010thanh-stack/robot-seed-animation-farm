import os,json,subprocess,sys
from pathlib import Path
stage=sys.argv[1]
def run(cmd):subprocess.run(cmd,check=True)
def probe(f):
 packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,flags','-of','json',str(f)]))['packets']
 for j,o in enumerate(packets):assert abs(float(o['pts_time'])-j/25)<.0001,(f,j,o)
 return packets
d=json.load(open('cuts.json'))
ed=[int(c.split()[0]) for c in open('edges')]+[22500]
p=Path('polish');p.mkdir(exist_ok=True)
encode=['-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-g','50','-bf','0','-threads','3']
def piece(a,b,chapter,old):
 out=p/f'{chapter}_{a}_{b}.mp4'
 tool=['ffmpeg','-y','-nostdin','-loglevel','error']
 if old:
  vid,key=old
  if a not in key:
   top=min(y for y in key if y>a)
   if top<b:return piece(a,top,chapter,old)+piece(top,b,chapter,old)
  run(tool+['-ss',f'{a/25:.2f}','-i',vid,'-frames:v',str(b-a),'-map','0:v']+(['-c','copy'] if a in key else encode)+[str(out)])
 elif stage=='draw':
  cmd=['./cinema','1920']+list(map(str,range(a+ed[chapter],b+ed[chapter])))
  with open('polish/joints.log','wb') as log:
   pipe=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log,env={**os.environ,'PIPE':'1','SIZE':'1920'})
   subprocess.run(tool+['-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate','25','-i','-','-an']+encode+[str(out)],stdin=pipe.stdout,check=True)
   assert pipe.wait()==0
  assert Path('polish/joints.log').stat().st_size==0
 assert len(probe(out))==b-a
 return [str(out)]
for chapter in range(15):
 cuts=[(a-ed[chapter],b-ed[chapter]) for a,b,c,i,k,m,*_ in d if c==chapter and (m in ('hunt','place','jump') or (c,i) in [(7,4),(13,13)])]
 if not cuts:continue
 if stage=='draw':
  for a,b in cuts:print('Drawing',chapter,a,b,flush=True);piece(a,b,chapter,None)
  continue
 seq=f'seq/{chapter:02d}.mp4'
 packets=probe(seq)
 keys=[i for i,v in enumerate(packets) if v['flags'].startswith('K')]+[len(packets)]
 assert len(packets)==ed[chapter+1]-ed[chapter]
 src=(seq,keys)
 prev=0;paths=[]
 for a,b in cuts:
  if prev<a:paths+=piece(prev,a,chapter,src)
  paths+=piece(a,b,chapter,None);prev=b
 if prev<len(packets):paths+=piece(prev,len(packets),chapter,src)
 Path('revise.txt').write_text(''.join(f"file '{f}'\n" for f in paths))
 run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','revise.txt','-c','copy',seq])
 assert len(probe(seq))==len(packets)
 print('Verified',seq,len(packets))
