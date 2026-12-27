from plan import rows
from timing import schedule
import subprocess as sp,json,sys,os,pathlib,hashlib
def run(*args):
 sp.run([str(x) for x in args],check=True)
def cmd(*args):run("ffmpeg","-hide_banner","-loglevel","error","-y",*args)
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
def size(f):
 s=probe(f)['streams'][0]
 assert [s['width'],s['height'],s['r_frame_rate'],s['has_b_frames'],s['time_base']]==[1920,1080,'25/1',0,'1/12800'],s
 return int(s['nb_frames'])
sec={n:max(s[-1] for s in schedule() if s[1]==n)//25 for n in range(1,25)}
markers=[sec[n] for n,*_ in rows]
assert hashlib.sha256(open("base.mp4","rb").read()).hexdigest()=="e15affdee7ad49f53f1271ca5f54b1bdb92e3846feeac67c5957dbdc06f35e26"
os.makedirs('parts',exist_ok=True)
os.makedirs('out',exist_ok=True)
cmd('-i','base.mp4','-map','0:v','-an','-c','copy','-map_metadata','-1','-map_chapters','-1','-f','segment','-segment_frames',','.join(str(t*25) for t in markers),'-reset_timestamps','1','parts/r%02d.mp4')
for i,(s,e) in enumerate(zip([0]+markers,markers+[312])):
 assert size('parts/r%02d.mp4'%i)==(e-s)*25,(i,s,e)
if 'test' in sys.argv:quit()
titles=[s.split('=',1)[1] for s in open('chapters.txt').read().splitlines() if s.startswith('title=')][1:]
for full in [False,True]:
 name='DEMO_R10_08m28' if full else 'CANH_MOI_R10_03m16'
 dst='out/'+name+'.mp4'
 meta=[';FFMETADATA1','title=R10 • '+('Xưởng chuyển động' if full else '14 cảnh bổ sung')]
 files=[];cursor=0;i=0
 def chapter(dt,desc):
  global cursor
  meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START=%s'%(cursor*1000),'END=%s'%((cursor+dt)*1000),'title='+desc]);cursor+=dt
 for n in range(1,25):
  if full:chapter(sec[n]-sec.get(n-1,0),titles[n-1])
  if i<len(rows) and n==rows[i][0]:
   if full:files.append('parts/r%02d.mp4'%i)
   _,k,a,b,ref,title=rows[i]
   chapter(14,('%02d+  '%n if full else '%02d  '%(i+1))+title)
   for piece,d in enumerate([a,b-a,14-b]):
    clip='parts/%02d_%d.mp4'%(i,piece)
    assert size(clip)==d*25,clip
    files.append(clip)
   i+=1
 if full:files.append('parts/r14.mp4')
 assert cursor==(508 if full else 196)
 open('manifest','w').write(''.join("file '%s'\n"%s for s in files))
 open('ch.txt','w').write('\n'.join(meta)+'\n')
 cmd('-f','concat','-safe','0','-i','manifest','-i','base.mp4','-i','base.mp4','-f','ffmetadata','-i','ch.txt','-filter_complex',f'[1:a][2:a]acrossfade=d=2,atrim=duration={cursor},afade=t=out:st={cursor-3}:d=3[m]','-map','0:v:0','-map','[m]','-map_chapters','3','-map_metadata','3','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dst)
 assert size(dst)==cursor*25
 stats=probe(dst)
 assert len(stats['chapters'])==(38 if full else 14)
 assert all(abs(float(s['duration'])-cursor)<.05 for s in stats['streams'][:2])
 cmd('-xerror','-i',dst,'-map','0:v','-map','0:a','-f','null','-')
 print(name,cursor,size(dst),len(stats['chapters']),os.stat(dst).st_size,flush=True)
 if not full:
  os.makedirs('qa',exist_ok=True)
  for j,(_,_,a,b,*_) in enumerate(rows):
   for i,v in enumerate([a*.68,a+.22,(a+b)/2,b-.21,(b+14)/2]):
    cmd('-ss',14*j+v,'-i',dst,'-frames:v','1','-vf','scale=384:216','-q:v',2,'qa/%02d-%d.jpg'%(j,i))
