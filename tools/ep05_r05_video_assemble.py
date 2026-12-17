"""Assemble the 12 independently rendered ranges, no image-quality review."""
import argparse,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from src.ep05_r05_video import state,FINAL
import numpy as np,wave
p=argparse.ArgumentParser();p.add_argument('--chunks',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
ms=sorted(a.chunks.rglob('manifest.json'),key=lambda p:json.loads(p.read_text())['first_frame'])
assert len(ms)==12,len(ms)
frames=[];paths=[];sha=set()
for m in ms:
 r=json.loads(m.read_text());frames.extend(x['frame'] for x in r['frames']);sha.add(r['git_sha']);paths.append(m.parent/'chunk.mp4')
assert frames==list(range(3000)) and len(sha)==1
lst=a.out/'chunks.txt';lst.write_text(''.join("file '"+str(p.resolve())+"'\n" for p in paths))
visual=a.out/'visual.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-c','copy',str(visual)],check=True)
# SFX on true impact events, phones and final strike. Commercial song is mixed privately if supplied.
sr=48000;fx=np.zeros((50*sr,2),np.float32);rng=np.random.default_rng(365);prev={}
for n in range(3000):
 f=state(n)
 for actor in f['actors']:
  name=actor['name'];hit=actor.get('impact',False);before=prev.get(name,False);prev[name]=hit
  if hit and not before:
   duration=.55 if n>=int(FINAL*60)-8 else .115
   tt=np.arange(int(sr*duration))/sr;sig=(.12*np.sin(2*np.pi*100*tt)+.08*rng.normal(size=len(tt)))*np.exp(-tt*(12 if duration>.2 else 43));off=n*sr//60;L=min(len(tt),len(fx)-off)
   pan={'motivation':.25,'discipline':.5,'obsession':.78}[name];fx[off:off+L,0]+=sig[:L]*(1-pan);fx[off:off+L,1]+=sig[:L]*pan
with wave.open(str(a.out/'sfx.wav'),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(fx,-1,1)*32767).astype('<i2').tobytes())
output=a.out/'WILLFORGE_EP05_R05_REVIEW_540P60.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(visual),'-i',str(a.out/'sfx.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(output)],check=True)
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_read_frames,duration','-of','json',str(output)]))['streams'][0]
assert (pr['width'],pr['height'],pr['avg_frame_rate'],int(pr['nb_read_frames']))==(540,960,'60/1',3000)
(a.out/'RENDER_RECEIPT.json').write_text(json.dumps(dict(source_sha=next(iter(sha)),frames=len(frames),video=pr,review=True,quality_review='owner requested'),indent=2))
visual.unlink();(a.out/'sfx.wav').unlink();lst.unlink()
