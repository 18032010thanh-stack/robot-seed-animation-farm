"""Continue the retained downward-shot camera diagnosis with one spatial solve.

Only camera controls change. Room, rig, planted stance, filmback and lens are
frozen. Reference measurements are analysis inputs, never renderer inputs.
This cannot establish an art/contact gate or silently enable a shot route.
"""
from pathlib import Path
import hashlib
import json
import importlib.util
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RECEIPT = ROOT / 'chamber_camera_timing_r10/timing_probe_receipt.json'
FROZEN = ROOT / 'chamber_downward_path_candidate/frozen_camera_joint_candidate_controls.json'
PROBE = ROOT / 'chamber_camera_timing_r10/probe_timing.py'
TIMES = np.array([8272., 8280., 8286., 8292., 8298., 8305.])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def camera_vectors(frames, controls):
    spline = PchipInterpolator(TIMES, controls, axis=0)
    slopes = spline.derivative()(TIMES)
    slopes[0] = slopes[-1] = 0.
    return CubicHermiteSpline(TIMES, controls, slopes, axis=0)(np.clip(frames, TIMES[0], TIMES[-1]))


def project(world, cameras, focal):
    yaw, pitch, roll = cameras[:, 3:].T
    sy, cy, sp, cp, sr, cr = np.sin(yaw), np.cos(yaw), np.sin(pitch), np.cos(pitch), np.sin(roll), np.cos(roll)
    forward = np.column_stack((sy * cp, cy * cp, -sp))
    right = np.column_stack((cy, -sy, np.zeros_like(yaw)))
    up = np.cross(right, forward)
    right, up = right * cr[:, None] + up * sr[:, None], up * cr[:, None] - right * sr[:, None]
    delta = world - cameras[:, :3]
    depth = np.sum(delta * forward, axis=1)
    return np.column_stack((960. + focal * np.sum(delta * right, axis=1) / depth,
                           540. - focal * np.sum(delta * up, axis=1) / depth))


def run():
    inputs = {'retiming_receipt': RECEIPT, 'frozen_camera': FROZEN, 'retained_probe': PROBE}
    hashes = {key: digest(path) for key, path in inputs.items()}
    old = json.loads(RECEIPT.read_text())
    frozen = json.loads(FROZEN.read_text())
    spec = importlib.util.spec_from_file_location('retained_camera_probe', PROBE)
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    states = frozen['camera_states']
    seeds = []
    for frame in TIMES:
        progress = probe.progress(frame, old['parameters'])
        index = min(1, int(progress)); weight = progress - index
        a, b = states[index:index + 2]
        seeds.append((1. - weight) * np.array(a['position'] + a['angles_yaw_pitch_roll']) +
                     weight * np.array(b['position'] + b['angles_yaw_pitch_roll']))
    seeds = np.array(seeds)
    samples = old['samples']
    frames = np.array([s['frame'] for s in samples], float)
    world = np.array([s['world'] for s in samples], float)
    targets = np.array([s['source'] for s in samples], float)
    weights = np.sqrt([s['ncc'] for s in samples])
    fit = np.array([s['split'] == 'fit' for s in samples])
    focal = states[0]['lens'] * 1920. / 36.
    scale = np.array([.30, .40, .40, .12, .12, .035])

    def controls(q):
        return np.vstack((seeds[0], seeds[1:] + q.reshape((-1, 6)) * scale))

    def residual(q):
        values = controls(q)
        pixels = project(world[fit], camera_vectors(frames[fit], values), focal)
        reprojection = ((pixels - targets[fit]) * weights[fit, None]).ravel()
        # A weak physical prior removes unconstrained camera excursions; it
        # does not force room landmarks to move with the picture.
        delta = (values - seeds) / scale
        regularizer = np.concatenate((.6 * q, .35 * np.diff(delta, n=2, axis=0).ravel()))
        return np.concatenate((reprojection, regularizer))

    solve = least_squares(residual, np.zeros(30), bounds=(-1., 1.), loss='soft_l1',
                          f_scale=4., max_nfev=100, ftol=1e-8, xtol=1e-8, gtol=1e-8)
    selected = controls(solve.x)
    pixels = project(world, camera_vectors(frames, selected), focal)
    errors = np.linalg.norm(pixels - targets, axis=1)
    before = np.array([s['after_error_px'] for s in samples])

    def stats(mask):
        return {key: {'count': int(np.count_nonzero(mask)), 'median': float(np.median(v[mask])),
                      'rms': float(np.sqrt(np.mean(v[mask] ** 2))), 'max': float(np.max(v[mask]))}
                for key, v in [('retimed', before), ('spatial', errors)]}

    assert all(digest(inputs[key]) == value for key, value in hashes.items())
    result = {
        'schema': 'gravity.camera.spatial-path-probe.v1',
        'status': 'NUMERIC_CANDIDATE_NOT_AN_APPROVED_CAMERA_OR_SHOT',
        'scope': [8266, 8315], 'source_reference_sha256': old['source_reference_sha256'],
        'input_hashes': hashes, 'inputs_unchanged': True,
        'parameter_count': 30, 'key_times': TIMES.tolist(),
        'controls_position_yaw_pitch_roll': selected.tolist(), 'lens_mm': states[0]['lens'],
        'filmback_shift': [0, 0], 'sensor_width_mm': 36,
        'hold_before': 8272, 'hold_after': 8305,
        'interpolation': 'componentwise PCHIP slopes, zero endpoint derivatives, cubic Hermite',
        'solver': {'success': bool(solve.success), 'nfev': solve.nfev, 'message': solve.message,
                   'bound_hits': int(np.sum(np.abs(solve.x) > .999))},
        'fit': stats(fit), 'numeric_holdout': stats(~fit),
        'holdout_definition': old['holdout_definition'],
        'samples': [{**s, 'candidate_pixel': px.tolist(), 'candidate_error_px': float(error)}
                    for s, px, error in zip(samples, pixels, errors)],
        'static_room_rig_stance_actor_changes': 0, 'rendered_frames': 0,
        'quality_gates': {'G1': False, 'G2': False, 'G3': False},
        'limitations': [
            'Source tracking inspected at8266,8280,8285,8289,8305; quantization and local drift remain.',
            'Numeric holdout is not unseen artistic validation or proof of the original camera.',
            'Existing actor path compensates the old camera and must be re-evaluated separately.',
            'Native painted room, basin contact, all50frames and actual GitHub images remain unvalidated.'
        ]
    }
    HERE.joinpath('spatial_path_receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ['status', 'solver', 'fit', 'numeric_holdout']}))


if __name__ == '__main__':
    run()
