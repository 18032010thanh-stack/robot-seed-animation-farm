#!/usr/bin/env python3
"""STICKMAN SERIES: inspect, verify, prepare, or export real source poses.
The frozen source is never patched by this tool. Candidate versions require
explicit opt-in. New motion must pass contact, visual and motion review.
"""
from pathlib import Path
import argparse,json,sys,hashlib,shutil,subprocess,importlib.util
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shared import library
LOCK=library.LOCK
PROOF={'EP01':[300], 'EP02':[1131], 'EP03_R07':[1690], 'EP03_R08':[1650]}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_source(key):
 v=LOCK[key];d=ROOT/v['source'];expected=v['files'];actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.ttf','.otf')}
 assert actual==set(expected),(key,'tree mismatch',sorted(actual-set(expected)),sorted(set(expected)-actual))
 for n,r in expected.items():
  p=d/n;b=p.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'],(key,n)
 return {'episode':key,'commit':v['commit'],'blob_count':len(expected),'status':'SOURCE_LOCK_PASS'}
def verify(public=False,numeric=False):
 results=[verify_source(k) for k in LOCK]
 if not public:
  manifest=ROOT/'MANIFEST_SHA256.json'
  if not manifest.is_file():raise FileNotFoundError('Full archive manifest absent; use --public only for public source checkout')
  entries=json.loads(manifest.read_text())['files'];actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p!=manifest}
  assert actual==set(entries),('package manifest path coverage',sorted(actual-set(entries))[:20],sorted(set(entries)-actual)[:20])
  for k,v in entries.items():p=ROOT/k;assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],k
 else:entries={}
 motion={}
 if numeric:
  for key in (*library.DEFAULTS,'EP03_R08'):
   v=LOCK[key];cmd=[sys.executable,'-B','-m',v['module']];motion[key]=json.loads(subprocess.check_output(cmd,cwd=ROOT/v['source'],text=True))
  for key in ('EP03_R07','EP03_R08'):
   v=LOCK[key];motion[key]['rope']=json.loads(subprocess.check_output([sys.executable,'-B','-m','tools.ep03_r06_audit'],cwd=ROOT/v['source'],text=True))
 return {'status':'PASS','package_files_verified':len(entries),'source_locks':results,'numeric':motion,'mode':'PUBLIC_SOURCE' if public else 'FULL_ARCHIVE','note':'Technical verification only; no automatic visual or creative approval'}
def prepare(key,dest,candidate=False,exact=False):
 v=library._require(key,candidate);verify_source(key);dest=dest.resolve()
 if dest.exists() or dest.is_relative_to(ROOT):raise ValueError('Use new destination outside master')
 shutil.copytree(ROOT/v['source'],dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
 if not exact:
  # Old automatic push triggers are a cost hazard. Archive, do not mutate the original.
  if (dest/'.github/workflows').exists():shutil.move(str(dest/'.github/workflows'),str(dest/'workflow_history'))
  (dest/'.github/workflows').mkdir(parents=True,exist_ok=True)
  shutil.copy2(ROOT/'shared/render/episode_workflow.yml',dest/'.github/workflows/episode.yml')
  shutil.copy2(ROOT/'shared/render/episode_runner.py',dest/'tools/episode_runner.py')
  # Reuse latest generic tools; they are isolated from the frozen snapshot.
  for tool in ('assemble.py','collect_chunks.py','frame_manifest.py','ep03_final_seams.py'):
   src=ROOT/LOCK['EP03_R07']['source']/'tools'/tool;shutil.copy2(src,dest/'tools'/tool)
  request={'mode':'proof','source_episode':key,'source_commit':v['commit'],'renderer':v['renderer'],'motion_module':v['module'],'frame_count':v['frames'],'fps':v['fps'],'width':1080,'height':1920,'proof_frames':PROOF.get(key,[0]),'chunk_frames':128,'full_authorized':False}
  (dest/'episode_request.json').write_text(json.dumps(request,indent=2)+'\n')
  (dest/'NEW_EPISODE_README.md').write_text('Read MASTER.md from the Production Master first. This is a mutable copy, not an approved new episode. Configure actual story and dependency impact before enabling full. Historical workflows are archived; manual proof/full template has only been exercised by its documented tests. Do not upload media/reference/music or private data.\n')
 return {'workspace':str(dest),'source':key,'commit':v['commit'],'exact':exact,'mode':'offline historical checkout, never push old workflows' if exact else 'manual proof default','renderer':v['renderer'],'frames':v['frames']}
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
 s.add_parser('list');v=s.add_parser('verify');v.add_argument('--public',action='store_true');v.add_argument('--numeric',action='store_true')
 c=s.add_parser('prepare');c.add_argument('episode',choices=LOCK);c.add_argument('destination',type=Path);c.add_argument('--candidate',action='store_true');c.add_argument('--exact',action='store_true')
 for name in ('segments','pose','sample'):
  q=s.add_parser(name);q.add_argument('episode',choices=LOCK);q.add_argument('--actor');q.add_argument('--candidate',action='store_true')
  if name=='segments':q.add_argument('--state');q.add_argument('--limit',type=int,default=20)
  elif name=='pose':q.add_argument('frame',type=int)
  else:q.add_argument('start',type=int);q.add_argument('end',type=int);q.add_argument('--speed',type=float,default=1.);q.add_argument('--fps',type=int,default=60);q.add_argument('--out',type=Path,required=True)
 a=p.parse_args()
 if a.cmd=='list':r={k:{x:y for x,y in v.items() if x!='files'} for k,v in LOCK.items()}
 elif a.cmd=='verify':r=verify(a.public,a.numeric)
 elif a.cmd=='prepare':r=prepare(a.episode,a.destination,a.candidate,a.exact)
 elif a.cmd=='segments':r=library.segments(a.episode,a.actor,a.state,a.candidate)[:a.limit]
 elif a.cmd=='pose':r=library.pose(a.episode,a.frame,a.actor,a.candidate)
 else:
  result=library.sample(a.episode,a.start,a.end,a.actor,a.speed,a.fps,a.candidate);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2));r={'output':str(a.out),'samples':len(result['samples']),'status':result['status']}
 print(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
