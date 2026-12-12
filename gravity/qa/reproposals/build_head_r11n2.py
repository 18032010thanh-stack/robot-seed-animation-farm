"""Compose retained D face and a source-measured x50 label repair.

This produces authored native vector controls. Reference measurements are QA;
neither a raster nor per-pixel data are used by the Blender scene.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def functions(source):
    return {n.name: n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}


def main():
    base = R/'qa/reproposals/head_r11d.py'
    reveal = R/'qa/reproposals/head_r11n.py'
    assert hashlib.sha256(base.read_bytes()).hexdigest() == '3401269f10a72f4a562903d14cff736f2eb6af64f7ec4b4cac8646747957b194'
    assert hashlib.sha256(reveal.read_bytes()).hexdigest() == '057cf713cc049e2b346f090e87d8d2051e177610ec2b7010793c8f7d560c3598'
    a, n = base.read_text(), reveal.read_text()
    nf = functions(n)
    draw = ast.get_source_segment(n, nf['draw_force_label'])
    windows = '''def _label_reveal_windows(char,source_frame):
    # Observed top cap and scattered zero perimeter at8095, then connected
    # left side at8096 and near-closed8097. Cumulative union prevents N's
    # unsupported disappearance of already exposed chalk fragments.
    if char!='0' or source_frame is None:return None
    f=int(source_frame)
    if f not in (8095,8096,8097):return None
    steps={
        8095:((0.,.075),(.205,.230),(.450,.462),(.507,.557),
              (.596,.626),(.662,.696),(.726,.752),(.803,.823),
              (.858,.897),(.974,1.)),
        8096:((0.,.385),(.430,.445),(.490,.505),(.550,.581),
              (.612,.673),(.701,.734),(.773,.820),(.864,.893),(.978,1.)),
        8097:((0.,.895),(.972,1.)),
    }
    result=[]
    for lo,hi in sorted(v for k,values in steps.items() if k<=f for v in values):
        if result and lo<=result[-1][1]:result[-1]=(result[-1][0],max(hi,result[-1][1]))
        else:result.append((lo,hi))
    return tuple(result)


def _label_profile(char,source_frame):
    # Four geometric scalars and one native stroke width per glyph. Source
    # x50 is more compact and has heavier chalk than the previous contours.
    if source_frame is None:return (0.,0.,1.,1.,3. if char=='x' else 2.9)
    return {'x':(.50,-2.60,.760,.840,4.0),
            '5':(2.52,-2.80,.803,.837,4.1),
            '0':(2.60,-2.72,.754,.839,4.1)}[char]


def _label_source_anchor(p,x,y,source_frame):
    # Five mature source poses constrain the small label drift. Position is
    # authored in screen design units, then inverted through the current
    # canvas transform. This does not copy or override the room camera.
    if source_frame is None or not 8098<=source_frame<=8117:return x,y
    keys=((8098,432.,202.),(8103,432.15,202.65),(8108,432.25,204.10),
          (8112,432.55,205.50),(8117,432.85,207.70))
    tx,ty=keys[-1][1:]
    for left,right in zip(keys,keys[1:]):
        if left[0]<=source_frame<=right[0]:
            t=(source_frame-left[0])/(right[0]-left[0])
            tx=left[1]+t*(right[1]-left[1]);ty=left[2]+t*(right[2]-left[2]);break
    a,b,c,d,e,f=p.c.matrix;det=a*d-b*c
    if abs(det)<1e-12:raise ValueError('Label needs an invertible canvas transform')
    return ((d*(tx-e)-c*(ty-f))/det,(-b*(tx-e)+a*(ty-f))/det)


'''
    draw = draw.replace('    with _tx(p,x,y,size/34):',
                        '    x,y=_label_source_anchor(p,x,y,source_frame)\n    with _tx(p,x,y,size/34):')
    draw = draw.replace('            with _tx(p,cursor,0):',
                        '            dx,dy,sx,sy,width=_label_profile(char,source_frame)\n            with _tx(p,cursor+dx,dy,sx,sy):')
    draw = draw.replace("draw_chalk_path(p,q,2.9 if char!='x' else 3.0,seed+i*103+j*19,", 'draw_chalk_path(p,q,width,seed+i*103+j*19,')
    before = ast.get_source_segment(a, functions(a)['draw_force_label'])
    assert a.count(before) == 1
    candidate = a.replace(before, windows+draw)
    out = R/'qa/reproposals/head_r11n2.py'
    assert not out.exists(), 'Frozen candidate cannot be overwritten'
    out.write_text(candidate+'\n')
    af, cf = functions(a), functions(candidate)
    changed = [k for k in af if ast.dump(af[k]) != ast.dump(cf[k])]
    assert changed == ['draw_force_label']
    assert set(cf)-set(af) == {'_label_reveal_windows','_label_profile','_label_source_anchor'}
    old, new = load('n2_base_d',base), load('n2_candidate',out)
    assert old._GLYPHS == new._GLYPHS
    # Reuse the existing simple command recorder instead of a second renderer.
    recorder = ast.parse((R/'qa/reproposals/check_head_r11n.py').read_text())
    ns={'copy':copy,'math':math}
    exec(compile(ast.Module(body=[v for v in recorder.body if isinstance(v,ast.ClassDef)],type_ignores=[]),'label_qa_recorder','exec'),ns)
    Pad=ns['Pad']; rows=[]
    for frame in range(8058,8118):
        pad=Pad();new.draw_force_label(pad,432,202,'x50',34,source_frame=frame)
        vertices=[v for cmd in pad.commands for tri in cmd[3] for v in tri]
        assert all(math.isfinite(x) for point in vertices for x in point)
        if frame<8090:assert not vertices
        if vertices:
            box=[min(v[k] for v in vertices) for k in (0,1)]+[max(v[k] for v in vertices) for k in (0,1)]
            assert 430<box[0]<box[2]<490 and 173<box[1]<box[3]<211,(frame,box)
            rows.append({'frame':frame,'triangles':sum(len(cmd[3]) for cmd in pad.commands),'design_bounds':box})
    for text in ('x50','×50','x30','×30'):
        pa,pb=Pad(),Pad();old.draw_force_label(pa,100,100,text);new.draw_force_label(pb,100,100,text)
        assert pa.commands==pb.commands,text
    wins={f:new._label_reveal_windows('0',f) for f in (8095,8096,8097)}
    for f in (8096,8097):
        assert all(any(c<=a and d>=b for c,d in wins[f]) for a,b in wins[f-1])
    proof={'status':'SOURCE_GEOMETRY_ONLY_NOT_RENDER_OR_VISUAL_PASS','candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
           'base_D_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),'all_D_face_functions_AST_exact':True,
           'chalk_primitive_and_canonical_glyph_paths_exact':True,'generic_untimed_labels_commands_exact':True,
           'frames_checked':60,'glyph_profiles':{c:new._label_profile(c,8098) for c in 'x50'},
           'zero_windows':wins,'zero_reveal_no_remask':True,'rows':rows}
    (out.parent/'head_r11n2_geometry.json').write_text(json.dumps(proof,indent=2)+'\n')
    review={'status':'FROZEN_FOR_ACTUAL8098_PROFILE_GATE','candidate':str(out.relative_to(R)),'candidate_sha256':proof['candidate_sha256'],
            'base':'D face/curl plus N semantic zero assembly; original D other scene files remain unchanged',
            'source_evidence':'private_reference/qa/zero_geometry/LABEL_MATURE_DRIFT.json',
            'observed':['Mature source glyphs are smaller than R11, with comparable bright ink area, hence heavier stroke relative to glyph size.',
                        'Source mature label drifts less horizontally and more downward than the current world-fixed label.',
                        'N windows remask already revealed portions at8096; source does not establish that disappearance.'],
            'method':'Native chalk width and per-glyph affine profiles; five sparse screen anchor poses; cumulative union of existing semantic zero arc windows.',
            'gates':'8098 mature glyph first; if gain,8096 actual assembly and8117 mature endpoint. No cache guard override; direct native render.',
            'limits':['Affine profiles cannot match every hand-drawn contour variation.','Cumulative reveal is an authored continuity inference; actual source comparison is required.','No images or raster arrays are scene inputs.'],
            'graphics_final_pass':False,'motion_final_pass':False}
    (out.parent/'head_r11n2_review.json').write_text(json.dumps(review,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':proof['candidate_sha256'],'frames_checked':60,'gates':[8098,8096,8117]}))


if __name__=='__main__':main()
