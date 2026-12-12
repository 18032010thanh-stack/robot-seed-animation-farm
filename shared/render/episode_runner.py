"""Reusable episode render gate for a mutable workspace. No arbitrary shell.
Proof always allowed; full requires explicit full_authorized and plan mode full.
Uses actual episode evaluator and Blender/Skia renderer; source engine declared.
"""
import argparse,importlib,json,subprocess,sys,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
def config():
 c=json.loads((ROOT/'episode_request.json').read_text());assert c['fps']==60 and c['width']==1080 and c['height']==1920
 assert isinstance(c['frame_count'],int) and 0<c['frame_count']<=3000,'Generic assembler currently supports at most 3000 frames; adapt and test longer episodes.'
 assert isinstance(c['chunk_frames'],int) and 8<=c['chunk_frames']<=384
 assert c['renderer'].endswith('.py') and (ROOT/c['renderer']).resolve().is_relative_to(ROOT) and (ROOT/c['renderer']).is_file()
 assert all(p.isidentifier() for p in c['motion_module'].split('.'))
 m=importlib.import_module(c['motion_module']);assert m.N_FRAMES==c['frame_count']
 assert c['proof_frames'] and len(c['proof_frames'])<=32 and len(set(c['proof_frames']))==len(c['proof_frames']) and all(isinstance(n,int) and 0<=n<c['frame_count'] for n in c['proof_frames'])
 return c,m
def plan(c,mode):
 assert mode in ('proof','full')
 if mode=='full':assert c['mode']=='full' and c['full_authorized'] is True,'Full render not authorized in locked request'
 return {'mode':mode,'frame_count':c['frame_count'],'include':[{'start':a,'end':min(a+c['chunk_frames'],c['frame_count'])} for a in range(0,c['frame_count'],c['chunk_frames'])] if mode=='full' else [{'start':0,'end':0}]}
def run(c,cmd,start,end,out):
 if cmd=='proof':frames=c['proof_frames'];args=['--frames',','.join(map(str,frames))]
 else:plan(c,'full');assert 0<=start<end<=c['frame_count'];frames=list(range(start,end));args=['--start',str(start),'--end',str(end)]
 # Blender 4.0 resolves relative --python paths from inherited PWD.
 # Align both cwd and PWD for isolated workspaces without touching locked source.
 env=os.environ.copy();env['PWD']=str(ROOT)
 subprocess.run([sys.executable,c['renderer'],*args,'--output',str(out)],cwd=ROOT,env=env,check=True)
 subprocess.run([sys.executable,'tools/frame_manifest.py','--input',str(out),'--frames',','.join(map(str,frames)),'--output',str(out/'manifest.json')],cwd=ROOT,check=True)
 receipt=json.loads((out/'render_manifest.json').read_text());manifest=json.loads((out/'manifest.json').read_text());assert [(x['frame'],x['sha256']) for x in receipt['frames']]==[(x['frame'],x['sha256']) for x in manifest['frames']]
 if 'ep03' in c['renderer']:
  r=json.loads((out/'blender_receipt.json').read_text());assert r['engine']=='CYCLES'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=['plan','check','proof','chunk']);p.add_argument('--mode',choices=['proof','full'],default='proof');p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,default=0);p.add_argument('--output',type=Path,default=Path('out/proof'));a=p.parse_args();c,m=config()
 if a.command=='plan':print(json.dumps(plan(c,a.mode),separators=(',',':')))
 elif a.command=='check':print(json.dumps(m.numeric_checks(),indent=2))
 else:run(c,a.command,a.start,a.end,a.output.resolve())
