"""Repair fissure tone and observed foreground drift without repainting floor."""
import ast
import hashlib
import json
import math
from pathlib import Path

R=Path(__file__).resolve().parents[2]


def main():
    base=R/'qa/reproposals/contact_r11_fissure_e.py'
    assert hashlib.sha256(base.read_bytes()).hexdigest()=='07a8b701a077cefb5c723d0dc6ce980ba7b23ad1bf5d13009da8e58d0ec0ef9e'
    before=base.read_text();candidate=before
    candidate=candidate.replace('from types import FunctionType','from types import FunctionType\nfrom tools2 import at',1)
    helper='''def _fissure_frame_offset(frame):
    # Five source-only camera-inverted tracking samples show foreground
    # displacement that the room's single projection does not reproduce.
    # This is an authored foreground transform, not a claim about the
    # original production camera or a claim that the floor physically moves.
    if not 8058<=frame<=8117:raise ValueError('Fissure motion outside authored shot')
    return at(frame,(8058,0.,-.75),(8078,0.,-1.5),(8098,0.,0.),
              (8108,-1.25,-.25),(8117,-2.25,1.))


'''
    candidate=candidate.replace('def _draw_fissure_e(p):',helper+'def _draw_fissure_e(p):',1)
    start=candidate.index('def _draw_fissure_e(p):');end=candidate.index('\n\nclass _FissureECanvas',start)
    old=candidate[start:end]
    new=old.replace("(.22,'2c293edc'),(.34,'202136ef'),(.49,'20223af2'),", "(.22,'2c293edc'),(.34,'1c1b2bef'),(.49,'171827f7'),")
    new=new.replace("(.64,'17203bfa'),(.82,'17233ff5'),(.96,'172644dd'),", "(.64,'17203bfa'),(.82,'0f1936f8'),(.96,'121e3ef5'),")
    assert old!=new
    lines=new.splitlines();new=lines[0]+'\n    dx,dy=_fissure_frame_offset(int(p.scene.frame_current))\n'
    new+='    p.c.save();p.c.translate(dx,dy)\n    try:\n'
    new+='\n'.join('    '+line if line else '' for line in lines[1:])
    new+='\n    finally:p.c.restore()\n'
    candidate=candidate[:start]+new+candidate[end:]
    old_funcs={n.name:ast.dump(n) for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
    new_funcs={n.name:ast.dump(n) for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef)}
    assert {k for k in old_funcs if old_funcs[k]!=new_funcs[k]}=={'_draw_fissure_e'}
    assert set(new_funcs)-set(old_funcs)=={'_fissure_frame_offset'}
    old_class=next(n for n in ast.parse(before).body if isinstance(n,ast.ClassDef))
    new_class=next(n for n in ast.parse(candidate).body if isinstance(n,ast.ClassDef))
    assert ast.dump(old_class)==ast.dump(new_class)
    out=R/'qa/reproposals/contact_r12f.py';assert not out.exists();out.write_text(candidate)
    ns={};tree=ast.parse((R/'legacy_contours/tools2.py').read_text())
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'clip','ease','ler','V','at'}],type_ignores=[]),'existing_motion_controls','exec'),ns)
    tree=ast.parse(candidate)
    selected=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name in {'_fissure_frame_offset','_fissure_e_contour'}) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_FISSURE_E_ROWS' for t in n.targets))]
    exec(compile(ast.Module(body=selected,type_ignores=[]),'fissure_source_geometry','exec'),ns)
    rows=[]
    for f in range(8058,8118):
        dx,dy=ns['_fissure_frame_offset'](f);assert math.isfinite(dx+dy)
        for edge in (0.,.36):
            q=ns['_fissure_e_contour'](edge);pts=[tuple(q[:2])]+q[2:-1]
            # Pure translation preserves the previously checked simple ring.
            assert all(math.isfinite(x+dx+y+dy) for x,y in pts)
        rows.append({'frame':f,'dx':dx,'dy':dy})
    assert ns['_fissure_frame_offset'](8098)==(0.,0.)
    tracking=json.loads((R/'private_reference/qa/fissure_f/SOURCE_FOREGROUND_DRIFT.json').read_text())
    source_support={'source_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
                    'tracking':tracking,'row_diagnostics':json.loads((R/'private_reference/qa/fissure_f/SOURCE_E_ROW_DIAGNOSTICS.json').read_text()),
                    'observed':'At late8117 E is displaced to the right/up relative to the source. A source-only translation fit over five real frames has0.96–0.98 cosine agreement with canonical8098 dark crack features. At8098 E core is too blue/bright in the middle and lower sections.',
                    'inference':'A small foreground-layer transform models the observed projection discrepancy. Original camera/parallax/compositing is unknown. No reference pixel is a scene input.',
                    'reference_frame_hashes':{str(v['frame']):hashlib.sha256((R/f"private_reference/qa/r08_motion/SOURCE_F{v['frame']:06d}.png").read_bytes()).hexdigest() for v in tracking['measurements']}}
    (out.parent/'contact_r12f_source_support.json').write_text(json.dumps(source_support,indent=2)+'\n')
    report={'status':'FROZEN_SOURCE_ONLY_BEFORE_ACTUAL8117_GATE','candidate':str(out.relative_to(R)),
            'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'base_E_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),
            'changes':['Frame-aware foreground translation from five source tracking measurements.','Four existing core gradient stops darkened; no outline growth or tail lengthening.'],
            'preserved':['All E contour rows','The two-object draw budget','ContactD near-ankle opening','Bank and floor patches','Room/cache producer','Character/head/FX/camera/render settings'],
            'geometry':{'all60_offsets_finite':True,'translations':rows,'canonical8098_zero_offset':True,'contour_shape_and_ring_topology_unchanged':True},
            'actual_gate':'8117 first; if gain,8098 validates canonical material and8078 validates largest upward offset/bank connection. Full motion remains required.',
            'limits':['Source patch tracking is a geometric diagnostic, not delivered frame registration. All actual comparison remains exact source frame with zero spatial/time alignment.','Neighboring floor brightness and texture discrepancies remain outside this edit.','No image material or visual acceptance from source preflight.'],
            'graphics_final_pass':False,'motion_final_pass':False}
    (out.parent/'contact_r12f_review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':report['candidate_sha256'],'frames_checked':60}))


if __name__=='__main__':main()
