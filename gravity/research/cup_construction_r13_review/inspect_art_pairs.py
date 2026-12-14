"""Read-only left/right camera-art crossing scope for the two failed keys."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[1]/'legacy_contours')]

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from research.cup_r11_sequence.entry import scene_frame
from research.cup_construction_r13_review import inspect_saved as shared


def combined(scene, side):
    domains = {'arm_'+side, 'hand_'+side}
    if side == 'l':
        domains.add('hook_l')
    points, triangles, owners = [], [], []
    for obj in scene.objects:
        if obj.hide_render or not obj.visible_camera or obj.get('gravity_art_domain') not in domains:
            continue
        geo = shared.geometry(obj)
        offset = len(points)
        points.extend(geo['points'])
        for triangle in geo['triangles']:
            triangles.append(tuple(i+offset for i in triangle))
            owners.append({'object': obj.name, 'domain': obj['gravity_art_domain'],
                           'order': int(obj['canvas_order']), 'opaque': shared.opaque_native_art(obj)})
    return {'points': points, 'triangles': triangles, 'owners': owners,
            'tree': BVHTree.FromPolygons(points, triangles, all_triangles=True)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--r12', required=True, type=Path)
    parser.add_argument('--r13', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    rows = []
    for version, path in (('r12', args.r12), ('r13', args.r13)):
        bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), use_scripts=False)
        scene = next(s for s in bpy.data.scenes if s.get('pipeline', '').startswith('GRAVITY_V1_CUP_R1'))
        bpy.context.window.scene = scene
        for frame in (7962, 7969):
            scene_frame(frame)
            left, right = combined(scene, 'l'), combined(scene, 'r')
            domains, objects, witnesses = Counter(), Counter(), []
            coplanar = 0
            for i, j in left['tree'].overlap(right['tree']):
                hits, coincidence = shared.triangle_crossings(
                    [left['points'][k] for k in left['triangles'][i]],
                    [right['points'][k] for k in right['triangles'][j]])
                coplanar += int(coincidence)
                if not hits:
                    continue
                a, b = left['owners'][i], right['owners'][j]
                domains[a['domain']+'/'+b['domain']] += 1
                objects[a['object']+'/'+b['object']] += 1
                world = Vector(tuple(sum(p[k] for p in hits)/len(hits) for k in range(3)))
                witnesses.append({'world': list(world), 'pixel': shared.pixel(scene, world),
                    'regions': [a['domain'], b['domain']], 'objects': [a['object'], b['object']],
                    'opaque': [a['opaque'], b['opaque']]})
            classification = shared.camera_classification(scene, shared.camera_supports(scene), witnesses)
            row = {'version': version, 'frame': frame, 'saved_scene_sha256': shared.sha(path),
                'proper_crossing_pairs': sum(domains.values()), 'domain_pairs': dict(domains),
                'object_pairs': dict(objects), 'coplanar_candidates_not_counted': coplanar,
                'camera_classification': classification, 'witnesses': witnesses}
            rows.append(row)
            print('CUP_ART_PAIRS', json.dumps({k: row[k] for k in ('version', 'frame', 'proper_crossing_pairs', 'domain_pairs')}), flush=True)
    args.out.write_text(json.dumps({'status': 'READ_ONLY_CAMERA_ART_PAIR_SCOPE_NOT_RENDER_REVIEW',
        'rows': rows, 'mesh_pose_or_material_mutations': 0, 'local_render_calls': 0,
        'limitations': ['Native triangle crossings of camera art do not change the failed physical construction gate.',
            'A first-hit geometric crossover is a visible-boundary risk, not proof of a rendered defect.',
            'Only left/right arm-hand art at F7962/F7969 is tested; body/neck and all-frame continuity are outside this report.'],
        'G1': False, 'G2': False, 'G3': False}, indent=2)+'\n')


if __name__ == '__main__':
    main()
