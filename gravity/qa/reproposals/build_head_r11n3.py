"""Repair the remaining measured x50 assembly and screen-space behavior."""
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path

R=Path(__file__).resolve().parents[2]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def main():
    base=R/'qa/reproposals/head_r11n2.py'
    assert hashlib.sha256(base.read_bytes()).hexdigest()=='47e5077d36a4f93ae61baa6c691b6bf8041cf95d92732b03ad69fc1d49a95383'
    before=base.read_text();candidate=before
    # The actual N2 left-zero prefix ends at(473.95,197.53); source8096
    # reaches the lower-left turn. A small extension, not a full bottom arc.
    assert candidate.count('8096:((0.,.385)')==1
    candidate=candidate.replace('8096:((0.,.385)','8096:((0.,.415)')
    helper='''def _label_canvas_scale(p,source_frame):
    # Source glyph spacing/height stay approximately constant while the room
    # camera pushes in. Position was already screen-authored in N2; cancel
    # only the inherited uniform room scale so label spacing does not expand.
    if source_frame is None:return 1.
    scale=math.hypot(p.c.matrix[0],p.c.matrix[1])
    if scale<1e-12:raise ValueError('Label needs a nonzero canvas scale')
    return scale


def _label_source_paths(char,source_frame):
    paths=_GLYPHS[char][1]
    if char!='5' or source_frame is None:return paths
    # The source middle bar extends farther before the rounded lower return.
    q=list(paths[0]);q[4]=(10.8,-14.0)
    q[5]=(16.3,-13.3,17.6,-8.0,15.7,-3.7)
    return [q]


def _label_source_tones(source_frame):
    # Source chalk-core quantiles are brighter than N2. Narrow the segment
    # contrast while retaining the same actual pore geometry and stable RNG.
    return None if source_frame is None else ('dfe3f5','f7faff','c1cbe1','d4ddeb')


'''
    candidate=candidate.replace('def draw_force_label(',helper+'def draw_force_label(',1)
    replacements=[('    with _tx(p,x,y,size/34):','    with _tx(p,x,y,size/34/_label_canvas_scale(p,source_frame)):'),
                  ('            advance,paths=_GLYPHS[char]','            advance,_=_GLYPHS[char]\n            paths=_label_source_paths(char,source_frame)'),
                  ('progress=amount,reveal_windows=reveal_windows)','progress=amount,reveal_windows=reveal_windows,tones=_label_source_tones(source_frame))')]
    for a,b in replacements:
        assert candidate.count(a)==1,a
        candidate=candidate.replace(a,b)
    af={n.name:ast.dump(n) for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
    cf={n.name:ast.dump(n) for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef)}
    assert {n for n in af if af[n]!=cf[n]}=={'_label_reveal_windows','draw_force_label'}
    assert set(cf)-set(af)=={'_label_canvas_scale','_label_source_paths','_label_source_tones'}
    out=R/'qa/reproposals/head_r11n3.py';assert not out.exists();out.write_text(candidate)
    old,new=load('n3_old',base),load('n3_new',out)
    assert old._GLYPHS==new._GLYPHS
    ns={'copy':copy,'math':math};tree=ast.parse((R/'qa/reproposals/check_head_r11n.py').read_text())
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.ClassDef)],type_ignores=[]),'existing_qa_recorder','exec'),ns)
    Pad=ns['Pad'];rows=[]
    for f in range(8058,8118):
        p=Pad();new.draw_force_label(p,432,202,'x50',source_frame=f)
        vv=[v for c in p.commands for tri in c[3] for v in tri]
        assert all(math.isfinite(x) for v in vv for x in v)
        if f<8090:assert not vv
        if vv:rows.append({'frame':f,'triangles':sum(len(c[3]) for c in p.commands)})
    for text in ('x50','×50','x30','×30'):
        a,b=Pad(),Pad();old.draw_force_label(a,100,100,text);new.draw_force_label(b,100,100,text)
        assert a.commands==b.commands
    # Test actual mature room projection, not an invented pose. New label
    # vertices must equal the screen-authored identity-camera draw at8117.
    a,b=Pad(),Pad();scale=960/941
    a.c.matrix=(scale,0,0,scale,480-476.5*scale,270-265*scale)
    new.draw_force_label(a,432,202,'x50',source_frame=8117)
    new.draw_force_label(b,432,202,'x50',source_frame=8117)
    av=[v for c in a.commands for tri in c[3] for v in tri]
    bv=[v for c in b.commands for tri in c[3] for v in tri]
    assert len(av)==len(bv)
    error=max(abs(x-y) for p,q in zip(av,bv) for x,y in zip(p,q));assert error<1e-10,error
    wins={f:new._label_reveal_windows('0',f) for f in (8095,8096,8097)}
    for f in (8096,8097):assert all(any(c<=a and d>=b for c,d in wins[f]) for a,b in wins[f-1])
    review={'status':'FROZEN_SOURCE_ONLY_BEFORE_ACTUAL8096_8117_GATES','candidate':str(out.relative_to(R)),
            'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'base_N2_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),
            'source_evidence':['qa/head_r11n2_actual_review.json','private_reference/qa/zero_geometry/LABEL_MATURE_DRIFT.json'],
            'observed':['N2 zero left prefix terminates before source8096 lower-left turn.','N2 late glyph spacing inherits room magnification despite source spacing remaining approximately fixed.','N2 median bright chalk RGB214/217/233 is below source229/231/249 at8098; transverse color bands are too visible.'],
            'inference':'Treat the source-timed label as an independent screen-space annotation. Exact original compositing technology is unknown.',
            'scope':['8096 zero prefix .385 to .415, still cumulative.','Cancel room scale only for source-timed x50; preserve N2 anchor controls and generic labels.','Lengthen5 middle bar1.8 canonical units, retaining final turn.','Four label-only tone colors; same pore geometry, seeds, and shared chalk primitive.'],
            'preserved':['All D face and curl code','Source facial timing','Generic labels','All non-head dependencies','Shared bone/arrow chalk behavior'],
            'preflight':{'frames_checked':60,'rows':rows,'zero_reveal_monotone':True,'actual8117_projection_max_error':error,'shared_chalk_AST_exact':True,'generic_labels_command_exact':True},
            'actual_gate':'8096 assembly first; if improved without new defect,8117 checks mature glyph spacing/brightness.8098 will be covered by combined real-motion render rather than a duplicate standalone key.',
            'limits':['Color quantiles support material direction, not perceived quality.','Source glyph shape and pores remain authored approximations.','No image or raster material inputs; no visual/motion approval from preflight.'],
            'graphics_final_pass':False,'motion_final_pass':False}
    (out.parent/'head_r11n3_review.json').write_text(json.dumps(review,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':review['candidate_sha256'],'frames_checked':60,'projection_error':error}))


if __name__=='__main__':main()
