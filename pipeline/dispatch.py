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
        frames = task['frames']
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

def render(task_id):
    data=request()
    task=next(t for t in data['tasks'] if t['id']==task_id)
    out=ROOT/'renders'/task_id
    out.mkdir(parents=True,exist_ok=True)
    before={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'src').rglob('*.py'))}
    receipt={'request_id':data['request_id'],'source_sha256':SOURCE_SHA,'task':task,
        'git_commit':os.getenv('GITHUB_SHA'),'run_id':os.getenv('GITHUB_RUN_ID'),
        'run_attempt':os.getenv('GITHUB_RUN_ATTEMPT'),'fps':30,'resolution':[1920,1080],
        'code_sha256':before,'frames':[],'visual_approved':False,'full_film_complete':False}
    t0=time.monotonic()
    for frame in task['frames']:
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
    after={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'src').rglob('*.py'))}
    assert before==after,'Source files changed during rendering'
    receipt.update({'technical_pass':True,'elapsed_seconds':round(time.monotonic()-t0,3),
        'qa':{'image':'PENDING_REVIEW','motion':'NOT_TESTED_BY_STILL_GATE','full_film':'INCOMPLETE'}})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'task':task_id,'technical_pass':True,'visual_approved':False,'frames':task['frames']}))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--plan',action='store_true'); p.add_argument('--task'); a=p.parse_args()
    if a.plan:
        d=request(); print(json.dumps({'include':[{'id':t['id']} for t in d['tasks']]},separators=(',',':')))
    elif a.task: render(a.task)
    else: p.error('Choose --plan or --task')
