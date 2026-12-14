"""Evaluated native ray checks derived from actual F7975 failure locations."""
from __future__ import annotations

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUERIES = [('neck', x, y) for x in (760, 800, 840, 880) for y in (730, 734, 738, 742)]
QUERIES += [('forearm', x, 1740-x+offset) for x in (780, 820, 860, 900, 930) for offset in (-8, 0, 8)]
QUERIES += [('near_shoulder', x, y) for x in (1190, 1195, 1200, 1205) for y in (800, 820, 840, 860)]


def inspect(scene, objects):
    deps = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    if camera.data.shift_x != 0. or camera.data.shift_y != 0.:
        raise RuntimeError('F7975 ray regression expects the protected unshifted camera')
    origin = camera.matrix_world.translation.copy()
    q = camera.matrix_world.to_quaternion()
    right, up, forward = (q @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    focal = 1920.*camera.data.lens/camera.data.sensor_width
    trees = []
    for obj in objects:
        if obj.hide_render:
            continue
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
        tree = BVHTree.FromPolygons(points, [tuple(f.vertices) for f in mesh.polygons])
        trees.append((obj.name, obj['gravity_art_domain'], int(obj['canvas_order']), tree))
        evaluated.to_mesh_clear()
    rows = []
    overlap_pixels = 0
    coverage = []
    for region, x, y in QUERIES:
        direction = (forward+right*((x-960.)/focal)+up*((540.-y)/focal)).normalized()
        hits = []
        for name, domain, order, tree in trees:
            location, normal, index, distance = tree.ray_cast(origin, direction, 20.)
            if location is not None:
                hits.append({'object': name, 'domain': domain, 'order': order, 'distance_m': distance})
        hits.sort(key=lambda row: row['distance_m'])
        coverage.append({'region': region, 'pixel': [x, y],
                         'domain_orders': sorted([h['domain'], h['order']] for h in hits)})
        inversions = []
        overlaps = 0
        for i, front in enumerate(hits):
            for back in hits[i+1:]:
                if front['domain'] != back['domain']:
                    continue
                overlaps += 1
                if front['order'] < back['order']:
                    inversions.append({'front': front['object'], 'front_order': front['order'],
                        'behind': back['object'], 'behind_order': back['order'],
                        'reversed_depth_m': back['distance_m']-front['distance_m']})
        overlap_pixels += bool(overlaps)
        if inversions:
            rows.append({'region': region, 'pixel': [x, y], 'hits': hits[:6],
                         'painter_order_inversions': inversions})
    return {'frame': scene.frame_current, 'queried_pixels': len(QUERIES),
        'pixels_with_same_domain_overlaps': overlap_pixels,
        'pixels_with_native_same_domain_painter_order_inversion': len(rows),
        'maximum_reversed_depth_m': max((i['reversed_depth_m'] for r in rows
            for i in r['painter_order_inversions']), default=0.),
        'coverage': coverage, 'rows': rows,
        'meaning': 'Actual evaluated triangle depth, not a raster test or construction-contact gate.',
        'local_render_calls': 0, 'source_image_inputs': 0}


def require_fixed(before, after):
    if before['queried_pixels'] != 47 or after['queried_pixels'] != 47:
        raise RuntimeError('Actual ray failure regression point set differs')
    if before['pixels_with_native_same_domain_painter_order_inversion'] != 15:
        raise RuntimeError('Base scene no longer reproduces the actual 15-pixel layer failure')
    if after['pixels_with_native_same_domain_painter_order_inversion']:
        raise RuntimeError('CUP layer inversion remains at actual F7975 failure points')
    if before['coverage'] != after['coverage']:
        raise RuntimeError('Layer repair changed 2D overlap coverage at actual regression rays')
    return {'pass': True, 'queried_pixels': 47,
            'before_inverted_pixels': 15, 'after_inverted_pixels': 0,
            'same_2d_coverage': True, 'maximum_before_reversed_depth_m': before['maximum_reversed_depth_m'],
            'maximum_after_reversed_depth_m': after['maximum_reversed_depth_m']}
