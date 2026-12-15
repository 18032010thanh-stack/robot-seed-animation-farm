"""Repackage existing immutable native artifacts; never starts Blender.

The historical renderer identity and this packaging job identity are separate.
Use only the current repository's GITHUB_TOKEN with actions:read permissions.
"""
from __future__ import annotations
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

from compact_delivery import artifact_catalog, package, ctl

ROOT = Path(__file__).resolve().parents[2]


def api_json(path):
    repository = os.environ['GITHUB_REPOSITORY']
    ctl.require(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository), 'Invalid repository identity')
    req = urllib.request.Request(f'https://api.github.com/repos/{repository}/{path}', headers={
        'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
        'Authorization': 'Bearer ' + os.environ['GH_TOKEN']})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def local_contract(request_path, repository):
    request = ctl.read(request_path)
    ctl.require(request.get('schema') == 'gravity-existing-native-compaction/1'
                and request.get('authorized') is True and request.get('native_render') is False,
                'Explicit existing-native packaging authorization is required')
    ctl.require(request['repository'] == repository, 'Cross-repository packaging is outside this job')
    ctl.require(type(request['source_run_id']) is int and request['source_run_id'] > 0
                and type(request['source_attempt']) is int and request['source_attempt'] > 0,
                'Invalid historical run identity')
    ctl.require(re.fullmatch(r'[0-9a-f]{40}', request['source_commit'])
                and re.fullmatch(r'[0-9a-f]{64}', request['source_lock_sha256']), 'Missing immutable source pins')
    ctl.require(0 < request['expected_frames'] <= 256, 'Historical source exceeds bounded request size')
    ctl.require(request.get('visual_final') is False, 'Compaction cannot approve visual quality')
    return request


def prepare(request_path):
    request = local_contract(request_path, os.environ['GITHUB_REPOSITORY'])
    run = api_json(f"actions/runs/{request['source_run_id']}")
    ctl.require(run['head_sha'] == request['source_commit']
                and run['head_branch'] == 'gravity-full-native-20261213'
                and run['run_attempt'] == request['source_attempt']
                and run['status'] == 'completed' and run['conclusion'] == 'success',
                'Source is not the pinned completed successful native run')
    catalog = artifact_catalog(request['source_run_id'])
    wanted = {x['id']: x for x in request['native_artifacts']}
    actual = {x['id']: x for x in catalog['artifacts']}
    ctl.require(set(wanted) == set(actual), 'Historical native artifact allocation changed')
    for artifact_id, item in wanted.items():
        current = actual[artifact_id]
        ctl.require(not current['expired'] and current['name'] == item['name']
                    and current['digest'] == item['digest'], 'Historical artifact identity differs')
    ctl.write(ROOT / 'historical-compaction-request.snapshot.json', request)
    ctl.write(ROOT / 'historical-source-artifacts.snapshot.json', catalog)
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        out.write(f"source_run_id={request['source_run_id']}\n")
        out.write(f"source_plan_name=gravity-current-plan-{request['source_run_id']}-{request['source_attempt']}\n")
        out.write(f"source_native_pattern=gravity-current-native-{request['source_run_id']}-*-{request['source_attempt']}\n")
    print(json.dumps({'source_run_id': request['source_run_id'], 'source_commit': request['source_commit'],
                      'expected_frames': request['expected_frames'], 'native_artifacts': len(wanted),
                      'purpose': 'Verify and package existing outputs; no native render'}))


def finish():
    request = local_contract(ROOT / 'historical-compaction-request.snapshot.json', os.environ['GITHUB_REPOSITORY'])
    lock_path = ROOT / 'historical_plan/github-current-lock.json'
    ctl.require(ctl.sha(lock_path) == request['source_lock_sha256'], 'Downloaded frozen lock bytes differ')
    lock = ctl.read(lock_path)
    ctl.require(lock['lock_id'] == request['source_lock_id'], 'Historical lock identity differs')
    expected = [frame for _, frame, _ in ctl.expected(lock)]
    ctl.require(len(expected) == request['expected_frames'] and len(set(expected)) == len(expected),
                'Historical frame count or allocation differs')
    expected_ranges = [[s['start'], s['end']] for s in lock['shots']]
    ctl.require(expected_ranges == request['frame_ranges'], 'Historical source ranges differ')
    catalog = ctl.read(ROOT / 'historical-source-artifacts.snapshot.json')
    output = ROOT / 'historical_compact'
    result = package(lock, ROOT / 'historical_native', output,
                     request['source_run_id'], request['source_commit'], catalog)
    ctl.require(result['status'] == 'VERIFIED_COMPLETE' and result['verified_frames'] == len(expected),
                'Historical source did not verify completely')
    execution = {'backend': 'github', 'repository': os.environ['GITHUB_REPOSITORY'],
                 'run_id': os.environ['GITHUB_RUN_ID'], 'run_attempt': os.environ['GITHUB_RUN_ATTEMPT'],
                 'commit': os.environ['GITHUB_SHA'], 'job': os.environ['GITHUB_JOB'],
                 'native_rendered_frames_in_this_job': 0, 'source_run_id': request['source_run_id'],
                 'source_commit': request['source_commit'], 'wrapper_sha256': ctl.sha(Path(__file__)),
                 'verified_source_lock_sha256': request['source_lock_sha256'],
                 'request_sha256': ctl.sha(ROOT / 'historical-compaction-request.snapshot.json')}
    for segment in result['segments']:
        p = output / segment['receipt']
        receipt = ctl.read(p)
        receipt['verification_backend'] = 'github_historical_packaging'
        receipt['packaging_execution'] = execution
        ctl.write(p, receipt)
    result['packaging_execution'] = execution
    result['note'] = 'Historical native source identity is preserved separately from the actual new verification/encoding job. No Blender process was launched.'
    ctl.write(output / 'COMPACT_PACKAGE.json', result)
    ctl.write(output / 'PACKAGING_EXECUTION_RECEIPT.json', execution)
    ctl.write(output / 'SOURCE_COMPACTION_REQUEST.json', request)
    print(json.dumps({'status': result['status'], 'source_verified_frames': result['verified_frames'],
                      'source_run_id': request['source_run_id'], 'packaging_run_id': execution['run_id'],
                      'native_rendered_frames_in_this_job': 0, 'visual_final': False}))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['prepare', 'package'])
    args = p.parse_args()
    ctl.require(os.environ.get('GITHUB_ACTIONS') == 'true', 'Requires an actual GitHub job identity')
    if args.stage == 'prepare':
        prepare(Path(__file__).with_name('historical_compact_request.json'))
    else:
        finish()


if __name__ == '__main__':
    main()
