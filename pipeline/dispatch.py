"""Small independent renderer driver; source media is never a render input."""
from __future__ import annotations
import argparse, hashlib, json, os, struct, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SHA = '5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04'

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def request():
    data = json.loads((ROOT/'render_request.json').read_text())
    assert data['source_sha256'] == SOURCE_SHA
    assert 1 <= data['max_parallel'] <= 4
    assert data['fps'] == 30 and data['resolution'] == [1920,1080]
    ids = set()
    for task in data['tasks']:
        assert task['id'] not in ids and task['id'].replace('-','').isalnum()
        ids.add(task['id'])
        script = (ROOT/task['script']).resolve()
        assert script.is_relative_to((ROOT/'src').resolve()) and script.is_file()
        assert ('frames' in task) != ('range' in task)
        frames = task.get('frames')
        if 'range' in task:
            start,end=task['range']
            assert isinstance(start,int) and isinstance(end,int) and 0<=start<end<=26754
            assert end-start<=300,'Pilot sequence chunks are bounded at ten seconds'
            frames=list(range(start,end))
            audit=task['audit_frames']
            assert audit==sorted(set(audit)) and len(audit)>=min(3,end-start)
            assert start in audit and end-1 in audit and all(start<=f<end for f in audit)
        assert frames and frames == sorted(set(frames))
        assert all(isinstance(f,int) and 0 <= f < 26754 for f in frames)
    return data

def invoke(command, logfile, timeout=900):
    with logfile.open('wb') as f:
        p = subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,cwd=ROOT)
    if p.returncode:
        tail=logfile.read_text(errors='replace')[-12000:]
        raise RuntimeError(f'Command exited {p.returncode}: {command}\n{tail}')

def png_info(path):
    with path.open('rb') as f: header=f.read(33)
    assert header[:8] == b'\x89PNG\r\n\x1a\n' and header[12:16] == b'IHDR'
    width,height,depth,colour = struct.unpack('>IIBB',header[16:26])
    assert (width,height)==(1920,1080) and depth==8 and colour in (2,6)
    p=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',str(path),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1'],capture_output=True,check=True)
    assert len(p.stdout)==width*height*3
    return {'width':width,'height':height,'bytes':path.stat().st_size,'sha256':digest(path),'rgb_sha256':hashlib.sha256(p.stdout).hexdigest()}

def source_inventory():
    selected=[]
    for directory in ['src','pipeline']:
        selected += [p for p in (ROOT/directory).rglob('*') if p.suffix in ('.py','.json','.z85')]
    selected += [ROOT/'render_request.json']
    return {str(p.relative_to(ROOT)):digest(p) for p in sorted(selected)}

def probe_video(path,expected_frames):
    p=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=width,height,r_frame_rate,nb_read_frames:format=duration',
        '-of','json',str(path)],capture_output=True,check=True)
    data=json.loads(p.stdout);stream=data['streams'][0]
    assert (stream['width'],stream['height'])==(1920,1080)
    assert stream['r_frame_rate']=='30/1'
    assert int(stream['nb_read_frames'])==expected_frames
    return {'sha256':digest(path),'bytes':path.stat().st_size,'probe':data}

def render_sequence(data,task,out,receipt):
    start,end=task['range']
    scene=out/'scene.blend';native_dir=out/'native';native_dir.mkdir(exist_ok=True)
    audit=[]
    # Independently rebuild three poses from the same authoring code. Comparing
    # them to the single saved native scene catches frame-dependent construction
    # that was never stored as animation in the .blend.
    for frame in task['audit_frames']:
        image=out/f'A{frame:06d}.png'
        command=['blender','--background','--threads','2','--python-exit-code','1','--python',str(ROOT/task['script']),'--',
            '--frame',str(frame),'--output',str(image),'--resolution','1920x1080','--samples',str(data['samples'])]
        if frame==start:command+=['--blend',str(scene)]
        invoke(command,out/f'A{frame:06d}_build.log')
        audit.append({'source_frame':frame,'authored':png_info(image)})
    assert scene.is_file() and scene.stat().st_size>1024
    invoke(['blender','--background',str(scene),'--threads','2','--python-exit-code','1',
        '--python',str(ROOT/'pipeline/sequence.py'),'--','--start',str(start),'--end',str(end),'--directory',str(native_dir)],
        out/'native_sequence.log',timeout=1050)
    expected=[f'F{f:06d}.png' for f in range(start,end)]
    assert sorted(p.name for p in native_dir.glob('*.png'))==expected,'Missing, extra or misnumbered native frames'
    for row in audit:
        row['native']=png_info(native_dir/f"F{row['source_frame']:06d}.png")
        row['native_rgb_exact']=row['authored']['rgb_sha256']==row['native']['rgb_sha256']
    receipt['native_rebuild_audit']=audit
    receipt['scene']={'file':scene.name,'sha256':digest(scene)}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert all(row['native_rgb_exact'] for row in audit),'Saved animation differs from independent builds'
    hashes=out/'native_rgb.framemd5'
    input_args=['ffmpeg','-v','error','-threads','1','-framerate','30','-start_number',str(start),'-i',str(native_dir/'F%06d.png')]
    invoke(input_args+['-map','0:v:0','-pix_fmt','rgb24','-f','framemd5','-y',str(hashes)],out/'native_hashes.log')
    lossless=out/'native_lossless.mkv';preview=out/'preview.mp4'
    invoke(input_args+['-frames:v',str(end-start),'-c:v','ffv1','-level','3','-pix_fmt','gbrp','-threads','2','-y',str(lossless)],out/'lossless_encode.log')
    invoke(input_args+['-frames:v',str(end-start),'-c:v','libx264','-crf','14','-preset','slow','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart','-y',str(preview)],out/'preview_encode.log')
    decoded=out/'lossless_rgb.framemd5'
    invoke(['ffmpeg','-v','error','-threads','1','-i',str(lossless),'-pix_fmt','rgb24','-f','framemd5','-y',str(decoded)],out/'lossless_verify.log')
    def frame_hashes(path):
        return [line.split(',')[-1].strip() for line in path.read_text().splitlines() if line and not line.startswith('#')]
    assert frame_hashes(hashes)==frame_hashes(decoded) and len(frame_hashes(hashes))==end-start,'Lossless encode changed decoded frames'
    receipt['sequence']={'source_range_exclusive':[start,end],'frame_count':end-start,'native_scene_only':True,
        'lossless_rgb_exact':True,'lossless':probe_video(lossless,end-start),'preview':probe_video(preview,end-start),
        'audio':'NOT_ASSEMBLED_IN_THIS_SILENT_MOTION_GATE'}
    receipt['frames']=[{'source_frame':f,'png_sha256':digest(native_dir/f'F{f:06d}.png')} for f in range(start,end)]
    # Preserve exact lossless video and its per-frame RGB verification plus audit
    # PNGs; drop redundant intermediate PNGs only after successful comparison.
    for f in range(start,end):
        if f not in task['audit_frames']:(native_dir/f'F{f:06d}.png').unlink()

def render(task_id):
    data=request()
    task=next(t for t in data['tasks'] if t['id']==task_id)
    out=ROOT/'renders'/task_id
    out.mkdir(parents=True,exist_ok=True)
    before=source_inventory()
    receipt={'request_id':data['request_id'],'source_sha256':SOURCE_SHA,'task':task,
        'git_commit':os.getenv('GITHUB_SHA'),'run_id':os.getenv('GITHUB_RUN_ID'),
        'run_attempt':os.getenv('GITHUB_RUN_ATTEMPT'),'fps':30,'resolution':[1920,1080],
        'code_sha256':before,'frames':[],'visual_approved':False,'full_film_complete':False}
    t0=time.monotonic()
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if 'range' in task:render_sequence(data,task,out,receipt)
    for frame in task.get('frames',[]):
        image=out/f'F{frame:06d}.png'
        scene=out/f'F{frame:06d}.blend'
        native=out/f'N{frame:06d}.png'
        command=['blender','--background','--threads','2','--python-exit-code','1','--python',str(ROOT/task['script']),'--',
            '--frame',str(frame),'--output',str(image),'--blend',str(scene),
            '--resolution','1920x1080','--samples',str(data['samples'])]
        invoke(command,out/f'F{frame:06d}_build.log')
        rendered=png_info(image)
        assert scene.is_file() and scene.stat().st_size>1024
        invoke(['blender','--background',str(scene),'--threads','2','--python-exit-code','1','--python',str(ROOT/'pipeline/replay.py'),'--',
            '--frame',str(frame),'--output',str(native)],out/f'F{frame:06d}_replay.log')
        replayed=png_info(native)
        exact=rendered['rgb_sha256']==replayed['rgb_sha256']
        row={'source_frame':frame,'image':image.name,'scene':scene.name,'scene_sha256':digest(scene),
             'rendered':rendered,'replayed':replayed,'native_rgb_exact':exact}
        receipt['frames'].append(row)
        (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        if not exact: raise RuntimeError('Native saved scene differs from authored render; inspect '+str(out))
    after=source_inventory()
    assert before==after,'Source files changed during rendering'
    receipt.update({'technical_pass':True,'elapsed_seconds':round(time.monotonic()-t0,3),
        'qa':{'image':'PENDING_REVIEW','motion':'PENDING_CONTINUOUS_VISUAL_REVIEW' if 'range' in task else 'NOT_TESTED_BY_STILL_GATE','full_film':'INCOMPLETE'}})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'task':task_id,'technical_pass':True,'visual_approved':False,'frames':task.get('frames'),'range':task.get('range')}))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--plan',action='store_true'); p.add_argument('--plan-github',action='store_true'); p.add_argument('--task'); a=p.parse_args()
    if a.plan or a.plan_github:
        d=request(); matrix=json.dumps({'include':[{'id':t['id']} for t in d['tasks']]},separators=(',',':'))
        if a.plan_github:
            with Path(os.environ['GITHUB_OUTPUT']).open('a') as output:
                output.write('matrix='+matrix+'\nparallel='+str(d['max_parallel'])+'\n')
        else: print(matrix)
    elif a.task: render(a.task)
    else: p.error('Choose --plan, --plan-github or --task')
