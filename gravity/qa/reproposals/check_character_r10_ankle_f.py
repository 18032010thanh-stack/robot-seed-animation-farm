"""Verify that F changes only the three existing cuff-ridge paint paths."""
from pathlib import Path
import ast
import hashlib
import json
from check_character_r10_ankle_e import load, record, flatten, crossing, close

HERE=Path(__file__).resolve().parent


def inside(pt, poly):
    x,y=pt; result=False
    for a,b in zip(poly,poly[1:]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            result=not result
    return result


def main():
    old=HERE/'character_r10_ankle_e.py'; new=HERE/'character_r10_ankle_f.py'
    O,N=load(old),load(new)
    rows=[]; outside=[]
    for f in range(8058,8118):
        op,np=record(O,f),record(N,f); a,b=op.records,np.records
        assert len(a)==len(b) and op.c.all==np.c.all
        changes=[]
        for i,(u,v) in enumerate(zip(a,b)):
            if close(u,v): continue
            assert u[0]==v[0]=='path'
            q=v[1][0]
            assert len(q)==4 and q[-1][1]==339.5 and q[-1][3]==341.4 and q[-1][5]==343.1
            assert isinstance(v[1][2],tuple) and v[1][2][0]=='grad'
            assert u[1][3] in (4.6,2.7,1.65)
            assert u[1][1] is None and v[1][1] is None
            assert not crossing(flatten(q)),(f,'ridge self-cross')
            gradxy,stops=v[1][2][1]
            assert all(0<=s[0]<=1 for s in stops)
            assert all(x[0]<y[0] for x,y in zip(stops,stops[1:])),(f,'unordered stops')
            assert all(0<=c<=1 for _,rgba in stops for c in rgba)
            if u[1][3]==1.65:
                surface=flatten(np.c.all[1]); top,bottom=gradxy[1],gradxy[3]
                for pt in flatten(q):
                    t=(pt[1]-top)/(bottom-top)
                    alpha=0
                    for (u0,c0),(u1,c1) in zip(stops,stops[1:]):
                        if u0<=t<=u1:
                            alpha=c0[3]+(c1[3]-c0[3])*(t-u0)/(u1-u0)
                            break
                    if alpha>.1 and not inside(pt,surface): outside.append([f,pt,alpha])
            changes.append(i)
        assert len(changes)==3,(f,changes)
        rows.append({'frame':f,'only_existing_three_ridge_paint_calls_changed':True,
            'filled_surfaces_clips_ankle_contacts_body_controls_HandF_unchanged':True,
            'changed_draw_indices':changes,'ridge_self_crossing':False})
    assert not outside, outside[:8]
    def funcs(path):
        return {x.name:ast.dump(x) for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)}
    of,nf=funcs(old),funcs(new)
    assert [k for k in of if of[k]!=nf[k]]==['draw_character']
    report={'status':'GEOMETRY_AND_SCOPE_ONLY_ACTUAL_MATERIAL_GATE_REQUIRED',
        'candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
        'parent_E_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
        'frames':rows,'visible_ridge_center_outside_unchanged_cuff_surface':outside,
        'limits':['Cubic checks sample40points per segment.','Opacity>.1 centers inside the existing clipped surface; this does not validate native material appearance.','No render, source image, audio or playback included in this check.'],
        'actual_gate_order':[8099,8058,8117,8098]}
    out=HERE/'character_r10_ankle_f_geometry.json';data=json.dumps(report,indent=2)+'\n'
    if out.exists(): assert out.read_text()==data,'Frozen F geometry differs.'
    else: out.write_text(data)
    print('60 states: only3 ridge paint calls change; filled shapes, clips, low ankle/contact and other body exact E.')
    print(hashlib.sha256(out.read_bytes()).hexdigest())


if __name__=='__main__':main()
