#!/usr/bin/env python3
"""Connector byte bridge into the unchanged V10 artifact manager.

JSON on stdin contains actual connector run/jobs/artifacts responses and one
download file_uri per requested artifact ID. Signed URLs are never printed or
retained. Do not use this for Library materialization.
"""
import argparse,json,shutil,sys,urllib.request,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'render_control/vendor/tools/render-control'))
import status,artifact_manager

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args()
    data=json.load(sys.stdin);repo=data['repository'];r=data['run'];jobs=data['jobs'];arts=data['artifacts']
    if len(jobs)>=100 or len(arts)>=100:raise ValueError('Supply a paginated snapshot through the V10 manager for 100+ entries')
    rid=r['id'];base=f'/repos/{repo}/actions/runs/{rid}'
    def get(path):
        if path==base:return r
        if path.startswith(base+'/jobs?'):return {'jobs':jobs}
        if path.startswith(base+'/artifacts?'):return {'artifacts':arts}
        raise ValueError('Unexpected snapshot resource')
    snap=status.snapshot(repo,rid,get=get)
    a.root.mkdir(parents=True,exist_ok=True);(a.root/'snapshot.json').write_text(json.dumps(snap,indent=2))
    received=[]
    for entry in data['downloads']:
        aid=entry['artifact_id'];matched=[x for x in snap['artifacts'] if x['id']==aid]
        if len(matched)!=1:raise ValueError('Downloaded artifact does not belong to observed run')
        artifact=matched[0]
        def acquire(path):
            uri=entry['file_uri']['download_url']
            if not uri.startswith('https://'):raise ValueError('HTTPS download required')
            with urllib.request.urlopen(uri,timeout=55) as response,path.open('wb') as f:shutil.copyfileobj(response,f)
        receipt=artifact_manager.store(a.root/'cache',snap,artifact,acquire,'ingest')
        folder=a.root/'extracted'/str(aid);folder.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(receipt['archive']) as z:
            for m in z.infolist():
                target=(folder/m.filename).resolve()
                if not target.is_relative_to(folder.resolve()):raise ValueError('Unsafe archive member path')
                if (m.external_attr>>16)&0o170000==0o120000:raise ValueError('Archive symlink rejected')
            z.extractall(folder)
        received.append({**receipt,'extracted':str(folder.resolve())})
    (a.root/'received.json').write_text(json.dumps(received,indent=2))
    print(json.dumps(received,indent=2))

if __name__=='__main__':main()
