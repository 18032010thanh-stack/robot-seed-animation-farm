"""Versioned animation access. All results preserve source provenance.
No generated poses are automatically promoted to approved motion.
"""
from pathlib import Path
import gzip,json,subprocess,sys
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
LOCK=json.loads((ROOT/'SOURCE_LOCK.json').read_text())['revisions']
BANKS={'EP01':('shared/ep01_pose_bank.jsonl.gz','shared/pose_index.json'), 'EP02':('shared/ep02_pose_bank.jsonl.gz','shared/ep02_pose_index.json'), 'EP03_R07':('shared/animation/ep03_r07_pose_bank.jsonl.gz','shared/animation/ep03_r07_pose_index.json'), 'EP03_R08':('shared/animation/ep03_r08_pose_bank.jsonl.gz','shared/animation/ep03_r08_pose_index.json')}
DEFAULTS=('EP01','EP02','EP03_R07')
def _require(key,allow_candidate):
 if key not in LOCK:raise ValueError('Unknown snapshot: '+key)
 if key not in DEFAULTS and not allow_candidate:raise ValueError('Non-default revision; explicitly opt in after reading TECHNIQUE_REGISTRY.json')
 return LOCK[key]
def _files(key):
 if key not in BANKS:raise ValueError('No indexed bank for revision; use evaluator instead')
 b,i=(ROOT/v for v in BANKS[key]);
 if not (b.is_file() and i.is_file()):raise FileNotFoundError('Run python tools/build_pose_banks.py --episode '+key+' in the source checkout')
 return b,i
def segments(key,actor=None,state=None,allow_candidate=False):
 spec=_require(key,allow_candidate);_,i=_files(key)
 return [{**s,'episode':key,'commit':spec['commit'],'status':spec['status']} for s in json.loads(i.read_text())['segments'] if (actor is None or s['actor']==actor) and (state is None or state.lower() in s['state'].lower())]
def pose(key,frame,actor=None,allow_candidate=False):
 spec=_require(key,allow_candidate)
 if not isinstance(frame,int) or not 0<=frame<spec['frames']:raise ValueError('frame out of range')
 b,_=_files(key)
 with gzip.open(b,'rt',encoding='utf8') as f:
  for n,line in enumerate(f):
   if n==frame:
    x=json.loads(line);assert x['frame']==frame
    return {'episode':key,'commit':spec['commit'],'frame':frame,'data':x if actor is None else next(a for a in x['actors'] if a['name']==actor)}
 raise ValueError('frame missing')
# Sampling the actual evaluator is better than interpolating a contact-constrained
# pose bank. Source time changes; downstream prop constraints/counters/SFX must
# still be recalculated and new motions rendered before promotion.
_SAMPLE='''import sys,importlib,json
m=importlib.import_module(sys.argv[1]);p=json.loads(sys.argv[2])
for i in range(p['count']):
 t=min(p['end']-1e-8,p['start']+i*p['speed']/p['fps']);f=m.evaluate(t)
 a=f if p['actor'] is None else next(x for x in f['actors'] if x['name']==p['actor'])
 print(json.dumps({'sample':i,'source_time':t,'data':a},allow_nan=False,separators=(',',':')))
'''
def sample(key,start_frame,end_exclusive,actor=None,speed=1.,fps=60,allow_candidate=False):
 import math
 spec=_require(key,allow_candidate)
 if not 0<=start_frame<end_exclusive<=spec['frames'] or not .1<=speed<=8 or not 1<=fps<=120:raise ValueError('invalid sampling parameters')
 count=math.ceil((end_exclusive-start_frame)/spec['fps']*fps/speed-1e-10)
 if count>20000:raise ValueError('Export at most 20,000 samples per call')
 q={'start':start_frame/spec['fps'],'end':end_exclusive/spec['fps'],'actor':actor,'speed':speed,'fps':fps,'count':count}
 raw=subprocess.check_output([sys.executable,'-B','-c',_SAMPLE,spec['module'],json.dumps(q)],cwd=ROOT/spec['source'],text=True)
 return {'episode':key,'source_commit':spec['commit'],'status':'SAMPLED_SOURCE_NOT_NEW_VALIDATED_ANIMATION','sampling':q,'samples':[json.loads(x) for x in raw.splitlines()]}
