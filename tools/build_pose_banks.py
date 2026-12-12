"""Generate or verify exact samples from isolated, locked episode evaluators.
Never rewrite EP01/EP02 historic banks. JSON output uses canonical key order only
for comparison; actor order follows the source or existing bank.
"""
import argparse,gzip,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LOCK=json.loads((ROOT/'SOURCE_LOCK.json').read_text())['revisions']
CONFIG={'EP01':('shared/ep01_pose_bank.jsonl.gz','shared/pose_index.json'), 'EP02':('shared/ep02_pose_bank.jsonl.gz','shared/ep02_pose_index.json'), 'EP03_R07':('shared/animation/ep03_r07_pose_bank.jsonl.gz','shared/animation/ep03_r07_pose_index.json'), 'EP03_R08':('shared/animation/ep03_r08_pose_bank.jsonl.gz','shared/animation/ep03_r08_pose_index.json')}
CODE='''import importlib,json,sys
m=importlib.import_module(sys.argv[1])
for n in range(m.N_FRAMES):
 f=m.evaluate_frame(n);print(json.dumps(f,separators=(',',':'),allow_nan=False))
'''
def dumps(o):return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)
def sample_equal(a,b,tol=1e-8):
 if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool) and not isinstance(b,bool):return abs(a-b)<=tol
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(sample_equal(a[k],b[k],tol) for k in a)
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(sample_equal(x,y,tol) for x,y in zip(a,b))
 return a==b
def segments(frames,day=True):
 result=[]
 for actor in ('discipline','motivation','obsession'):
  old=None;start=0
  for n,f in enumerate(frames):
   a=next(x for x in f['actors'] if x['name']==actor);k=(a['state'],a.get('day',f.get('day')) if day else None)
   if old!=k:
    if old is not None:result.append({'actor':actor,'state':old[0],**({'day':old[1]} if day else {}),'start_frame':start,'end_exclusive':n})
    old=k;start=n
  if old is not None:result.append({'actor':actor,'state':old[0],**({'day':old[1]} if day else {}),'start_frame':start,'end_exclusive':len(frames)})
 return result
def generate(key,out,verify=True):
 spec=LOCK[key]; paths=CONFIG[key]; bank=out/paths[0];idx=out/paths[1]
 # Streaming source evaluation; temp file isolates module imports and bounds memory.
 with tempfile.TemporaryFile(mode='w+t',encoding='utf8') as buf:
  subprocess.run([sys.executable,'-B','-c',CODE,spec['module']],cwd=ROOT/spec['source'],stdout=buf,check=True)
  buf.seek(0);frames=[];existing=bank.exists() and verify;old_stream=gzip.open(bank,'rt',encoding='utf8') if existing else None
  h=hashlib.sha256();exact=0;numeric=0
  for n,line in enumerate(buf):
   src=json.loads(line);assert len(src['actors'])==3
   if key=='EP01':fresh={'frame':n,'actors':[{k:v for k,v in actor.items() if k not in ('day','counter')} for actor in src['actors']],'detached_arms':src['detached_arms']}
   elif key=='EP02':fresh={'frame':n,'actors':src['actors']}
   else:fresh={'frame':n,**src}
   if old_stream:
    old=json.loads(next(old_stream));assert old['frame']==n
    # EP01 bank actor order was sorted independently from evaluate(); compare by name.
    a={x['name']:x for x in old['actors']};b={x['name']:x for x in fresh['actors']}
    assert sample_equal(a,b),(key,n,'actor values differ')
    assert sample_equal({k:v for k,v in old.items() if k!='actors'},{k:v for k,v in fresh.items() if k!='actors'}),(key,n,'scene values differ')
    exact+=int(dumps(a)==dumps(b));numeric+=1;fresh=old
   frames.append(fresh);h.update((dumps(fresh)+'\n').encode())
  if old_stream:assert not old_stream.readline();old_stream.close()
 assert len(frames)==spec['frames']
 index=segments(frames,day=key!='EP01');report={'episode':key,'source_commit':spec['commit'],'frame_count':len(frames),'actor_pose_records':len(frames)*3,'segment_count':len(index),'normalized_sha256':h.hexdigest(),'source_match_exact_frames':exact if existing else len(frames),'source_match_numeric_frames':numeric if existing else len(frames),'bank_was_present':existing}
 if existing:
  original=json.loads(idx.read_text());a=original['segments'];assert sorted(a,key=dumps)==sorted(index,key=dumps),(key,len(a),len(index))
 else:
  bank.parent.mkdir(parents=True,exist_ok=True)
  with gzip.GzipFile(filename=str(bank),mode='wb',mtime=0,compresslevel=6) as f:
   for v in frames:f.write((dumps(v)+'\n').encode())
  idx.parent.mkdir(parents=True,exist_ok=True);idx.write_text(json.dumps({**report,'fps':60,'coordinates':'source screen pixels; l/r = screen side; rope z virtual','segments':index},indent=2)+'\n')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT);p.add_argument('--episode',choices=list(CONFIG),action='append');a=p.parse_args()
 print(json.dumps([generate(k,a.out.resolve()) for k in a.episode or CONFIG],indent=2))
