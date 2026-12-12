"""Bound H2 to the observed far-sleeve rim and fold construction.

The H candidate remains immutable. This builder does not render, trace pixels,
change the native field helper, or touch active production source.
"""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / 'qa/reproposals/character_r11_sleeve_h.py'
OUT = ROOT / 'qa/reproposals/character_r11_sleeve_h2.py'


def main():
    original = H.read_text()
    assert hashlib.sha256(H.read_bytes()).hexdigest() == '908be152da50f7a4531826c0fd573776a11fc80211c4ab176420864ff0405970'
    old = """    sleeve_rim=[550,270.3,(557,271,564,276,570,282.5),
                (579,291,587,300,586.1,305.4)]
    sleeve_rim_early=[539,247,(546,244.5,555,247,562,251.5),
                      (579,262.2,594.4,274,591.6,283.4)]"""
    new = """    # H2: place the ridge on the visible filled side of the boundary.
    # H's upper ridge was partly outside the surface/final ink and too weak.
    sleeve_rim=[550,273.4,(557,273.2,563,278,569,284.4),
                (577.5,293,585.3,300.5,584.5,305.4)]
    sleeve_rim_early=[540,249.8,(547,247.2,554.7,249.3,561.5,253.8),
                      (578.3,264.5,592.1,275.6,590.8,283.5)]"""
    assert original.count(old) == 1
    candidate = original.replace(old, new)
    old = """    for fold,early_fold in ((lower_fold,lower_fold_early),(upper_fold,upper_fold_early)):
        line(fold,'675b753e',3.8,True,early=early_fold)
        line(fold,'746879',1.45,True,early=early_fold)"""
    new = """    # Each fold is one non-self-overlapping triangulated surface field.
    # Do not use coplanar translucent stroke joins; G2 exposed their order
    # sensitivity. These two real folds have separate canvas depths.
    for fold,early_fold in ((lower_fold,lower_fold_early),(upper_fold,upper_fold_early)):
        _surface_reflection(p,far_surface,posed(fold,early_fold),
                            2.3,'746879',strength=.9,
                            surface_profile=False,start_gain=False)"""
    assert candidate.count(old) == 1
    candidate = candidate.replace(old, new)
    begin = '    # Far sleeve H:'
    end = '    # Loaded near hand / forearm'
    assert original.split(begin)[0] == candidate.split(begin)[0]
    assert original.split(end)[1] == candidate.split(end)[1]
    a = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(original).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    b = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(candidate).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    changed = [name for name in a if a[name] != b[name]]
    assert changed == ['draw_character']
    assert a['_surface_reflection'] == b['_surface_reflection']
    if OUT.exists():
        raise FileExistsError('H2 already exists; frozen candidate may not be overwritten')
    OUT.write_text(candidate)
    report = {
        'status': 'SCOPED_CANDIDATE_ACTUAL8058_REQUIRED',
        'base_candidate': str(H.relative_to(ROOT)),
        'candidate': str(OUT.relative_to(ROOT)),
        'candidate_sha256': hashlib.sha256(OUT.read_bytes()).hexdigest(),
        'changed_functions': changed,
        'outside_sleeve_source_identical': True,
        'surface_helper_ast_identical': True,
        'reason': 'H rim was partially hidden by boundary ink; move its authored ridge inward. Replace the observed two folds with guarded scalar fields to remove coplanar translucent stroke overlap exposed by G2.',
        'preserved': 'Closed sleeve outline, shoulder overlap, early black seam, base/lower paint, pose, camera, head, hands, ankle/contact and FX. No active source mutation.',
        'gate': 'Actual8058 before any later key. Inspect sustained upper rim, two separate soft folds and all outside-ROI changes.',
        'quality_pass': False,
    }
    (OUT.parent / 'character_r11_sleeve_h2_review.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
