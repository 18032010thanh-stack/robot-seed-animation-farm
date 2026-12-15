"""Package verified candidate segments, QA sheets and exact native evidence.

The existing controller still freezes, renders and assembles every request.
This post-assembly packager retains numerical PNG provenance while reducing
the amount of native imagery that must be downloaded to a bounded workspace.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from control import renderctl as ctl

BINARY_SHA = '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'


def artifact_catalog(run_id):
    repo = os.environ['GITHUB_REPOSITORY']
    ctl.require(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo), 'Invalid repository')
    rows = []
    for page in range(1, 5):
        url = f'https://api.github.com/repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100&page={page}'
        request = urllib.request.Request(url, headers={
            'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
            'Authorization': 'Bearer ' + os.environ['GH_TOKEN']})
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.load(response)
        for item in body['artifacts']:
            if not item['name'].startswith(f'gravity-current-native-{run_id}-'):
                continue
            ctl.require(re.fullmatch(r'sha256:[0-9a-f]{64}', item.get('digest', '')), 'Missing platform artifact digest')
            rows.append({key: item.get(key) for key in ('id', 'name', 'size_in_bytes', 'digest', 'expired', 'expires_at')})
        if len(body['artifacts']) < 100:
            break
    ctl.require(rows, 'No native artifact identities returned by the platform')
    return {'repository': repo, 'run_id': run_id, 'artifacts': rows,
            'archive_digest_evidence': 'Platform-reported original ZIP digest; Actions download-artifact checks it during download. This packager independently verifies every retained PNG and native file.'}


def verify(lock, cache, run_id, commit):
    found, bad = ctl.cache_index([cache], lock)
    ctl.require(not bad, 'Invalid controller frame receipts: ' + json.dumps(bad))
    launches, native, launch_rows = {}, {}, []
    for path in sorted(cache.rglob('launch.json')):
        d = ctl.read(path)
        if d.get('status') != 'completed' or d.get('child_exit_code') != 0:
            continue
        ex = d['execution']
        ctl.require(ex['backend'] == 'github' and str(ex['run_id']) == str(run_id)
                    and ex['commit'] == commit, 'Native execution identity differs')
        ctl.require(d['requested_size'] == [1920, 1080] and d['requested_samples'] == 16
                    and d['requested_threads'] == 3, 'Unexpected native render settings')
        ctl.require(d['blender_binary_sha256'] == BINARY_SHA, 'Unexpected Blender binary')
        ctl.require(d['native_files'], 'Completed launch lacks a native snapshot')
        names = []
        for item in d['native_files']:
            p = ctl.within(path.parent.resolve(), item['name'])
            ctl.require(p.is_file() and not p.is_symlink() and p.stat().st_size == item['bytes']
                        and ctl.sha(p) == item['sha256'], 'Native evidence digest differs')
            native[str(p)] = {'path': str(p), 'bytes': item['bytes'], 'sha256': item['sha256']}
            names.append(str(p))
        launch_rows.append({'path': str(path), 'frames': d['requested_frames'],
                            'wall_seconds': d['wall_seconds'], 'cpu_seconds': d['total_cpu_seconds'],
                            'peak_rss_bytes': d['peak_rss_bytes'], 'native_paths': names})
        for frame in d['requested_frames']:
            ctl.require(frame not in launches, 'Duplicate native execution for one source frame')
            launches[frame] = path, d
    rows, missing = [], []
    for shot, frame, key in ctl.expected(lock):
        if key not in found or frame not in launches:
            missing.append(frame)
            continue
        digest, cache_png = found[key]
        launch_path, d = launches[frame]
        ctl.require(d['script_sha256'] == shot['deps'][d['script']]
                    and d['adapter_sha256'] == shot['deps']['production/runtime_20261215/render_entry.py'],
                    'Native source or adapter differs from the frozen shot')
        raw = launch_path.parent / f'F{frame:06d}.png'
        ctl.require(raw.is_file() and not raw.is_symlink() and ctl.sha(raw) == digest,
                    'Native original and controller PNG differ')
        rows.append({'frame': frame, 'path': str(cache_png), 'bytes': cache_png.stat().st_size,
                     'sha256': digest, 'backend': 'github', 'visual_final': False,
                     'provenance': {'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
                                    'shot': shot['id'], 'controller_frame_receipt': str(cache_png.with_suffix('.frame.json')),
                                    'native_launch_receipt': str(launch_path), 'script': d['script'],
                                    'script_sha256': d['script_sha256'], 'blender_binary_sha256': BINARY_SHA}})
    return sorted(rows, key=lambda r: r['frame']), missing, list(native.values()), launch_rows


def groups(rows):
    result = []
    for row in rows:
        if not result or row['frame'] != result[-1][-1]['frame'] + 1:
            result.append([])
        result[-1].append(row)
    return result


def package(lock, cache, out, run_id, commit, catalog, delivery=None):
    start = time.monotonic()
    ctl.require(not out.exists() or not any(out.iterdir()), 'Refusing to overwrite a compact package')
    out.mkdir(parents=True, exist_ok=True)
    rows, missing, natives, launches = verify(lock, cache, run_id, commit)
    ctl.require(rows, 'No completed native frames can be packaged')
    ctl.write(out / 'SOURCE_ARTIFACTS.json', catalog)
    scopes = groups(rows)
    segments = []
    for scope in scopes:
        first, last = scope[0]['frame'], scope[-1]['frame']
        launch_paths = {r['provenance']['native_launch_receipt'] for r in scope}
        segment_launches = [r for r in launches if r['path'] in launch_paths]
        native_paths = {p for r in segment_launches for p in r['native_paths']}
        index = {'schema': 'gravity-canonical-candidate-frames/1', 'status': 'VERIFIED_COMPLETE',
                 'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
                 'frames_count': len(scope), 'source_frames_inclusive': [first, last],
                 'size': [1920, 1080], 'fps': '30', 'visual_status': 'HOLD',
                 'final_approved_frames': 0, 'source_pixels_uploaded': False,
                 'complete_frozen_request': not missing and len(scopes) == 1,
                 'frozen_request_total_frames': len(rows) + len(missing),
                 'frames': scope, 'native_files': [r for r in natives if r['path'] in native_paths],
                 'native_launches': segment_launches}
        index_path = out / f'INDEX_F{first:06d}_F{last:06d}.json'
        ctl.write(index_path, index)
        # Use the established segment encoder and its count/decode checks.
        subprocess.run([sys.executable, str(Path(__file__).with_name('encode_segment.py')),
                        '--index', str(index_path), '--first', str(first), '--last', str(last),
                        '--out', str(out)], check=True)
        stem = f'GRAVITY_V1_NATIVE_F{first:06d}_F{last:06d}_1080P30_CANDIDATE'
        receipt_path = out / (stem + '_RECEIPT.json')
        receipt = ctl.read(receipt_path)
        receipt['source_github_artifacts'] = catalog
        receipt['verification_backend'] = 'github_assembly' if os.environ.get('GITHUB_ACTIONS') == 'true' else 'cloud_historical_receipt_verification'
        receipt['compact_packager_sha256'] = ctl.sha(Path(__file__))
        receipt['native_archive'] = 'NATIVE_EVIDENCE.zip'
        ctl.write(receipt_path, receipt)
        segments.append({'first': first, 'last': last, 'frames': len(scope),
                         'video': stem + '.mp4', 'sha256': receipt['sha256'],
                         'receipt': receipt_path.name, 'index': index_path.name})
    qa = out / 'qa_sheets'
    qa.mkdir()
    for offset in range(0, len(rows), 15):
        part = rows[offset:offset + 15]
        sheet = Image.new('RGB', (1800, 690), (24, 24, 24))
        draw = ImageDraw.Draw(sheet)
        for n, row in enumerate(part):
            with Image.open(row['path']) as source:
                thumb = source.convert('RGB')
                thumb.thumbnail((360, 203))
            x, y = n % 5 * 360, n // 5 * 230
            sheet.paste(thumb, (x, y))
            draw.text((x + 7, y + 206), f"F{row['frame']:06d}", fill='white')
        sheet.save(qa / f"ACTUAL_F{part[0]['frame']:06d}_F{part[-1]['frame']:06d}.jpg", quality=90)
    keys = out / 'key_frames'
    keys.mkdir()
    key_rows = {r['frame']: r for scope in scopes for r in (scope[0], scope[-1])}
    for row in key_rows.values():
        shutil.copyfile(row['path'], keys / f"F{row['frame']:06d}.png")
    archive = out / 'NATIVE_EVIDENCE.zip'
    documents = {Path(r['path']) for r in launches}
    documents.update(cache.rglob('*.frame.json'))
    documents.update(cache.rglob('batch_receipt.json'))
    documents.update(cache.rglob('install_receipt.json'))
    documents.update(cache.rglob('dependency_receipt.json'))
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for row in natives:
            path = Path(row['path'])
            row['archive_member'] = str(path.relative_to(cache))
            z.write(path, row['archive_member'])
        for path in sorted(documents):
            z.write(path, str(path.relative_to(cache)))
        z.writestr('FROZEN_LOCK.json', json.dumps(lock, indent=2))
    with zipfile.ZipFile(archive) as z:
        for row in natives:
            h = hashlib.sha256()
            with z.open(row['archive_member']) as f:
                for data in iter(lambda: f.read(1048576), b''):
                    h.update(data)
            ctl.require(h.hexdigest() == row['sha256'], 'Native archive decompression identity failed')
    ctl.write(out / 'NATIVE_EVIDENCE_MANIFEST.json', {'native_files': natives,
              'archive_sha256': ctl.sha(archive), 'reference_pixels_included': False,
              'all_decompressed_native_hashes_match': True})
    result = {'schema': 'gravity-compact-native-candidates/1',
              'status': 'VERIFIED_COMPLETE' if not missing else 'PARTIAL_VERIFIED',
              'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
              'verified_frames': len(rows), 'expected_frames': len(rows) + len(missing),
              'missing_frame_ids': missing, 'segments': segments,
              'native_files': len(natives), 'source_pixels_uploaded': False,
              'visual_final': False, 'final_approved_frames': 0, 'visual_status': 'HOLD',
              'packaging_wall_seconds': time.monotonic() - start,
              'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'raw_png_retention': 'Original per-batch GitHub artifacts; full per-frame hashes retained in segment receipts. MP4 is lossy.',
              'full_pngs_in_compact_package': sorted(key_rows),
              'packager_sha256': ctl.sha(Path(__file__))}
    ctl.write(out / 'COMPACT_PACKAGE.json', result)
    print(json.dumps({k: result[k] for k in ('status', 'verified_frames', 'expected_frames', 'native_files', 'packaging_wall_seconds', 'visual_final')}))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--lock', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    ctl.require(os.environ.get('GITHUB_ACTIONS') == 'true', 'This entry point packages actual GitHub assembly output')
    lock = ctl.read(args.lock)
    ctl.validate_lock(args.manifest, lock)
    run_id, commit = os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_SHA']
    catalog = artifact_catalog(run_id)
    package(lock, args.cache.resolve(), args.out.resolve(), run_id, commit, catalog)


if __name__ == '__main__':
    main()
