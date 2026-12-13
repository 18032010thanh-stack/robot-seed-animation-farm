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

VERSION = "gravity_v1_cup_intrinsic_grasp_r10c_1"
PALM_LENGTH = .065
DIGIT_LENGTH_FACTOR = 1.63
DIGIT_PACK = .91
DIGIT_RADII = (.0205, .0210, .0205, .0185)
SURFACE_GAP = .0032
BOWL_METRIC_SCALE = (.85, .85, .96)


def _sample(frame, keys):
    return native._at(frame, keys)[0]


def _late_tilt(frame):
    # The rejected R10 probe applied 18 degrees at all keys. Here the bowl
    # stays upright through the near-face hold; only the later front hold
    # is a separately measured orientation candidate. No early foot claim.
    return _sample(frame, ((7954, 0.), (7969, 0.), (7974, 10.),
                           (7984, 18.), (7994, 18.)))


def _candidate_pose_state(frame):
    state = pose_state(frame, tilt_degrees=_late_tilt(frame))
    source = state['source']
    camera = Vector(source['camera']['position'])
    old_world = Vector(source['bowl_position'])
    old_depth = source['bowl']['camera_depth']
    depth_offset = _sample(frame, ((7954, -.25), (7959, -.23), (7964, -.20),
                                  (7969, -.14), (7974, -.06), (7984, 0.), (7994, 0.)))
    position = camera+(old_world-camera)*((old_depth+depth_offset)/old_depth)
    actor_matrix = Matrix.Translation(Vector(source['actor_offset'])) @ Matrix.Rotation(source['actor_yaw'], 4, 'Z')
    actor_position = actor_matrix.inverted() @ position
    state['bowl_position'] = tuple(position)
    state['bowl_position_actor'] = tuple(actor_position)
    state['bowl_metric_scale'] = BOWL_METRIC_SCALE
    state['bowl_camera_depth_offset_m'] = depth_offset
    staging = state['staging']
    staging['bowl_position'] = tuple(position)
    staging['bowl_position_actor'] = tuple(actor_position)
    staging['bowl']['center_world'] = tuple(position)
    staging['bowl']['center_actor'] = tuple(actor_position)
    staging['bowl']['camera_depth'] = old_depth+depth_offset
    staging['bowl']['metric_scale'] = BOWL_METRIC_SCALE
    staging['bowl']['depth_fit_status'] = 'SOURCE_CENTRE_PRESERVED_CAMERA_FIXED_INTRINSIC_GRASP_CLEARANCE_CANDIDATE'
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


def _surface_support(state, grasp):
    centre = Vector(state['bowl_position_actor'])
    rotation = state['delta_actor_rotation']
    inverse = rotation.transposed()
    blend = native._ease(grasp)
    counters = {'max_ring_correction_m': 0., 'supported_rings': 0}
    def support(point, frame, radius_x, radius_z, part):
        local = inverse @ (Vector(point)-centre)
        z = local.z/BOWL_METRIC_SCALE[2] + .003
        if blend < 1.e-6 or not -.1315 <= z <= .1375:
            return Vector(point)
        radial = Vector((local.x, local.y, 0.))
        if radial.length < 1.e-8:
            return Vector(point)
        outward = radial.normalized()
        wall, normal = props._outer_at(z, math.atan2(local.y, local.x))
        normal_actor = rotation @ normal
        radial_actor = rotation @ outward
        # The full section's projected radius, not a distal-pad centroid,
        # stays outside the actual radial wall envelope. Baked subdivision
        # then supplies the smooth source-facing skin.
        thickness = math.sqrt((radius_x*frame.col[0].dot(radial_actor))**2 +
                              (radius_z*frame.col[2].dot(radial_actor))**2)
        needed = math.hypot(wall.x, wall.y)*BOWL_METRIC_SCALE[0]+thickness+SURFACE_GAP
        correction = max(0., needed-radial.length)*blend
        counters['max_ring_correction_m'] = max(counters['max_ring_correction_m'], correction)
        counters['supported_rings'] += int(correction > 0.)
        return Vector(point)+radial_actor*correction
    return support, counters


def _over_hand_support(base_support, far_skin, dorsal):
    """Give the near hand a real contact layer above the far hand.

    At the near-face hold both hands share several projected finger columns.
    Those near digits rest on the far hand, not on the same bowl-wall point.
    Sweep the *whole section* against the evaluated far skin along the
    authored dorsal direction, then pose its controls and corrective skin
    together. This is a local solid-contact operation, not a draw-order hack.
    """
    tree = BVHTree.FromPolygons(far_skin['points'], far_skin['faces'])
    direction = Vector(dorsal).normalized()
    counters = {'supported_sections': 0, 'maximum_contact_layer_m': 0.}
    def support(point, frame, radius_x, radius_z, part):
        point = base_support(point, frame, radius_x, radius_z, part)
        if part == 'thumb':
            # The opposed thumb closes on the bowl behind the finger fan.
            # Placing it on the same dorsal layer folds it through its own
            # fingers; it receives its separate volar contact below.
            return point
        correction = 0.
        offsets = [Vector()] + [frame.col[0]*(radius_x*math.cos(i*math.tau/8.))+
                    frame.col[2]*(radius_z*math.sin(i*math.tau/8.)) for i in range(8)]
        for offset in offsets:
            sample = point+offset
            hit, normal, index, distance = tree.ray_cast(sample+direction*1.5, -direction, 3.)
            if hit is not None:
                correction = max(correction, (hit-sample).dot(direction)+.0018)
        if correction > .10:
            raise RuntimeError(f'Near-hand contact exceeds bounded 100mm support envelope: {correction:.6f}')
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
    support, counters = _surface_support(state, grasp)
    rotation = Quaternion().slerp(state['delta_actor_rotation'].to_quaternion(), native._ease(grasp)).to_matrix()
    centre = Vector(stage['bowl_position_actor'])
    new_centre = Vector(state['bowl_position_actor'])
    delta = Matrix.Translation(new_centre) @ rotation.to_4x4() @ Matrix.Translation(-centre)
    actor_rotation = Matrix.Rotation(stage['actor_yaw'], 3, 'Z')
    image_right = actor_rotation.transposed() @ Vector(stage['camera']['right'])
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
            hand_support, over_hand_counters = _over_hand_support(support, far_skin, -basis.col[2])
        root_center = sum((Vector(spec[1][0]) for spec in old_specs[:4]), Vector())/4.
        old_tips = sum((Vector(spec[1][-1]) for spec in old_specs[:4]), Vector())/4.
        anchor = old_tips-centre
        radial = Vector((anchor.x, anchor.y, 0.)).normalized()
        wall, _ = props._outer_at(max(-.1315, min(.1375, anchor.z+.003)), math.atan2(anchor.y, anchor.x))
        radial_rebase = radial*((BOWL_METRIC_SCALE[0]-1.)*math.hypot(wall.x, wall.y))*native._ease(grasp)
        lift = _sample(frame, ((7954, 0.), (7959, .015), (7964, .025),
                              (7969, .025), (7974, .015), (7984, 0.), (7994, 0.)))
        if side == 'l':
            lift -= _sample(frame, ((7954, 0.), (7959, .008), (7964, .025),
                                   (7969, .025), (7974, .015), (7984, .020), (7994, .020)))
        else:
            lift += _sample(frame, ((7954, 0.), (7974, 0.), (7984, .026), (7994, .026)))
        lift *= native._ease(grasp)
        lateral = (_sample(frame, ((7954, -.023), (7969, -.023), (7984, -.015), (7994, -.015)))
                   if side == 'r' else
                   _sample(frame, ((7954, .009), (7959, .019), (7969, .019), (7984, 0.), (7994, 0.))))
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
                pack = 1.0 if side == 'l' else DIGIT_PACK
                point += old_basis.col[0]*((point-root_center).dot(old_basis.col[0])*(pack-1.))
                point.z += lift
                point += radial_rebase
            points = [delta @ point+shift for point in points]
            radius = DIGIT_RADII[template]
            # Real phalanx controls use the same section support as the
            # visible pose-corrected skin, so the rig is not a dormant prop.
            supported = []
            for i, point in enumerate(points):
                before, after = points[max(0, i-1)], points[min(3, i+1)]
                local_frame = native._frame_basis(after-before, basis.col[0])
                section = .10 if i == 3 else .90
                supported.append(hand_support(point, local_frame, radius*section, radius*section*.89, f'finger{slot+1}'))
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
        # Opposed thumb: retain the V1 metacarpal and two phalanx lengths,
        # instead of shortening it into a floating palm hook. Its tip is a
        # lower-wall contact, distinct from the visible four-finger pads.
        sign = -1. if side == 'l' else 1.
        thumb_base = wrist+basis @ Vector((sign*.065, .023, .016))
        bowl_rotation = state['delta_actor_rotation']
        anchor = bowl_rotation.transposed() @ (thumb_base-new_centre)
        # Each opposed thumb closes under its own finger fan. Targeting
        # both inner-palm azimuths made the two thumbs occupy the same place.
        fan = sum((bowl_rotation.transposed() @ (spec[1][-1]-new_centre)
                   for spec in new_specs), Vector())/4.
        theta = math.atan2(fan.y, fan.x)
        z_contact = -.090 if side == 'l' else -.072
        point, normal = props._outer_at(z_contact, theta)
        point = Vector((point.x*BOWL_METRIC_SCALE[0], point.y*BOWL_METRIC_SCALE[1],
                        (point.z-.003)*BOWL_METRIC_SCALE[2]))
        contact = new_centre+bowl_rotation @ point
        radial_normal = bowl_rotation @ Vector((math.cos(theta), math.sin(theta), 0.))
        thumb_tip = contact+radial_normal*SURFACE_GAP
        thumb_pole = thumb_base+basis @ Vector((sign*.08, .08, .10))
        knuckle, target, thumb_error = native._solve_two(thumb_base, thumb_tip, .073, .093, thumb_pole)
        distal = knuckle+(target-knuckle)*(.055/.093)
        opposed = [thumb_base, knuckle, distal, target]
        old_wrist = old_markers['wrist_'+side]
        relaxed = [wrist+basis @ (old_basis.transposed() @ (Vector(point)-old_wrist))
                   for point in old_specs[4][1]]
        blend = native._ease(grasp)
        thumb = [a.lerp(b, blend) for a, b in zip(relaxed, opposed)]
        thumb = [hand_support(point, basis, .0 if i == 3 else .020,
                         .0 if i == 3 else .017, 'thumb') for i, point in enumerate(thumb)]
        new_specs.append(([f'thumb.{j}.{suffix}' for j in (1, 2, 3)], thumb, .021))
        altered['upper_arm.'+suffix] = (shoulder, elbow, 'clavicle.'+suffix)
        altered['forearm.'+suffix] = (elbow, wrist, 'upper_arm.'+suffix)
        altered['forearm_twist_mid.'+suffix] = (elbow, wrist, 'forearm.'+suffix)
        altered['forearm_twist_end.'+suffix] = (elbow, wrist, 'forearm_twist_mid.'+suffix)
        altered['hand.'+suffix] = (wrist, wrist+basis.col[1]*PALM_LENGTH, 'forearm.'+suffix)
        for names, points, _ in new_specs:
            for j, (name, start, end) in enumerate(zip(names, points, points[1:])):
                altered[name] = (start, end, 'hand.'+suffix if j == 0 else names[j-1])
        hands[side] = {'basis': basis, 'wrist': wrist, 'elbow': elbow, 'shoulder': shoulder,
                       'specs': new_specs, 'support': hand_support}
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


def _desired_skin(actor, side, design):
    hand = design['hands'][side]
    suffix = side.upper()
    rig, collection = actor['rig'], actor['collection']
    arm = native._chain_loft('GraspTemporaryArm.'+suffix,
        [hand['shoulder'], hand['elbow'], hand['wrist']],
        ['upper_arm.'+suffix, 'forearm.'+suffix],
        [(.112, .115), (.080, .085), (.048, .036)],
        actor['materials']['skin'], rig, collection, sides=20)
    cage = build_connected_hand(arm, rig, collection, actor['materials']['skin'], suffix,
        hand['wrist'], hand['elbow'], hand['basis'], hand['specs'],
        palm_length=PALM_LENGTH, surface_support=hand.get('support', design['support']))
    cage.modifiers.get('GravityArmature').show_viewport = False
    cage.modifiers.get('GravityArmature').show_render = False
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
    return {'points': points, 'faces': faces, 'weights': weights, 'all_weights': all_weights}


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


def bake_grasp_family(scene, camera, actor, bowl, frames=None, frame_callback=None):
    """Bake one isolated CUP family onto the real existing scene/rig.

    Callback sets normal scene state for a source frame before the candidate
    takes ownership of hands/arms/bowl. It must not render. Native scene,
    source camera, room, face and unaffected V1 meshes remain caller-owned.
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
    retained = _hide_old_hands(actor)
    state = {'objects': [], 'skin': {}, 'nails': {}, 'weights': {}, 'frames': [], 'receipt': {}}
    minimum = 1.
    for frame in frames:
        scene.frame_set(frame)
        if frame_callback is not None:
            frame_callback(frame)
        else:
            set_camera(camera, frame, 'cup')
        pose = _apply_pose(actor, bowl, frame, keyframe=True)
        for side in ('l', 'r'):
            skin = _desired_skin(actor, side, pose['design'])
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
        state['frames'].append({'frame': frame, 'tilt_degrees': pose['tilt_degrees'],
            'bowl_camera_depth_offset_m': pose['bowl_camera_depth_offset_m'],
            'phase': ('wall_presented' if frame == 7954 else 'reach_over_rim' if frame <= 7964 else 'front_hold'),
            'pose_errors': pose['pose_errors'], 'surface_support': pose['design']['support_metrics'],
            'over_hand_contact': pose['design']['over_hand_contact'],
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
        'bowl_projection_centre_preserved': True,
        'pose_frames': state['frames'], 'status': 'CANDIDATE_REQUIRES_NATIVE_SURFACE_AND_GITHUB_IMAGE_GATES'}
    actor['cup_grasp_family'] = state
    return state
