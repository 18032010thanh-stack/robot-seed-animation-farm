"""Generate Vietnamese narration and measured paragraph timing. No source audio reuse."""
from __future__ import annotations
import argparse, asyncio, hashlib, json, math, os, re, subprocess, sys, time, wave
from pathlib import Path

BASE = Path(__file__).resolve().parent

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--story', default=str(BASE/'story.json'))
    ap.add_argument('--output-dir', default=str(BASE/'generated'))
    ap.add_argument('--runtime', default=os.environ.get('NEM_THU_TTS_RUNTIME'))
    ap.add_argument('--rate')
    ap.add_argument('--fps', type=int, default=30)
    args=ap.parse_args()
    if args.runtime: sys.path.insert(0,args.runtime)
    import edge_tts
    import edge_tts.network
    import numpy as np
    ca=os.environ.get('SSL_CERT_FILE')
    if ca and Path(ca).is_file(): edge_tts.network.SSL_CTX.load_verify_locations(cafile=ca)
    story=json.loads(Path(args.story).read_text())
    out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    raw=out/'raw'; raw.mkdir(exist_ok=True)
    rate=args.rate or story['rate']; sr=48000
    receipts=[]; timing=[]; samples=[]; cursor=0
    lead=round(.12*sr); samples.append(np.zeros(lead,np.int16)); cursor+=lead
    async def synth(s,dst,meta):
        async def do():
            communicate=edge_tts.Communicate(s['text'],story['voice'],rate=rate)
            await communicate.save(str(dst),str(meta))
        await asyncio.wait_for(do(),timeout=55)
    for s in story['segments']:
        mp3=raw/(s['id']+'.mp3'); meta=raw/(s['id']+'.jsonl'); stamp=raw/(s['id']+'.receipt.json')
        key=hashlib.sha256(json.dumps([s['text'],story['voice'],rate],ensure_ascii=False).encode()).hexdigest()
        previous=json.loads(stamp.read_text()) if stamp.exists() else {}
        if not (mp3.exists() and mp3.stat().st_size>2000 and previous.get('request_sha256')==key):
            started=time.monotonic();asyncio.run(synth(s,mp3,meta))
            receipt={'id':s['id'],'request_sha256':key,'text':s['text'],'voice':story['voice'],'rate':rate,'provider':'Microsoft Edge online neural TTS via edge-tts','edge_tts_version':edge_tts.__version__,'tls_verification':True,'generation_wall_seconds':round(time.monotonic()-started,3),'mp3_sha256':hashlib.sha256(mp3.read_bytes()).hexdigest(),'auditioned':False}
            stamp.write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
        else: receipt=previous
        pcm=raw/(s['id']+'.pcm')
        run(['ffmpeg','-v','error','-y','-i',str(mp3),'-ac','1','-ar',str(sr),'-f','s16le',str(pcm)])
        x=np.frombuffer(pcm.read_bytes(),np.int16).copy()
        size=480; n=len(x)//size
        energy=np.sqrt(np.mean((x[:n*size].reshape(n,size).astype(float)/32768)**2,axis=1))
        active=np.where(energy>10**(-48/20))[0]
        if len(active)==0:raise RuntimeError('Empty narration '+s['id'])
        a=max(0,int(active[0]*size-.055*sr));b=min(len(x),int((active[-1]+1)*size+.10*sr))
        x=x[a:b]
        start=cursor/sr; samples.append(x);cursor+=len(x);end=cursor/sr
        events=[]
        if meta.exists():
            for line in meta.read_text().splitlines():
                e=json.loads(line)
                if e.get('type') in ['SentenceBoundary','WordBoundary']:
                    events.append({'kind':e['type'],'text':e.get('text',''),'start':max(start,start+e['offset']/1e7-a/sr),'end':min(end,start+(e['offset']+e['duration'])/1e7-a/sr)})
        timing.append({**s,'start':round(start,6),'end':round(end,6),'duration':round(end-start,6),'trim_start':a/sr,'trim_end':(len(pcm.read_bytes())//2-b)/sr,'provider_events':events})
        receipts.append(receipt)
        gap=.18 if s['id']=='S07' else .10
        if s['kind']=='punchline': gap=.8
        silence=np.zeros(round(gap*sr),np.int16);samples.append(silence);cursor+=len(silence)
        print(json.dumps({'id':s['id'],'duration':round(end-start,3),'start':start,'end':end},ensure_ascii=False),flush=True)
    frames=math.ceil(cursor/sr*args.fps);duration=frames/args.fps
    remainder=round(duration*sr)-cursor
    if remainder:samples.append(np.zeros(remainder,np.int16))
    combined=np.concatenate(samples)
    tmp=out/'narration_pre_normalize.wav'
    with wave.open(str(tmp),'wb') as w:w.setparams((1,2,sr,len(combined),'NONE','not compressed'));w.writeframes(combined.tobytes())
    wav=out/'NEM_THU_NARRATION.wav'
    result=run(['ffmpeg','-hide_banner','-y','-i',str(tmp),'-af','loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json','-ar',str(sr),'-c:a','pcm_s16le',str(wav)])
    # Measure the written PCM, not the predicted normalization output.
    measured=run(['ffmpeg','-hide_banner','-i',str(wav),'-af','loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json','-f','null','-'])
    matches=re.findall(r'\{\s*"input_i"[\s\S]*?\}',measured.stderr)
    if not matches:raise RuntimeError('Written narration loudness was not measurable')
    loud=json.loads(matches[-1])
    metrics={'integrated_lufs':float(loud['input_i']),'true_peak_dbtp':float(loud['input_tp']),'loudness_range_lu':float(loud['input_lra']),'measured_file':wav.name,'method':'FFmpeg loudnorm analysis of written 48k PCM'}
    run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','libmp3lame','-b:a','192k',str(out/'NEM_THU_NARRATION.mp3')])
    data={'title':story['title'],'subtitle':story['subtitle'],'fps':args.fps,'frame_start':0,'frame_end':frames-1,'total_frames':frames,'duration_seconds':duration,'sample_rate':sr,'voice':story['voice'],'rate':rate,'source_audio_reused':False,'loudness':metrics,'segments':timing}
    (out/'audio_timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (out/'generation_receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+'\n')
    (out/'narration_vi.txt').write_text('\n\n'.join(s['text'] for s in story['segments'])+'\n')
    def tc(t):
        ms=round(t*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
    (out/'NEM_THU_SUBTITLES.srt').write_text('\n\n'.join(f"{i+1}\n{tc(s['start'])} --> {tc(s['end'])}\n{s['text']}" for i,s in enumerate(timing))+'\n')
    print(json.dumps({k:v for k,v in data.items() if k!='segments'},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
