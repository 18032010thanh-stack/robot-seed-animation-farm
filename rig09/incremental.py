"""Select dirty acting shots by dependency or explicit scene ID. Use a fresh output directory."""
from pathlib import Path
from timing import schedule
import sys,hashlib,json
deps={'catch.h':[6,7],'nursery.h':[1,2,3,4,5,24],'court.h':[14],'phone.h':[16],'kitchen.py':[16,18],'yard.py':[8,9,10,11,12,13,14,15,17,19,20,21,22,24]}
def state():
 files=[*Path('.').glob('*.h'),*Path('.').glob('*.cpp')]+list(map(Path,['form.py','wide.py','kitchen.py','yard.py','segments.py','timing.py','batch.sh']))
 return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files if f.name not in {'first.h','pre.h','render.h','tmptools.h','temp.h'}}
def plan(changes):
 ids=set()
 for f in changes:
  ids.update([int(f)] if f.isdigit() else deps.get(f,range(1,25)))
 assert all(1<=n<=24 for n in ids)
 return [(a,b,c,d) for i,n,k,a,b,c,d in schedule() if not k and n in ids]
if __name__=='__main__':
 if sys.argv[1:]==['snapshot']:
  Path('baseline.json').write_text(json.dumps(state(),indent=2,sort_keys=True))
 else:
  before=json.load(open('baseline.json'));after=state()
  changed=[f for f in set(before)|set(after) if before.get(f)!=after.get(f)]
  ps=plan(changed+sys.argv[1:])
  for shot in ps:print(*shot)
  print(len(ps),'shots,',sum(d-c for a,b,c,d in ps),'acting frames',file=sys.stderr)
