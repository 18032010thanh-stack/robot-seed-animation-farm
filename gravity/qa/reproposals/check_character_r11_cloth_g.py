"""Scope/clip check for front-garment G; no visual approval is implied."""
from pathlib import Path
import ast
import hashlib
import json
from check_character_r10_ankle_e import load, Recorder, flatten, crossing

HERE=Path(__file__).resolve().parent


class Recorded(Recorder):
    def __init__(self):
        super().__init__(); self.clips_at_record={}
    def path(self,*a,**k):
        self.clips_at_record[len(self.records)]=[q[:] for q in self.c.clips]
        super().path(*a,**k)


def record(env,frame):
    p=Recorded();env['draw_character'](p,frame,env['wide_layout'](frame)[1])
    assert not p.c.stack and not p.c.clips
    return p


def find(records,needle):
    return next(i for i,r in enumerate(records) if r[0]=='path' and needle in str(r[1][1]))


def main():
    old=HERE/'character_r10_ankle_f.py'; new=HERE/'character_r11_cloth_g.py'
    O,N=load(old),load(new);frames=[]
    for f in range(8058,8118):
        op,np=record(O,f),record(N,f);a,b=op.records,np.records
        oi,ni=find(a,'646173'),find(b,'535464')
        oe,ne=find(a,'777384'),find(b,'777384')
        assert a[:oi]==b[:ni] and a[oe:]==b[ne:], (f,'non-front drawing changed')
        assert a[oi][1][0]==b[ni][1][0] and a[oi][1][2:]==b[ni][1][2:]
        front=b[ni][1][0]
        assert len(np.c.all)==len(op.c.all)+2 and np.c.all[:len(op.c.all)]==op.c.all
        assert np.c.all[-2:]==[front,front]
        assert [r for r in a[oi:oe] if r[0]=='field']==[r for r in b[ni:ne] if r[0]=='field']
        for i in range(ni+1,ne):
            r=b[i]
            if r[0]=='field': continue
            assert r[0]=='path' and np.clips_at_record[i]==[front]
            q=r[1][0]
            assert not crossing(flatten(q)),(f,'paint path self-cross',i)
        frames.append({'frame':f,'front_outer_geometry_and_ink_unchanged':True,
            'all_new_paint_clipped_to_same_front':True,'outside_front_draw_calls_identical':True,
            'F_ankle_ContactD_controls_HandF_far_sleeve_head_camera_FX_unchanged':True,
            'new_paint_self_crossing':False,'clip_scopes_balanced':True})
    def functions(p):
        return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
    of,nf=functions(old),functions(new)
    assert [k for k in of if of[k]!=nf[k]]==['draw_character']
    result={'status':'GEOMETRY_SCOPE_ONLY_ACTUAL8058_REQUIRED',
        'candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
        'parent_F_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
        'frames':frames,'existing_native_helpers_unchanged':True,
        'limits':['Cubic self-crossings use40samples per segment.','Clip recording does not prove native triangulation/material output.','Covered late crease continuation is inferred from the unchanged garment deformation, not directly observed through chalk.'],
        'actual_gate_order':[8058,8098,8117]}
    out=HERE/'character_r11_cloth_g_geometry.json';data=json.dumps(result,indent=2)+'\n'
    if out.exists():assert out.read_text()==data,'Frozen G proof differs.'
    else:out.write_text(data)
    print('60states: only front paint changes; unchanged outline, other body and controls; all new paint clipped; no sampled self-cross.')
    print(hashlib.sha256(out.read_bytes()).hexdigest())


if __name__=='__main__':main()
