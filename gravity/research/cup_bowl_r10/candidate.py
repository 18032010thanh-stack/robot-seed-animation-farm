"""Isolated V1 bowl repair and coupled hand pose; no production defaults.

Builds on ``volumetric.props.build_bowl`` and the unchanged cup staging.
Only actual Blender geometry is created.  No source image, texture, local
render, runtime module monkeypatch, camera change or source-file mutation.

The 18 degree tilt is a bounded reconstruction hypothesis from the exposed
foot ellipse at F7954.  Its world direction stays fixed through the shot;
the existing prop yaw continues underneath it.  Later occluded views do not
uniquely determine this angle.  GitHub images/motion must decide promotion.
"""
from __future__ import annotations

import math
from collections import OrderedDict
from copy import deepcopy

import bpy
from mathutils import Matrix, Quaternion, Vector

from volumetric import character as native_actor
from volumetric import props as native_props
from volumetric.cup_stage import cup_state

VERSION = "gravity_v1_bowl_r10_isolated_1"
TILT_DEGREES = 18.0
CENTER_Z = .003
# Only the underside, below the lowest unchanged contact wall ring, changes.
# A wider recessed foot matches the F7954 ellipse-to-bowl width ratio.  The
# wall at and above Z=-.066, all lip rings, cavity and grip anchors are V1.
UNDERSIDE_RADII = (.000, .072, .103, .118, .125, .140)
UNCHANGED_WALL_START_Z = -.066


def _rings():
    offset = 0
    result = []
    for radius, _, _ in native_props.PROFILE:
        count = 1 if radius == 0. else native_props.SEGMENTS
        result.append(tuple(range(offset, offset + count)))
        offset += count
    return result


def _fixed_tilt_world(degrees):
    first = cup_state(7954)
    viewer = Vector(first["camera"]["position"]) - Vector(first["bowl_position"])
    viewer.z = 0.
    viewer.normalize()
    # Rotate +Z away from the first camera, exposing the underside.  Fixed
    # in world space: this is not a camera-facing billboard or a view driver.
    axis = Vector((0., 0., 1.)).cross(-viewer).normalized()
    return Quaternion(axis, math.radians(float(degrees)))


def pose_state(frame, tilt_degrees=TILT_DEGREES):
    """Return the original staging plus one rigid prop/contact transform.

    The original root centre, camera, scale, actor root and head are kept.
    ``delta_actor`` maps *all* old prop-local contact points/normals and the
    associated hand frame into the tilted bowl frame.  Never rotate only
    the visible shell and leave the contact solver upright.
    """
    source = cup_state(frame)
    tilt = _fixed_tilt_world(tilt_degrees)
    yaw = Quaternion((0., 0., 1.), source["actor_yaw"])
    old_rotation = yaw.to_matrix()
    new_rotation = (tilt @ yaw).to_matrix()
    delta_actor_rotation = old_rotation.transposed() @ tilt.to_matrix() @ old_rotation
    centre = Vector(source["bowl_position_actor"])
    delta_actor = Matrix.Translation(centre) @ delta_actor_rotation.to_4x4() @ Matrix.Translation(-centre)
    staging = deepcopy(source)
    staging["version"] = source["version"] + "/" + VERSION
    staging["bowl_euler"] = tuple((tilt @ yaw).to_euler("XYZ"))
    staging["bowl"]["rotation_euler_world"] = staging["bowl_euler"]
    staging["bowl"]["rotation_quaternion_world"] = tuple(tilt @ yaw)
    actor_matrix = Matrix.Translation(Vector(source["actor_offset"])) @ old_rotation.to_4x4()
    for side in ("l", "r"):
        point = delta_actor @ Vector(source["wrists_local"][side])
        staging["wrists_local"][side] = tuple(point)
        staging["wrists_world"][side] = tuple(actor_matrix @ point)
    for side in ("near", "far"):
        for role in ("wrist", "palm"):
            point = delta_actor @ Vector(source["grips"][side][role + "_actor"])
            staging["grips"][side][role + "_actor"] = tuple(point)
            staging["grips"][side][role + "_world"] = tuple(actor_matrix @ point)
        for key in ("dorsal_normal_actor", "contact_normal_actor"):
            staging["grips"][side][key] = tuple(delta_actor_rotation @ Vector(source["grips"][side][key]))
    return {
        "version": VERSION,
        "source": source,
        "staging": staging,
        "frame": int(frame),
        "tilt_degrees": float(tilt_degrees),
        "bowl_position": source["bowl_position"],
        "bowl_quaternion": (tilt @ yaw),
        "bowl_world_rotation": new_rotation,
        "bowl_old_world_rotation": old_rotation,
        "delta_world_rotation": tilt.to_matrix(),
        "delta_actor_rotation": delta_actor_rotation,
        "delta_actor": delta_actor,
        "camera_unchanged": True,
        "actor_root_unchanged": True,
        "source_status": "F7954_FOOT_ELLIPSE_INFERENCE_LATER_VIEWS_OCCLUDED",
    }


def apply_geometry(bowl, widen_foot=False):
    """Repair one existing V1 bowl instance, preserving public anchor APIs.

    No global profile or material is changed.  The nonplanar transition
    bands receive smooth shading; genuine planar lip facets stay flat.
    The underside can be widened independently for the controlled probe.
    """
    root = bowl["root"]
    if root.get("gravity_bowl_r10_candidate"):
        raise ValueError("Bowl candidate already applied to this instance")
    if root.get("gravity_prop_version") != native_props.VERSION:
        raise ValueError("Candidate requires an unchanged V1 build_bowl instance")
    rings = _rings()
    old_profile = native_props.PROFILE
    expected_vertices = sum(len(ring) for ring in rings)
    for obj in (bowl["body"], bowl["outline"]):
        mesh = obj.data
        if len(mesh.vertices) != expected_vertices or len(mesh.polygons) != 18 * native_props.SEGMENTS:
            raise ValueError("Unexpected V1 bowl topology")
        if widen_foot:
            for ring_index, radius in enumerate(UNDERSIDE_RADII):
                _, z, mix = old_profile[ring_index]
                for segment, index in enumerate(rings[ring_index]):
                    angle = segment * math.tau / native_props.SEGMENTS
                    mesh.vertices[index].co = native_props._point(radius, z - CENTER_Z, mix, angle)
        for polygon in mesh.polygons:
            band = polygon.index // native_props.SEGMENTS
            if band in (7, 13):
                polygon.use_smooth = True
        mesh.update()
        obj["gravity_bowl_r10_candidate"] = VERSION
    if widen_foot:
        foot = next(obj for obj in bowl["objects"] if obj.name.startswith("BowlFootRingInk"))
        for segment, point in enumerate(foot.data.splines[0].points):
            angle = segment * math.tau / native_props.SEGMENTS
            position = native_props._point(UNDERSIDE_RADII[3], -.1325 - CENTER_Z, 0., angle)
            point.co = (*position, 1.)
    root["gravity_bowl_r10_candidate"] = VERSION
    root["gravity_bowl_r10_foot_widened"] = bool(widen_foot)
    root["gravity_bowl_r10_tilt_applied"] = False
    root["gravity_visual_status"] = "ISOLATED_CANDIDATE_NOT_RENDER_REVIEWED"
    bowl["candidate"] = {
        "version": VERSION, "widen_foot": bool(widen_foot),
        "unchanged_wall_start_z": UNCHANGED_WALL_START_Z,
        "grip_anchors_unchanged_locally": True,
        "body_topology_unchanged": True,
        "changed_smooth_bands": [7, 13],
        "status": "NUMERICAL_PROBE_ONLY_GITHUB_VISUAL_GATE_OPEN",
    }
    return bowl


def build_bowl(materials, widen_foot=False):
    return apply_geometry(native_props.build_bowl(materials), widen_foot=widen_foot)


def _arm_matrix(rig, name, start, end, preferred=None):
    rest = rig.data.bones[name]
    old_direction = (rest.tail_local - rest.head_local).normalized()
    new_direction = (end - start).normalized()
    if preferred is None:
        rotation = old_direction.rotation_difference(new_direction) @ rest.matrix_local.to_quaternion()
    else:
        old_preferred, new_preferred = preferred
        old_frame = native_actor._frame_basis(old_direction, old_preferred)
        new_frame = native_actor._frame_basis(new_direction, new_preferred)
        rotation = (new_frame @ old_frame.transposed()).to_quaternion() @ rest.matrix_local.to_quaternion()
    matrix = rotation.to_matrix().to_4x4()
    matrix.translation = start
    return matrix


def apply_coupled_pose(actor, bowl, frame, keyframe=False, tilt_degrees=TILT_DEGREES):
    """Pose the unchanged 58-bone actor and tilt bowl + contacts together.

    Owns the CUP actor/bowl pose for this frame.  Caller owns camera, face,
    FX and contours.  Call instead of production ``set_pose`` for this
    isolated probe, after ``scene.frame_set``.  For a full scene integration
    consume returned staging when setting bowl-dependent FX.  Keyframes are
    ordinary native Blender curves; no frame handler is needed for replay.

    At grasp=0 the relaxed hands remain below crop.  During reach the hand
    frame blends continuously toward the prop rotation.  At full grip all
    wrist, palm, finger, thumb and contact coordinates share exactly the
    same rigid delta as the bowl.  Upper/forearms solve to the new wrists
    using original bone lengths, and reject unreachable contact targets.
    """
    state = pose_state(frame, tilt_degrees=tilt_degrees)
    stage = state["source"]
    rig = actor["rig"]
    rig.location = stage["actor_offset"]
    rig.rotation_mode = "XYZ"
    rig.rotation_euler = (0., 0., stage["actor_yaw"])
    if keyframe:
        # Root staging must be keyed before any shared Action bone writes.
        for path in ("location", "rotation_euler", "rotation_quaternion", "scale"):
            rig.keyframe_insert(data_path=path, frame=frame)
    native_props.set_bowl_pose(bowl["root"], state["bowl_position"], state["bowl_quaternion"])
    native_actor.set_pose(actor, int(frame), "cup", keyframe=False)
    bpy.context.view_layer.update()
    # Native armature bone roll is not the authored palm basis. Reusing a
    # hand PoseBone X column here can reverse forearm roll by ~180 degrees.
    # Recover the same semantic hand bases consumed by V1 set_pose instead.
    targets = native_actor._targets(int(frame), "cup")
    helper_bones, helper_markers, _ = native_actor._skeleton(targets)
    hand_bases = {side: native_actor._hand_bones(
        helper_bones, helper_markers, side, targets["hand_curl"], "cup",
        targets["hand_grips"][side])[0] for side in ("l", "r")}
    matrices = OrderedDict((bone.name, bone.matrix.copy()) for bone in rig.pose.bones)
    baseline_markers = {name: Vector(point) for name, point in actor["landmarks"].items()}
    markers = {name: point.copy() for name, point in baseline_markers.items()}
    centre = Vector(stage["bowl_position_actor"])
    grasp = float(stage["bowl"]["grasp_weight"])
    blend = native_actor._ease(grasp)
    hand_rotation = Quaternion().slerp(state["delta_actor_rotation"].to_quaternion(), blend).to_matrix()
    hand_delta = Matrix.Translation(centre) @ hand_rotation.to_4x4() @ Matrix.Translation(-centre)
    residuals = {}
    maximum_contact_local_error = 0.
    hand_names = []
    for side in ("l", "r"):
        if blend < 1.e-10:
            # No contact yet: leave even the original forearm roll intact.
            residuals[side] = 0.
            continue
        suffix = side.upper()
        wrist = hand_delta @ baseline_markers["wrist_" + side]
        shoulder = baseline_markers["shoulder_" + side]
        pole = Vector((-.70 if side == "l" else .70, .05, 1.82))
        elbow, solved_wrist, error = native_actor._solve_two(
            shoulder, wrist, native_actor._ARM_UPPER, native_actor._ARM_FORE, pole)
        residuals[side] = float(error)
        if error > 1.e-4:
            raise RuntimeError(f"Tilted bowl contact is unreachable at F{frame} {side}: {error:.6f}m")
        matrices["upper_arm." + suffix] = _arm_matrix(rig, "upper_arm." + suffix, shoulder, elbow)
        matrices["forearm." + suffix] = _arm_matrix(rig, "forearm." + suffix, elbow, solved_wrist)
        old_preferred = actor["hand_rest_bases"][side].col[0]
        new_preferred = hand_rotation @ hand_bases[side].col[0]
        fully_turned = _arm_matrix(
            rig, "forearm_twist_end." + suffix, elbow, solved_wrist,
            preferred=(old_preferred, new_preferred))
        for kind, amount in (("mid", .5), ("end", 1.)):
            name = "forearm_twist_" + kind + "." + suffix
            rotation = matrices["forearm." + suffix].to_quaternion().slerp(
                fully_turned.to_quaternion(), amount)
            matrices[name] = rotation.to_matrix().to_4x4()
            matrices[name].translation = elbow
        for name in matrices:
            if name.endswith("." + suffix) and name.startswith(("hand.", "finger", "thumb.")):
                matrices[name] = hand_delta @ matrices[name]
                hand_names.append(name)
        markers["elbow_" + side] = elbow
        for name in baseline_markers:
            if name == "wrist_" + side or (name.endswith("_" + side) and name.startswith(("palm_", "finger", "thumb_"))):
                markers[name] = hand_delta @ baseline_markers[name]
                if blend >= 1. - 1.e-8:
                    before = baseline_markers[name] - centre
                    after = state["delta_actor_rotation"].transposed() @ (markers[name] - centre)
                    maximum_contact_local_error = max(maximum_contact_local_error, (after - before).length)
    for name, matrix in matrices.items():
        rest = rig.data.bones[name]
        parent = rest.parent
        conversion = ({"parent_matrix": matrices[parent.name],
                       "parent_matrix_local": parent.matrix_local} if parent else {})
        rig.pose.bones[name].matrix_basis = rest.convert_local_to_pose(
            matrix, rest.matrix_local, invert=True, **conversion)
        if keyframe:
            for path in ("location", "rotation_quaternion", "scale"):
                rig.pose.bones[name].keyframe_insert(data_path=path, frame=frame, group=name)
    if keyframe:
        for path in ("location", "rotation_euler", "rotation_quaternion", "scale"):
            bowl["root"].keyframe_insert(data_path=path, frame=frame)
        for obj in (rig, bowl["root"]):
            if obj.animation_data and obj.animation_data.action:
                for curve in obj.animation_data.action.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation = "LINEAR"
    bpy.context.view_layer.update()
    evaluated_error = max((rig.pose.bones[name].matrix.translation - matrix.translation).length
                          for name, matrix in matrices.items())
    expected_root = Matrix.Translation(Vector(stage["actor_offset"])) @ Matrix.Rotation(stage["actor_yaw"], 4, "Z")
    root_error = max(abs(rig.matrix_world[r][c] - expected_root[r][c]) for r in range(4) for c in range(4))
    if max(evaluated_error, root_error) > 1.e-4:
        raise RuntimeError("Candidate root/pose matrix was not retained by the native Action")
    actor["landmarks"] = {name: tuple(point) for name, point in markers.items()}
    actor["landmarks_world"] = {name: tuple(rig.matrix_world @ point) for name, point in markers.items()}
    actor["pose_residuals"]["bowl_r10_arm_goal_max"] = max(residuals.values())
    actor["cup_staging"] = state["staging"]
    if actor.get("garment_kinematic"):
        from volumetric.garment_kinematic import update_pose
        update_pose(actor, int(frame), "cup", keyframe=keyframe)
    bowl["root"]["gravity_bowl_r10_tilt_applied"] = True
    bowl["root"]["gravity_bowl_r10_tilt_degrees"] = float(tilt_degrees)
    state["contact_landmarks_world"] = {
        name: tuple(bowl["root"].matrix_world @ Vector(point))
        for name, point in bowl["landmarks_local"].items()}
    state["receipt"] = {
        "frame": int(frame), "grasp": grasp, "hand_rotation_blend": blend,
        "tilt_degrees": float(tilt_degrees),
        "arm_reach_error_m": residuals,
        "contact_local_rigid_invariance_error_m": maximum_contact_local_error,
        "evaluated_bone_head_error_m": evaluated_error,
        "evaluated_root_matrix_error": root_error,
        "bowl_root_position_error_m": (bowl["root"].matrix_world.translation - Vector(stage["bowl_position"])).length,
        "changed_hand_bones": len(hand_names),
        "visible_art_status": "GITHUB_VISUAL_AND_MOTION_GATE_OPEN",
    }
    return state
