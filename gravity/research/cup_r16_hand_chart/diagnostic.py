"""Native feature and wrist-outline measurements; no raster quality claim."""
from __future__ import annotations

import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from research.cup_r11_sequence import tracks
from . import hands


def old_identity(scene):
    caps, outlines = {}, {}
    for side, fill_order in (('l', 24), ('r', 36)):
        objects = [o for o in scene.objects if o.get('gravity_art_domain') == 'hand_'+side]
        fill = next(o for o in objects if int(o.get('canvas_order', -1)) == fill_order)
        stroke = next(o for o in objects if int(o.get('canvas_order', -1)) == fill_order+1)
        basis = fill.data.shape_keys.key_blocks['Basis'].data
        xy = np.array([(v.co.x, -v.co.y) for v in basis])
        uv = (xy-hands.ORIGIN[side])/hands.SCALE[side]
        ids = []
        for lo, hi, centre in ((0., 13., 6.7), (13., 25.7, 19.), (25.7, 38.2, 31.5), (38.2, 54., 43.5)):
            possible = np.flatnonzero((uv[:, 0] >= lo) & (uv[:, 0] < hi))
            top = np.min(uv[possible, 1])
            top_ids = possible[abs(uv[possible, 1]-top) < 1.e-5]
            ids.append(int(min(top_ids, key=lambda index: abs(uv[index, 0]-centre))))
        caps[side] = {'object': fill.name, 'indices': ids}
        outlines[side] = stroke.name
    return caps, outlines


def caps(scene, handles, frame):
    deps = bpy.context.evaluated_depsgraph_get()
    rows = []
    for side, handle in handles.items():
        if side == 'l' and frame < 7969:
            continue
        obj = bpy.data.objects[handle['object']]
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        projected = []
        for index in handle['indices']:
            view = world_to_camera_view(scene, scene.camera, evaluated.matrix_world @ mesh.vertices[index].co)
            projected.append((view.x*1920., (1.-view.y)*1080.))
        evaluated.to_mesh_clear()
        target, uncertainty = hands.target_caps(side, frame)
        errors = [math.dist(p, q) for p, q in zip(projected, target)]
        rows.append({'frame': frame, 'side': side, 'actual_native_cap_pixels': projected,
            'manual_visible_cap_observations_px': target.tolist(), 'sigma_px': uncertainty,
            'distance_px': errors, 'rms_px': math.sqrt(sum(v*v for v in errors)/len(errors)),
            'maximum_error_px': max(errors)})
    return rows


def wrists(scene, outlines, frame):
    deps = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    origin = camera.matrix_world.translation.copy()
    q = camera.matrix_world.to_quaternion()
    right, up, forward = (q @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    focal = 1920.*camera.data.lens/camera.data.sensor_width
    rows = []
    for side, name in outlines.items():
        if side == 'l' and frame < 7969:
            continue
        obj = bpy.data.objects[name]
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        tree = BVHTree.FromPolygons([evaluated.matrix_world @ v.co for v in mesh.vertices],
                                   [tuple(p.vertices) for p in mesh.polygons])
        evaluated.to_mesh_clear()
        hits = []
        for u in (18., 22., 26., 30., 34., 38.):
            for v in (84., 86., 88., 90., 92., 94.):
                x, y = tracks.hand_point(side, frame, u, v)*2.
                ray = (forward+right*((x-960.)/focal)+up*((540.-y)/focal)).normalized()
                location, normal, index, distance = tree.ray_cast(origin, ray, 20.)
                if location is not None:
                    hits.append({'palm_chart_uv': [u, v], 'pixel': [float(x), float(y)]})
        rows.append({'frame': frame, 'side': side, 'queried_native_rays': 36,
                     'outer_outline_hits_in_wrist_interior': len(hits), 'hits': hits})
    return rows


def summarize(before_caps, after_caps, before_wrists, after_wrists):
    before_errors = [e for row in before_caps for e in row['distance_px']]
    after_errors = [e for row in after_caps for e in row['distance_px']]
    if len(before_errors) != 36 or len(after_errors) != 36:
        raise RuntimeError('Expected 36 visible native cap features across the five risk frames')
    if max(after_errors) > .05:
        raise RuntimeError('Native cap vertices do not meet the authored visible-feature controls')
    old_wrist_hits = sum(r['outer_outline_hits_in_wrist_interior'] for r in before_wrists)
    new_wrist_hits = sum(r['outer_outline_hits_in_wrist_interior'] for r in after_wrists)
    if old_wrist_hits <= 0:
        raise RuntimeError('Original R12 closed wrist diagnostic no longer reproduces')
    return {'native_cap_controls_pass': True, 'visible_cap_count': 36,
        'before_cap_rms_px': math.sqrt(sum(e*e for e in before_errors)/len(before_errors)),
        'after_cap_rms_px': math.sqrt(sum(e*e for e in after_errors)/len(after_errors)),
        'after_cap_maximum_error_px': max(after_errors),
        'wrist_interior_rays': sum(r['queried_native_rays'] for r in before_wrists),
        'before_wrist_outer_outline_hits': old_wrist_hits,
        'after_wrist_outer_outline_hits': new_wrist_hits,
        'legacy_wrist_probe_approval': False,
        'legacy_wrist_probe_scope': 'Retained exact old sample recorded for comparison. R16 changes the wrist chart and tests actual finite closure/outline coverage by the existing sleeve separately; an isolated outline ray does not establish its rendered visibility.',
        'meaning': 'Agreement of authored native cap features only. Actual new wrist closure must pass its separate opaque-sleeve visibility test. No independent visual quality or contact approval.',
        'G1': False, 'G2': False, 'G3': False}
