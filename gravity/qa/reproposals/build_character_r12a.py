"""Exact disjoint-source merge: R11 + frozen G2 front/H4 sleeve/I3 trousers.

This produces only a character proposal. It does not modify active source,
import another scene, or render anything. Head/FX integration belongs to root.
"""
from pathlib import Path
import ast,difflib,hashlib,json

H=Path(__file__).resolve().parent
BASE=('character_r10_ankle_f.py','d17d05d56ac4cefbc05608d8d220c8f45e9f854dc42cd26109e3c058dc8d58cf')
VARIANTS={
 'G2':('character_r11_cloth_g2.py','6e751c0899d6c5b75b9b2777793ce76836f815c6ec810ee5b11e628fd6e55537'),
 'H4':('character_r11_sleeve_h4.py','475af2d8221e4293a9a2cdf00f597dce616c7d4411ac83c368af238b80b75d2f'),
 'I3':('character_r11_trouser_i3.py','3ce10ad6077ccbae05566537da7c9bd5fd22e28acb64141c7e9ecc44684c1e38')}
sha=lambda b:hashlib.sha256(b).hexdigest()

def frozen_read(spec):
    name,h=spec;b=(H/name).read_bytes();assert sha(b)==h,(name,'source hash mismatch')
    return b.decode()

def source_edits():
    base=frozen_read(BASE).splitlines(keepends=True);edits=[]
    for tag,spec in VARIANTS.items():
        lines=frozen_read(spec).splitlines(keepends=True)
        for op,a,b,c,d in difflib.SequenceMatcher(None,base,lines,autojunk=False).get_opcodes():
            if op!='equal':edits.append({'tag':tag,'operation':op,'base_start0':a,'base_end0':b,
                                        'variant_start0':c,'variant_end0':d,'replacement':lines[c:d]})
    edits.sort(key=lambda e:(e['base_start0'],e['base_end0']))
    for a,b in zip(edits,edits[1:]):
        assert a['base_end0']<=b['base_start0'],('source scope overlap',a['tag'],b['tag'])
        assert not (a['base_start0']==a['base_end0']==b['base_start0']),('ambiguous shared insertion',a['tag'],b['tag'])
    return base,edits

def main():
    base,edits=source_edits();out=base[:]
    for e in reversed(edits):out[e['base_start0']:e['base_end0']]=e['replacement']
    text=''.join(out);ast.parse(text);compile(text,'character_r12a.py','exec')
    p=H/'character_r12a.py'
    if p.exists():assert p.read_text()==text,'Frozen R12a differs.'
    else:p.write_text(text)
    record={'status':'SOURCE_ONLY_EXACT_DISJOINT_MERGE_NO_RENDER','candidate_sha256':sha(p.read_bytes()),
      'base':{'path':BASE[0],'sha256':BASE[1]},
      'variants':{tag:{'path':spec[0],'sha256':spec[1]} for tag,spec in VARIANTS.items()},
      'source_hunks':[{k:v for k,v in e.items() if k!='replacement'} for e in edits],
      'conflicting_source_hunks':0,'active_source_modified':False,'rendered':False,
      'note':'Line intervals are zero-based/end-exclusive for reproducing this exact merge; visual scope is checked separately.'}
    q=H/'character_r12a_merge.json';data=json.dumps(record,indent=2)+'\n'
    if q.exists():assert q.read_text()==data,'Frozen merge record differs.'
    else:q.write_text(data)
    print(json.dumps({'candidate_sha256':sha(p.read_bytes()),'merge_sha256':sha(q.read_bytes()),'hunks':record['source_hunks']},indent=2))

if __name__=='__main__':main()
