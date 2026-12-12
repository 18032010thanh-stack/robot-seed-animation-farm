"""Correct the visible curl proportion without changing the face or head field."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    base = ROOT / 'qa/reproposals/head_r11b.py'
    original = base.read_text()
    assert hashlib.sha256(base.read_bytes()).hexdigest() == 'e461ffbe71c61b2993f77542a413941ca2a6a635f3f7d7c5fc5986d7d8c57f84'
    old = '''        p.line([.4,-55.7,(-1.5,-65.5,2.5,-74.6,10.1,-75.0),
                (17.4,-78.1,23.7,-72.5,22.5,-67.4),
                (21.1,-62.8,14.5,-62.1,11.3,-65.1)],INK,6.5)'''
    new = '''        # Source8058/8098/8117 shows a narrower, lower hook. The
        # former curl reaches too far right and too high in all three poses.
        # This authored local transform preserves its head attachment and
        # existing timing; no source raster or new animation key is used.
        with _tx(p,0.,1.6,.87,1.):
            p.line([.4,-55.7,(-1.5,-65.5,2.5,-74.6,10.1,-75.0),
                    (17.4,-78.1,23.7,-72.5,22.5,-67.4),
                    (21.1,-62.8,14.5,-62.1,11.3,-65.1)],INK,6.5)'''
    assert original.count(old) == 1
    candidate = original.replace(old, new)
    aa = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(original).body if isinstance(n, ast.FunctionDef)}
    bb = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(candidate).body if isinstance(n, ast.FunctionDef)}
    assert [k for k in aa if aa[k] != bb[k]] == ['draw_head']
    assert aa['draw_chalk_path'] == bb['draw_chalk_path']
    out = ROOT / 'qa/reproposals/head_r11c.py'
    assert not out.exists(), 'Frozen candidates cannot be overwritten'
    out.write_text(candidate)
    report = {
        'status': 'FROZEN_FOR_ACTUAL8098_GATE',
        'candidate': str(out.relative_to(ROOT)),
        'candidate_sha256': hashlib.sha256(out.read_bytes()).hexdigest(),
        'base_candidate_sha256': hashlib.sha256(base.read_bytes()).hexdigest(),
        'observed': 'Three exact source/native crops show that the B curl is too wide and high. At8098 the source dark right extent is approximately561.5designpx versus B565; upper source edge139 versus B137.5. Compression and grain make single dark pixels uncertain.',
        'scope': 'Only the local curl transform, xscale0.87 and yoffset1.6 canonical units. Preserve B shading, skull outline, all feature paths, timings, chalk, other actors and camera.',
        'method': 'Authored native stroke geometry, using three scalar transform values. Measurements are QA only.',
        'private_evidence': 'private_reference/qa/head_c/CURL_REFERENCE_B_3KEYS.png',
        'gate': 'Actual8098 first. Inspect curl proportion and scalp attachment, then existing source endpoints only if no regression.',
        'reference_image_scene_inputs': 0,
        'quality_pass': False,
    }
    (out.parent / 'head_r11c_review.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'candidate_sha256': report['candidate_sha256']}))


if __name__ == '__main__':
    main()
