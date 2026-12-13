"""Native CUP grasp family derived from V1 rig, cage, nail and material code.

This isolated module does not edit production modules or camera calibration.
The final meshes have native Armature deformation plus baked pose correctives.
The 58 existing controls supply wrist, individual digit pose, depth and arm IK.
No frame image, raster texture, image generator or local render is used.
"""
from __future__ import annotations

from collections import OrderedDict
import math
import time

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from volumetric import character as native
from volumetric import props
from volumetric.camera import set_camera
from volumetric.cup_stage import cup_state
from volumetric.garment_kinematic import _inverse_skin, _shape
from research.cup_bowl_r10.candidate import apply_geometry, pose_state
from .profile_cage import build_connected_hand
from .depth_model import (VERSION as DEPTH_VERSION, VESSEL_SCALE, vessel_state,
                          attach_head_relief, set_head_relief, actor_local_geometry)
from .underface import attach_lower_return

VERSION = "gravity_v1_cup_relief_contact_family_r10c_2"
PALM_LENGTH = .030
DIGIT_LENGTH_FACTOR = 1.75
DIGIT_PACK = .91
DIGIT_RADII = (.0205, .0210, .0205, .0185)
SURFACE_GAP = .0032
BOWL_METRIC_SCALE = VESSEL_SCALE


def _sample(frame, keys):
    return native._at(frame, keys)[0]


def _late_tilt(frame):
    return vessel_state(frame)['tilt_degrees']


def _candidate_pose_state(frame):
    vessel = vessel_state(frame)
    state = pose_state(frame, tilt_degrees=vessel['tilt_degrees'])
    source = state['source']
    position = Vector(vessel['position'])
    actor_matrix = Matrix.Translation(Vector(source['actor_offset'])) @ Matrix.Rotation(source['actor_yaw'], 4, 'Z')
    actor_position = actor_matrix.inverted() @ position
    state['bowl_position'] = tuple(position)
    state['bowl_position_actor'] = tuple(actor_position)
    state['bowl_metric_scale'] = BOWL_METRIC_SCALE
    state['bowl_camera_depth_offset_m'] = vessel['depth_offset_m']
    state['bowl_quaternion'] = vessel['rotation']
    state['bowl_world_rotation'] = vessel['rotation'].to_matrix()
    state['bowl_actor_rotation'] = actor_matrix.to_3x3().transposed() @ state['bowl_world_rotation']
    state['depth_model_version'] = DEPTH_VERSION
    staging = state['staging']
    staging['bowl_position'] = tuple(position)
    staging['bowl_position_actor'] = tuple(actor_position)
    staging['bowl']['center_world'] = tuple(position)
    staging['bowl']['center_actor'] = tuple(actor_position)
    staging['bowl']['camera_depth'] = vessel['camera_depth']
    staging['bowl']['metric_scale'] = BOWL_METRIC_SCALE
    staging['bowl_euler'] = tuple(vessel['rotation'].to_euler('XYZ'))
    staging['bowl']['rotation_euler_world'] = staging['bowl_euler']
    staging['bowl']['rotation_quaternion_world'] = tuple(vessel['rotation'])
    staging['bowl']['depth_fit_status'] = 'SOURCE_PIXEL_CENTRE_FIXED_ELLIPTIC_SHAPE_CONSTANT_HEAD_RELATIVE_HELD_DEPTH'
    staging['bowl']['depth_rule'] = vessel['depth_rule']
    return state


def _head_tail_matrix(rig, name, start, end, old_preferred=None, new_preferred=None):
    rest = rig.data.bones[name]
    direction = (end-start).normalized()
    old_direction = (rest.tail_local-rest.head_local).normalized()
    if new_preferred is None:
        rotation = old_direction.rotation_difference(direction) @ rest.matrix_local.to_quaternion()
    else:
        old = native._frame_basis(old_direction, old_preferred)
        new = native._frame_basis(direction, new_preferred)
        rotation = (new @ old.transposed()).to_quaternion() @ rest.matrix_local.to_quaternion()
    matrix = rotation.to_matrix().to_4x4()
    matrix.col[1] *= (end-start).length/rest.length
    matrix.translation = start
    return matrix


def _surface_support(state, grasp, actor, bowl):
    """Support full skin sections against the actual shared native solids."""
    rig = actor['rig']
    bg = actor_local_geometry(bowl['body'], rig)
    hg = actor_local_geometry(actor['head'], rig)
    bowl_tree = BVHTree.FromPolygons(bg['points'], bg['faces'])
    head_tree = BVHTree.FromPolygons(hg['points'], hg['faces'])
    camera_actor = rig.matrix_world.inverted() @ Vector(state['source']['camera']['position'])
    forward_actor = rig.matrix_world.to_3x3().transposed() @ Vector(state['source']['camera']['forward'])
    right_actor = rig.matrix_world.to_3x3().transposed() @ Vector(state['source']['camera']['right'])
    up_actor = rig.matrix_world.to_3x3().transposed() @ Vector(state['source']['camera']['up'])
    projection_samples = []
    for point in bg['points']:
        relative = point-camera_actor
        depth = relative.dot(forward_actor)
        projection_samples.append((relative.dot(right_actor)/depth,
                                   relative.dot(up_actor)/depth, depth))
    counters = {'max_ring_correction_m': 0., 'supported_rings': 0,
                'head_avoidance_max_m': 0., 'head_avoidance_sections': 0}
    def sweep(tree, point, frame, radius_x, radius_z, gap):
        dorsal = (camera_actor-point).normalized()
        offsets = [Vector()] + [frame.col[0]*(radius_x*math.cos(i*math.tau/8.))+
                    frame.col[2]*(radius_z*math.sin(i*math.tau/8.)) for i in range(8)]
        move = 0.
        for offset in offsets:
            sample = point+offset
            hit, normal, index, distance = tree.ray_cast(sample+dorsal*1.5, -dorsal, 3.)
            if hit is not None:
                move = max(move, (hit-sample).dot(dorsal)+gap)
        return point+dorsal*max(0., move), max(0., move)
    def support(point, frame, radius_x, radius_z, part):
        point, shift = sweep(bowl_tree, Vector(point), frame, radius_x, radius_z, SURFACE_GAP)
        counters['max_ring_correction_m'] = max(counters['max_ring_correction_m'], shift)
        counters['supported_rings'] += int(shift > 0.)
        point, shift = sweep(head_tree, point, frame, radius_x, radius_z, .0045)
        counters['head_avoidance_max_m'] = max(counters['head_avoidance_max_m'], shift)
        counters['head_avoidance_sections'] += int(shift > 0.)
        if shift > .35:
            raise RuntimeError('Head avoidance exceeds bounded 350mm native reach envelope')
        return point
    def contact_depth(point, radius, blend):
        ray = Vector(point)-camera_actor
        hit, normal, index, distance = bowl_tree.ray_cast(camera_actor, ray.normalized(), 8.)
        if hit is None:
            # The palm and lower phalanges continue the bowl's frontal
            # support plane below its foot. They must not retain unrelated
            # old spherical-cup depths when their rays miss the small prop.
            depth = ray.dot(forward_actor)
            x, y = ray.dot(right_actor)/depth, ray.dot(up_actor)/depth
            ranked = sorted((((sx-x)**2+(sy-y)**2, sd) for sx, sy, sd in projection_samples))
            angular_limit = ranked[0][0]+1.e-6
            front_depth = min(sd for distance, sd in ranked[:12] if distance <= angular_limit)
            target = camera_actor+ray*((front_depth-radius*.80-SURFACE_GAP)/depth)
            return Vector(point).lerp(target, blend)
        target = hit-ray.normalized()*(radius*.80+SURFACE_GAP)
        return Vector(point).lerp(target, blend)
    state['contact_depth'] = contact_depth
    state['bowl_contact_tree_actor'] = bowl_tree
    state['head_contact_tree_actor'] = head_tree
    state['camera_actor'] = camera_actor
    return support, counters


def _over_hand_support(base_support, far_skin, camera_actor):
    """Give the near hand a real contact layer above the far hand.

    At the near-face hold both hands share several projected finger columns.
    Those near digits rest on the far hand, not on the same bowl-wall point.
    Sweep the *whole section* against the evaluated far skin along its
    production construction ray, then pose controls and corrective skin
    together. A fixed palm-dorsal sweep can hit an unrelated forearm during
    reach; geometric camera rays retain the intended shared occlusion.
    """
    tree = BVHTree.FromPolygons(far_skin['points'], far_skin['faces'])
    camera_actor = Vector(camera_actor)
    counters = {'supported_sections': 0, 'maximum_contact_layer_m': 0.}
    def support(point, frame, radius_x, radius_z, part):
        point = base_support(point, frame, radius_x, radius_z, part)
        if part == 'thumb':
            # The resting thumb folds behind its own finger fan. It is
            # not claimed as a bowl-contact pad.
            # Placing it on the same dorsal layer folds it through its own
            # fingers; it receives its separate volar contact below.
            return point
        correction = 0.
        direction = (camera_actor-point).normalized()
        offsets = [Vector()] + [frame.col[0]*(radius_x*math.cos(i*math.tau/8.))+
                    frame.col[2]*(radius_z*math.sin(i*math.tau/8.)) for i in range(8)]
        for offset in offsets:
            sample = point+offset
            ray = sample-camera_actor
            depths = _ray_intervals(tree, camera_actor, ray.normalized())
            if not depths or ray.length > depths[-1]+.0018:
                continue
            correction = max(correction, ray.length-depths[0]+.0018)
        if correction > .22:
            raise RuntimeError(f'Near-hand contact exceeds bounded 220mm finger-arch envelope: {correction:.6f}')
        counters['supported_sections'] += int(correction > 0.)
        counters['maximum_contact_layer_m'] = max(counters['maximum_contact_layer_m'], correction)
        return point+direction*max(0., correction)
    return support, counters


def _design(actor, frame, state):
    stage = state['source']
    targets = native._targets(frame, 'cup')
    old_bones, old_markers, _ = native._skeleton(targets)
    old_hands = {}
    for side in ('l', 'r'):
        basis, specs = native._hand_bones(old_bones, old_markers, side,
            targets['hand_curl'], 'cup', targets['hand_grips'][side])
        old_hands[side] = (basis, specs)
    grasp = stage['bowl']['grasp_weight']
    support, counters = _surface_support(state, grasp, actor, state['bowl'])
    rotation = Quaternion().slerp(state['delta_actor_rotation'].to_quaternion(), native._ease(grasp)).to_matrix()
    centre = Vector(stage['bowl_position_actor'])
    new_centre = Vector(state['bowl_position_actor'])
    delta = Matrix.Translation(new_centre) @ rotation.to_4x4() @ Matrix.Translation(-centre)
    actor_rotation = Matrix.Rotation(stage['actor_yaw'], 3, 'Z')
    image_right = actor_rotation.transposed() @ Vector(stage['camera']['right'])
    body_view_yaw = stage['actor_yaw']+math.atan2(stage['camera']['forward'][0], stage['camera']['forward'][1])
    side_view = max(0., min(1., body_view_yaw/.65))
    fingers = {}
    hands = {}
    markers = {name: point.copy() for name, point in old_markers.items()}
    altered = OrderedDict()
    arm_errors = {}
    far_skin = None
    over_hand_counters = None
    for side in ('l', 'r'):
        suffix = side.upper()
        old_basis, old_specs = old_hands[side]
        basis = rotation @ old_basis
        hand_support = support
        if side == 'r' and far_skin is not None:
            hand_support, over_hand_counters = _over_hand_support(support, far_skin, state['camera_actor'])
        root_center = sum((Vector(spec[1][0]) for spec in old_specs[:4]), Vector())/4.
        old_tips = sum((Vector(spec[1][-1]) for spec in old_specs[:4]), Vector())/4.
        anchor = old_tips-centre
        radial = Vector((anchor.x, anchor.y, 0.)).normalized()
        wall, _ = props._outer_at(max(-.1315, min(.1375, anchor.z+.003)), math.atan2(anchor.y, anchor.x))
        radial_rebase = radial*((BOWL_METRIC_SCALE[0]-1.)*math.hypot(wall.x, wall.y))*native._ease(grasp)
        lift = (-.020+.012*side_view if side == 'l' else .010+.023*(1.-side_view))
        lift *= native._ease(grasp)
        lateral = -.024 if side == 'r' else .058*max(0., body_view_yaw)
        shift = image_right*lateral*native._ease(grasp)
        new_specs = []
        for slot in range(4):
            # The source's far and near hands have mirrored digit-length
            # order. V1 used the same short-to-long ordering on both palms.
            template = 3-slot if side == 'l' else slot
            template_points = [Vector(p) for p in old_specs[template][1]]
            original_root = Vector(old_specs[slot][1][0])
            offset = original_root-template_points[0]
            points = [p+offset for p in template_points]
            tip = points[-1].copy()
            points = [tip+(point-tip)*DIGIT_LENGTH_FACTOR for point in points]
            for point in points:
                pack = .92 if side == 'l' else DIGIT_PACK
                point += old_basis.col[0]*((point-root_center).dot(old_basis.col[0])*(pack-1.))
                point.z += lift
                point += radial_rebase
            points = [delta @ point+shift for point in points]
            radius = DIGIT_RADII[template]
            points = [state['contact_depth'](point, radius*(.1 if i == 3 else 1.), native._ease(grasp))
                      for i, point in enumerate(points)]
            # Real phalanx controls use the same section support as the
            # visible pose-corrected skin, so the rig is not a dormant prop.
            supported = []
            for i, point in enumerate(points):
                before, after = points[max(0, i-1)], points[min(3, i+1)]
                local_frame = native._frame_basis(after-before, basis.col[0])
                section = .10 if i == 3 else .90
                supported.append(hand_support(point, local_frame, radius*section, radius*section*.50, f'finger{slot+1}'))
            names = [f'finger{slot+1}.{j}.{suffix}' for j in (1, 2, 3)]
            new_specs.append((names, supported, radius))
        roots = [points[0] for _, points, _ in new_specs]
        wrist = sum(roots, Vector())/4.-basis.col[1]*PALM_LENGTH
        shoulder = old_markers['shoulder_'+side]
        # Source forearms enter from below rather than folding horizontally
        # beside the bowl. Keep fixed lengths and use a stable low pole.
        pole = shoulder+Vector((0., 0., -1.0))+image_right*(-.50 if side == 'l' else .50)
        elbow, solved, error = native._solve_two(shoulder, wrist, native._ARM_UPPER, native._ARM_FORE, pole)
        arm_errors[side] = error
        if error > 1.e-4:
            raise RuntimeError(f'Grasp wrist exceeds native arm reach F{frame} {side}: {error:.6f}')
        wrist = solved
        # Source thumbnails are occluded in the two-hand front cradle.
        # Fold the thumb across its own volar palm, retaining all three V1
        # bone lengths. The rejected underside-reaching route threaded the
        # near web through the far palm and is not part of this family.
        # These thumbs are a resting pose, not claimed bowl contact pads.
        sign = -1. if side == 'l' else 1.
        old_wrist = old_markers['wrist_'+side]
        blend = native._ease(grasp)
        old_thumb = [old_basis.transposed() @ (Vector(point)-old_wrist) for point in old_specs[4][1]]
        base = old_thumb[0].lerp(Vector((sign*.065, .010, .025)), blend)
        thumb = [wrist+basis @ base]
        fold_directions = (Vector((-sign*.92, .20, .34)),
                           Vector((-sign*.90, -.25, -.10)),
                           Vector((sign*.35, -.90, .12)))
        for i, length in enumerate((.073, .055, .038)):
            old_direction = (old_thumb[i+1]-old_thumb[i]).normalized()
            direction = old_direction.lerp(fold_directions[i].normalized(), blend).normalized()
            thumb.append(thumb[-1]+basis @ direction*length)
        thumb = [hand_support(point, basis, .0 if i == 3 else .020,
                         .0 if i == 3 else .0105, 'thumb') for i, point in enumerate(thumb)]
        new_specs.append(([f'thumb.{j}.{suffix}' for j in (1, 2, 3)], thumb, .019))
        altered['upper_arm.'+suffix] = (shoulder, elbow, 'clavicle.'+suffix)
        altered['forearm.'+suffix] = (elbow, wrist, 'upper_arm.'+suffix)
        altered['forearm_twist_mid.'+suffix] = (elbow, wrist, 'forearm.'+suffix)
        altered['forearm_twist_end.'+suffix] = (elbow, wrist, 'forearm_twist_mid.'+suffix)
        altered['hand.'+suffix] = (wrist, wrist+basis.col[1]*PALM_LENGTH, 'forearm.'+suffix)
        for names, points, _ in new_specs:
            for j, (name, start, end) in enumerate(zip(names, points, points[1:])):
                altered[name] = (start, end, 'hand.'+suffix if j == 0 else names[j-1])
        hands[side] = {'basis': basis, 'wrist': wrist, 'elbow': elbow, 'shoulder': shoulder,
                       'specs': new_specs, 'support': hand_support, 'far_skin': far_skin,
                       'camera_actor': state['camera_actor'],
                       'bowl_tree': state['bowl_contact_tree_actor'],
                       'head_tree': state['head_contact_tree_actor']}
        markers['wrist_'+side] = wrist
        markers['elbow_'+side] = elbow
        markers['palm_'+side] = wrist+basis.col[1]*(PALM_LENGTH*.62)
        for slot, (_, points, _) in enumerate(new_specs[:4], 1):
            markers[f'finger{slot}_tip_{side}'] = points[-1]
        markers['thumb_tip_'+side] = thumb[-1]
        if side == 'l':
            far_skin = _desired_skin(actor, side, {'hands': hands, 'support': support})
    return {'hands': hands, 'bones': altered, 'markers': markers,
            'support': support, 'support_metrics': counters, 'arm_reach': arm_errors,
            'over_hand_contact': over_hand_counters}


def _apply_pose(actor, bowl, frame, keyframe=True):
    state = _candidate_pose_state(frame)
    stage, rig = state['source'], actor['rig']
    rig.location = stage['actor_offset']
    rig.rotation_mode = 'XYZ'
    rig.rotation_euler = (0., 0., stage['actor_yaw'])
    if keyframe:
        for path in ('location', 'rotation_euler', 'rotation_quaternion', 'scale'):
            rig.keyframe_insert(data_path=path, frame=frame)
    native.set_pose(actor, frame, 'cup', keyframe=False)
    bowl['root'].scale = BOWL_METRIC_SCALE
    props.set_bowl_pose(bowl['root'], state['bowl_position'], state['bowl_quaternion'])
    set_head_relief(actor['cup_head_relief'], bpy.context.scene.camera, frame, keyframe=keyframe)
    state['bowl'] = bowl
    design = _design(actor, frame, state)
    matrices = OrderedDict((bone.name, bone.matrix.copy()) for bone in rig.pose.bones)
    for name, (start, end, parent) in design['bones'].items():
        side = 'l' if name.endswith('.L') else 'r'
        new_pref = design['hands'][side]['basis'].col[0]
        old_pref = actor['hand_rest_bases'][side].col[0]
        matrix = _head_tail_matrix(rig, name, start, end, old_pref, new_pref)
        if name.startswith('forearm_twist_'):
            unturned = matrices['forearm.'+side.upper()].to_quaternion()
            amount = .5 if '_mid.' in name else 1.
            rot = unturned.slerp(matrix.to_quaternion(), amount)
            matrix = rot.to_matrix().to_4x4()
            matrix.translation = start
        matrices[name] = matrix
    for name, matrix in matrices.items():
        rest = rig.data.bones[name]
        parent = rest.parent
        kw = {'parent_matrix': matrices[parent.name], 'parent_matrix_local': parent.matrix_local} if parent else {}
        bone = rig.pose.bones[name]
        bone.matrix_basis = rest.convert_local_to_pose(matrix, rest.matrix_local, invert=True, **kw)
        if keyframe:
            for path in ('location', 'rotation_quaternion', 'scale'):
                bone.keyframe_insert(data_path=path, frame=frame, group=name)
    bowl['root'].scale = BOWL_METRIC_SCALE
    props.set_bowl_pose(bowl['root'], state['bowl_position'], state['bowl_quaternion'])
    if keyframe:
        for path in ('location', 'rotation_quaternion', 'scale'):
            bowl['root'].keyframe_insert(data_path=path, frame=frame)
    bpy.context.view_layer.update()
    maximum = max((rig.pose.bones[name].head-start).length for name, (start, end, _) in design['bones'].items())
    tail_maximum = max((rig.pose.bones[name].tail-end).length for name, (start, end, _) in design['bones'].items()
                       if not name.startswith('forearm_twist_'))
    if max(maximum, tail_maximum) > 1.e-4:
        raise RuntimeError(f'Grasp bone pose mismatch F{frame}: {maximum}, {tail_maximum}')
    actor['landmarks'] = {name: tuple(point) for name, point in design['markers'].items()}
    actor['landmarks_world'] = {name: tuple(rig.matrix_world @ point) for name, point in design['markers'].items()}
    staging = state['staging']
    staging['version'] = stage['version']+'/'+VERSION
    staging['grips']['contact_status'] = 'NATIVE_RELIEF_GRASP_CANDIDATE_ACTUAL_SURFACE_GATES_OPEN'
    staging['grips']['pose_origin'] = 'current corrected rig controls; source wrist annotations retained separately'
    inverse_bowl = bowl['root'].matrix_world.inverted()
    for side, role in (('l', 'far'), ('r', 'near')):
        hand, grip = design['hands'][side], staging['grips'][role]
        staging['wrists_local'][side] = tuple(hand['wrist'])
        staging['wrists_world'][side] = tuple(rig.matrix_world @ hand['wrist'])
        for kind in ('wrist', 'palm'):
            point = design['markers'][kind+'_'+side]
            world = rig.matrix_world @ point
            grip[kind+'_actor'] = tuple(point)
            grip[kind+'_world'] = tuple(world)
            grip[kind+'_bowl_local'] = tuple(inverse_bowl @ world)
        dorsal = -hand['basis'].col[2]
        grip['dorsal_normal_actor'] = tuple(dorsal)
        grip['dorsal_normal_world'] = tuple(rig.matrix_world.to_3x3() @ dorsal)
        nearest, normal, index, distance = hand['bowl_tree'].find_nearest(design['markers']['palm_'+side])
        grip['contact_normal_actor'] = tuple(normal)
        grip['contact_normal_world'] = tuple(rig.matrix_world.to_3x3() @ normal)
        grip['contact_normal_status'] = 'nearest real bowl surface normal; not a claim that palm touches it'
        grip['thumb_contact_status'] = 'resting volar fold; no prop contact claim'
    actor['cup_staging'] = state['staging']
    if actor.get('garment_kinematic'):
        from volumetric.garment_kinematic import update_pose
        update_pose(actor, frame, 'cup', keyframe=keyframe)
    state['design'] = design
    state['pose_errors'] = {'bone_head_max_m': maximum, 'bone_tail_max_m': tail_maximum,
                            'arm_reach_m': design['arm_reach']}
    return state


def _delete(obj):
    mesh = obj.data if obj.type == 'MESH' else None
    bpy.data.objects.remove(obj, do_unlink=True)
    if mesh is not None and mesh.users == 0:
        bpy.data.meshes.remove(mesh)


def _ray_intervals(tree, origin, direction, maximum=8.):
    """Native surface hits, in order; no image, z-buffer or pixel mask."""
    cursor = Vector(origin)
    travelled = 0.
    distances = []
    for _ in range(20):
        hit, normal, index, distance = tree.ray_cast(cursor, direction, maximum-travelled)
        if hit is None:
            break
        value = travelled+distance
        distances.append(value)
        cursor = hit+direction*2.e-5
        travelled = value+2.e-5
        if travelled >= maximum:
            break
    return distances


def _contact_layers(geometry, hand):
    """Small post-subdivision solid corrections preserve projected art.

    Ring constraints establish the pose. Catmull-Clark can still bow a web
    or a thumb through a neighboring solid. A native depth sweep translates
    the complete local thickness along each geometric camera ray, using
    both front and back intersections. It never clamps only a distal-pad
    centroid or collapses the two sides onto the obstacle's surface.
    """
    points, faces, weights = geometry['points'], geometry['faces'], geometry['weights']
    camera = hand['camera_actor']
    hand_weight = [sum(v for k, v in w.items() if k.startswith(('hand.', 'finger', 'thumb.')))
                   for w in weights]
    thumb_weight = [sum(v for k, v in w.items() if k.startswith('thumb.')) for w in weights]
    finger_weight = [sum(v for k, v in w.items() if k.startswith('finger')) for w in weights]
    def subset(weight, threshold=.55):
        return [face for face in faces if all(weight[i] > threshold for i in face)]
    hand_faces, thumb_faces, finger_faces = subset(hand_weight), subset(thumb_weight), subset(finger_weight)
    receipt = {'thumb_behind_fan_max_m': 0., 'head_front_max_m': 0.,
               'bowl_front_max_m': 0., 'far_hand_front_max_m': 0., 'moved_vertices': 0,
               'known_surface_endpoint_fallbacks': 0}
    def layer(obstacle, own_faces, selection, *, behind=False, gap=.0035, label, bound=.16,
              preserve_disjoint=False):
        own = BVHTree.FromPolygons(points, own_faces)
        changes = {}
        for i, point in enumerate(points):
            if selection[i] < .15:
                continue
            ray = point-camera
            depth = ray.length
            direction = ray/depth
            hits = _ray_intervals(obstacle, camera, direction)
            if not hits:
                continue
            own_hits = _ray_intervals(own, camera, direction)
            if not own_hits:
                receipt['known_surface_endpoint_fallbacks'] += 1
            # This sample IS a vertex of the owned surface. A ray exactly
            # through a mesh vertex/edge may miss all adjacent triangles
            # numerically. Retain this known endpoint rather than leaving
            # one uncorrected spike inside an otherwise separated solid.
            own_hits = sorted(own_hits+[depth])
            # During reach a resting thumb can already be safely behind
            # the other forearm on the same ray. Do not drag a separated
            # solid through that arm to impose a front-cradle draw order.
            # Actual intersecting intervals still receive the shared
            # surface constraint below; measured collisions stay visible.
            if preserve_disjoint and own_hits[0] >= hits[-1]+gap:
                continue
            shift = (max(0., hits[-1]+gap-own_hits[0]) if behind else
                     min(0., hits[0]-gap-own_hits[-1]))
            weight = native._ease(min(1., max(0., (selection[i]-.05)/.40)))
            shift *= weight
            if abs(shift) > bound:
                raise RuntimeError(f'Native contact corrective {label} exceeds {bound:.3f}m: {shift:.6f}; '
                                   f'vertex={i}, weights={weights[i]}, obstacle_depths={hits}, own_depths={own_hits}')
            if abs(shift) > 1.e-7:
                changes[i] = point+direction*shift
                receipt[label] = max(receipt[label], abs(shift))
        for i, point in changes.items():
            points[i] = point
        receipt['moved_vertices'] += len(changes)
    # Two coupled sweeps resolve the small residual introduced when a
    # later surface constraint changes a web already checked above.
    for iteration in range(2):
        finger_tree = BVHTree.FromPolygons(points, finger_faces)
        layer(finger_tree, thumb_faces, thumb_weight, behind=True,
              label='thumb_behind_fan_max_m', bound=.14)
        layer(hand['bowl_tree'], hand_faces, hand_weight,
              label='bowl_front_max_m', bound=.10)
        layer(hand['head_tree'], hand_faces, hand_weight,
              label='head_front_max_m', bound=.18)
        if hand['far_skin'] is not None:
            far = hand['far_skin']
            far_tree = BVHTree.FromPolygons(far['points'], far['faces'])
            # Conservative cage margin: sparse wrist/web faces span a
            # curved obstacle between ray samples. The receipt measures
            # the resulting real gap rather than claiming this parameter
            # is the final anatomical contact distance.
            layer(far_tree, hand_faces, hand_weight, gap=.016,
                  label='far_hand_front_max_m', bound=.20, preserve_disjoint=True)
    geometry['contact_layer_receipt'] = receipt
    return geometry


def _desired_skin(actor, side, design):
    hand = design['hands'][side]
    suffix = side.upper()
    rig, collection = actor['rig'], actor['collection']
    arm = native._chain_loft('GraspTemporaryArm.'+suffix,
        [hand['shoulder'], hand['elbow'], hand['wrist']],
        ['upper_arm.'+suffix, 'forearm.'+suffix],
        [(.112, .115), (.080, .085), (.048, .023)],
        actor['materials']['skin'], rig, collection, sides=20)
    cage = build_connected_hand(arm, rig, collection, actor['materials']['skin'], suffix,
        hand['wrist'], hand['elbow'], hand['basis'], hand['specs'],
        palm_length=PALM_LENGTH, surface_support=hand.get('support', design['support']))
    cage.modifiers.get('GravityArmature').show_viewport = False
    cage.modifiers.get('GravityArmature').show_render = False
    cage.modifiers.get('Anatomical cage subdivision').levels = 2
    cage.modifiers.get('Anatomical cage subdivision').render_levels = 2
    bpy.context.view_layer.update()
    evaluated = cage.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    points = [vertex.co.copy() for vertex in mesh.vertices]
    faces = [tuple(polygon.vertices) for polygon in mesh.polygons]
    group_names = {group.index: group.name for group in cage.vertex_groups}
    all_weights = [{group_names[g.group]: g.weight for g in v.groups if g.weight > 1.e-8}
                  for v in mesh.vertices]
    weights = [{name: value for name, value in wm.items() if name in rig.data.bones} for wm in all_weights]
    for wm in weights:
        total = sum(wm.values())
        for name in wm:
            wm[name] /= total
    evaluated.to_mesh_clear()
    _delete(cage)
    geometry = {'points': points, 'faces': faces, 'weights': weights, 'all_weights': all_weights}
    return _contact_layers(geometry, hand)


def _mesh_object(actor, name, geometry, material, kind):
    points, minimum = _inverse_skin(actor['rig'], geometry['points'], geometry['weights'])
    obj = native._mesh(name, points, geometry['faces'], geometry['weights'], material,
                       actor['rig'], actor['collection'], kind)
    obj.modifiers.get('GravityArmature').use_deform_preserve_volume = False
    # Retain semantic surface patches for actual evaluated collision checks.
    for i, weights in enumerate(geometry.get('all_weights', geometry['weights'])):
        for name, value in weights.items():
            if name in actor['rig'].data.bones:
                continue
            group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            group.add([i], value, 'REPLACE')
    obj['gravity_grasp_family'] = VERSION
    obj['gravity_no_outline'] = True
    obj['gravity_reference_image_inputs'] = 0
    obj.shape_key_add(name='Basis', from_mix=False)
    return obj, minimum


def _desired_nails(actor, side, design, skin):
    suffix = side.upper()
    hand = design['hands'][side]
    nails = native._nails(suffix, hand['basis'], hand['specs'], actor['materials'],
                          actor['rig'], actor['collection'])
    tree = BVHTree.FromPolygons(skin['points'], skin['faces'])
    result = []
    for obj in nails:
        names = {group.index: group.name for group in obj.vertex_groups}
        points = []
        for vertex in obj.data.vertices:
            nearest, normal, _, distance = tree.find_nearest(vertex.co)
            points.append(nearest+normal*.0009)
        weights = [{names[g.group]: g.weight for g in v.groups} for v in obj.data.vertices]
        result.append({'points': points, 'faces': [tuple(p.vertices) for p in obj.data.polygons], 'weights': weights})
        _delete(obj)
    return result


def _hide_old_hands(actor):
    old = [obj for obj in actor['objects'] if obj.name.startswith(('GravityArmHand.', 'GravityNail'))]
    for obj in old:
        original = obj.name
        obj.name = original+'_V1_RETAINED_SUPPORT'
        obj.hide_render = True
        obj['gravity_replaced_by_grasp'] = VERSION
    actor['objects'] = [obj for obj in actor['objects'] if obj not in old]
    actor['outline_objects'] = [obj for obj in actor['outline_objects'] if obj not in old]
    for obj in bpy.data.objects:
        if obj.get('gravity_outline_source') in ('GravityArmHand.L', 'GravityArmHand.R'):
            obj.hide_render = True
    actor['mesh_topology'] = {obj.name: (len(obj.data.vertices), len(obj.data.polygons)) for obj in actor['objects']}
    return old


def _contours(actor, objects, frame, keyframe):
    state = actor.get('native_contours')
    if state is None:
        return None
    hands = [obj for obj in objects if obj.name in ('GravityArmHand.L', 'GravityArmHand.R')]
    collection = state['collection']
    for obj in list(collection.objects):
        if obj not in hands:
            collection.objects.unlink(obj)
    for obj in hands:
        if obj.name not in collection.objects:
            collection.objects.link(obj)
    state['subjects'] = hands
    from volumetric.contours import set_frame
    receipt = set_frame(state, frame, keyframe=False)
    value = max(1.1, min(3., receipt['applied_width_px']*.50))
    state['line_style'].thickness = value
    if keyframe:
        state['line_style'].keyframe_insert(data_path='thickness', frame=frame)
    return value


def bake_grasp_family(scene, camera, actor, bowl, frames=None, frame_callback=None,
                      post_pose_callback=None):
    """Bake one isolated CUP family onto the real existing scene/rig.

    Callback sets normal scene state for a source frame before the candidate
    takes ownership of hands/arms/bowl. It must not render. Native scene,
    source camera, room, face and unaffected V1 meshes remain caller-owned.
    Build face and outlines before this call. Optional post_pose_callback
    receives (frame, actor, bowl) after the corrected controls/skin exist;
    it may key dependent FX but must not reset actor or prop pose.
    All 41 source frames are the default; callers may deliberately select
    risk keys and must label that narrower scope in their render receipt.
    """
    frames = sorted(set(range(7954, 7995) if frames is None else frames))
    if not frames or any(f != int(f) or not 7954 <= f <= 7994 for f in frames):
        raise ValueError('CUP family accepts source integer frames 7954--7994')
    started = time.monotonic()
    # Individual digit proportions use their own native Y scales. Disable
    # inherited nonuniform scale in these chains so child rotations do not
    # require an unrepresentable shear in ordinary pose-channel keyframes.
    for bone in actor['rig'].data.bones:
        if bone.name.startswith(('hand.', 'finger', 'thumb.')):
            bone.inherit_scale = 'NONE'
    if not bowl['root'].get('gravity_bowl_r10_candidate'):
        apply_geometry(bowl, widen_foot=False)
    if not bowl['root'].get('gravity_lower_return'):
        attach_lower_return(bowl)
    retained = _hide_old_hands(actor)
    if not actor.get('cup_head_relief'):
        attach_head_relief(scene, actor)
    state = {'objects': [], 'skin': {}, 'nails': {}, 'weights': {}, 'frames': [],
             'staging_by_frame': {}, 'receipt': {}}
    minimum = 1.
    for frame in frames:
        print('GRASP_NATIVE_BAKE', frame, flush=True)
        scene.frame_set(frame)
        if frame_callback is not None:
            frame_callback(frame)
        else:
            set_camera(camera, frame, 'cup')
        pose = _apply_pose(actor, bowl, frame, keyframe=True)
        layers = {}
        for side in ('l', 'r'):
            skin = _desired_skin(actor, side, pose['design'])
            layers[side] = skin['contact_layer_receipt']
            nails = _desired_nails(actor, side, pose['design'], skin)
            if side not in state['skin']:
                obj, determinant = _mesh_object(actor, 'GravityArmHand.'+side.upper(), skin,
                    actor['materials']['skin'], 'connected_arm_palm_webbing_five_digits')
                state['skin'][side] = obj
                state['objects'].append(obj)
                state['weights'][obj.name] = skin['weights']
                state['nails'][side] = []
                for index, geometry in enumerate(nails, 1):
                    nail, d = _mesh_object(actor, f'GravityNail{index}.{side.upper()}', geometry,
                        native._nail_ink(actor['materials']), 'dorsal_nail_surface_ribbon')
                    state['nails'][side].append(nail)
                    state['objects'].append(nail)
                    state['weights'][nail.name] = geometry['weights']
                    determinant = min(determinant, d)
                actor['objects'].extend([obj, *state['nails'][side]])
                actor['mesh_topology'] = {o.name: (len(o.data.vertices), len(o.data.polygons)) for o in actor['objects']}
                minimum = min(minimum, determinant)
            pairs = [(state['skin'][side], skin), *zip(state['nails'][side], nails)]
            for obj, geometry in pairs:
                if len(obj.data.vertices) != len(geometry['points']) or len(obj.data.polygons) != len(geometry['faces']):
                    raise RuntimeError('Grasp family changed native mesh topology')
                points, determinant = _inverse_skin(actor['rig'], geometry['points'], state['weights'][obj.name])
                minimum = min(minimum, determinant)
                _shape(obj, points, frame, 'cup', True)
        bpy.context.view_layer.update()
        width = _contours(actor, state['objects'], frame, True)
        state['staging_by_frame'][frame] = actor['cup_staging']
        if post_pose_callback is not None:
            post_pose_callback(frame, actor, bowl)
        state['frames'].append({'frame': frame, 'tilt_degrees': pose['tilt_degrees'],
            'bowl_camera_depth_offset_m': pose['bowl_camera_depth_offset_m'],
            'phase': ('wall_presented' if frame == 7954 else 'reach_over_rim' if frame <= 7964 else 'front_hold'),
            'pose_errors': pose['pose_errors'], 'surface_support': pose['design']['support_metrics'],
            'over_hand_contact': pose['design']['over_hand_contact'],
            'post_subdivision_contact_layers': layers,
            'line_width_px': width})
        for path in ('location', 'rotation_euler'):
            camera.keyframe_insert(data_path=path, frame=frame)
        for path in ('lens', 'shift_x', 'shift_y'):
            camera.data.keyframe_insert(data_path=path, frame=frame)
    for obj in (actor['rig'], bowl['root'], camera):
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for point in curve.keyframe_points:
                    point.interpolation = 'LINEAR'
    state['receipt'] = {'version': VERSION, 'authored_source_frames': frames,
        'native_objects': len(state['objects']),
        'vertices': sum(len(obj.data.vertices) for obj in state['objects']),
        'faces': sum(len(obj.data.polygons) for obj in state['objects']),
        'skin_vertices_per_hand': {side: len(obj.data.vertices) for side, obj in state['skin'].items()},
        'retained_v1_support_objects': [obj.name for obj in retained],
        'minimum_inverse_skin_determinant': minimum, 'build_bake_seconds': time.monotonic()-started,
        'camera_changed': False, 'actor_root_changed': False, 'source_image_inputs': 0,
        'bowl_metric_scale': BOWL_METRIC_SCALE,
        'depth_model': DEPTH_VERSION,
        'head_relief_objects': [{'name': q['object'].name, 'neck_join': q['neck_join']}
                                for q in actor['cup_head_relief']['objects']],
        'bowl_projection_centre_preserved': True,
        'pose_frames': state['frames'], 'status': 'CANDIDATE_REQUIRES_NATIVE_SURFACE_AND_GITHUB_IMAGE_GATES'}
    actor['cup_grasp_family'] = state
    return state
