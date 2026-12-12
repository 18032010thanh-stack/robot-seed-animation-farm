"""R08 audio restoration: preserve R07 decoded mix outside restored chapter.
Restore matching original reference music clock and deterministic Day100 foley.
Source publication rights are unverified. No external audio uploaded to GitHub.
"""
from pathlib import Path
from math import pi,sin
import sys,subprocess,hashlib,json,wave
import numpy as np
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--reference',type=Path,required=True)
parser.add_argument('--r07',type=Path,required=True)
parser.add_argument('--r07-qa',type=Path,required=True)
parser.add_argument('--source-root',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args();WORK=args.out.resolve();WORK.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(args.source_root.resolve()))
from src import ep03 as ep
RATE=48000;N=ep.N_FRAMES*800
source=args.reference.resolve();old=args.r07.resolve()
def packets(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip().split('=')[1]
assert packets(source)==ep.CONFIG['audio_hash']
assert hashlib.sha256(old.read_bytes()).hexdigest()==json.loads(args.r07_qa.read_text())['sha256']
def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).astype(np.float64)
music=pcm(source);prior=pcm(old);assert len(music)>=N and len(prior)>=2309*800
mix=music[:N].copy();cut1=1506*800;cut2=2196*800;shift=cut2-cut1;cross=round(.20*RATE)
# Decoded R07 mix retained exactly outside two small crossfade windows.
mix[:cut1-cross]=prior[:cut1-cross]
q=(.5-.5*np.cos(np.linspace(0,pi,cross)))[:,None]
mix[cut1-cross:cut1]=prior[cut1-cross:cut1]*(1-q)+music[cut1-cross:cut1]*q
mix[cut2:cut2+cross]=music[cut2:cut2+cross]*(1-q)+prior[cut1:cut1+cross]*q
mix[cut2+cross:]=prior[cut1+cross:cut1+N-cut2]
# Day100-only original procedural Foley and restrained rain ambience.
rng=np.random.default_rng(73108);fx=np.zeros_like(mix)
def place(t,s,pan,gain):
 i=round(t*RATE);start=max(cut1,i);end=min(cut2,i+len(s))
 if end<=start:return
 weights=np.sqrt(np.array([(1-pan)/2,(1+pan)/2]));fx[start:end]+=s[start-i:end-i,None]*weights*gain
def noise(dur):
 n=round(dur*RATE);x=rng.normal(0,1,n);x=x-np.convolve(x,np.ones(13)/13.,mode='same');x=np.convolve(x,np.ones(6)/6.,mode='same');return x/max(1e-6,np.max(np.abs(x)))
def thud(dur):
 t=np.arange(round(dur*RATE))/RATE;return (np.sin(2*pi*(84*t-135*t*t))*.7+noise(dur)*.3)*np.exp(-t*39)*np.minimum(t/.004,1)
def swish(dur):
 x=noise(dur);return x*np.sin(np.linspace(0,pi,len(x)))**2
def phase_inverse(target):
 lo=0.;hi=1.
 for _ in range(32):
  mid=(lo+hi)/2
  if mid-.45*sin(2*pi*mid)/(2*pi)<target:lo=mid
  else:hi=mid
 return (lo+hi)/2
landings=0;turns=0
for name,events in ep.SCHEDULE[100].items():
 pan={'motivation':-.68,'discipline':0.,'obsession':.68}[name]
 for ev in events:
  a,b=ev['start'],ev['end'];landings+=1;place(b,thud(.09),pan,.025 if name=='discipline' else .038)
  g=.19 if ev['turns']==1 else .13
  for k in range(ev['turns']):
   turns+=1;t=a+(b-a)*(g+(1-g)*phase_inverse((k+.5)/ev['turns']));dt=min(.055,max(.018,(b-a)/ev['turns']*.42));place(t-dt*.5,swish(dt),pan,.020 if name=='discipline' else .030)
# Quiet filtered rain; no artificial loudness changes or beat reset.
nt=cut2-cut1
for ch in range(2):
 raw=rng.normal(0,1,nt);raw=np.convolve(raw,np.ones(15)/15.,mode='same');raw=raw-np.convolve(raw,np.ones(120)/120.,mode='same');raw*=.0038/max(np.sqrt(np.mean(raw*raw)),1e-8)
 envelope=np.minimum(np.arange(nt)/RATE/.50,np.arange(nt)[::-1]/RATE/.50).clip(0,1)
 fx[cut1:cut2,ch]+=raw*envelope
mix+=fx
peak=float(np.abs(mix).max());assert peak<1.,peak
assert np.array_equal(mix[:cut1-cross],prior[:cut1-cross]);assert np.array_equal(mix[cut2+cross:],prior[cut1+cross:cut1+N-cut2])
output=WORK/'R08_AUDIO_48K.wav'
with wave.open(str(output),'wb') as w:w.setparams((2,2,RATE,0,'NONE','not compressed'));w.writeframes(np.round(mix*32767).astype('<i2').tobytes())
report={'duration':N/RATE,'samples':N,'source_music_packet_sha256':packets(source),'r07_audio_packet_sha256':packets(old),'preserved_decoded_mix_samples':int(cut1-cross+N-cut2-cross),'crossfade_seconds_each':cross/RATE,'restored_chapter_seconds':shift/RATE,'new_day100_landings':landings,'new_day100_rope_sfx':turns,'rain_rms_target':.0038,'peak':peak,'mix_rms':float(np.sqrt(np.mean(mix*mix))),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'rights':'UNVERIFIED_PRIVATE_REVIEW_ONLY','note':'Preserves R07 PCM outside restoration windows before re-encoding; AAC output not byte-identical. Audio analysis not subjective listening.'}
(WORK/'audio_qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
