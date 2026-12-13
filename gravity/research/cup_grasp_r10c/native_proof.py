"""Independent measurements of saved native CUP geometry; never renders."""
from __future__ import annotations
import math
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
from volumetric.camera import projected_pixel
from volumetric.cup_stage import cup_state
from research.cup_bowl_r10.check_candidate import _geometry, _signed_distance


def _selected(obj, geo, prefix):
    groups = {g.index for g in obj.vertex_groups if g.name.startswith(prefix)
              and g.name in bpy.data.objects['GravityV1Rig'].data.bones}
    return {i for i, weights in enumerate(geo['groups'])
            if sum(v for k, v in weights.items() if k in groups) > .6}


def _part(geo, ids):
    triangles = [t for t in geo['triangles'] if all(i in ids for i in t)]
    return {'vertices': geo['vertices'], 'triangles': triangles,
            'tree': BVHTree.FromPolygons(geo['vertices'], triangles, all_triangles=True)}


def crossings(a, b, limit=1000):
    count = 0
    for ia, ib in a['tree'].overlap(b['tree']):
        aa = [a['vertices'][i] for i in a['triangles'][ia]]
        bb = [b['vertices'][i] for i in b['triangles'][ib]]
        found = False
        for polygon, triangle in ((aa, bb), (bb, aa)):
            for p, q in zip(polygon, polygon[1:]+polygon[:1]):
                delta = q-p; length = delta.length
                if length < 1.e-9: continue
                hit = intersect_ray_tri(*triangle, delta/length, p, True)
                if hit is not None and 2.e-5 < (hit-p).length < length-2.e-5:
                    found = True; break
            if found: break
        if found:
            count += 1
            if count >= limit: break
    return {'proper_triangle_crossings': count, 'limit': limit, 'truncated': count >= limit}


def volume(geo):
    origin = sum(geo['vertices'], Vector())/len(geo['vertices'])
    return sum((geo['vertices'][a]-origin).dot((geo['vertices'][b]-origin).cross(geo['vertices'][c]-origin))/6.
               for a, b, c in geo['triangles'])


def measure_frame(scene, camera, actor, bowl, frame, detailed=False):
    head, prop = _geometry(actor['head']), _geometry(bowl['body'])
    hands = {s: _geometry(bpy.data.objects['GravityArmHand.'+s.upper()]) for s in ('l', 'r')}
    ids = {s: _selected(bpy.data.objects['GravityArmHand.'+s.upper()], hands[s], ('hand.', 'finger', 'thumb.'))
           for s in hands}
    head_gaps = [_signed_distance(head['tree'], p) for p in prop['vertices']]
    forward = camera.matrix_world.to_quaternion() @ Vector((0., 0., -1.))
    depths = [(p-camera.location).dot(forward) for p in head['vertices']]
    stage = cup_state(frame)
    root = Matrix.Translation(Vector(stage['actor_offset'])) @ Matrix.Rotation(stage['actor_yaw'], 4, 'Z')
    row = {'frame': frame, 'head_volume_m3': volume(head),
           'head_camera_depth_span_m': max(depths)-min(depths),
           'bowl_head_min_signed_gap_m': min(head_gaps),
           'bowl_head_penetrating_vertices_over_1mm': sum(d < -.001 for d in head_gaps),
           'root_matrix_error': max(abs(actor['rig'].matrix_world[r][c]-root[r][c]) for r in range(4) for c in range(4)),
           'camera_position_error_m': (camera.location-Vector(stage['camera']['position'])).length,
           'bowl_pixel_center_error_px': (Vector(projected_pixel(scene, camera, bowl['root'].matrix_world.translation)[:2])-
                                          Vector(stage['source_targets']['bowl_center_estimate_px'])).length,
           'hands': {}}
    for side in hands:
        other = 'r' if side == 'l' else 'l'
        selected = [hands[side]['vertices'][i] for i in ids[side]]
        hb = [_signed_distance(prop['tree'], p) for p in selected]
        hh = [_signed_distance(head['tree'], p) for p in selected]
        mutual = [_signed_distance(hands[other]['tree'], p) for p in selected]
        row['hands'][side] = {'checked_skin_vertices': len(selected),
            'minimum_bowl_signed_gap_m': min(hb), 'bowl_penetrating_vertices_over_1mm': sum(d < -.001 for d in hb),
            'minimum_head_signed_gap_m': min(hh), 'head_penetrating_vertices_over_1mm': sum(d < -.001 for d in hh),
            'minimum_other_hand_signed_gap_m': min(mutual), 'other_hand_penetrating_vertices_over_1mm': sum(d < -.001 for d in mutual)}
        if detailed:
            obj = bpy.data.objects['GravityArmHand.'+side.upper()]
            digits = {name: _part(hands[side], _selected(obj, hands[side], (name+'.',)))
                      for name in ('finger1', 'finger2', 'finger3', 'finger4', 'thumb')}
            pairs = {}
            for i, a in enumerate(digits):
                for b in list(digits)[i+1:]:
                    result = crossings(digits[a], digits[b])
                    if result['proper_triangle_crossings']: pairs[a+'/'+b] = result
            row['hands'][side]['proper_self_digit_crossings'] = pairs
    if detailed:
        row['hand_hand_crossings'] = crossings(_part(hands['l'], ids['l']), _part(hands['r'], ids['r']))
        row['bowl_head_crossings'] = crossings(prop, head)
        row['lower_return_projection_px'] = [projected_pixel(scene, camera, bowl['root'].matrix_world @ p)[:2]
                                             for p in bowl['lower_return']['points_local'][::12]]
    return row


def capture(scene, objects):
    result = {}
    for name in objects:
        obj = bpy.data.objects[name]
        row = {'matrix': [list(q) for q in obj.matrix_world]}
        if obj.type == 'MESH':
            geo = _geometry(obj)
            indices = sorted({0, len(geo['vertices'])//7, len(geo['vertices'])//3,
                              len(geo['vertices'])//2, len(geo['vertices'])-1})
            row['vertices'] = [list(geo['vertices'][i]) for i in indices]
        if obj.type == 'ARMATURE':
            row['bones'] = {p.name: [list(q) for q in p.matrix] for p in obj.pose.bones}
        result[name] = row
    result['_visible_face_objects'] = sorted(o.name for o in scene.objects
        if o.get('gravity_face_state_group') and not o.hide_render)
    return result


def compare_capture(before, after):
    matrix_error = skin_error = bone_error = 0.
    for name, a in before.items():
        if name.startswith('_'): continue
        b = after[name]
        matrix_error = max(matrix_error, max(abs(x-y) for rowa, rowb in zip(a['matrix'], b['matrix']) for x, y in zip(rowa, rowb)))
        if 'vertices' in a:
            skin_error = max(skin_error, max((Vector(x)-Vector(y)).length for x, y in zip(a['vertices'], b['vertices'])))
        if 'bones' in a:
            bone_error = max(bone_error, max(abs(x-y) for bone in a['bones']
                for rowa, rowb in zip(a['bones'][bone], b['bones'][bone]) for x, y in zip(rowa, rowb)))
    return {'world_matrix_max_error': matrix_error, 'bone_matrix_max_error': bone_error,
            'evaluated_skin_sample_max_error_m': skin_error,
            'face_visibility_equal': before['_visible_face_objects'] == after['_visible_face_objects']}


def make_inspection_cameras(scene, camera, head):
    centre = sum(_geometry(head)['vertices'], Vector())/len(head.data.vertices)
    made = []
    for angle in (-30., 30.):
        obj = bpy.data.objects.new('CUP geometry inspection '+str(int(angle)), camera.data.copy())
        scene.collection.objects.link(obj)
        obj.location = centre+Quaternion((0., 0., 1.), math.radians(angle)) @ (camera.location-centre)
        obj.rotation_euler = (centre-obj.location).to_track_quat('-Z', 'Y').to_euler()
        obj['gravity_role'] = 'alternate_geometry_inspection_not_art_production_camera'
        made.append(obj.name)
    return made


def alternate_geometry(scene, production_camera, names, head):
    baseline = _geometry(head)
    rows = []
    for name in names:
        camera = bpy.data.objects[name]
        scene.camera = camera
        bpy.context.view_layer.update()
        actual = _geometry(head)
        pixels = [projected_pixel(scene, camera, p)[:2] for p in actual['vertices']]
        rows.append({'camera': name,
            'unchanged_world_vertices_max_error_m': max((a-b).length for a, b in zip(baseline['vertices'], actual['vertices'])),
            'same_world_volume_m3': volume(actual),
            'head_projected_bounds_px': [min(p[0] for p in pixels), min(p[1] for p in pixels),
                                         max(p[0] for p in pixels), max(p[1] for p in pixels)],
            'status': 'NUMERIC_GEOMETRY_INSPECTION_ONLY_NO_ALTERNATE_VIEW_RENDER_CLAIM'})
    scene.camera = production_camera
    bpy.context.view_layer.update()
    return rows
