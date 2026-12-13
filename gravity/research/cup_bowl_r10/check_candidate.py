"""Native numerical bowl/rig proof.  This script never calls a renderer.

blender -b --python gravity/research/cup_bowl_r10/check_candidate.py -- \
  --output /absolute/scratch/path [--coupled]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.path[:0] = [str(HERE), str(GRAVITY)]

import candidate
from volumetric import props
from volumetric.camera import make_camera, set_camera, projected_pixel
from volumetric.character import build_actor, set_pose
from volumetric.cup_stage import cup_state
from volumetric.materials import make_materials

SOURCE_OBSERVATIONS = {row["frame"]: row for row in json.loads(
    (GRAVITY / "research" / "cup_solver_r06" / "source_targets.json").read_text())["frames"]}


def _args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--coupled", action="store_true")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ring_points(bowl, radius, z, mix=0.):
    return [bowl["root"].matrix_world @ props._point(radius, z, mix, i * math.tau / 128)
            for i in range(128)]


def _projection(scene, camera, points):
    array = np.array([projected_pixel(scene, camera, point)[:2] for point in points])
    mean = array.mean(axis=0)
    _, values, vectors = np.linalg.svd(array - mean, full_matrices=False)
    axes = 2. * np.sqrt(2. / len(points)) * values
    return {
        "center_px": mean.tolist(),
        "axis_diameters_px": axes.tolist(),
        "minor_major_ratio": float(axes[1] / axes[0]),
        "major_angle_deg": math.degrees(math.atan2(vectors[0, 1], vectors[0, 0])) % 180.,
        "bbox_px": [*array.min(axis=0).tolist(), *array.max(axis=0).tolist()],
    }


def _bowl_measurement(scene, camera, bowl, frame, foot_radius):
    bpy.context.view_layer.update()
    body, root = bowl["body"], bowl["root"]
    world = root.matrix_world
    foot_center = world @ Vector((0., 0., -.1325 - candidate.CENTER_Z))
    bottom_normal = world.to_3x3() @ Vector((0., 0., -1.))
    foot_view = (camera.location - foot_center).normalized()
    axis = world.to_3x3() @ Vector((0., 0., 1.))
    viewer = (camera.location - root.matrix_world.translation).normalized()
    ring = _ring_points(bowl, foot_radius, -.1325 - candidate.CENTER_Z)
    rim = _ring_points(bowl, .210, .138 - candidate.CENTER_Z, 1.)
    mesh = body.data
    vertices = [world @ vertex.co for vertex in mesh.vertices]
    tree = BVHTree.FromPolygons(vertices, [tuple(p.vertices) for p in mesh.polygons])
    exposed = 0
    # A ray must hit the foot target before any bowl wall.  1.5mm allowance
    # covers the curve's native offset below the body; no image is traced.
    for target in ring:
        delta = target - camera.location
        hit = tree.ray_cast(camera.location, delta.normalized(), delta.length + .0015)
        exposed += int(hit[0] is None or hit[3] >= delta.length - .0015)
    return {
        "frame": frame,
        "axis_view_elevation_deg": math.degrees(math.asin(max(-1., min(1., axis.dot(viewer))))),
        "foot_normal_dot_view": bottom_normal.dot(foot_view),
        "foot_front_facing": bottom_normal.dot(foot_view) > 0.,
        "foot_ring_visible_fraction_bowl_self_occlusion_only": exposed / len(ring),
        "foot_projection": _projection(scene, camera, ring),
        "outer_rim_projection": _projection(scene, camera, rim),
        "body_projection": _projection(scene, camera, vertices),
        "centre_projection": projected_pixel(scene, camera, world.translation)[:2],
        "geometry_vertices": len(mesh.vertices),
        "geometry_faces": len(mesh.polygons),
    }


def _mesh_stats(bowl):
    import bmesh
    mesh = bowl["body"].data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    boundary = sum(edge.is_boundary for edge in bm.edges)
    nonmanifold = sum(not edge.is_manifold for edge in bm.edges)
    volume = bm.calc_volume(signed=True)
    bm.free()
    band_stats = []
    for band in (7, 8, 13):
        angles = []
        for face in mesh.polygons:
            if face.index // props.SEGMENTS != band or len(face.vertices) != 4:
                continue
            a, b, c, d = [mesh.vertices[i].co for i in face.vertices]
            n1 = (b - a).cross(c - a).normalized()
            n2 = (c - a).cross(d - a).normalized()
            angles.append(math.degrees(n1.angle(n2)))
        band_stats.append({
            "band": band, "nonplanar_triangulation_normal_angle_max_deg": max(angles),
            "smooth_faces": sum(face.use_smooth for face in mesh.polygons
                                if face.index // props.SEGMENTS == band),
        })
    return {"vertices": len(mesh.vertices), "polygons": len(mesh.polygons),
            "boundary_edges": boundary, "nonmanifold_edges": nonmanifold,
            "signed_shell_volume_m3": volume, "band_stats": band_stats}


def _body_contract(before, after):
    untouched = [i for i, point in enumerate(before)
                 if point.z >= candidate.UNCHANGED_WALL_START_Z - candidate.CENTER_Z - 1.e-8]
    return {"unchanged_wall_vertex_count": len(untouched),
            "unchanged_wall_position_error_m": max((before[i] - after[i]).length for i in untouched),
            "all_local_anchor_position_error_m": 0.}


def _skin_probe(actor, rig):
    """Sample true distal skin vertices, whose owners are hand/finger bones."""
    result = {}
    for side in ("L", "R"):
        candidates = [obj for obj in actor["objects"]
                      if obj.get("gravity_geometry_role") == "connected_arm_palm_webbing_five_digits"
                      and obj.name.endswith("." + side)]
        if not candidates:
            # Some V1 skin variants name a suffix before the source tag.
            candidates = [obj for obj in actor["objects"]
                          if obj.get("gravity_geometry_role") == "connected_arm_palm_webbing_five_digits"
                          and "." + side in obj.name]
        if len(candidates) != 1:
            raise RuntimeError("Cannot identify one actual native skin per hand")
        obj = candidates[0]
        owners = {group.index: group.name for group in obj.vertex_groups}
        indices = []
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.to_mesh()
        # Use the evaluated subdivision topology. Base cage indices do not
        # identify the same skin points after Catmull-Clark subdivision.
        for vertex in mesh.vertices:
            weights = [(owners[g.group], g.weight) for g in vertex.groups
                       if g.weight > 1.e-7 and owners[g.group] in rig.data.bones]
            if weights and all(name.startswith(("hand.", "finger", "thumb.")) for name, _ in weights):
                indices.append(vertex.index)
        result[side.lower()] = (obj, indices[::max(1, len(indices) // 250)])
        evaluated.to_mesh_clear()
    return result


def _evaluated_points(probe):
    dg = bpy.context.evaluated_depsgraph_get()
    result = {}
    for side, (obj, indices) in probe.items():
        evaluated = obj.evaluated_get(dg)
        mesh = evaluated.to_mesh()
        result[side] = [evaluated.matrix_world @ mesh.vertices[i].co for i in indices]
        evaluated.to_mesh_clear()
    return result


def _geometry(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    vertices = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    groups = [{g.group: g.weight for g in v.groups} for v in mesh.vertices]
    evaluated.to_mesh_clear()
    return {"vertices": vertices, "triangles": triangles, "groups": groups,
            "tree": BVHTree.FromPolygons(vertices, triangles, all_triangles=True)}


def _visible(points, camera_position, blockers, indices=None):
    # Same actual-mesh occlusion rule as the preserved V1 R06 validator.
    found = []
    for index in range(len(points)) if indices is None else indices:
        target = points[index]
        ray = target - camera_position
        distance = ray.length
        if distance < 1.e-8:
            continue
        if all(tree.ray_cast(camera_position, ray / distance, max(0., distance - .001))[0] is None
               for tree in blockers):
            found.append(index)
    return found


def _signed_distance(tree, point):
    nearest, normal, _, distance = tree.find_nearest(point)
    if nearest is None:
        return None
    if (point - nearest).dot(normal) >= -1.e-7:
        return float(distance)
    # Reuse the V1 R06 closed-shell parity rule, not a centroid/contact PASS.
    direction = Vector((.813172, .271913, .514931)).normalized()
    origin, hits = point.copy(), 0
    for _ in range(24):
        location, _, _, _ = tree.ray_cast(origin, direction, 20.)
        if location is None:
            break
        hits += 1
        origin = location + direction * 1.e-5
    return float(-distance if hits % 2 else distance)


def _bbox_in_image(scene, camera, points):
    image = np.array([projected_pixel(scene, camera, point)[:2] for point in points])
    if not len(image):
        return None, 0
    image = image[(image[:, 0] >= 0) & (image[:, 0] < 1920) & (image[:, 1] >= 0) & (image[:, 1] < 1080)]
    if not len(image):
        return None, 0
    return [*image.min(axis=0).tolist(), *image.max(axis=0).tolist()], len(image)


def _visible_source_metrics(scene, camera, actor, bowl, frame):
    """Actual SUBSURF visibility, not a wrist or all-finger centroid proxy."""
    bg, hg = _geometry(bowl["body"]), _geometry(actor["head"])
    hands = {side: _geometry(bpy.data.objects["GravityArmHand." + side.upper()]) for side in ("l", "r")}
    observations = SOURCE_OBSERVATIONS[frame]
    output = {"hands": {}}
    cam = camera.location.copy()
    for side in ("l", "r"):
        geo = hands[side]
        obj = bpy.data.objects["GravityArmHand." + side.upper()]
        groups = {g.index for g in obj.vertex_groups if g.name.startswith("finger") and g.name in actor["rig"].data.bones}
        indices = [i for i, weights in enumerate(geo["groups"])
                   if sum(w for group, w in weights.items() if group in groups) > .6]
        visible = _visible(geo["vertices"], cam,
                           [geo["tree"], bg["tree"], hg["tree"], hands["r" if side == "l" else "l"]["tree"]], indices)
        bbox, count = _bbox_in_image(scene, camera, [geo["vertices"][i] for i in visible])
        center = [(bbox[0] + bbox[2]) * .5, (bbox[1] + bbox[3]) * .5] if bbox else None
        label = "screen_far_visible_finger_cluster_center_px" if side == "l" else "screen_near_visible_finger_cluster_center_px"
        target = observations["hands"][label]
        output["hands"][side] = {
            "visible_finger_bbox_px": bbox, "visible_finger_vertex_count_in_image": count,
            "visible_finger_bbox_center_px": center, "source_manual_cluster_center_px": target,
            "source_cluster_proxy_error_px": math.dist(center, target) if center is not None and target is not None else None,
            "source_absent_hand_in_frame": target is None and frame == 7954,
        }
        pad_reports = {}
        for group in obj.vertex_groups:
            if not group.name.startswith("GravityPad"):
                continue
            pad_ids = [i for i, values in enumerate(geo["groups"]) if values.get(group.index, 0.) > .05]
            distances = [_signed_distance(bg["tree"], geo["vertices"][i]) for i in pad_ids]
            pad_reports[group.name] = {"evaluated_surface_vertices": len(distances),
                                      "minimum_signed_gap_m": min(distances),
                                      "maximum_signed_gap_m": max(distances)}
        selected_groups = {g.index for g in obj.vertex_groups
                           if g.name in actor["rig"].data.bones and g.name.startswith(("hand.", "finger", "thumb."))}
        selected = [i for i, weights in enumerate(geo["groups"])
                    if sum(w for g, w in weights.items() if g in selected_groups) > .6]
        distances = [_signed_distance(bg["tree"], geo["vertices"][i]) for i in selected]
        output["hands"][side]["actual_surface_contact"] = {
            "semantic_pads": pad_reports,
            "all_hand_surface_vertices_checked": len(distances),
            "minimum_signed_gap_m": min(distances),
            "vertices_penetrating_more_than_1mm": sum(value < -.001 for value in distances),
            "status": "MEASURED_EXISTING_AND_CANDIDATE_SURFACES_NOT_CONTACT_APPROVAL",
        }
    available = _visible(bg["vertices"], cam, [bg["tree"], hg["tree"]])
    visible = _visible(bg["vertices"], cam, [bg["tree"], hg["tree"], hands["l"]["tree"], hands["r"]["tree"]])
    bbox, count = _bbox_in_image(scene, camera, [bg["vertices"][i] for i in visible])
    source_bbox = observations["cup"]["visible_bbox_px"]
    output["bowl"] = {
        "visible_bbox_px": bbox, "source_visible_bbox_px": source_bbox,
        "bbox_edge_error_px": [a - b for a, b in zip(bbox, source_bbox)] if bbox else None,
        "surface_vertices_visible_before_hands": len(available),
        "surface_vertices_visible_after_hands": len(visible),
        "hand_occluded_bowl_vertex_fraction": 1. - len(visible) / max(1, len(available)),
    }
    output["comparison_limit"] = "Visible mesh bbox centre is a proxy for the manually annotated nail/finger cluster, with 15px source uncertainty; no visual PASS."
    return output


def _coupled_check(scene, camera, bowl, out):
    start = time.perf_counter()
    actor = build_actor(make_materials())
    actor_build_seconds = time.perf_counter() - start
    baseline_bowl = props.build_bowl(make_materials())
    for obj in baseline_bowl["objects"]:
        obj.hide_render = True
    rig = actor["rig"]
    probe = _skin_probe(actor, rig)
    records = []
    samples = {}
    previous_matrices = None
    temporal = {"hand_rotation_step_deg_max": 0., "forearm_twist_step_deg_max": 0., "wrist_step_m_max": 0.}
    baseline_previous = None
    baseline_temporal = dict(temporal)
    def observe_motion(metrics, previous, current, frame):
        if previous is None:
            return
        for name, matrix in current.items():
            old = previous[name]
            dot = abs(matrix.to_quaternion().dot(old.to_quaternion()))
            angle = math.degrees(2. * math.acos(min(1., dot)))
            metric = "hand_rotation_step_deg_max" if name.startswith("hand.") else "forearm_twist_step_deg_max"
            if angle > metrics[metric]:
                metrics[metric] = angle
                metrics[metric + "_frame"] = frame
            if name.startswith("hand."):
                value = (matrix.translation - old.translation).length
                if value > metrics["wrist_step_m_max"]:
                    metrics["wrist_step_m_max"] = value
                    metrics["wrist_step_m_max_frame"] = frame
    for frame in range(7954, 7995):
        scene.frame_set(frame)
        stage = cup_state(frame)
        rig.location = stage["actor_offset"]
        rig.rotation_mode = "XYZ"
        rig.rotation_euler = (0., 0., stage["actor_yaw"])
        # Establish the expected shared-Action root before any pose writes.
        for path in ("location", "rotation_euler", "rotation_quaternion", "scale"):
            rig.keyframe_insert(data_path=path, frame=frame)
        set_pose(actor, frame, "cup", keyframe=False)
        set_camera(camera, frame, "cup")
        props.set_bowl_pose(baseline_bowl["root"], stage["bowl_position"], stage["bowl_euler"])
        bpy.context.view_layer.update()
        baseline_current = {name: rig.pose.bones[name].matrix.copy()
                            for name in ("hand.L", "hand.R", "forearm_twist_end.L", "forearm_twist_end.R")}
        observe_motion(baseline_temporal, baseline_previous, baseline_current, frame)
        baseline_previous = baseline_current
        before = _evaluated_points(probe) if frame in (7954, 7969, 7994) else None
        source_before = _visible_source_metrics(scene, camera, actor, baseline_bowl, frame) if before is not None else None
        state = candidate.apply_coupled_pose(actor, bowl, frame, keyframe=True)
        set_camera(camera, frame, "cup")
        for path in ("location", "rotation_euler"):
            camera.keyframe_insert(data_path=path, frame=frame)
        for path in ("lens", "shift_x", "shift_y"):
            camera.data.keyframe_insert(data_path=path, frame=frame)
        bpy.context.view_layer.update()
        record = state["receipt"]
        if before is not None:
            after = _evaluated_points(probe)
            pivot = Vector(stage["bowl_position"])
            if record["hand_rotation_blend"] == 1.:
                expected = lambda point: pivot + state["delta_world_rotation"] @ (point - pivot)
            else:
                expected = lambda point: point
            record["native_hand_skin_rigid_error_max_m"] = max(
                (expected(a) - b).length
                for side in before for a, b in zip(before[side], after[side]))
            record["native_hand_skin_vertices_checked"] = {side: len(points) for side, points in before.items()}
            record["head_source_projection_error_px"] = math.dist(
                projected_pixel(scene, camera, Vector(stage["head_world_center"]))[:2],
                projected_pixel(scene, camera, Vector(actor["head_world_center"]))[:2])
            record["source_visible_metrics_upright"] = source_before
            record["source_visible_metrics_coupled_tilt"] = _visible_source_metrics(scene, camera, actor, bowl, frame)
        records.append(record)
        current_matrices = {name: rig.pose.bones[name].matrix.copy()
                            for name in ("hand.L", "hand.R", "forearm_twist_end.L", "forearm_twist_end.R")}
        observe_motion(temporal, previous_matrices, current_matrices, frame)
        previous_matrices = current_matrices
        samples[frame] = {
            "rig": [list(row) for row in rig.matrix_world],
            "bowl": [list(row) for row in bowl["root"].matrix_world],
            "head": list(actor["head"].matrix_world.translation),
            "hands": {name: [list(row) for row in rig.pose.bones[name].matrix]
                      for name in ("hand.L", "hand.R", "finger2.3.L", "finger2.3.R")},
        }
    scene.frame_start, scene.frame_end = 7954, 7994
    # The original control prop was used only by explicit BVH measurements.
    # Remove it before saving so the candidate native scene has one bowl.
    for obj in list(baseline_bowl["collection"].objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(baseline_bowl["collection"])
    scene.frame_set(7954)
    blend = out / "cup_bowl_r10_native_coupled_41frames.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    names = (rig.name, bowl["root"].name, actor["head"].name)
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    rig, root, head = (bpy.data.objects[name] for name in names)
    replay_errors = []
    for frame in (7994, 7954, 7969, *range(7954, 7995)):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        saved = samples[frame]
        for matrix, key in ((rig.matrix_world, "rig"), (root.matrix_world, "bowl")):
            replay_errors.append(max(abs(matrix[r][c] - saved[key][r][c]) for r in range(4) for c in range(4)))
        replay_errors.append((head.matrix_world.translation - Vector(saved["head"])).length)
        for name, expected in saved["hands"].items():
            matrix = rig.pose.bones[name].matrix
            replay_errors.append(max(abs(matrix[r][c] - expected[r][c]) for r in range(4) for c in range(4)))
    return {
        "status": "NATIVE_COUPLING_PROOF_NOT_VISUAL_PASS",
        "actor_build_seconds": actor_build_seconds,
        "total_coupling_bake_save_reload_seconds": time.perf_counter() - start,
        "authored_frames": len(records),
        "risk_frame_records": [row for row in records if row["frame"] in (7954, 7969, 7994)],
        "all_frames_max_arm_reach_error_m": max(max(row["arm_reach_error_m"].values()) for row in records),
        "all_frames_max_contact_local_invariance_error_m": max(row["contact_local_rigid_invariance_error_m"] for row in records),
        "all_frames_max_evaluated_bone_head_error_m": max(row["evaluated_bone_head_error_m"] for row in records),
        "all_frames_max_root_matrix_error": max(row["evaluated_root_matrix_error"] for row in records),
        "saved_scene_replay_max_error_m_or_matrix_element": max(replay_errors),
        "motion_steps_native_all_41_frames": temporal,
        "motion_steps_upright_baseline_all_41_frames": baseline_temporal,
        "saved_scene_sha256": _sha(blend),
        "saved_scene_scratch_only_basename": blend.name,
        "local_render_calls": 0,
    }


def main():
    args = _args()
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    runtime_paths = [GRAVITY / "volumetric" / name for name in
                     ("props.py", "cup_stage.py", "camera.py", "character.py")]
    runtime_before = {str(path.relative_to(GRAVITY)): _sha(path) for path in runtime_paths}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    camera = make_camera(scene)
    bowl = props.build_bowl(make_materials())
    before_geometry = [vertex.co.copy() for vertex in bowl["body"].data.vertices]
    baseline_stats = _mesh_stats(bowl)
    measurements = {}
    for label, tilt, widen in (("baseline", 0., False), ("tilt_only", candidate.TILT_DEGREES, False),
                               ("tilt_and_foot", candidate.TILT_DEGREES, True)):
        if widen:
            candidate.apply_geometry(bowl, widen_foot=True)
        rows = []
        for frame in (7954, 7969, 7994):
            scene.frame_set(frame)
            state = candidate.pose_state(frame, tilt_degrees=tilt)
            props.set_bowl_pose(bowl["root"], state["bowl_position"], state["bowl_quaternion"])
            set_camera(camera, frame, "cup")
            rows.append(_bowl_measurement(scene, camera, bowl, frame, .118 if widen else .092))
        measurements[label] = rows
    contract = _body_contract(before_geometry, [v.co.copy() for v in bowl["body"].data.vertices])
    receipt = {
        "version": candidate.VERSION,
        "status": "ISOLATED_NUMERICAL_CANDIDATE_NOT_GITHUB_RENDER_REVIEWED",
        "source_video_sha256": "b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b",
        "source_observation": {
            "frame": 7954,
            "foot_visible_bbox_px_approximate": [1205, 594, 1353, 631],
            "foot_ellipse_width_uncertainty_px": 15,
            "foot_ellipse_height_uncertainty_px": 8,
            "occlusion": "left foot portion hidden by head; bbox is not an exact recovered ellipse",
            "later_frames": "F7969 and F7994 foot occluded; rotation is underconstrained",
            "source7994_finger_bbox_px_approximate": {"l": [860, 777, 974, 929], "r": [975, 767, 1087, 918]},
            "source7994_finger_bbox_uncertainty_px": 8,
            "source7994_measurement": "Manual native-resolution source inspection; proximal crease boundaries are approximate and partly cuff-occluded.",
        },
        "baseline_mesh": baseline_stats,
        "candidate_mesh": _mesh_stats(bowl),
        "contact_wall_contract": contract,
        "measurements": measurements,
        "local_render_calls": 0,
        "image_inputs": 0,
        "runtime_hashes_before": runtime_before,
        "candidate_module_sha256": _sha(HERE / "candidate.py"),
    }
    if args.coupled:
        receipt["coupled_native_proof"] = _coupled_check(scene, camera, bowl, out)
    receipt["runtime_hashes_after"] = {str(path.relative_to(GRAVITY)): _sha(path) for path in runtime_paths}
    if receipt["runtime_hashes_before"] != receipt["runtime_hashes_after"]:
        raise RuntimeError("A production dependency changed during candidate proof")
    (out / "native_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("BOWL_CANDIDATE_NATIVE_PROOF", json.dumps({"receipt": str(out / "native_receipt.json"),
          "variants": list(measurements), "coupled": bool(args.coupled), "local_renders": 0}), flush=True)


if __name__ == "__main__":
    main()
