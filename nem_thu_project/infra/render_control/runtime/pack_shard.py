#!/usr/bin/env python3
"""Emit an identity receipt for the current project's verified contiguous frame clip."""
import argparse, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from v11 import require, hex40, hex64, integer, verify_media, save

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--request-id',required=True); p.add_argument('--render-key',required=True)
    p.add_argument('--expected-head',required=True); p.add_argument('--shard-id',required=True)
    for n in ['start','end','fps','width','height']: p.add_argument('--'+n,type=int,required=True)
    a=p.parse_args()
    import re
    require(re.fullmatch('[0-9a-f]{32}',a.request_id) and hex64(a.render_key) and hex40(a.expected_head),'Invalid render identity')
    require(os.environ.get('GITHUB_SHA')==a.expected_head,'Checkout commit does not match request')
    require(re.fullmatch('[A-Za-z0-9_-]{1,32}',a.shard_id) and integer(a.start,1,10_000_000) and integer(a.end,a.start,10_000_000),'Invalid frame range')
    require(integer(a.fps,1,120) and integer(a.width,16,8192) and integer(a.height,16,8192),'Invalid media settings')
    run_id=int(os.environ['GITHUB_RUN_ID']); attempt=int(os.environ['GITHUB_RUN_ATTEMPT'])
    require(run_id>0 and attempt>0,'Invalid run identity')
    require(sorted(x.name for x in a.directory.iterdir())==['clip.mp4'],'Shard directory must contain clip.mp4 only before packing')
    media=verify_media(a.directory/'clip.mp4',a.end-a.start+1,a.fps,a.width,a.height)
    save(a.directory/'receipt.json',dict(request_id=a.request_id,render_key=a.render_key,head_sha=a.expected_head,run_id=run_id,attempt=attempt,shard_id=a.shard_id,start=a.start,end=a.end,fps=a.fps,width=a.width,height=a.height,sha256=media['sha256']))
    print('TECHNICAL_PASS',a.shard_id,media['frames'])
if __name__=='__main__': main()
