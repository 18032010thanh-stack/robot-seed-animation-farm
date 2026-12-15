"""Thin renderctl range adapter for the exact saved CUP R20 V4 scene.

The frozen renderer's resume branch does not consume its legacy --source
or --parent-receipt inputs. They are satisfied with the already verified V4
scene and V4 build receipt; no V3 asset is required or loaded by this adapter.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = Path(__file__).with_name('native_contract.json')


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


def verified_build_receipt(source, out, contract):
    """Preserve the exact original evidence, including its historical base."""
    source = Path(source).resolve()
    expected = contract['native_build_receipt_sha256']
    if digest(source) != expected:
        raise ValueError('V4 saved-native build receipt differs from its pin')
    build = json.loads(source.read_text())
    if (build['native_blend_sha256'] != contract['native_blend_sha256']
            or build['parent_native_sha256'] != contract['parent_native_sha256']
            or build['source_closure'] != contract['source_closure']
            or build['version'] != contract['version']
            or build['source_images_in_scene'] != 0
            or build['native_corrective_frames'] != list(range(7954, 7995))):
        raise ValueError('Build evidence does not bind this native/source/range')
    target = out / 'build_receipt.json'
    if target.exists():
        if digest(target) != expected:
            raise ValueError('Output already has different build evidence; refusing overwrite')
        return target
    with tempfile.NamedTemporaryFile(dir=out, prefix='build-receipt-', suffix='.tmp', delete=False) as stream:
        temporary = Path(stream.name)
    try:
        shutil.copyfile(source, temporary)
        if digest(temporary) != expected:
            raise ValueError('Copied build receipt failed its hash check')
        # Atomic create: a concurrent writer cannot be overwritten.
        try:
            os.link(temporary, target)
        except FileExistsError:
            if digest(target) != expected:
                raise ValueError('Concurrent output build evidence differs')
    finally:
        temporary.unlink(missing_ok=True)
    return target


def observe_child(argv, environment, on_start=None):
    """Measure this child directly; do not infer its status from a shell wrapper."""
    started = time.monotonic()
    child = subprocess.Popen(argv, cwd=ROOT, env=environment, start_new_session=True)
    forwarded_signals = []

    def forward(signum, _frame):
        forwarded_signals.append(signum)
        try:
            os.killpg(child.pid, signum)
        except ProcessLookupError:
            pass

    previous = {sig: signal.signal(sig, forward) for sig in (signal.SIGINT, signal.SIGTERM)}
    start_receipt_error = None
    try:
        if on_start is not None:
            try:
                on_start(child.pid)
            except OSError as error:
                # A failed progress-write must not orphan a running child.
                # Keep waiting and record the error with its actual final status.
                start_receipt_error = str(error)
        while True:
            try:
                waited_pid, status, usage = os.wait4(child.pid, 0)
                break
            except InterruptedError:
                continue
        if waited_pid != child.pid:
            raise RuntimeError('Unexpected child returned by wait4')
        child.returncode = os.waitstatus_to_exitcode(status)
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    # This adapter targets the verified Linux cloud runtime: ru_maxrss is KiB.
    return {
        'child_pid': child.pid,
        'raw_wait_status': status,
        'raw_child_returncode': child.returncode,
        'child_exit_code': os.WEXITSTATUS(status) if os.WIFEXITED(status) else None,
        'child_terminating_signal': os.WTERMSIG(status) if os.WIFSIGNALED(status) else None,
        'child_core_dumped': bool(os.WCOREDUMP(status)) if os.WIFSIGNALED(status) else False,
        'forwarded_signals': forwarded_signals,
        'start_receipt_update_error': start_receipt_error,
        'wall_seconds': time.monotonic() - started,
        'user_cpu_seconds': usage.ru_utime,
        'system_cpu_seconds': usage.ru_stime,
        'total_cpu_seconds': usage.ru_utime + usage.ru_stime,
        'peak_rss_kib': usage.ru_maxrss,
        'peak_rss_bytes': usage.ru_maxrss * 1024,
        'measurement_method': 'Linux os.wait4 for the direct child; CPU times cover its full lifetime, including loading and rendering when argv is Blender',
    }


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix='launch-', suffix='.tmp', delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(value, stream, indent=2)
        stream.write('\n')
    os.replace(temporary, path)


def frame_receipt_snapshot(out, start, end, contract):
    # These are evidence hashes, not a second cache, coverage gate or encoder.
    result = {}
    for frame in range(start, end + 1):
        receipt = out / contract['receipt_pattern'].format(frame=frame)
        if receipt.is_file():
            result[str(frame)] = {'path': receipt.name, 'sha256': digest(receipt)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--native-scene', '--resume-native', dest='native_scene', type=Path)
    parser.add_argument('--native-build-receipt', '--build-receipt', dest='native_build_receipt', type=Path)
    parser.add_argument('--check-only', action='store_true', help='Verify/copy exact input evidence and print argv without starting Blender')
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text())
    if (contract['cli_threads_requested'] != 8
            or contract['script_configured_threads_literal'] != 2
            or contract['maximum_concurrent_blender_processes'] != 1):
        raise ValueError('This adapter requires the allocated single-process CLI8 profile')
    first, last = contract['frames']
    if [first, last] != [7954, 7994] or not first <= args.start <= args.end <= last:
        raise ValueError('Requested range is outside frozen CUP frames 7954–7994')
    source = args.native_scene or os.environ.get(contract['asset_environment'])
    if not source:
        raise RuntimeError('Supply --resume-native or GRAVITY_CUP_R20_V4_NATIVE; this adapter does not rebuild')
    native = Path(source).resolve()
    if digest(native) != contract['native_blend_sha256']:
        raise ValueError('Saved native is not the exact V4 asset')
    pins = {**contract['source_closure'], **contract['supplemental_source_pins']}
    if len(contract['source_closure']) != 15 or len(contract['supplemental_source_pins']) != 6:
        raise ValueError('Expected 15 declared and 6 supplemental runtime source pins')
    for relative, expected in pins.items():
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError('Pinned runtime source differs: ' + relative)
    script = ROOT / contract['render_script']
    if digest(script) != contract['render_script_sha256']:
        raise ValueError('Frozen V4 rendering script differs')
    receipt_source = (args.native_build_receipt
                      or os.environ.get(contract['build_receipt_environment'])
                      or native.with_name('build_receipt.json'))
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    receipt = verified_build_receipt(receipt_source, out, contract)
    frames = ','.join(str(frame) for frame in range(args.start, args.end + 1))
    argv = ['blender', '-b', '-t', str(contract['cli_threads_requested']), '--python-exit-code', '1', '--python', str(script), '--',
            '--source', str(native), '--parent-receipt', str(receipt),
            '--resume-native', str(native), '--out', str(out), '--frames', frames,
            '--source-base-commit', contract['source_base_commit']]
    # Both legacy parser-required arguments above are unused in the frozen
    # --resume-native branch. Only this V4 native and its V4 build evidence
    # are dependencies; the V3 parent hash remains historical provenance.
    if args.check_only:
        print(json.dumps({'verified': True, 'blender_started': False,
            'native_sha256': contract['native_blend_sha256'],
            'build_receipt_sha256': contract['native_build_receipt_sha256'],
            'runtime_source_pins_verified': len(pins), 'frames': [args.start, args.end],
            'cli_threads_requested': contract['cli_threads_requested'],
            'script_configured_threads_literal': contract['script_configured_threads_literal'],
            'legacy_parent_assets_required': False, 'argv': argv}, indent=2))
        return 0
    environment = dict(os.environ, OMP_NUM_THREADS='8', OPENBLAS_NUM_THREADS='1')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    launch_id = f'cup-r20-v4-{stamp}-{uuid.uuid4().hex[:8]}'
    launch_path = out / f'launch_F{args.start:06d}_F{args.end:06d}_{launch_id}.json'
    executable = shutil.which(argv[0])
    executable_path = Path(executable).resolve() if executable else None
    launch = {
        'schema': 'gravity-native-cloud-launch/1', 'launch_id': launch_id,
        'status': 'starting', 'started_utc': datetime.now(timezone.utc).isoformat(),
        'receipt_kind': contract['receipt_kind'], 'requested_range': [args.start, args.end],
        'native_blend_sha256': contract['native_blend_sha256'],
        'native_build_receipt_sha256': contract['native_build_receipt_sha256'],
        'source_base_commit': contract['source_base_commit'],
        'adapter_sha256': digest(__file__), 'contract_sha256': digest(CONTRACT),
        'frozen_render_script_sha256': contract['render_script_sha256'],
        'runtime_source_pins_verified': len(pins),
        'cli_threads_requested': 8, 'script_configured_threads_literal': 2,
        'maximum_concurrent_blender_processes': 1,
        'thread_evidence_note': 'Frozen frame receipts retain their script literal 2; this external receipt records the actual launch request -t 8. No historical frame receipt is rewritten.',
        'argv': argv, 'environment_overrides': {'OMP_NUM_THREADS': '8', 'OPENBLAS_NUM_THREADS': '1'},
        'resolved_executable': str(executable_path) if executable_path else None,
        'resolved_executable_sha256': digest(executable_path) if executable_path else None,
        'frame_receipts_before': frame_receipt_snapshot(out, args.start, args.end, contract),
        'G1': False, 'G2': False, 'G3': False,
    }
    atomic_json(launch_path, launch)

    def child_started(pid):
        launch.update(status='running', child_pid=pid)
        atomic_json(launch_path, launch)

    try:
        measured = observe_child(argv, environment, on_start=child_started)
    except OSError as error:
        launch.update(status='launch_failed', finished_utc=datetime.now(timezone.utc).isoformat(), error=str(error))
        atomic_json(launch_path, launch)
        raise
    launch.update(measured)
    launch.update(status='completed' if measured['raw_child_returncode'] == 0 else 'child_failed_or_interrupted',
                  finished_utc=datetime.now(timezone.utc).isoformat(),
                  frame_receipts_after=frame_receipt_snapshot(out, args.start, args.end, contract))
    atomic_json(launch_path, launch)
    print('CUP_V4_LAUNCH_RECEIPT ' + str(launch_path), flush=True)
    code = measured['raw_child_returncode']
    return code if code >= 0 else 128 - code


if __name__ == '__main__':
    sys.exit(main())
