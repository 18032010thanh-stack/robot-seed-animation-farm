"""Measure existing private source / GitHub PNGs; never renders or fits controls."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import sys

import numpy as np
from PIL import Image


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workspace', type=Path, required=True)
    args = ap.parse_args()
    ws = args.workspace
    repo = ws / 'gravity_repo'
    research = repo / 'gravity/research/rise_head_motion_r10d'
    sys.path.insert(0, str(research))
    spec = importlib.util.spec_from_file_location('retained_head_measurement', research / 'measure_source.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    inputs = json.loads((ws / 'private_qa/r10d_pairs/INPUTS.json').read_text())
    # Source paths/hashes are frozen analytical inputs, never runtime dependencies.
    inputs = inputs.get('frames', inputs.get('rows', []))
    prov = json.loads((repo / 'gravity/qa/r10d_native_outputs_verified.json').read_text())
    verified = {r['frame']: r for r in prov['frames']}
    rows = []
    for r in inputs:
        f = r['frame']
        if f not in verified:
            continue
        batch = 'b001' if f <= 8072 else 'b002' if f <= 8087 else 'b003' if f <= 8102 else 'b004'
        old_receipt = ws / f'artifacts/r10m/{batch}/outputs/volume-73809edbecdfdd8f/F{f:06d}.json'
        old_origin = np.array(json.loads(old_receipt.read_text())['head_projected_pixel'][:2])
        new_origin = np.array(verified[f]['head_projected_pixel'][:2])
        source = ws / r['source_path']
        old = ws / r['baseline_path']
        new = ws / verified[f]['path']
        assert sha(source) == r['source_sha256'] and sha(old) == r['baseline_sha256']
        assert sha(new) == verified[f]['sha256']
        row = {'frame': f, 'baseline_head_control_px': old_origin.tolist(),
               'actual_head_control_px': new_origin.tolist(),
               'control_delta_px': (new_origin - old_origin).tolist()}
        images = {}
        for label, path, origin in [('source', source, old_origin), ('R10M', old, old_origin), ('R10D', new, new_origin)]:
            images[label] = np.array(Image.open(path).convert('RGB'), dtype=np.float64)
            row[label] = module.circle(images[label] @ np.array([.2126, .7152, .0722]), origin)
            row[label]['png_sha256'] = sha(path)
        window = np.abs(images['R10D'][220:420, 710:900] - images['R10M'][220:420, 710:900])
        row['protected_window_rgb_difference'] = {'mean': float(window.mean()), 'max': float(window.max())}
        if f == 8058 or f >= 8074:
            yy, xx = np.ogrid[:1080, :1920]
            mask = (xx - old_origin[0]) ** 2 + (yy - old_origin[1]) ** 2 < 95 ** 2
            diff = np.abs(images['R10D'][mask] - images['R10M'][mask])
            row['protected_head_core_rgb_difference'] = {'mean': float(diff.mean()), 'max': float(diff.max()),
                                                        'mask_radius_px': 95, 'sample_pixels': int(mask.sum())}
        rows.append(row)
    assert any(r['frame'] == 8058 for r in rows), '8058 protected anchor must be downloaded before motion measurement'
    base = next(r for r in rows if r['frame'] == 8058)
    for row in rows:
        for label in ['source', 'R10M', 'R10D']:
            row[label]['displacement_from_8058_px'] = (np.array(row[label]['center_fullres_pixels']) -
                                                       np.array(base[label]['center_fullres_pixels'])).tolist()
            row[label]['radius_change_from_8058_px'] = (row[label]['inner_edge_radius_pixels'] -
                                                        base[label]['inner_edge_radius_pixels'])
        for label in ['R10M', 'R10D']:
            err = np.array(row[label]['displacement_from_8058_px']) - np.array(row['source']['displacement_from_8058_px'])
            row[label]['motion_error_xy_px'] = err.tolist()
            row[label]['motion_error_2d_px'] = float(np.linalg.norm(err))
    report = {'schema': 'gravity.r10d.actual-head-motion.v1', 'status': 'ACTUAL_PNG_DIAGNOSTIC_NOT_VISUAL_OR_MOTION_PASS',
              'run': prov['run'], 'commit': prov['commit'], 'source_sha256': prov['source_sha256'],
              'measurement_method_sha256': sha(research / 'measure_source.py'),
              'parameters_changed_or_fitted': False, 'rows': rows,
              'limits': ['Only six sparse canary frames are available; this does not establish continuous 60-frame motion.',
                         '8066 was a fitted source anchor;8070 was used for model-family selection and is not blind validation.',
                         'Baseline-subtracted high-contrast inner outline displacement avoids constant registration bias.',
                         'Approximate landmark uncertainty is 2 design pixels (4 full-resolution pixels); fitted residuals are not absolute certainty.',
                         'Core pixel equality checks do not certify the whole head silhouette, neck occlusion or scene likeness.'],
              'render_calls': 0, 'runtime_modified': False,
              'G1': False, 'G2': False, 'G3': False}
    out = repo / 'gravity/qa/r10d_actual_head_motion_diagnostic.json'
    out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'receipt': str(out), 'sha256': sha(out), 'frames': [r['frame'] for r in rows],
                      'errors': [{'frame': r['frame'], 'R10M': r['R10M']['motion_error_2d_px'],
                                  'R10D': r['R10D']['motion_error_2d_px']} for r in rows]}, indent=2))


if __name__ == '__main__':
    main()
