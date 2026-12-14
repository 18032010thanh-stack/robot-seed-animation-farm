"""One computed shared-support correction for the two native CUP arm sheets.

Hands/hook, body, physical construction, head, bowl, camera, UVs and materials
are retained. This bounded arm experiment does not assign a blanket rank to
the whole near hand and does not claim to repair its inherited limitations.
"""
from __future__ import annotations

import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from research.cup_r11_sequence.entry import scene_frame
from research.cup_r12_layers import layers as inherited

VERSION = 'GRAVITY_V1_CUP_R14_SHARED_ARM_RECIPROCAL_SUPPORT_1'
KEYS = (7962, 7969, 7975, 7990, 7994)
MINIMUM_ORDER_MARGIN_M = .0005
MAXIMUM_VERTEX_DISPLACEMENT_M = .020
MAXIMUM_DEPTH_CENTROID_CHANGE_M = .001
COORDINATE_SCALE_PX = 512.


def owned(scene):
    objects = [o for o in scene.objects if o.get('gravity_r12_owner') == inherited.VERSION
               and o.get('gravity_art_domain') in {'arm_l', 'arm_r'}]
    far = sorted([o for o in objects if o['gravity_art_domain'] == 'arm_l'],
                 key=lambda o: int(o['canvas_order']))
    near = sorted([o for o in objects if o['gravity_art_domain'] == 'arm_r'],
                  key=lambda o: int(o['canvas_order']))
    if (len(far), len(near)) != (5, 7):
        raise RuntimeError('Expected the frozen five far/seven near arm art components')
    return far+near


def signature(obj):
    mesh = obj.data
    uv = [tuple(loop.uv) for layer in mesh.uv_layers for loop in layer.data]
    value = {'faces': [tuple(p.vertices) for p in mesh.polygons],
             'uv': uv, 'materials': [m.name if m else None for m in mesh.materials],
             'matrix_basis': [list(row) for row in obj.matrix_basis],
             'matrix_parent_inverse': [list(row) for row in obj.matrix_parent_inverse]}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def world_geometry(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    world = np.array([tuple(evaluated.matrix_world @ v.co) for v in mesh.vertices], dtype=float)
    faces = np.array([tuple(p.vertices) for p in mesh.polygons], dtype=np.int32)
    evaluated.to_mesh_clear()
    if faces.ndim != 2 or faces.shape[1] != 3:
        raise RuntimeError('Shared arm support requires the inherited triangular native art')
    return world, faces


def camera_basis(camera):
    q = camera.matrix_world.to_quaternion()
    if camera.data.shift_x != 0. or camera.data.shift_y != 0.:
        raise RuntimeError('Protected CUP camera unexpectedly uses a lens shift')
    return {'origin': np.array(camera.matrix_world.translation),
        'right': np.array(q @ Vector((1., 0., 0.))),
        'up': np.array(q @ Vector((0., 1., 0.))),
        'forward': np.array(q @ Vector((0., 0., -1.))),
        'focal': 1920.*camera.data.lens/camera.data.sensor_width}


def project(world, camera):
    delta = world-camera['origin']
    depth = delta @ camera['forward']
    pixels = np.column_stack((960.+camera['focal']*(delta @ camera['right'])/depth,
                              540.-camera['focal']*(delta @ camera['up'])/depth))
    return pixels, depth


def polynomial(pixels):
    uv = (pixels-np.array((960., 540.)))/COORDINATE_SCALE_PX
    u, v = uv[:, 0], uv[:, 1]
    return np.column_stack((np.ones(len(uv)), u, v, u*u, u*v, v*v))


def plan(scene):
    objects = owned(scene)
    names = [o.name for o in objects]
    raw_ranks = {name: float(rank) for rank, name in enumerate(names)}
    # Match the same balanced per-vertex weights used by the shared field
    # fit. A closed-form center keeps the mean reciprocal depth unchanged
    # rather than translating the entire interaction toward the camera.
    centers = []
    for domain in ('arm_l', 'arm_r'):
        group = [o for o in objects if o['gravity_art_domain'] == domain]
        total = sum(len(o.data.vertices) for o in group)
        centers.append(sum(raw_ranks[o.name]*len(o.data.vertices) for o in group)/total)
    rank_center = sum(centers)*.5
    ranks = {name: rank-rank_center for name, rank in raw_ranks.items()}
    result = {'objects': names, 'frames': {}, 'ranks': ranks,
              'signatures': {o.name: signature(o) for o in objects}}
    global_error = 0.
    minimum_depth = float('inf')
    for frame in KEYS:
        scene_frame(frame)
        camera = camera_basis(scene.camera)
        row = {'camera': camera, 'objects': {}}
        fit_positions, fit_targets, fit_weights = [], [], []
        group_records = {}
        for obj in objects:
            world, faces = world_geometry(obj)
            pixels, depth = project(world, camera)
            if np.min(depth) <= 0.:
                raise RuntimeError('Arm artwork is not in front of the protected camera')
            base_depth = depth-float(obj['gravity_r12_support_offset_m'])
            record = {'world': world, 'faces': faces, 'pixels': pixels, 'depth': depth,
                      'base_depth': base_depth, 'domain': obj['gravity_art_domain']}
            row['objects'][obj.name] = record
            group_records.setdefault(record['domain'], []).append(record)
            minimum_depth = min(minimum_depth, float(np.min(depth)))
        for domain in ('arm_l', 'arm_r'):
            xy = np.concatenate([r['pixels'] for r in group_records[domain]])
            q = np.concatenate([1./r['depth'] for r in group_records[domain]])
            fit_positions.append(xy)
            fit_targets.append(q)
            fit_weights.append(np.full(len(xy), (.5/len(xy))**.5))
        xy = np.concatenate(fit_positions)
        q = np.concatenate(fit_targets)
        weights = np.concatenate(fit_weights)
        matrix = polynomial(xy)
        coefficients, residuals, rank, singular = np.linalg.lstsq(matrix*weights[:, None], q*weights, rcond=None)
        if rank != 6:
            raise RuntimeError('Common native support is underdetermined')
        hessian = np.array(((2.*coefficients[3], coefficients[4]),
                            (coefficients[4], 2.*coefficients[5])))
        curvature = float(np.linalg.norm(hessian, 2))
        if curvature < 1.e-8:
            raise RuntimeError('Refusing a flat camera card as the shared native support')
        maximum_edge2 = 0.
        for record in row['objects'].values():
            tri = record['pixels'][record['faces']]/COORDINATE_SCALE_PX
            edge2 = np.sum((tri-np.roll(tri, -1, axis=1))**2, axis=2)
            maximum_edge2 = max(maximum_edge2, float(np.max(edge2)))
        # A quadratic's affine triangle interpolation error is bounded by
        # 1/2 ||H|| diameter^2. Independent sheets may have opposite errors.
        interpolation_error = .5*curvature*maximum_edge2
        row.update(coefficients=coefficients, hessian_norm=curvature,
            maximum_projected_edge_px=maximum_edge2**.5*COORDINATE_SCALE_PX,
            reciprocal_depth_interpolation_error_bound=interpolation_error,
            support_fit_weighted_rms_reciprocal_depth=float(np.linalg.norm((matrix @ coefficients-q)*weights)))
        result['frames'][frame] = row
        global_error = max(global_error, interpolation_error)

    depth_floor = minimum_depth-MAXIMUM_VERTEX_DISPLACEMENT_M
    margin = MINIMUM_ORDER_MARGIN_M/(depth_floor*(depth_floor-MINIMUM_ORDER_MARGIN_M))
    step = 2.*global_error+margin
    result['separation'] = {'method': 'one_global_bound_from_all_five_saved_projected_meshes',
        'minimum_order_margin_m': MINIMUM_ORDER_MARGIN_M,
        'minimum_original_camera_depth_m': minimum_depth,
        'conservative_target_depth_floor_m': depth_floor,
        'maximum_triangle_interpolation_error_bound_reciprocal_m': global_error,
        'numerical_margin_reciprocal_m': margin, 'ordered_step_reciprocal_m': step,
        'balanced_rank_center': rank_center,
        'far_ranks': [ranks[o.name] for o in objects if o['gravity_art_domain'] == 'arm_l'],
        'near_ranks': [ranks[o.name] for o in objects if o['gravity_art_domain'] == 'arm_r'],
        'global_depth_push_iterations': 0}
    summaries = []
    for frame, row in result['frames'].items():
        maximum_move, maximum_camera_move = 0., 0.
        group_change = {}
        support_depths = []
        for name, record in row['objects'].items():
            shared_q = polynomial(record['pixels']) @ row['coefficients']
            target_q = shared_q+ranks[name]*step
            if np.min(target_q) <= 0.:
                raise RuntimeError('Computed native support has nonpositive camera depth')
            target_depth = 1./target_q
            target_world = row['camera']['origin']+(record['world']-row['camera']['origin'])*(target_depth/record['depth'])[:, None]
            record.update(target_depth=target_depth, target_world=target_world)
            maximum_move = max(maximum_move, float(np.max(np.linalg.norm(target_world-record['world'], axis=1))))
            maximum_camera_move = max(maximum_camera_move, float(np.max(abs(target_depth-record['depth']))))
            group_change.setdefault(record['domain'], []).append(target_depth-record['depth'])
            support_depths.extend((float(np.min(1./shared_q)), float(np.max(1./shared_q))))
        centroid = .5*sum(float(np.mean(np.concatenate(v))) for v in group_change.values())
        summary = {'frame': frame, 'coefficients_reciprocal_depth': row['coefficients'].tolist(),
            'hessian_norm': row['hessian_norm'],
            'maximum_projected_triangle_edge_px': row['maximum_projected_edge_px'],
            'triangle_interpolation_error_bound_reciprocal_m': row['reciprocal_depth_interpolation_error_bound'],
            'maximum_vertex_displacement_m': maximum_move,
            'maximum_camera_depth_change_m': maximum_camera_move,
            'balanced_group_depth_centroid_change_m': centroid,
            'shared_support_depth_span_m': max(support_depths)-min(support_depths)}
        summaries.append(summary)
        if maximum_move > MAXIMUM_VERTEX_DISPLACEMENT_M:
            raise RuntimeError('Shared support rejected: vertex displacement exceeds 20 mm: '+json.dumps(summary))
        if abs(centroid) > MAXIMUM_DEPTH_CENTROID_CHANGE_M:
            raise RuntimeError('Shared support rejected: balanced depth centroid changes over 1 mm: '+json.dumps(summary))
        if summary['shared_support_depth_span_m'] < .001:
            raise RuntimeError('Shared support rejected: no meaningful nonplanar depth span')
    result['summaries'] = summaries
    return result


def apply(scene, plan, frame):
    scene_frame(frame)
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    inverse_root = rig.matrix_world.inverted()
    inverse = {bone.name: (bone.matrix @ rig.data.bones[bone.name].matrix_local.inverted()).inverted()
               @ inverse_root for bone in rig.pose.bones}
    basis_precision = []
    for name, record in plan['frames'][frame]['objects'].items():
        obj = bpy.data.objects[name]
        groups = {g.index: g.name for g in obj.vertex_groups}
        points = []
        for vertex, target in zip(obj.data.vertices, record['target_world']):
            weighted = [(groups[g.group], g.weight) for g in vertex.groups if groups[g.group] in inverse]
            if len(weighted) != 1 or abs(weighted[0][1]-1.) > 1.e-6:
                raise RuntimeError('Expected frozen rigid single-bone art ownership')
            points.append(inverse[weighted[0][0]] @ Vector(target))
        key = obj.data.shape_keys.key_blocks.get(f'POSE_CUP_R12_LAYERS_F{frame:06d}')
        if key is None:
            raise RuntimeError('Expected exactly the existing five-key native arm correctives')
        values = [v for point in points for v in point]
        key.data.foreach_set('co', values)
        if frame == KEYS[0]:
            keys = obj.data.shape_keys
            basis = keys.key_blocks['Basis']
            if not keys.use_relative or any(k.relative_key != basis for k in keys.key_blocks if k != basis):
                raise RuntimeError('Numerical basis recentering requires the retained relative-key layout')
            # The inherited Basis contains canonical design-pixel coordinates
            # near 600, whereas the keyed positions are metre-scale. Blender's
            # float32 Basis + (pose - Basis) loses up to 42 micrometres here.
            # Recenter only this numerical reference on the first authored
            # native pose. Every absolute pose key remains its computed target.
            # UVs, material, topology, bones and the separation bound do not change.
            previous_scale = max(abs(v) for point in basis.data for v in point.co)
            basis.data.foreach_set('co', values)
            basis_precision.append({'object': name, 'reference_frame': frame,
                'old_basis_maximum_absolute_coordinate': previous_scale,
                'new_basis_maximum_absolute_coordinate': max(abs(v) for v in values)})
            keys.update_tag()
        obj.data.update()
        obj['gravity_r14_support_owner'] = VERSION
        obj['gravity_r14_semantic_rank'] = plan['ranks'][name]
    bpy.context.view_layer.update()
    maximum_projection_error = 0.
    maximum_target_error = 0.
    for name, record in plan['frames'][frame]['objects'].items():
        obj = bpy.data.objects[name]
        if signature(obj) != plan['signatures'][name]:
            raise RuntimeError('Native art topology, UV, material or object transform changed')
        actual, faces = world_geometry(obj)
        pixels, depth = project(actual, plan['frames'][frame]['camera'])
        maximum_projection_error = max(maximum_projection_error, float(np.max(np.linalg.norm(pixels-record['pixels'], axis=1))))
        maximum_target_error = max(maximum_target_error, float(np.max(np.linalg.norm(actual-record['target_world'], axis=1))))
    if maximum_projection_error > .05 or maximum_target_error > 1.e-5:
        raise RuntimeError('Native shared-support application changed projection or missed its computed target: '
            +json.dumps({'frame': frame, 'projection_error_px': maximum_projection_error,
                         'target_error_m': maximum_target_error}))
    return {'frame': frame, 'maximum_projected_vertex_error_px': maximum_projection_error,
            'maximum_native_target_error_m': maximum_target_error,
            'numerical_basis_recentered': basis_precision,
            'topology_uv_material_transform_signatures_equal': True}
