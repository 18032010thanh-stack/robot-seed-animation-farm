"""Bind the lower sleeve material to the corrected H3 native silhouette."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    base = ROOT / 'qa/reproposals/character_r11_sleeve_h3.py'
    original = base.read_text()
    assert hashlib.sha256(base.read_bytes()).hexdigest() == 'b50684456f27e90cc846ff1aa687f1ab50fda12177d75a71f2b44e802db79c87'
    start = original.index('    # Preserve the inherited lower paint')
    end = original.index('    # Ridge continues', start)
    replacement = '''    # H3 exposed the inherited shadow polygon's boundary as a bright
    # lower wedge after the real sleeve contour grew. The shadow belongs
    # to this full closed sleeve, not to a second independent silhouette.
    # A continuous native gradient covers the same receiver as the base.
    path(far_closed,
         grad((546.5,283,541.8,292.75),
              [(0,'625f7600'),(.15,'625f7612'),
               (.45,sleeve_tone('6b627965','5a526a88')),
               (.8,sleeve_tone('6d637baa','514963dd')),
               (1,sleeve_tone('6d637bbd','514963ee'))],early=(541,271,538.5,284.3)),None,warp=True,
         early=far_closed_early)
'''
    candidate = original[:start] + replacement + original[end:]
    aa = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(original).body if isinstance(n, ast.FunctionDef)}
    bb = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(candidate).body if isinstance(n, ast.FunctionDef)}
    assert [k for k in aa if aa[k] != bb[k]] == ['draw_character']
    assert aa['_surface_reflection'] == bb['_surface_reflection']
    out = ROOT / 'qa/reproposals/character_r11_sleeve_h4.py'
    assert not out.exists(), 'Frozen candidates cannot be overwritten'
    out.write_text(candidate)
    report = {
        'status': 'FROZEN_FOR_ACTUAL8058_GATE',
        'candidate': str(out.relative_to(ROOT)),
        'candidate_sha256': hashlib.sha256(out.read_bytes()).hexdigest(),
        'base_candidate_sha256': hashlib.sha256(base.read_bytes()).hexdigest(),
        'reason': 'ActualH3 has a bright lower triangular band: its old independently bounded paint does not cover the newly corrected sleeve. Sparse source medians also show the lower shadow is too light.',
        'scope': 'Replace only the lower-paint receiver with the existing actual closed sleeve; deepen early scalar stops. H3 contour/rim and H2 guarded fold fields are unchanged. No pose/camera/head/hand/feet/front-cloth mutation.',
        'observed_evidence': ['qa/far_sleeve_r11h3_actual_review.json'],
        'method': 'One native filled receiver with a continuous material gradient; no reference image, no separate patch and no added stroke stacks.',
        'field_guard_preserved': True, 'reference_image_inputs': 0,
        'quality_pass': False,
        'gate': 'Actual8058 first; inspect lower silhouette continuity before later keys.',
    }
    (out.parent / 'character_r11_sleeve_h4_review.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'candidate_sha256': report['candidate_sha256']}))


if __name__ == '__main__':
    main()
