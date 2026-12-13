"""Verify R10E connector artifacts with the retained R10D/controller tools.

No network, dispatch, rendering or visual approval. Exact API ZIP identity,
controller frame identity, native source closure, and PNG bytes are mandatory.
"""
import argparse
import json
import os
import re
import shutil
from pathlib import Path

from verify_r10d_actual import (GRAVITY, artifact_manager, renderctl,
                               safe_extract, zero_image_flags)

REPO = '18032010thanh-stack/robot-seed-animation-farm'
RUN = 49101821377
COMMIT = '6ed67f989b811f763d31127c8b0cd654eaf0631f'
SID = '6acb269bde8ec7ecd76ef672486d9349b5897b9b52b1f54d80f2b26116913981'
FRAMES = (8058, 8066, 8070, 8087, 8098, 8099, 8107, 8108, 8117)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workspace', type=Path, required=True)
    ap.add_argument('--metadata', type=Path, required=True)
    ap.add_argument('--artifact-id', type=int, required=True)
    ap.add_argument('--zip', type=Path, required=True)
    args = ap.parse_args()
    w = args.workspace.resolve()
    root = w / 'artifacts/r10e'
    metadata = renderctl.read(args.metadata)
    matches = [a for a in metadata['artifacts'] if a['id'] == args.artifact_id]
    assert len(matches) == 1
    raw = matches[0]
    assert raw['workflow_run']['id'] == RUN
    assert raw['workflow_run']['head_sha'] == COMMIT
    assert raw['workflow_run']['head_branch'] == 'gravity-full-native-20261213'
    match = re.fullmatch(r'gravity-frames-' + str(RUN) + r'-(b\d{3})-1', raw['name'])
    assert match, raw['name']
    batch = match.group(1)
    artifact = {**raw, 'bytes': raw['size_in_bytes']}
    ingested = artifact_manager.store(
        w / 'artifacts/verified_actions', {'repository': REPO, 'run_id': RUN},
        artifact, lambda dest: shutil.copyfile(args.zip, dest), 'ingest')
    archive = Path(ingested['archive'])
    records = safe_extract(archive, root / batch, args.artifact_id)
    friendly = root / f'{batch}.zip'
    if friendly.exists():
        assert renderctl.sha(friendly) == renderctl.sha(archive)
    else:
        os.link(archive, friendly)

    lock = renderctl.read(root / 'plan/render-lock.json')
    plan = renderctl.read(root / 'plan/render-plan.json')
    renderctl.validate_plan(lock, plan)
    assert lock['size'] == [1920, 1080] and lock['fps'] == '30'
    freeze = renderctl.read(GRAVITY / 'qa/r10e_freeze.json')
    assert freeze['source_sha256'] == SID
    deps = {r['path']: r['sha256'] for r in freeze['source_closure']}
    assert sorted(s['start'] for s in lock['shots']) == list(FRAMES)
    assert all(s['start'] == s['end'] and s['deps'] == deps for s in lock['shots'])
    assert plan['total_frames'] == 9 and plan['reused_frames'] == 0
    expected_all = {key: (shot, frame) for shot, frame, key in renderctl.expected(lock)}
    expected_frames = {f for b in plan['batches'] if b['id'] == batch
                       for c in b['chunks'] for f in range(c['start'], c['end'] + 1)}
    assert expected_frames
    found, bad = renderctl.cache_index([root / batch], lock)
    assert not bad, bad
    assert {expected_all[k][1] for k in found} == expected_frames
    output = root / batch / 'outputs' / f'volume-{SID[:16]}'
    rows = []
    for key, (digest, png) in found.items():
        shot, frame = expected_all[key]
        assert frame in FRAMES
        receipt = output / f'F{frame:06d}.json'
        native = renderctl.read(receipt)
        assert (native['source_sha256'], native['commit'], int(native['run_id'])) == (SID, COMMIT, RUN)
        assert (native['frame'], native['size'], native['picture_fps']) == (frame, [1920, 1080], 30)
        assert native['runtime'] == '4.3.2' and native['renderer'] == 'CYCLES' and native['device'] == 'CPU'
        assert native['art_profile'] == 'hybrid_rise'
        assert native['png_sha256'] == digest and native['bytes'] == png.stat().st_size
        assert native['external_reference_images'] == 0
        zero_image_flags(native)
        hybrid = native['native_room']['hybrid_illustration']
        for name, value in hybrid['source_identity'].items():
            assert deps[name] == value, (frame, name, 'executed art source mismatch')
        for name, value in native['actor_structure']['surface_revision']['code_sha256'].items():
            assert deps['volumetric/' + name] == value
        destination = root / f'R10E_FRAME_{frame:06d}.png'
        if destination.exists():
            assert renderctl.sha(destination) == digest
        else:
            os.link(png, destination)
        rows.append({'frame': frame, 'batch': batch, 'path': str(destination.relative_to(w)),
                     'sha256': digest, 'bytes': png.stat().st_size, 'controller_key': key,
                     'native_receipt': str(receipt.relative_to(w)),
                     'native_receipt_sha256': renderctl.sha(receipt),
                     'render_seconds': native['render_seconds'],
                     'head_projected_pixel': native['head_projected_pixel'],
                     'no_image_inputs': True, 'executed_source_hashes_match_freeze': True,
                     'size': [1920, 1080], 'picture_fps': 30, 'visual_status': 'NOT_REVIEWED'})
    blends = [{'path': str((root / batch / r['path']).relative_to(w)),
               'bytes': r['bytes'], 'sha256': r['sha256']}
              for r in records if r['path'].endswith('.blend')]
    assert len(blends) == len(expected_frames), (batch, 'unexpected saved-scene count')
    batch_receipt = {'status': 'ZIP_CONTROLLER_NATIVE_PNG_AND_BLEND_HASH_VERIFIED_NOT_VISUAL_PASS',
                     'run': RUN, 'commit': COMMIT, 'source_sha256': SID, 'batch': batch,
                     'artifact_id': args.artifact_id, 'artifact_name': raw['name'],
                     'zip_bytes': artifact['bytes'], 'zip_sha256': artifact_manager.api_hash(artifact),
                     'api_digest_matched': True, 'frames': sorted(rows, key=lambda r: r['frame']),
                     'blends': blends}
    renderctl.write(root / f'{batch}_verified_frames.json', batch_receipt)
    batches = [renderctl.read(p) for p in sorted(root.glob('b???_verified_frames.json'))]
    all_frames = sorted([r for b in batches for r in b['frames']], key=lambda r: r['frame'])
    assert len({r['frame'] for r in all_frames}) == len(all_frames)
    all_done = [r['frame'] for r in all_frames] == list(FRAMES)
    report = {'schema': 'gravity.r10e-native-actual-verification.v1',
              'status': ('ALL9' if all_done else 'PARTIAL') + '_ACTUAL_NATIVE_KEYS_HASH_VERIFIED_NOT_VISUAL_PASS',
              'run': RUN, 'commit': COMMIT, 'source_sha256': SID, 'frames_expected': list(FRAMES),
              'frames': all_frames, 'blends': [r for b in batches for r in b['blends']],
              'artifacts': [{'batch': b['batch'], 'artifact_id': b['artifact_id'],
                             'zip_sha256': b['zip_sha256'], 'zip_bytes': b['zip_bytes']} for b in batches],
              'frozen_lock_id': lock['lock_id'], 'plan_id': plan['plan_id'],
              'full60_motion_verified': False, 'G1': False, 'G2': False, 'G3': False,
              'production_expansion_allowed': False, 'final_approved_frames': 0,
              'verification_reuses': ['qa/verify_r10d_actual.py', 'control/tools/artifact_manager.py',
                                      'control/renderctl.py'],
              'verifier_sha256': renderctl.sha(Path(__file__)), 'local_render_calls': 0}
    renderctl.write(GRAVITY / 'qa/r10e_native_outputs_verified.json', report)
    print(json.dumps({'batch': batch, 'frames': rows, 'zip_sha256': batch_receipt['zip_sha256'],
                      'zip_bytes': artifact['bytes'], 'all_verified_frames': [r['frame'] for r in all_frames],
                      'saved_blends': len(blends)}, indent=2))


if __name__ == '__main__':
    main()
