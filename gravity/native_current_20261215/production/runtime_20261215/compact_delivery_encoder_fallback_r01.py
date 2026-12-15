"""Versioned compact assembler: preserve verified native work without apt.

The immutable compact_delivery verifier remains the source of truth. If both
encoder tools exist, use its established encoder and decode checks unchanged.
Otherwise publish exact canonical PNGs once, with native evidence, for a later
first encode. No branch renders, installs software, or grants visual approval.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compact_delivery as legacy

ctl = legacy.ctl


def encoder_tools():
    return {name: shutil.which(name) for name in ('ffmpeg', 'ffprobe')}


def checked_member(archive, path, member, expected_sha, expected_bytes):
    """Check the source and streamed ZIP round trip; never trust ZIP CRC alone."""
    path = Path(path)
    ctl.require(not path.is_symlink() and path.is_file(), 'Missing or symlinked archive source')
    ctl.require(path.stat().st_size == expected_bytes and ctl.sha(path) == expected_sha,
                'Archive source size or SHA differs')
    ctl.require(member not in archive.namelist(), 'Duplicate archive member')
    archive.write(path, member)
    digest, size = hashlib.sha256(), 0
    with archive.open(member) as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            digest.update(block)
            size += len(block)
    ctl.require(size == expected_bytes and digest.hexdigest() == expected_sha,
                'Archive decompression identity failed')


def raw_package(lock, cache, out, run_id, commit, catalog, verified, tools):
    """Packaging layer; production callers must pass legacy.verify's result."""
    started = time.monotonic()
    rows, missing, natives, launches = verified
    expected_ids = [frame for _, frame, _ in ctl.expected(lock)]
    frame_ids = [r['frame'] for r in rows]
    ctl.require(len(frame_ids) == len(set(frame_ids)), 'Duplicate canonical frame')
    ctl.require(set(frame_ids).isdisjoint(missing)
                and sorted(frame_ids + missing) == sorted(expected_ids),
                'Verified and missing frames do not partition the frozen request')
    ctl.require(not rows or natives, 'Verified frames lack native evidence')
    for row in rows:
        p = row['provenance']
        ctl.require(row['backend'] == 'github' and str(p['run_id']) == str(run_id)
                    and p['commit'] == commit and p['lock_id'] == lock['lock_id']
                    and p['blender_binary_sha256'] == legacy.BINARY_SHA,
                    'Canonical row provenance identity differs')
    ctl.write(out / 'SOURCE_ARTIFACTS.json', catalog)
    raw = out / 'RAW_FRAMES.zip'
    raw_rows = []
    # PNG is already compressed. Store exactly one canonical copy per frame.
    with zipfile.ZipFile(raw, 'x', compression=zipfile.ZIP_STORED) as z:
        for row in rows:
            member = f"canonical/F{row['frame']:06d}.png"
            checked_member(z, row['path'], member, row['sha256'], row['bytes'])
            raw_rows.append({'frame': row['frame'], 'archive_member': member,
                             'bytes': row['bytes'], 'sha256': row['sha256']})
    ctl.write(out / 'RAW_FRAMES_MANIFEST.json', {
        'schema': 'gravity-raw-canonical-frames/1', 'archive': raw.name,
        'archive_sha256': ctl.sha(raw), 'archive_bytes': raw.stat().st_size,
        'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
        'frames': raw_rows, 'unique_frames': len(rows),
        'all_decompressed_png_hashes_match': True, 'reference_pixels_included': False})

    native_zip = out / 'NATIVE_EVIDENCE.zip'
    packed_natives = []
    documents = set(cache.rglob('*.json'))
    documents.update(Path(r['path']) for r in launches)
    with zipfile.ZipFile(native_zip, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for row in natives:
            path = Path(row['path'])
            member = path.relative_to(cache).as_posix()
            checked_member(z, path, member, row['sha256'], row['bytes'])
            packed_natives.append(dict(row, archive_member=member))
        native_members = set(z.namelist())
        for path in sorted(documents):
            member = path.relative_to(cache).as_posix()
            if member not in native_members:
                checked_member(z, path, member, ctl.sha(path), path.stat().st_size)
        ctl.require('FROZEN_LOCK.json' not in z.namelist(), 'Reserved frozen lock member collision')
        z.writestr('FROZEN_LOCK.json', json.dumps(lock, indent=2))
    ctl.write(out / 'NATIVE_EVIDENCE_MANIFEST.json', {
        'native_files': packed_natives, 'archive_sha256': ctl.sha(native_zip),
        'reference_pixels_included': False, 'all_decompressed_native_hashes_match': True})

    scopes, segments = legacy.groups(rows), []
    for scope in scopes:
        first, last = scope[0]['frame'], scope[-1]['frame']
        launch_paths = {r['provenance']['native_launch_receipt'] for r in scope}
        segment_launches = [r for r in launches if r['path'] in launch_paths]
        native_paths = {p for r in segment_launches for p in r['native_paths']}
        canonical = [dict(r, canonical_archive=raw.name,
                          archive_member=f"canonical/F{r['frame']:06d}.png") for r in scope]
        index = {
            'schema': 'gravity-canonical-candidate-frames/1', 'status': 'VERIFIED_COMPLETE',
            'media_status': 'MEDIA_PENDING_ENCODER', 'run_id': str(run_id),
            'commit': commit, 'lock_id': lock['lock_id'], 'frames_count': len(scope),
            'source_frames_inclusive': [first, last], 'size': [1920, 1080], 'fps': '30',
            'visual_status': 'HOLD', 'final_approved_frames': 0, 'source_pixels_uploaded': False,
            'complete_frozen_request': not missing and len(scopes) == 1,
            'frozen_request_total_frames': len(expected_ids), 'frames': canonical,
            'native_files': [r for r in packed_natives if r['path'] in native_paths],
            'native_launches': segment_launches}
        name = f'INDEX_F{first:06d}_F{last:06d}.json'
        ctl.write(out / name, index)
        segments.append({'first': first, 'last': last, 'frames': len(scope),
                         'index': name, 'media_status': 'MEDIA_PENDING_ENCODER',
                         'raw_archive': raw.name})
    result = {
        'schema': 'gravity-compact-native-candidates/2',
        'status': 'PARTIAL_VERIFIED' if missing else 'MEDIA_PENDING_ENCODER',
        'coverage_status': 'PARTIAL_VERIFIED' if missing else 'VERIFIED_COMPLETE',
        'media_status': 'MEDIA_PENDING_ENCODER', 'encoder_tools': tools,
        'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
        'verified_frames': len(rows), 'expected_frames': len(expected_ids),
        'missing_frame_ids': missing, 'segments': segments, 'native_files': len(natives),
        'source_pixels_uploaded': False, 'visual_final': False,
        'final_approved_frames': 0, 'visual_status': 'HOLD',
        'raw_png_retention': 'One exact canonical PNG per verified frame in RAW_FRAMES.zip.',
        'full_pngs_in_compact_package': frame_ids,
        'raw_archive_sha256': ctl.sha(raw), 'native_archive_sha256': ctl.sha(native_zip),
        'legacy_verifier_sha256': ctl.sha(Path(legacy.__file__)),
        'verification_backend': 'github_assembly' if os.environ.get('GITHUB_ACTIONS') == 'true' else 'cloud_historical_receipt_verification',
        'packager_sha256': ctl.sha(Path(__file__)), 'encode_performed': False,
        'native_render_performed': False, 'apt_invoked': False,
        'packaging_wall_seconds': time.monotonic() - started,
        'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    ctl.write(out / 'COMPACT_PACKAGE.json', result)
    return result


def package(lock, cache, out, run_id, commit, catalog):
    ctl.require(not out.exists() or not any(out.iterdir()), 'Refusing to overwrite a compact package')
    tools = encoder_tools()
    if all(tools.values()):
        # This calls legacy.verify itself, then the established encoder/decode path.
        return legacy.package(lock, cache, out, run_id, commit, catalog)
    out.mkdir(parents=True, exist_ok=True)
    try:
        verified = legacy.verify(lock, cache, run_id, commit)
        return raw_package(lock, cache, out, run_id, commit, catalog, verified, tools)
    except Exception as exc:
        # Never convert failed native/provenance checks into a complete raw bundle.
        ctl.write(out / 'COMPACT_PACKAGE.json', {
            'schema': 'gravity-compact-native-candidates/2', 'status': 'PARTIAL_VERIFICATION_REJECTED',
            'coverage_status': 'UNVERIFIED', 'media_status': 'MEDIA_PENDING_ENCODER',
            'run_id': str(run_id), 'commit': commit, 'lock_id': lock['lock_id'],
            'verified_frames': 0, 'expected_frames': len(list(ctl.expected(lock))),
            'missing_frame_ids': [f for _, f, _ in ctl.expected(lock)],
            'segments': [], 'integrity_error': str(exc), 'visual_status': 'HOLD',
            'visual_final': False, 'final_approved_frames': 0,
            'partially_written_archives_usable': False, 'encoder_tools': tools})
        raise


def main():
    parser = argparse.ArgumentParser()
    for name in ('manifest', 'lock', 'cache', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    ctl.require(os.environ.get('GITHUB_ACTIONS') == 'true',
                'This entry point packages actual GitHub assembly output')
    lock = ctl.read(args.lock)
    ctl.validate_lock(args.manifest, lock)
    run_id, commit = os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_SHA']
    result = package(lock, args.cache.resolve(), args.out.resolve(), run_id, commit,
                     legacy.artifact_catalog(run_id))
    print(json.dumps({k: result[k] for k in ('status', 'verified_frames', 'expected_frames', 'visual_final')}))


if __name__ == '__main__':
    main()
