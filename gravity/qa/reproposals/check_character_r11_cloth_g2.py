"""All60 scope/clip checks for G2; these do not approve actual appearance."""
from pathlib import Path
import ast
import hashlib
import json
from check_character_r11_cloth_g import load, record, find, flatten, crossing

HERE = Path(__file__).resolve().parent


def main():
    old = HERE / 'character_r11_cloth_g.py'
    new = HERE / 'character_r11_cloth_g2.py'
    O, N = load(old), load(new)
    frames = []
    for f in range(8058,8118):
        op, np = record(O,f), record(N,f)
        a,b = op.records,np.records
        oi,ni = find(a,'535464'),find(b,'535464')
        oe,ne = find(a,'777384'),find(b,'777384')
        assert a[:oi+1] == b[:ni+1] and a[oe:] == b[ne:], (f,'base or non-front changed')
        assert a[oe-6:oe] == b[ne-6:ne], (f,'directional hatches changed')
        assert op.c.all == np.c.all and len(op.c.all)==5
        assert [r for r in a[oi:oe] if r[0]=='field'] == [r for r in b[ni:ne] if r[0]=='field']
        front=b[ni][1][0]
        for i in range(ni+1,ne):
            r=b[i]
            if r[0]=='field': continue
            assert r[0]=='path' and np.clips_at_record[i]==[front]
            assert not crossing(flatten(r[1][0])), (f,'paint self-cross',i)
        frames.append({'frame':f,'base_palette_outer_contour_ink_exact_G':True,
            'all_non_front_records_exact_G':True,'warm_return_and_hatches_exact_G':True,
            'all_paint_clipped_to_original_front':True,'self_crossing_sampled':False,
            'clip_scopes_balanced':True})
    def functions(p):
        return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
    of,nf=functions(old),functions(new)
    assert [k for k in of if of[k]!=nf[k]]==['draw_character']
    result={'status':'GEOMETRY_SCOPE_ONLY_ACTUAL8058_REQUIRED',
        'candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
        'parent_G_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
        'frames':frames,'native_helpers_unchanged':True,
        'limits':['40samples/cubic self-crossing check; actual native triangulation/material still require render.',
                  'Covered late crease is attached continuation, not directly seen through chalk.',
                  'No visual or motion PASS.'],
        'actual_gate_order':[8058,8098,8117]}
    out=HERE/'character_r11_cloth_g2_geometry.json'
    data=json.dumps(result,indent=2)+'\n'
    if out.exists(): assert out.read_text()==data,'Frozen G2 proof differs.'
    else: out.write_text(data)
    print('60states preserve base, silhouette, hatches, warm return and all other body. No sampled self-cross.')
    print(hashlib.sha256(out.read_bytes()).hexdigest())


if __name__=='__main__':main()
