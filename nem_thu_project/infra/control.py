#!/usr/bin/env python3
"""Current-project adapter: push-trigger orchestration with unchanged V10 runtime.

This is not the V11 dispatch CLI. Render-input identity remains stable when only
run_request or the reviewed gate changes; both GitHub heads are recorded.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, re, shutil, subprocess, sys, time, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INFRA=ROOT/'infra'
HEX64=re.compile(r'^[0-9a-f]{64}$')

def require(ok,message):
    if not ok: raise RuntimeError(message)

def read(p): return json.loads(Path(p).read_text())
def write(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(data): return json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def run(argv,**kw):
    return subprocess.run([str(x) for x in argv],check=True,**kw)

def settings():
    s=read(INFRA/'settings.json')
    for k in ['fps','width','height','samples','threads','chunk_frames','max_parallel','job_timeout_minutes']:
        require(type(s[k]) is int and s[k]>0,'Invalid setting: '+k)
    require(s['width']%2==0 and s['height']%2==0,'Even video dimensions required')
    require(s['fps']<=60 and s['max_parallel']<=6,'Current operational workload limits exceeded')
    require(s['engine'] in ['CYCLES','BLENDER_EEVEE_NEXT'],'Unsupported engine')
    return s

def seal():
    files=[]
    for folder in ['scene','audio']:
        files.extend(p for p in (ROOT/folder).glob('*.py'))
        files.extend(p for p in (ROOT/folder).glob('*.json'))
    files.extend([INFRA/'control.py',INFRA/'settings.json',INFRA/'nem-thu-parkour.yml'])
    files.extend(p for p in (INFRA/'render_control').rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    require((ROOT/'scene/render_scene.py').is_file(),'Scene renderer missing')
    require((ROOT/'audio/assemble_video.py').is_file(),'Actual compositor missing')
    entries={str(p.relative_to(ROOT)):sha(p) for p in sorted(set(files))}
    lock={'schema':1,'files':entries,'settings':settings()}
    lock['render_key']=hashlib.sha256(canonical(lock)).hexdigest()
    write(INFRA/'input_lock.json',lock)
    print(json.dumps({'render_key':lock['render_key'],'file_count':len(entries)}))
    return lock

def locked():
    lock=read(INFRA/'input_lock.json')
    identity={k:v for k,v in lock.items() if k!='render_key'}
    require(hashlib.sha256(canonical(identity)).hexdigest()==lock['render_key'],'Invalid input lock identity')
    require(lock['settings']==settings(),'Settings changed after seal')
    for rel,h in lock['files'].items():
        p=(ROOT/rel).resolve()
        require(p.is_relative_to(ROOT.resolve()) and p.is_file(),'Missing locked input '+rel)
        require(sha(p)==h,'Input changed after seal: '+rel)
    return lock

def request():
    q=read(INFRA/'run_request.json')
    require(re.fullmatch(r'[a-z0-9][a-z0-9-]{1,46}',q['request_id']),'Invalid request ID')
    require(q['mode'] in ['preview','production'],'Invalid run mode')
    return q

def preview_audio_source(q):
    source=q.get('audio_source')
    if source is None:return None
    require(q['mode']=='preview','Optional audio_source is only for a preview request')
    for k in ['artifact_id','run_id']:
        require(type(source.get(k)) is int and source[k]>0,'Invalid preview audio source '+k)
    for k in ['audio_sha256','timing_sha256','story_sha256','generator_sha256']:
        require(isinstance(source.get(k),str) and HEX64.fullmatch(source[k]),'Invalid preview audio source '+k)
    require(source['story_sha256']==sha(ROOT/'audio/story.json'),'Reused narration story source changed')
    require(source['generator_sha256']==sha(ROOT/'audio/generate_audio.py'),'Reused narration generator source changed')
    return source

def output(**data):
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            for k,v in data.items():
                f.write(k+'='+(json.dumps(v,separators=(',',':')) if isinstance(v,(dict,list)) else str(v))+'\n')
    print(json.dumps(data,ensure_ascii=False))

def preflight():
    lock=locked();q=request();s=settings()
    if os.environ.get('GITHUB_REF_NAME'):
        require(os.environ['GITHUB_REF_NAME']=='nem-thu-parkour','Task branch mismatch')
        head=run(['git','rev-parse','HEAD'],cwd=ROOT,capture_output=True,text=True).stdout.strip()
        require(head==os.environ['GITHUB_SHA'],'Checkout does not match event commit')
    run([sys.executable,INFRA/'render_control/VERIFY_SOURCE.py'])
    values={'mode':q['mode'],'request_id':q['request_id'],'render_key':lock['render_key'],
            'max_parallel':s['max_parallel'],'timeout_minutes':s['job_timeout_minutes'],
            'audio_artifact_id':'','audio_run_id':''}
    if q['mode']=='preview':
        source=preview_audio_source(q)
        if source:values.update(audio_artifact_id=source['artifact_id'],audio_run_id=source['run_id'])
    if q['mode']=='production':
        g=read(INFRA/'visual_gate.json')
        require(g.get('reviewed') is True and g.get('technical_only') is True,'Actual reviewed preview gate missing')
        require(g['render_key']==lock['render_key'],'Preview gate does not match source/settings')
        for k in ['preview_run_id','audio_artifact_id']:
            require(type(g[k]) is int and g[k]>0,'Invalid gate '+k)
        require(HEX64.fullmatch(g['audio_sha256']) and HEX64.fullmatch(g['timing_sha256']),'Invalid gate audio identity')
        require(g.get('review_findings') and g.get('preview_artifacts'),'Preview review evidence missing')
        values.update(audio_artifact_id=g['audio_artifact_id'],audio_run_id=g['preview_run_id'])
    output(**values)

def audio_state(folder):
    folder=Path(folder);d=read(folder/'audio_timing.json');s=settings();lock=locked()
    require(d['fps']==s['fps'],'Audio timing FPS mismatch')
    require(d['frame_start']==0 and d['frame_end']==d['total_frames']-1,'Audio frame coverage mismatch')
    require(abs(d['duration_seconds']-d['total_frames']/s['fps'])<1e-7,'Audio duration/frame mismatch')
    require(60<=d['total_frames']<=3600,'Unexpected workload duration')
    wav=folder/'NEM_THU_NARRATION.wav'
    require(wav.is_file() and wav.stat().st_size>2000,'Missing real narration')
    q=request();h=sha(wav);timing=sha(folder/'audio_timing.json')
    if q['mode']=='preview':
        source=preview_audio_source(q)
        previous=None
        if source:
            require(h==source['audio_sha256'] and timing==source['timing_sha256'],'Requested preview audio/timing hash mismatch')
            previous=read(folder/'audio_receipt.json')
            require(previous['audio_sha256']==h and previous['timing_sha256']==timing,'Downloaded preview audio receipt mismatch')
            for name,h0 in previous['files'].items():require(sha(folder/name)==h0,'Downloaded preview audio file changed '+name)
            if previous['render_key']==lock['render_key']:
                require(previous.get('derived_from_audio_source')==source,'Rebound preview audio provenance mismatch')
                return d,previous
            require(previous['run_id']==source['run_id'],'Downloaded narration came from the wrong source run')
        if (folder/'audio_receipt.json').exists():
            existing=read(folder/'audio_receipt.json')
            if not source:
                require(existing['render_key']==lock['render_key'],'Preview narration source mismatch')
                require(existing['audio_sha256']==h and existing['timing_sha256']==timing,'Preview narration/timing bytes changed')
                for name,h0 in existing['files'].items():require(sha(folder/name)==h0,'Preview audio file changed '+name)
                return d,existing
        receipt={'schema':1,'render_key':lock['render_key'],'audio_sha256':h,'timing_sha256':timing,
                 'duration_seconds':d['duration_seconds'],'total_frames':d['total_frames'],
                 'fps':d['fps'],'source_head':os.environ.get('GITHUB_SHA'),
                 'run_id':int(os.environ.get('GITHUB_RUN_ID','0')),
                 'files':{name:sha(folder/name) for name in ['NEM_THU_NARRATION.wav','NEM_THU_NARRATION.mp3','audio_timing.json','generation_receipts.json','narration_vi.txt','NEM_THU_SUBTITLES.srt']}}
        if source:
            receipt['derived_from_audio_source']=source
            receipt['previous_render_key']=previous['render_key']
            receipt['previous_source_head']=previous.get('source_head')
        write(folder/'audio_receipt.json',receipt)
    else:
        receipt=read(folder/'audio_receipt.json');g=read(INFRA/'visual_gate.json')
        require(receipt['render_key']==lock['render_key'],'Preview audio source identity mismatch')
        require(receipt['audio_sha256']==h==g['audio_sha256'],'Approved audio bytes mismatch')
        require(receipt['timing_sha256']==timing==g['timing_sha256'],'Approved audio timing mismatch')
        require(receipt['run_id']==g['preview_run_id'],'Wrong preview audio run')
        for name,h0 in receipt['files'].items():require(sha(folder/name)==h0,'Audio file changed '+name)
    return d,receipt

def plan(folder):
    d,a=audio_state(folder);q=request();s=settings();n=d['total_frames']
    if q['mode']=='preview':
        risk=sorted(set(min(n-1,max(0,round(v*(n-1)))) for v in s['risk_frame_fractions']))
        jobs=[{'id':'proof','frames':risk}, {'id':'motion','start':0,'end':min(n-1,round(s['preview_seconds']*s['fps'])-1)}]
    else:
        jobs=[{'id':f'chunk-{i//s["chunk_frames"]:03d}','start':i,'end':min(n-1,i+s['chunk_frames']-1)} for i in range(0,n,s['chunk_frames'])]
        require([f for j in jobs for f in range(j['start'],j['end']+1)]==list(range(n)),'Chunk coverage not exact')
    output(matrix={'include':jobs},duration=d['duration_seconds'],total_frames=n,audio_sha256=a['audio_sha256'],timing_sha256=a['timing_sha256'],fps=s['fps'])

def probe(path):
    raw=run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',path],capture_output=True,text=True)
    return json.loads(raw.stdout)

def verify_video(path,n,s,audio=False):
    p=probe(path);videos=[v for v in p['streams'] if v['codec_type']=='video'];require(len(videos)==1,'Expected one video stream')
    v=videos[0];require(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p','Wrong video encoding')
    require(v['width']==s['width'] and v['height']==s['height'],'Resolution mismatch')
    require(v['avg_frame_rate']==str(s['fps'])+'/1','Frame rate mismatch')
    require(int(v['nb_read_frames'])==n,'Decoded frame count mismatch')
    require(abs(float(v['duration'])-n/s['fps'])<1/s['fps']+.001,'Video duration mismatch')
    require(any(v['codec_type']=='audio' for v in p['streams'])==audio,'Unexpected audio stream state')
    run(['ffmpeg','-v','error','-i',path,'-f','null','-'],capture_output=True)
    return {'frames':n,'fps':s['fps'],'width':s['width'],'height':s['height'],'sha256':sha(path),'bytes':Path(path).stat().st_size}

def render(args):
    lock=locked();s=settings();q=request();job=json.loads(os.environ['NEM_RENDER_JOB'])
    require(re.fullmatch(r'(proof|motion|chunk-[0-9]{3})',job['id']),'Invalid render job')
    duration=float(args.duration);n=int(args.total_frames);require(abs(duration-n/s['fps'])<1e-7,'Timeline inputs mismatch')
    frames=job.get('frames',list(range(job.get('start',0),job.get('end',-1)+1)))
    require(frames and all(type(f) is int and 0<=f<n for f in frames),'Invalid frame range')
    require(frames==sorted(set(frames)),'Duplicate/unordered frame numbers')
    if q['mode']=='production':require(frames==list(range(frames[0],frames[-1]+1)),'Production range is not contiguous')
    require(HEX64.fullmatch(args.audio_sha256),'Missing audio identity')
    ver=run(['blender','--version'],capture_output=True,text=True).stdout.splitlines()[0]
    require(ver=='Blender '+s['blender_version'],'Unexpected Blender runtime: '+ver)
    dest=Path(args.output_dir).resolve();require(not dest.exists() or not list(dest.iterdir()),'Output directory must be fresh')
    dest.mkdir(parents=True,exist_ok=True)
    tmp=Path(os.environ.get('RUNNER_TEMP',str(dest.parent)))/('nemframes-'+job['id'])
    require(not tmp.exists() or not list(tmp.iterdir()),'Frame directory must be fresh')
    tmp.mkdir(parents=True,exist_ok=True)
    command=['blender','-b','-t',s['threads'],'--python-exit-code','1','--python',ROOT/'scene/render_scene.py','--',
        '--output-dir',tmp,'--fps',s['fps'],'--duration',duration,'--width',s['width'],'--height',s['height'],
        '--samples',s['samples'],'--engine',s['engine']]
    if 'frames' in job:command+=['--frames',','.join(map(str,frames))]
    else:command+=['--start-frame',frames[0],'--end-frame',frames[-1]]
    if shutil.which('xvfb-run'):command=['xvfb-run','-a',*command]
    started=time.monotonic();run(command,cwd=ROOT);elapsed=time.monotonic()-started
    images=[tmp/f'frame_{f:06d}.png' for f in frames]
    require(all(p.is_file() and p.stat().st_size>1024 for p in images),'Rendered frame missing/empty')
    actual=sorted(int(p.stem.split('_')[-1]) for p in tmp.glob('frame_*.png'))
    require(actual==frames,'Unexpected or stale rendered frames')
    scene=read(tmp/'scene_receipt.json');require(scene['frames']==frames,'Scene receipt coverage mismatch')
    route=read(tmp/'route_validation.json');require(route['ok'] is True,'Camera/landing validation failed')
    receipt={'schema':1,'mode':q['mode'],'request_id':q['request_id'],'render_key':lock['render_key'],
      'job_id':job['id'],'run_id':int(os.environ.get('GITHUB_RUN_ID','0')),'attempt':int(os.environ.get('GITHUB_RUN_ATTEMPT','0')),
      'head_sha':os.environ.get('GITHUB_SHA'),'frames':frames,'start':frames[0],'end':frames[-1],
      'fps':s['fps'],'width':s['width'],'height':s['height'],'duration_seconds':duration,'total_frames':n,
      'audio_sha256':args.audio_sha256,'blender_version':ver,'engine':s['engine'],'samples':s['samples'],
      'render_seconds':round(elapsed,3),'average_seconds_per_frame':round(elapsed/len(frames),4)}
    if 'frames' not in job:
        enc=s['encoding'];clip=dest/'clip.mp4'
        run(['ffmpeg','-v','error','-y','-framerate',s['fps'],'-start_number',frames[0],'-i',tmp/'frame_%06d.png',
             '-frames:v',len(frames),'-an','-c:v',enc['codec'],'-preset',enc['preset'],'-crf',enc['crf'],
             '-pix_fmt',enc['pixel_format'],'-r',s['fps'],'-g',s['fps'],'-threads',s['threads'],'-movflags','+faststart',clip])
        receipt['media']=verify_video(clip,len(frames),s)
        for p in [images[0],images[-1]]:shutil.copy2(p,dest/p.name)
    else:
        for p in images:shutil.copy2(p,dest/p.name)
    for name in ['scene_receipt.json','route_validation.json']:shutil.copy2(tmp/name,dest/name)
    receipt['files']={p.name:sha(p) for p in dest.iterdir() if p.is_file()}
    write(dest/'receipt.json',receipt);print(json.dumps(receipt,ensure_ascii=False))

def collect(args):
    lock=locked();s=settings();q=request();d,a=audio_state(args.audio_dir)
    dest=Path(args.output_dir);dest.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for p in Path(args.inputs).rglob('receipt.json'):
        r=read(p)
        if r.get('request_id')!=q['request_id']:continue
        require(r['render_key']==lock['render_key'],'Shard render identity mismatch')
        require(r['audio_sha256']==a['audio_sha256'],'Shard narration identity mismatch')
        require(r['head_sha']==os.environ.get('GITHUB_SHA',r['head_sha']),'Stale source head in shard')
        for name,h in r['files'].items():require(sha(p.parent/name)==h,'Shard byte mismatch '+name)
        receipts.append((p.parent,r))
    require(receipts,'No matching shard receipts')
    # Native targeted retry keeps successful earlier shards. Select the newest
    # matching receipt for each job, after validating its current source/audio.
    chosen={}
    for folder,r in receipts:
        old=chosen.get(r['job_id'])
        if old is None or r['attempt']>old[1]['attempt']:chosen[r['job_id']]=(folder,r)
    receipts=list(chosen.values())
    clips=sorted([(p,r) for p,r in receipts if 'media' in r],key=lambda x:x[1]['start'])
    require(clips,'No matching video clips')
    if q['mode']=='production':
        coverage=[f for _,r in clips for f in r['frames']]
        require(coverage==list(range(d['total_frames'])),'Production frame gaps/duplicates/order errors')
        n=d['total_frames'];background=dest/'NEM_THU_SCENE.mp4'
    else:
        require(len(clips)==1 and clips[0][1]['job_id']=='motion','Preview motion clip missing/duplicate')
        n=len(clips[0][1]['frames']);background=dest/'NEM_THU_MOTION_SCENE.mp4'
    concat=dest/'concat.txt'
    require(all("'" not in str(p.resolve()) for p,_ in clips),'Unsupported quote in artifact path')
    concat.write_text(''.join("file '"+str((p/'clip.mp4').resolve())+"'\n" for p,_ in clips))
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',concat,'-map','0:v:0','-an','-c','copy','-movflags','+faststart',background])
    media=verify_video(background,n,s)
    proof=dest/'proof_frames';proof.mkdir(exist_ok=True)
    for folder,r in receipts:
        for p in folder.glob('frame_*.png'):shutil.copy2(p,proof/p.name)
    rows=[]
    try:
        from PIL import Image,ImageDraw
        pics=sorted(proof.glob('frame_*.png'))
        if pics:
            cols=5;tw=216;th=384;canvas=Image.new('RGB',(cols*tw,math.ceil(len(pics)/cols)*(th+24)),(18,22,25));draw=ImageDraw.Draw(canvas)
            for i,p in enumerate(pics):
                im=Image.open(p).convert('RGB');im.thumbnail((tw,th));x=i%cols*tw;y=i//cols*(th+24);canvas.paste(im,(x,y));draw.text((x+5,y+th+5),p.stem,fill='white')
            canvas.save(dest/'NEM_THU_RENDER_OVERVIEW.jpg',quality=92)
    except ImportError:pass
    write(dest/'background_receipt.json',{'request_id':q['request_id'],'render_key':lock['render_key'],
       'audio_sha256':a['audio_sha256'],'timing_sha256':a['timing_sha256'],'media':media,'shards':[r for _,r in receipts]})
    final=dest/('NEM_THU_PREVIEW_2S.mp4' if q['mode']=='preview' else 'NEM_THU_FINAL.mp4')
    command=[sys.executable,ROOT/'audio/assemble_video.py','--background',background,'--audio-dir',args.audio_dir,'--output',final]
    if q['mode']=='preview':command+=['--preview',n/s['fps']]
    run(command,cwd=ROOT)
    final_media=verify_video(final,n,s,audio=True)
    write(dest/'delivery_receipt.json',{'request_id':q['request_id'],'mode':q['mode'],'render_key':lock['render_key'],
       'head_sha':os.environ.get('GITHUB_SHA'),'run_id':int(os.environ.get('GITHUB_RUN_ID','0')),
       'audio_sha256':a['audio_sha256'],'timing_sha256':a['timing_sha256'],'final':final_media,
       'status':'TECHNICAL_PASS_REQUIRES_ACTUAL_VISUAL_REVIEW'})
    concat.unlink();print(json.dumps({'output':str(final),'media':final_media}))

def main():
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest='cmd',required=True)
    for name in ['seal','preflight']:sub.add_parser(name)
    p=sub.add_parser('plan');p.add_argument('--audio-dir',required=True)
    p=sub.add_parser('render');p.add_argument('--duration',required=True);p.add_argument('--total-frames',required=True);p.add_argument('--audio-sha256',required=True);p.add_argument('--output-dir',required=True)
    p=sub.add_parser('collect');p.add_argument('--inputs',required=True);p.add_argument('--audio-dir',required=True);p.add_argument('--output-dir',required=True)
    a=ap.parse_args()
    if a.cmd=='seal':seal()
    elif a.cmd=='preflight':preflight()
    elif a.cmd=='plan':plan(a.audio_dir)
    elif a.cmd=='render':render(a)
    elif a.cmd=='collect':collect(a)

if __name__=='__main__':main()
