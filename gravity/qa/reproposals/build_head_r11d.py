"""Correct measured grit-feature geometry and muted teeth from actual source QA."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    base = ROOT / 'qa/reproposals/head_r11c.py'
    original = base.read_text()
    assert hashlib.sha256(base.read_bytes()).hexdigest() == '37bec241b79b6b01cf7e908ff51bd7725af3b85fdc2f533788fd5e08d6316857'
    candidate = original
    replacements = [
        ("p.line([32.6,-6.1,(36.3,-7.2,41.0,-9.6,44.6,-11.1)],INK,2.6)",
         "p.line([34.0,-6.1,(37.1,-7.2,41.5,-9.1,44.2,-10.4)],INK,2.2)"),
        ("p.line([-1.7,-22.5,(3.9,-19.1,10.7,-14.5,15.0,-10.8)],INK,3.7)",
         "p.line([-3.8,-22.7,(2.2,-19.5,9.8,-14.8,14.5,-10.3)],INK,3.4)"),
        ("p.line([32.8,-11.0,(36.9,-16.2,41.7,-20.4,45.1,-23.3)],INK,3.5)",
         "p.line([32.4,-10.7,(35.7,-15.0,40.2,-19.5,43.8,-22.4)],_right_brow_ink(p),3.15)"),
        ("[32.6,-6.1,(36.3,-7.2,41,-9.6,44.6,-11.1)],",
         "[34.0,-6.1,(37.1,-7.2,41.5,-9.1,44.2,-10.4)],"),
        ("eye_amount,-1.4),INK,2.6-.1*eye_amount)",
         "eye_amount,-1.4),INK,2.2+.3*eye_amount)"),
        ("[-1.7,-22.5,(3.9,-19.1,10.7,-14.5,15,-10.8)],",
         "[-3.8,-22.7,(2.2,-19.5,9.8,-14.8,14.5,-10.3)],"),
        ("brow_amount),INK,3.7-.7*brow_amount)",
         "brow_amount),INK,3.4-.4*brow_amount)"),
        ("[32.8,-11,(36.9,-16.2,41.7,-20.4,45.1,-23.3)],",
         "[32.4,-10.7,(35.7,-15.0,40.2,-19.5,43.8,-22.4)],"),
        ("brow_amount),INK,3.5-.6*brow_amount)",
         "brow_amount),_right_brow_ink(p,brow_amount),3.15-.25*brow_amount)"),
    ]
    for before, after in replacements:
        assert candidate.count(before) == 1, before
        candidate = candidate.replace(before, after)
    helper = '''def _right_brow_ink(p,relax=0.):
    # The source's rim-facing brow is a dark warm gray, not solid black.
    # Carry that native gradient with its existing relaxation controls.
    a=max(0.,min(1.,relax));ink=tuple(bytes.fromhex(INK))
    colors=[tuple((v*(1-a)+w*a)/255 for v,w in zip(bytes.fromhex(c),ink))
            for c in ('190f1e','201323','32242c')]
    q=(32.4+(31.6-32.4)*a,-10.7+(-18.7+10.7)*a,
       43.8+(47.2-43.8)*a,-22.4+(-18.2+22.4)*a)
    return p.grad(q,colors)


'''
    candidate = candidate.replace('def _grit_brows(p):', helper + 'def _grit_brows(p):')
    start = candidate.index('def _grit_mouth(p):')
    end = candidate.index('\ndef _pant_eyes', start)
    mouth = candidate[start:end]
    mouth = mouth.replace("['4e5267','6a6d80','8b8492']", "['43475b','585c6e','7a7483']")
    mouth = mouth.replace("(32.7,17.8)],INK,1.1)", "(32.7,17.8)],INK,1.55)")
    mouth = mouth.replace("(18.6,21.5)],INK,1.0)", "(18.6,21.5)],INK,1.4)")
    mouth = mouth.replace("(25.2,21.5)],INK,1.0)", "(25.2,21.5)],INK,1.4)")
    lines = mouth.rstrip().splitlines()
    mouth = lines[0] + '\n    # Source mouth is higher, slightly narrower, with darker teeth and stronger separators.\n'
    mouth += '    with _tx(p,-.35,-1.6,.985,1.05):\n'
    mouth += '\n'.join('    '+line if line else '' for line in lines[1:]) + '\n\n'
    candidate = candidate[:start] + mouth + candidate[end:]
    aa = {n.name: ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
    bb = {n.name: ast.dump(n,include_attributes=False) for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef)}
    changed = [k for k in aa if aa[k] != bb[k]]
    assert set(changed) == {'_grit_eyes','_grit_brows','_grit_mouth','_relaxing_eyes'}
    assert set(bb)-set(aa) == {'_right_brow_ink'}
    out = ROOT / 'qa/reproposals/head_r11d.py'
    assert not out.exists(), 'Frozen candidates cannot be overwritten'
    out.write_text(candidate)
    report = {
        'status':'FROZEN_FOR_ACTUAL8098_GATE',
        'candidate':str(out.relative_to(ROOT)),
        'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
        'base_candidate_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),
        'evidence':'qa/reproposals/head_r11c_feature_probes.json',
        'observed':['Left brow begins too far right; right brow nearly touches the rim and is too uniformly black.','Right upper lid extends too far left.','Grit mouth is low and slightly wide, its teeth too bright and separators too thin.'],
        'scope':'Existing grit brow guides/widths and right-brow material, right upper lid, grit mouth transform/teeth/separators. Matching grit endpoints inside the existing relaxing-eye interpolation change with them; timing values and weary endpoints stay unchanged.',
        'preserved':['C curl','B head materials','Skull outline','Early/weary face paths','Face event timing','Chalk primitive and force label','All non-head files'],
        'changed_functions':changed,'added_functions':['_right_brow_ink'],
        'gate':'Actual8098 first; if gained,8058/8117 verify retained endpoint states and8112 verifies the real grit-to-weary eye transition. No invented poses.',
        'reference_image_scene_inputs':0,'quality_pass':False,
    }
    (out.parent/'head_r11d_review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':report['candidate_sha256']}))


if __name__ == '__main__':
    main()
