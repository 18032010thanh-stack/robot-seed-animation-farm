"""Check exact global coverage and encoded chunk identity before stream-copy concat."""
import argparse,json,subprocess,hashlib
from pathlib import Path
def probe(p):
    x=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames','-of','json',str(p)]))
    return x['streams'][0]
def main():
    p=argparse.ArgumentParser();p.add_argument('--chunks',type=Path,required=True);p.add_argument('--episode',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    ms=sorted(a.chunks.rglob('manifest.json'),key=lambda p:json.loads(p.read_text())['first_frame'])
    assert len(ms)==6,len(ms);frames=[];entries=[];shas=set()
    for m in ms:
        r=json.loads(m.read_text());shas.add(r['git_sha']);assert (r['width'],r['height'],r['fps'])==(540,960,60)
        frames += [i['frame'] for i in r['frames']]
        video=m.parent/'chunk.mp4';pr=probe(video);assert (pr['width'],pr['height'],pr['avg_frame_rate'],int(pr['nb_read_frames']))==(540,960,'60/1',500),pr
        entries.append(video.resolve())
    assert frames==list(range(3000)) and len(shas)==1
    a.out.mkdir(parents=True,exist_ok=True);lst=a.out/'chunks.txt';lst.write_text(''.join("file '"+str(v)+"'\n" for v in entries))
    output=a.out/'visual.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-c','copy','-movflags','+faststart',str(output)],check=True)
    pr=probe(output);assert int(pr['nb_read_frames'])==3000,pr
    (a.out/'QA_ASSEMBLY.json').write_text(json.dumps(dict(episode=a.episode,source='RECONSTRUCTION',source_sha=next(iter(shas)),global_frames=len(frames),stream=pr,preview=True,coverage='verified',visual_qa='pending full viewing'),indent=2))
if __name__=='__main__':main()
