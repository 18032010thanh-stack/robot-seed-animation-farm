"""Connect a native Blender scene entry to the existing renderctl controller.

The controller owns planning, cache identity, frame receipts and assembly.
This adapter only starts Blender, records its actual backend, preserves native
evidence and copies completed PNGs out of the controller's temporary folder.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from control import renderctl
from control.runtime.render_backend import resolve_backend


def observer():
    """Reuse the existing direct-child CPU, RSS and exit-status observer."""
    path = ROOT / 'production/cup_r20_arm/render_range.py'
    spec = importlib.util.spec_from_file_location('gravity_direct_child_observer', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def observed_launch(helper, argv, environment, log_path, started):
    sys.stdout.flush()
    sys.stderr.flush()
    saved_out, saved_err = os.dup(1), os.dup(2)
    try:
        with log_path.open('xb') as output:
            os.dup2(output.fileno(), 1)
            os.dup2(output.fileno(), 2)
            return helper.observe_child(argv, environment, on_start=started)
    finally:
        os.dup2(saved_out, 1)
        os.dup2(saved_err, 2)
        os.close(saved_out)
        os.close(saved_err)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--script', required=True, help='Native entry relative to gravity/')
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--width', type=int, default=1920)
    parser.add_argument('--height', type=int, default=1080)
    parser.add_argument('--samples', type=int, default=16)
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--native-argument', action='append', default=[],
                        help='Explicit additional argument supported by the selected native entry')
    parser.add_argument('--evidence-root', type=Path, default=Path('outputs/stage2-20261215'))
    parser.add_argument('--source-base-commit')
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    if not 0 <= args.start <= args.end <= 34014:
        parser.error('Frame range must remain inside the source timeline 0..34014')
    if min(args.width, args.height, args.samples, args.threads) <= 0:
        parser.error('Dimensions, samples and requested CPU threads must be positive')
    script = renderctl.within(ROOT, args.script)
    if not script.is_file() or script.suffix != '.py':
        parser.error('The native Blender entry must be an existing .py file')
    executable = os.environ.get('GRAVITY_BLENDER') or shutil.which('blender')
    if not executable or not Path(executable).is_file():
        raise RuntimeError('Blender executable is unavailable')
    executable = Path(executable).resolve()
    backend = resolve_backend('auto', args.source_base_commit)
    output = args.out.resolve()
    evidence_root = args.evidence_root
    if not evidence_root.is_absolute():
        evidence_root = ROOT / evidence_root
    evidence_root = evidence_root.resolve()
    if evidence_root.is_relative_to(output):
        raise ValueError('Native evidence must survive renderctl temporary-output cleanup')
    label = f'{script.parent.name}_F{args.start:06d}_F{args.end:06d}_{uuid.uuid4().hex[:8]}'
    evidence = evidence_root / label
    frames = list(range(args.start, args.end + 1))
    argv = [str(executable), '-b', '--factory-startup', '--disable-autoexec',
            '-t', str(args.threads), '--python-exit-code', '1', '--python', str(script),
            '--', '--frames', ','.join(map(str, frames)), '--out', str(evidence),
            '--width', str(args.width), '--height', str(args.height),
            '--samples', str(args.samples), *args.native_argument]
    if args.check_only:
        print(json.dumps({'ready': True, 'blender_started': False,
                          'backend': backend['backend'], 'argv': argv,
                          'controller_output_pattern': 'F%06d.png'}))
        return 0
    evidence.mkdir(parents=True, exist_ok=False)
    output.mkdir(parents=True, exist_ok=True)
    receipt_path = evidence / 'launch.json'
    record = {
        'schema': 'gravity-native-entry-launch/1', 'status': 'starting',
        'execution': backend, 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'requested_frames': frames, 'requested_size': [args.width, args.height],
        'requested_samples': args.samples, 'requested_threads': args.threads,
        'additional_native_arguments': args.native_argument,
        'runtime_environment': {
            'logical_cpu_count': os.cpu_count(),
            'cpu_affinity_count': len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else None,
            'dedicated_cpu_quota_verified': False,
        },
        'script': args.script, 'script_sha256': renderctl.sha(script),
        'adapter_sha256': renderctl.sha(__file__),
        'blender_binary_sha256': renderctl.sha(executable),
        'argv': argv, 'evidence_directory': str(evidence),
        'visual_status': 'NOT_REVIEWED',
    }
    renderctl.write(receipt_path, record)
    print('GRAVITY_NATIVE_START ' + json.dumps({'frames': [args.start, args.end],
          'backend': backend['backend'], 'evidence': str(evidence)}), flush=True)

    def started(pid):
        record.update(status='running', child_pid=pid)
        renderctl.write(receipt_path, record)

    environment = dict(os.environ, OMP_NUM_THREADS=str(args.threads), OPENBLAS_NUM_THREADS='1')
    try:
        measured = observed_launch(observer(), argv, environment, evidence / 'blender.log', started)
    except OSError as error:
        record.update(status='launch_failed', error=str(error))
        renderctl.write(receipt_path, record)
        raise
    record.update(measured)
    record['completed_at_utc'] = datetime.now(timezone.utc).isoformat()
    copied, missing = [], []
    for frame in frames:
        name = f'F{frame:06d}.png'
        png = evidence / name
        try:
            renderctl.png_check(png, [args.width, args.height])
            shutil.copy2(png, output / name)
            copied.append(frame)
        except (OSError, ValueError) as error:
            missing.append({'frame': frame, 'error': str(error)})
    record['completed_frames'] = copied
    record['missing_frames'] = missing
    record['native_files'] = [{'name': p.relative_to(evidence).as_posix(),
                              'bytes': p.stat().st_size, 'sha256': renderctl.sha(p)}
                              for p in sorted(evidence.rglob('*.blend'))]
    record['status'] = ('completed' if measured['raw_child_returncode'] == 0 and not missing
                        else 'partial_or_failed')
    renderctl.write(receipt_path, record)
    print('GRAVITY_NATIVE_FINISH ' + json.dumps({'receipt': str(receipt_path),
          'completed': len(copied), 'expected': len(frames),
          'wall_seconds': measured['wall_seconds'], 'status': record['status']}), flush=True)
    raw = measured['raw_child_returncode']
    return (raw if raw > 0 else 128 - raw) if raw else int(bool(missing))


if __name__ == '__main__':
    sys.exit(main())
