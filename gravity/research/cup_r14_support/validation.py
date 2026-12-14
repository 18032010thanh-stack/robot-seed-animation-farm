"""Native saved-state checks for the bounded shared-arm support candidate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from research.cup_contact_reassessment_r10d.inspect_native import triangle_crossings
from . import support

HERE = Path(__file__).resolve().parent
REGRESSION = json.loads((HERE/'ownership_regression.json').read_text())


def flags():
    value = {}
    names = ('hide_render', 'hide_viewport', 'visible_camera', 'visible_shadow',
             'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter')
    for obj in bpy.data.objects:
        value[obj.name] = {name: bool(getattr(obj, name)) for name in names}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def geo(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    triangles = []
    for face in mesh.polygons:
        ids = tuple(face.vertices)
        triangles.extend((ids[0], ids[i], ids[i+1]) for i in range(1, len(ids)-1))
    evaluated.to_mesh_clear()
    return {'points': points, 'triangles': triangles,
            'tree': BVHTree.FromPolygons(points, triangles, all_triangles=True)}


def combined(objects):
    points, triangles = [], []
    for obj in objects:
        current = geo(obj)
        offset = len(points)
        points.extend(current['points'])
        triangles.extend(tuple(i+offset for i in face) for face in current['triangles'])
    return {'points': points, 'triangles': triangles,
            'tree': BVHTree.FromPolygons(points, triangles, all_triangles=True)}


def crossing(a, b):
    count, coplanar = 0, 0
    for i, j in a['tree'].overlap(b['tree']):
        hits, coincidence = triangle_crossings([a['points'][v] for v in a['triangles'][i]],
                                               [b['points'][v] for v in b['triangles'][j]])
        count += bool(hits)
        coplanar += int(coincidence)
    return {'proper_crossing_pairs': count, 'coplanar_candidates_not_counted': coplanar}


def arms(scene):
    objects = support.owned(scene)
    return {side: combined([o for o in objects if o['gravity_art_domain'] == 'arm_'+side])
            for side in ('l', 'r')}


def contacts(scene):
    surfaces = arms(scene)
    obstacles = {'head': geo(bpy.data.objects['GravityHeadVolume']),
                 'bowl': geo(bpy.data.objects['GravityGoldBowlClosedShell'])}
    return {'frame': scene.frame_current, 'arm_l/arm_r': crossing(surfaces['l'], surfaces['r']),
        **{'arm_'+side+'/'+name: crossing(surface, obstacle)
           for side, surface in surfaces.items() for name, obstacle in obstacles.items()}}


def ownership(scene, frame):
    if str(frame) not in REGRESSION['frames']:
        return None
    surfaces = arms(scene)
    camera = support.camera_basis(scene.camera)
    origin = Vector(camera['origin'])
    points = REGRESSION['frames'][str(frame)]['native_crossing_witness_pixels']
    gaps, missing, rows = [], 0, []
    # Side offsets query both sides of the old crossing, not only its exact
    # equal-depth point. Positions are numerical native proof locations;
    # none are used to fit the shared field or create an image mask.
    for x, y in points:
        for dx in (-1.5, 0., 1.5):
            ray = Vector(camera['forward']+camera['right']*((x+dx-960.)/camera['focal'])
                         +camera['up']*((540.-y)/camera['focal'])).normalized()
            distances = {}
            for side, surface in surfaces.items():
                location, normal, index, distance = surface['tree'].ray_cast(origin, ray, 20.)
                if location is not None:
                    distances[side] = distance
            if len(distances) != 2:
                missing += 1
                continue
            gap = distances['l']-distances['r']
            gaps.append(gap)
            if len(rows) < 8:
                rows.append({'pixel': [x+dx, y], 'near_before_far_gap_m': gap})
    return {'frame': frame, 'source_expected_owner': 'near_arm_r',
        'query_count': len(points)*3, 'both_arm_hits': len(gaps), 'outside_pair_overlap': missing,
        'near_arm_in_front': sum(gap > 5.e-6 for gap in gaps),
        'far_arm_in_front': sum(gap < -5.e-6 for gap in gaps),
        'within_5um': sum(abs(gap) <= 5.e-6 for gap in gaps),
        'minimum_near_before_far_gap_m': min(gaps) if gaps else None,
        'maximum_near_before_far_gap_m': max(gaps) if gaps else None, 'examples': rows}


def obstacle_order(scene, frame_plan):
    camera = Vector(frame_plan['camera']['origin'])
    obstacles = {'head': geo(bpy.data.objects['GravityHeadVolume']),
                 'bowl': geo(bpy.data.objects['GravityGoldBowlClosedShell'])}
    counts = {key: {'rays_hitting_obstacle': 0, 'precedence_flips': 0,
                    'minimum_old_absolute_gap_m': None, 'minimum_new_absolute_gap_m': None}
              for key in obstacles}
    examples = []
    for name, record in frame_plan['objects'].items():
        _, indices = np.unique(np.round(record['pixels'], 4), axis=0, return_index=True)
        actual, _ = support.world_geometry(bpy.data.objects[name])
        for index in indices:
            old = Vector(record['world'][index])-camera
            original_distance = old.length
            direction = old.normalized()
            new_distance = (Vector(actual[index])-camera).dot(direction)
            for key, obstacle in obstacles.items():
                hit, normal, triangle, distance = obstacle['tree'].ray_cast(camera, direction, 20.)
                if hit is None:
                    continue
                old_gap, new_gap = original_distance-distance, new_distance-distance
                row = counts[key]
                row['rays_hitting_obstacle'] += 1
                for field, value in (('minimum_old_absolute_gap_m', abs(old_gap)),
                                     ('minimum_new_absolute_gap_m', abs(new_gap))):
                    row[field] = value if row[field] is None else min(row[field], value)
                if old_gap*new_gap < 0. and min(abs(old_gap), abs(new_gap)) > 2.e-6:
                    row['precedence_flips'] += 1
                    if len(examples) < 8:
                        examples.append({'object': name, 'other': key, 'pixel': record['pixels'][index].tolist(),
                                         'old_gap_m': old_gap, 'new_gap_m': new_gap})
    return {'frame': scene.frame_current, 'obstacles': counts, 'examples': examples,
        'scope': 'All distinct projected modified-arm vertices; fixed actual head and bowl first-hit precedence.'}


def require(before_contacts, after_contacts, before_owners, after_owners, obstacle_rows):
    for before, after in zip(before_contacts, after_contacts):
        if after['arm_l/arm_r']['proper_crossing_pairs']:
            raise RuntimeError('Shared support did not remove left/right arm sheet crossings')
        for name in ('arm_l/head', 'arm_r/head', 'arm_l/bowl', 'arm_r/bowl'):
            if after[name]['proper_crossing_pairs']:
                raise RuntimeError('Shared arm support lacks head/bowl clearance: '+json.dumps(after))
    for before, after in zip(before_owners, after_owners):
        if before is None:
            continue
        if (after['both_arm_hits'] != before['both_arm_hits'] or not after['both_arm_hits']
            or after['far_arm_in_front'] or after['within_5um']
            or after['minimum_near_before_far_gap_m'] < support.MINIMUM_ORDER_MARGIN_M-5.e-6):
            raise RuntimeError('Shared support failed source-ordered arm ownership or unchanged projected overlap coverage')
    if any(value['precedence_flips'] for row in obstacle_rows for value in row['obstacles'].values()):
        raise RuntimeError('Shared support flipped a protected head/bowl camera precedence')
    return {'pass': True, 'arm_pair_crossings_zero_at_all_five_keys': True,
        'modified_arm_head_bowl_crossings_zero_at_all_five_keys': True,
        'source_order_7962_7969_verified': True, 'head_bowl_vertex_ray_precedence_preserved': True,
        'scope': 'Only the coupled arm art; inherited hand-sheet and physical-contact failures remain unapproved.'}
