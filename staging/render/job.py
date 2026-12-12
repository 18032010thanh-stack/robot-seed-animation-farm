import json,sys,os,time,subprocess as sp,hashlib,shutil,statistics
from pathlib import Path
groups={'edge':(113,313),'child':(4396,4611),'rise':(8058,8266),'sky':(27543,27890)}
def admit(q):
 a,b=groups[q['shot']]
 assert q['kind'] in ('test','take','voice')
 if q['kind']=='voice':return [],610
 ids=q.get('frames',list(range(a,b)))
 assert ids==sorted(set(ids)) and all(type(f)==int and a<=f<b for f in ids) and ids
 if q['kind']=='test':assert len(ids)<=18
 else:assert q['proof']>0 and ids==list(range(ids[0],ids[-1]+1))
 cost=max(1.4,float(q.get('p95',1.4)))*1.4
 # Every control is a deterministic function of frame number. No sim cache.
 for seq in (ids,):
  assert cost*len(seq)+90<930
 secs=200+len(ids)*cost
 assert secs<960
 return ids,secs
def call(*args):sp.run(list(map(str,args)),check=True)
def main():
 q=json.load(open('request.json'));ids,secs=admit(q);print('estimated seconds',secs)
 if 'GITHUB_OUTPUT' in os.environ:
  with open(os.environ['GITHUB_OUTPUT'],'a') as g:print('mode='+q['kind'],file=g)
 if '--check' in sys.argv or q['kind']=='voice':return
 start=time.time();o=Path('result');o.mkdir(exist_ok=True);d=Path('tmp');d.mkdir(exist_ok=True)
 name=q['shot'];isclip=q['kind']=='take'
 call('blender','-t',3,'-b','--factory-startup','--python-exit-code',1,'-P','build.py','--',d,*([f'{ids[0]}-{ids[-1]}'] if isclip else ids),'--save')
 from PIL import Image
 for f in ids:
  p=d/('%05d.png'%f)
  with Image.open(p) as im:assert im.size==(1920,1080);im.verify()
  if not isclip:shutil.copyfile(p,o/p.name)
 if isclip:
  movie=o/(name+'.mp4')
  call('ffmpeg','-v','error','-y','-framerate',30,'-start_number',ids[0],'-i',d/'%05d.png','-frames:v',len(ids),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-c:v','libx264','-crf',13,'-threads',4,'-preset','fast','-movflags','+faststart',movie)
  assert int(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',movie]))==len(ids)
 shutil.copyfile(d/'stage.blend',o/(name+'.blend'));shutil.copyfile(d/'time.csv',o/'time.csv')
 t=sorted(float(l.split(',')[1]) for l in (d/'time.csv').read_text().splitlines())
 receipt=dict(request=q,sha=os.getenv('GITHUB_SHA'),run=os.getenv('GITHUB_RUN_ID'),elapsed=time.time()-start,n=len(ids),p95=t[int(.95*len(t))],mean=statistics.mean(t),files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in o.iterdir()})
 print(receipt);(o/'receipt.json').write_text(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
