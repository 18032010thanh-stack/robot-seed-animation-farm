"""Validate an explicit native candidate request, then use the existing controller."""
from __future__ import annotations
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from control import renderctl


def prepare(request_path):
    """Pure local/runner validation without starting Blender or writing a plan."""
    request = renderctl.read(request_path)
    schema = request.get('schema')
    renderctl.require(schema in {'gravity-current-canary-request/1', 'gravity-current-native-request/2'}
                      and request.get('authorized') is True
                      and request.get('source_comparison_reviewed') is True,
                      'An explicit authorized request with completed source comparison is required')
    manifest = renderctl.within(ROOT, request['manifest'])
    renderctl.require(manifest.parent == ROOT and manifest.name.endswith('.json')
                      and manifest.name not in {'render-project.json', 'render-request.json'},
                      'Canary requests require a separate manifest at gravity/')
    lock = renderctl.freeze(manifest)
    total = sum(s['end'] - s['start'] + 1 for s in lock['shots'])
    candidate = schema == 'gravity-current-native-request/2'
    maximum_frames, maximum_runners = (256, 4) if candidate else (12, 2)
    renderctl.require(lock['stage'] in {'preview', 'motion'} and 1 <= total <= maximum_frames,
                      'The reviewed native request exceeds its bounded candidate scope')
    renderctl.require(1 <= int(lock['limits'].get('runners', 1)) <= maximum_runners,
                      'The request exceeds its authorized GitHub runner allocation')
    if candidate:
        renderctl.require(request.get('request_kind') == 'production_candidate'
                          and request.get('final_visual_status') == 'HOLD'
                          and request.get('final_delivery_authorized') is False,
                          'Candidate execution does not grant final visual approval')
        ranges = [[s['start'], s['end']] for s in lock['shots']]
        frame_ids = [f for a, b in ranges for f in range(a, b + 1)]
        renderctl.require(request.get('frame_ranges') == ranges
                          and len(set(frame_ids)) == len(frame_ids)
                          and min(frame_ids) >= 0 and max(frame_ids) <= 34014,
                          'The explicit source-frame scope differs from the manifest')
        pins = {name: digest for shot in lock['shots'] for name, digest in shot['deps'].items()}
        renderctl.require(request.get('source_pins') == pins,
                          'A frozen candidate source dependency changed')
    plan = renderctl.make_plan(lock)
    return request, manifest, lock, plan, candidate


def main():
    request, manifest, lock, plan, candidate = prepare(Path(__file__).with_name('github_request.json'))
    total = plan['total_frames']
    renderctl.write(ROOT / 'github-current-lock.json', lock)
    renderctl.write(ROOT / 'github-current-plan.json', plan)
    folder = ROOT / 'github_current_native'
    folder.mkdir(exist_ok=True)
    presence = {'schema': 'gravity-optional-kaggle-availability/1',
                'available_to_this_workflow': bool(os.environ.get('KAGGLE_API_TOKEN')),
                'authentication_tested': False,
                'reason': 'Native Blender candidates do not depend on Kaggle; no credential value is logged'}
    renderctl.write(folder / 'kaggle_availability.json', presence)
    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
        output.write('manifest=' + manifest.name + '\n')
        output.write('matrix=' + json.dumps({'include': [{'id': b['id']} for b in plan['batches']]},
                                             separators=(',', ':')) + '\n')
        output.write('count=' + str(len(plan['batches'])) + '\n')
        output.write('parallel=' + str(plan['max_parallel']) + '\n')
        output.write('runtime_sha=' + lock['runtime']['sha256'] + '\n')
    print(json.dumps({'requested_frames': total, 'batches': len(plan['batches']),
                      'max_parallel': plan['max_parallel'], 'manifest': manifest.name,
                      'kaggle_available_to_workflow': presence['available_to_this_workflow'],
                      'request_kind': request.get('request_kind', 'technical_benchmark'),
                      'visual_status': 'HOLD' if candidate else 'NOT_REVIEWED'}))


if __name__ == '__main__':
    main()
