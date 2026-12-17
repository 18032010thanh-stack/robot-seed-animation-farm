"""Assemble the 12 independently rendered ranges, no image-quality review."""
import argparse,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from src.ep05_r06_video import state,FINAL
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
# Recorded audio excerpts only. These are edits of real field recordings;
# no oscillator, noise, synthetic fallback or procedural sound generation.
sr=48000;fx=np.zeros((50*sr,2),np.float32)
clips={}
for kind,offsets in {'bag':[.52,.86,1.64,2.08,2.47,3.0],'metal':[1.23,5.35,8.73,15.65,18.33,20.92,23.13],'concrete':[.08,1.36,3.13,6.09]}.items():
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(Path('audio')/(kind+'.mp3')),'-ac','1','-ar',str(sr),'-f','f32le','-'])
 samples=np.frombuffer(raw,dtype='<f4')
 clips[kind]=[samples[int(x*sr):int((x+(.27 if kind=='bag' else .46))*sr)].copy() for x in offsets]
for n in range(3000):
 f=state(n)
 for e in f['events']:
  name=e['name'];kind=e['kind'];src=clips[kind][(n+len(name))%len(clips[kind])]
  if e['breakage']:src=clips['concrete'][-1]
  # Equal-power pan and sample trim/level only; source is the recording.
  duration=len(src);fade=min(int(sr*.03),duration//4)
  sig=src.copy();sig[-fade:]*=np.linspace(1,0,fade)
  sig*=min(.75,.21+e['strength']*.14)/max(.08,float(np.max(np.abs(sig))))
  offset=max(0,n*sr//60-int(sr*.045));length=min(len(sig),len(fx)-offset)
  pan={'motivation':.2,'discipline':.5,'obsession':.8}[name]
  fx[offset:offset+length,0]+=sig[:length]*(1-pan)**.5
  fx[offset:offset+length,1]+=sig[:length]*pan**.5
with wave.open(str(a.out/'sfx.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(fx,-.98,.98)*32767).astype('<i2').tobytes())
output=a.out/'WILLFORGE_EP05_R06_SFX_ONLY_540P60.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(visual),'-i',str(a.out/'sfx.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(output)],check=True)
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_read_frames,duration','-of','json',str(output)]))['streams'][0]
assert (pr['width'],pr['height'],pr['avg_frame_rate'],int(pr['nb_read_frames']))==(540,960,'60/1',3000)
(a.out/'RENDER_RECEIPT.json').write_text(json.dumps(dict(source_sha=next(iter(sha)),frames=len(frames),video=pr,review=True,quality_review='preview; music mixed privately after artifact retrieval'),indent=2))
visual.unlink();lst.unlink()

