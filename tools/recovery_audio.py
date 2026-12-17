"""Original procedural SFX at motion impact/landing. No bundled commercial music."""
import argparse,importlib,json,wave
from pathlib import Path
import numpy as np
def main():
    p=argparse.ArgumentParser();p.add_argument('--episode',choices=['05','06'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    mod=importlib.import_module('src.ep'+a.episode);sr=48000;N=sr*50;fx=np.zeros((N,2),np.float32);rng=np.random.default_rng(365);prev={};events=[]
    for n in range(3000):
        f=mod.evaluate_frame(n)
        for actor in f['actors']:
            name=actor['name'];i=mod.NAMES.index(name);key=(name,f['day'])
            hit=actor.get('impact',False) if a.episode=='05' else not actor.get('airborne',False)
            before=prev.get(key,hit);prev[key]=hit
            if not hit or before:continue
            t=np.arange(int(sr*.105))/sr
            signal=(.12*np.sin(2*np.pi*(110 if a.episode=='05' else 74)*t)+.07*rng.normal(size=len(t)))*np.exp(-t*48)
            off=n*sr//60;L=min(len(t),N-off);panning=(.22,.5,.78)[i];fx[off:off+L,0]+=signal[:L]*(1-panning);fx[off:off+L,1]+=signal[:L]*panning
            events.append(dict(frame=n,actor=name))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(a.out),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(fx,-1,1)*32767).astype('<i2').tobytes())
    a.out.with_suffix('.json').write_text(json.dumps(dict(source='procedural SFX, no commercial music',events=events,sample_rate=sr,frames=N),indent=2))
if __name__=='__main__':main()
