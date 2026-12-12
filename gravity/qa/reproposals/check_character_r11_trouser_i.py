"""Bounded all60 trouser geometry/scope proof; actual appearance remains gated."""
from pathlib import Path
import ast
import hashlib
import json
from check_character_r11_cloth_g import load,record,find,flatten,crossing

HERE=Path(__file__).resolve().parent

def main():
    old=HERE/'character_r10_ankle_f.py';new=HERE/'character_r11_trouser_i.py'
    O,N=load(old),load(new);frames=[]
    for f in range(8058,8118):
        op,np=record(O,f),record(N,f);a,b=op.records,np.records
        oi=next(i for i,r in enumerate(a) if r[0]=='path' and r[1][0][:2]==[488,305])
        ni=next(i for i,r in enumerate(b) if r[0]=='path' and '343443' in str(r[1][1]))
        oe,ne=find(a,'646173'),find(b,'646173')
        assert a[:oi]==b[:ni],(f,'foot or ankle definition prefix changed')
        assert a[oe:]==b[ne:],(f,'front/sleeve/hand/head call suffix changed')
        oa=next(i for i,r in enumerate(a) if r[0]=='path' and '24212e' in str(r[1][1]))
        na=next(i for i,r in enumerate(b) if r[0]=='path' and '24212e' in str(r[1][1]))
        assert a[oa:oa+5]==b[na:na+5],(f,'near ankle draw records changed')
        def legs(records):
            return next(r[1][0] for r in records if r[0]=='path' and r[1][0][:2]==[389,275] and r[1][1]=='151321')
        ol,nl=legs(a),legs(b)
        assert ol[5:]==nl[5:] and ol[4][-2:]==nl[4][-2:]==(416,347)
        # The F ridge material/control and right cuff field stay exact,
        # apart from the supporting surface's separately owned left boundary.
        oldfields=[r for r in a[oi:oe] if r[0]=='field']
        newfields=[r for r in b[ni:ne] if r[0]=='field']
        oldright=next(r for r in oldfields if r[1][1][:2]==[416,344.6])
        newright=next(r for r in newfields if r[1][1][:2]==[416,344.6])
        assert oldright[1][1:]==newright[1][1:] and oldright[2]==newright[2]
        assert oldright[1][0][5:]==newright[1][0][5:]
        def ridge(rs):
            return [r for r in rs if r[0]=='path' and isinstance(r[1][2],tuple)
                and r[1][2][0]=='grad' and len(r[1][0])==4
                and len(r[1][0][2])==6 and 323<r[1][0][1]<335]
        assert ridge(a)==ridge(b),(f,'F cuff ridge changed')
        checked=[]
        for i,r in enumerate(b[ni:ne],ni):
            if r[0]=='field':
                assert not crossing(flatten(r[1][0])),(f,'field base self crossing',i)
                continue
            if r[0]!='path':continue
            q=r[1][0]
            assert not crossing(flatten(q)),(f,'path self crossing',i)
            checked.append(i)
        assert not np.c.stack and not np.c.clips
        assert O['wide_camera'](f)==N['wide_camera'](f)
        assert O['wide_layout'](f)==N['wide_layout'](f)
        assert O['late_load_offsets'](f)==N['late_load_offsets'](f)
        frames.append({'frame':f,'foot_prefix_and_other_body_suffix_exact':True,
            'near_ankle_5draws_exact':True,'right_cuff_support_and_F_ridge_exact':True,
            'fixed_near_attachment':[416,347],'pose_load_camera_exact':True,
            'changed_only_trouser_interval':True,'new_paint_paths_checked':checked,
            'self_crossing_sampled':False,'clip_scopes_balanced':True,
            'old_draw_records':len(a),'new_draw_records':len(b)})
    def funcs(p):return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
    of,nf=funcs(old),funcs(new)
    assert [k for k in of if of[k]!=nf[k]]==['draw_character']
    out={'status':'GEOMETRY_SCOPE_ONLY_BEFORE_ACTUAL8058','candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
         'parent_character_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
         'frames':frames,'all_existing_top_level_helpers_AST_exact':True,
         'intentional_cloth_shape_change':'Near left shaft and cloth hem (right cuff and ankle untouched); far inner upper contour and late cloth offset using existing cuff_dx.',
         'expected_render_delta_scope':'Union of old/new near and far trouser polygons, projected by unchanged camera, plus3 native pixels AA margin; protect ankle/contact observations separately. This mask is derived before actual render and is not widened to absorb remote deltas.',
         'known_render_risk':'Additional native paint draws shift later Canvas Z order. Existing far-sleeve transparent stroke overlap is a diagnosed sensitivity; any off-mask pixels must be counted and inspected, not dismissed.',
         'limits':['40 samples/cubic crossing audit; not native mesh raster or visual approval.','Source-hidden continuations are naturally occluded, not claimed observed.','No new pose keys, source images, camera/hand/head/room/FX/contact changes.'],
         'actual_gate_order':[8058,8098,8117]}
    p=HERE/'character_r11_trouser_i_geometry.json';data=json.dumps(out,indent=2)+'\n'
    if p.exists():assert p.read_text()==data,'Frozen I proof differs.'
    else:p.write_text(data)
    print('60 states: bounded trousers only; protected ankle/right cuff/ridge/feet/pose/other body unchanged; no sampled self-cross.')
    print(hashlib.sha256(p.read_bytes()).hexdigest())

if __name__=='__main__':main()
