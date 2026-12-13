"""Surface-bound facial geometry for the Gravity V1 volumetric candidate.

The head is supplied by ``character.py`` and has its sphere centre at local
origin. Its local front is -Y, right is +X, and crown is +Z. Authored V1
facial paths are tessellated once, projected onto the real head surface and
parented to that head. No source image, raster mask, screen-facing billboard,
or per-frame geometry rebuild is used.

The old V1 face was drawn looking towards screen-right. Its eye/mouth design
is recentered here; actual head rotation now produces the viewing direction.
Feature states remain deliberately graphic. Do not add a nose, ears or
realistic eyeballs to this character.

Timing 8058--8117 reuses ``head_native.source_face_state``. Cup and the lying
chamber proof are grounded in the recovered reference clips. Later rise
transition boundaries are provisional sparse-sample fitting, recorded as
such on the head; they are not a motion-QA PASS.
"""

from __future__ import annotations

import json
import math

import bpy
from mathutils import Matrix

try:
    from ..native_canvas import Canvas
    from .. import head_native as legacy
except ImportError:  # Entry points add gravity/ directly to sys.path.
    from native_canvas import Canvas
    import head_native as legacy


FACE_VERSION = "gravity_v1_surface_face_1"
DESIGN_RADIUS = 56.5
FACE_CENTRE_X = 22.0
INK = legacy.INK


def _state_signature(state):
    return json.dumps(state, sort_keys=True, separators=(",", ":"))


def _draw_rise_state(pad, state):
    """Reuse V1 authored features, without the old flat head or background."""
    with legacy._tx(pad, -FACE_CENTRE_X, 0):
        if state["cheeks"]:
            legacy._pant_cheeks(pad, state["cheeks"])
        if state["eyes"] == "early":
            legacy._pant_eyes(pad, False)
        elif state["eyes"] == "weary":
            legacy._pant_eyes(pad, True)
        elif state["eyes"] == "relax":
            legacy._relaxing_eyes(pad, state["eye_relax"], state["brow_relax"])
        else:
            legacy._grit_eyes(pad, draw_brows=state["brows"] == "grit")
            if state["brows"] == "early":
                legacy._pant_brows(pad, False)
        if state["mouth"] == "pant":
            legacy._pant_mouth(pad, state["weary"])
        else:
            legacy._grit_mouth(pad)
    # Forehead/temple accents were already head-relative in V1. Applying the
    # feature recentering to them would incorrectly move sweat off the skull.
    if state["vein"] != "none":
        legacy._anger_mark(pad, small=state["vein"] == "small")
    if state["sweat"] == "pair":
        legacy._sweat_marks(pad, True)
    elif state["sweat"] == "reduced":
        legacy._sweat_marks(pad, True, large_scale=.55, small_drop=False)
    elif state["sweat"] == "tiny":
        legacy._sweat_marks(pad, False)


def _draw_heavy_eyes(pad, blink=0.0):
    """Cup/lying source: heavy graphic upper lids and compact pupils."""
    blink = min(1.0, max(0.0, float(blink)))
    for x in (-18.0, 18.0):
        if blink >= .99:
            pad.line([x - 6.6, -2.1,
                      (x - 3.8, 1.1, x + 3.4, 1.5, x + 6.4, -2.0)],
                     INK, 2.6)
            continue
        height = 11.6 * (1.0 - blink)
        pad.path([x - 5.5, -4.6, (x + 5.6, -4.6),
                  (x + 5.3, -4.6 + height * .73,
                   x + 2.7, -4.6 + height,
                   x, -4.6 + height),
                  (x - 3.1, -4.6 + height,
                   x - 5.1, -4.6 + height * .66,
                   x - 5.5, -4.6), "Z"], INK, None)
        pad.line([x - 7.0, -5.3, (x + 6.8, -5.3)], INK, 2.8)
        if blink < .4:
            # Tiny cool highlight, not a large white eyeball.
            pad.el(x + 1.3, -3.2, 1.0, .46, "b1abbc", None)


def _draw_brows(pad, mood):
    if mood == "calm":
        pad.line([-29, -22, (-24, -24.3, -17, -25.3, -11, -24.8)], INK, 3.1)
        pad.line([11, -24.8, (17, -25.3, 24, -24.3, 29, -22)], INK, 3.1)
    elif mood == "worried":
        pad.line([-29, -19, (-24, -21.6, -16, -25.0, -10, -27)], INK, 3.2)
        pad.line([10, -27, (16, -25.0, 24, -21.6, 29, -19)], INK, 3.2)
    else:
        pad.line([-28, -22, (-11, -24)], INK, 3.2)
        pad.line([11, -24, (28, -22)], INK, 3.2)


def _draw_simple_face(pad, kind):
    if kind == "surprised":
        _draw_brows(pad, "worried")
        for x in (-18, 18):
            pad.el(x, -1, 3.5, 5.8, INK, None)
            pad.el(x + .8, -2.7, .85, 1.15, "b8b3c3", None)
    elif kind == "cup_closed":
        _draw_heavy_eyes(pad, 1.0)
        _draw_brows(pad, "calm")
    elif kind == "cup_half_smile":
        _draw_heavy_eyes(pad, .58)
        _draw_brows(pad, "calm")
    else:
        _draw_heavy_eyes(pad)
        _draw_brows(pad, "worried" if kind in ("cup_worried", "lying") else "neutral")
    if kind in ("cup_closed", "cup_half_smile"):
        pad.line([-6.0, 16.8, (-2.2, 19.3, 2.7, 19.4, 6.1, 16.8)], INK, 2.9)
    elif kind == "lying":
        pad.line([-5.5, 19.6, (-4.5, 14.0, 2.8, 13.5, 6.3, 17.8)], INK, 2.7)
    else:
        pad.line([-5.0, 17.0, (5.0, 17.0)], INK, 2.8)


def _midpoint(a, b):
    return tuple((x + y) * .5 for x, y in zip(a, b))


def _refined_triangles(triangle, max_edge=2.8, depth=0):
    """Refine design-space triangles before sphere projection; preserve UVs.

    Without this step large cheek/pupil triangles are chords inside the head
    and disappear under its surface even when their corner points fit.
    """
    a, b, c = triangle
    length = max(math.dist(a[:2], b[:2]), math.dist(b[:2], c[:2]),
                 math.dist(c[:2], a[:2]))
    if length <= max_edge or depth >= 7:
        yield triangle
        return
    ab, bc, ca = _midpoint(a, b), _midpoint(b, c), _midpoint(c, a)
    for child in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
        yield from _refined_triangles(child, max_edge, depth + 1)


def _camera_only_material(material):
    """Keep expression ink/accents from casting shadows or lighting the face."""
    if material.get("gravity_face_camera_only"):
        return
    nodes, links = material.node_tree.nodes, material.node_tree.links
    output = next(node for node in nodes if node.bl_idname == "ShaderNodeOutputMaterial")
    previous = output.inputs["Surface"].links[0].from_socket
    path = nodes.new("ShaderNodeLightPath")
    path.name = "Facial marks camera visibility"
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    mix.name = "No facial cast shadow or emission"
    links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(previous, mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    material["gravity_face_camera_only"] = True


def _project_object(obj, head, radius, group_name):
    old = obj.data
    source_uv = old.uv_layers.get("CanvasUV")
    scale = radius / DESIGN_RADIUS
    # Give separate stroke/fill layers a small true radial offset. It avoids
    # coplanar z fighting while preserving occlusion by the actual head.
    offset = radius * (.0045 + float(obj.get("canvas_order", 0)) * .00012)
    vertices, faces, uvs = [], [], []
    edge_points = 0
    for polygon in old.polygons:
        if len(polygon.loop_indices) != 3:
            raise ValueError("V1 facial emitter must output triangles")
        triangle = []
        for loop_index in polygon.loop_indices:
            vertex = old.vertices[old.loops[loop_index].vertex_index].co
            uv = source_uv.data[loop_index].uv if source_uv else (vertex.x, -vertex.y)
            triangle.append((float(vertex.x), float(-vertex.y), float(uv[0]), float(uv[1])))
        for refined in _refined_triangles(tuple(triangle)):
            base = len(vertices)
            for x_design, y_design, u, v in refined:
                x, z = x_design * scale, -y_design * scale
                radial = math.hypot(x, z)
                # Only tiny silhouette sweat tips can exceed the legacy head
                # radius. Keep them on the real hemisphere, record the fitting
                # correction, and leave its visual acceptance to rendered QA.
                if radial > radius * .997:
                    correction = radius * .997 / radial
                    x *= correction
                    z *= correction
                    edge_points += 1
                y = -math.sqrt(max(0.0, radius * radius - x * x - z * z))
                outward = (radius + offset) / radius
                vertices.append((x * outward, y * outward, z * outward))
                uvs.append((u, v))
            faces.append((base, base + 1, base + 2))
    mesh = bpy.data.meshes.new(obj.name + "_head_surface")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for material in old.materials:
        _camera_only_material(material)
        mesh.materials.append(material)
    layer = mesh.uv_layers.new(name="CanvasUV")
    for polygon in mesh.polygons:
        polygon.use_smooth = True
        for loop_index in polygon.loop_indices:
            layer.data[loop_index].uv = uvs[mesh.loops[loop_index].vertex_index]
    obj.data = mesh
    if old.users == 0:
        bpy.data.meshes.remove(old)
    obj.parent = head
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = (0, 0, 0)
    obj.rotation_euler = (0, 0, 0)
    obj.scale = (1, 1, 1)
    obj.name = "GravityFace_" + group_name + "_" + str(obj.get("canvas_order", 0))
    obj["gravity_face_version"] = FACE_VERSION
    obj["gravity_face_state_group"] = group_name
    obj["gravity_face_projection"] = "head_local_sphere_front_minus_Y"
    obj["gravity_face_source_module"] = "gravity/head_native.py"
    obj["gravity_face_surface_offset"] = offset
    obj["gravity_face_edge_fit_vertices"] = edge_points
    for property_name in ("visible_shadow", "visible_diffuse", "visible_glossy",
                          "visible_transmission", "visible_volume_scatter"):
        if hasattr(obj, property_name):
            setattr(obj, property_name, False)
    return obj


def _build_group(head, radius, name, draw):
    pad = Canvas(name="GravityFace_" + name, depth=0, layer_step=.001,
                 tolerance=.10)
    draw(pad)
    pad.finalize()
    objects = tuple(pad.collection.all_objects)
    for obj in objects:
        if obj.type != "MESH":
            raise TypeError("Facial expression must use authored native mesh paths")
        _project_object(obj, head, radius, name)
        obj.hide_render = True
        obj.hide_viewport = True
    return objects


def _build_curl(head, radius, ink):
    """The V1 curl becomes one real round curve, attached at the crown."""
    path = [.4, -55.7, (-1.5, -65.5, 2.5, -74.6, 10.1, -75.0),
            (17.4, -78.1, 23.7, -72.5, 22.5, -67.4),
            (21.1, -62.8, 14.5, -62.1, 11.3, -65.1)]
    points, _ = legacy._flatten(path, tolerance=.08)
    curve = bpy.data.curves.new("GravityHeadCurlCurve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius * 3.25 / DESIGN_RADIUS
    curve.bevel_resolution = 3
    curve.resolution_u = 4
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    scale = radius / DESIGN_RADIUS
    for point, (x, y) in zip(spline.points, points):
        point.co = (x * scale, -.025 * radius, -y * scale, 1)
    curve.materials.append(ink)
    obj = bpy.data.objects.new("GravityHeadCurl", curve)
    (tuple(head.users_collection) or (bpy.context.scene.collection,))[0].objects.link(obj)
    obj.parent = head
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = (0, 0, 0)
    obj["gravity_face_version"] = FACE_VERSION
    obj["gravity_face_source_module"] = "gravity/head_native.py:draw_head curl"
    obj["gravity_face_attachment"] = "head_local_crown"
    return obj


def build_face(head, materials, radius=.57):
    """Build reusable facial groups on a supplied local-centred spherical head.

    ``materials`` is the shared material dictionary and must contain ``ink``.
    The returned dictionary is passed to :func:`set_expression`. Constant
    visibility keys are enabled by default while traversing global source
    frames. Set ``keyframe_expressions`` False only for a deliberate unsaved
    inspection; geometry is never regenerated.
    """
    radius = float(radius)
    if not math.isfinite(radius) or radius <= 0:
        raise ValueError("Head radius must be positive and finite")
    if head.type != "MESH":
        raise TypeError("build_face expects the real head mesh object")
    if "ink" not in materials:
        raise KeyError("Shared face materials require 'ink'")
    groups, signature_to_group = {}, {}
    for frame, name in ((8058, "rise_pant"), (8068, "rise_eye_lead"),
                        (8070, "rise_grit_early"), (8072, "rise_grit"),
                        (8112, "rise_relax_65"), (8113, "rise_relax_85"),
                        (8114, "rise_relax_full"), (8116, "rise_weary")):
        state = legacy.source_face_state(frame)
        signature_to_group[_state_signature(state)] = name
        groups[name] = _build_group(head, radius, name,
                                   lambda pad, state=state: _draw_rise_state(pad, state))
    for name in ("neutral", "cup_worried", "cup_half_smile", "cup_closed",
                 "lying", "surprised"):
        groups[name] = _build_group(head, radius, name,
                                   lambda pad, name=name: _draw_simple_face(pad, name))
    curl = _build_curl(head, radius, materials["ink"])
    face = {
        "head": head, "radius": radius, "groups": groups,
        "always": (curl,), "signature_to_group": signature_to_group,
        "keyframe_expressions": False, "active": None,
        "objects": tuple(obj for group in groups.values() for obj in group) + (curl,),
        "version": FACE_VERSION,
    }
    head["gravity_face_version"] = FACE_VERSION
    head["gravity_face_local_front"] = "-Y"
    head["gravity_face_reuses_v1"] = "head_native authored feature paths and 8058-8117 timing"
    set_expression(face, 8058)
    face["keyframe_expressions"] = True
    return face


def _select_group(face, frame, shot):
    if shot in ("cup", "cup_reference"):
        if not 7954 <= frame <= 7994:
            raise ValueError("Cup face is authored only for global frames 7954-7994")
        if frame >= 7992:
            return "cup_closed", "source_keys_verified_transition_boundaries_candidate"
        if frame >= 7988:
            return "cup_half_smile", "source_keys_verified_transition_boundaries_candidate"
        if frame >= 7968:
            return "cup_worried", "source_keys_verified_transition_boundaries_candidate"
        return "neutral", "source_keys_verified_transition_boundaries_candidate"
    if shot in ("orbit", "chamber", "pullback", "chamber_pullback"):
        if not 6807 <= frame <= 6892:
            raise ValueError("Lying chamber face is authored only for frames 6807-6892")
        return "lying", "source_clip_sampled_2fps_and_final_key"
    if shot not in ("rise", "rise_wide", "rise_insert", "rise_return"):
        raise ValueError("Unsupported facial shot family: " + str(shot))
    if not 8058 <= frame <= 8265:
        raise ValueError("Rise face is authored only for global frames 8058-8265")
    if frame <= 8117:
        state = legacy.source_face_state(frame)
        return face["signature_to_group"][_state_signature(state)], "v1_source_timing_reused_8058_8117"
    if frame <= 8143:
        return "rise_weary", "insert_head_out_of_crop_state_continues_from_8117"
    # Sparse recovered source keys: F8148 grit, F8178 neutral,
    # F8208 grit, F8238 surprised, F8265 grit. These intermediate event
    # boundaries are explicit candidates pending dense motion comparison.
    if frame <= 8170:
        return "rise_grit", "sparse_source_keys_transition_boundaries_candidate"
    if frame <= 8188:
        return "neutral", "sparse_source_keys_transition_boundaries_candidate"
    if frame <= 8218:
        return "rise_grit", "sparse_source_keys_transition_boundaries_candidate"
    if frame <= 8244:
        return "surprised", "sparse_source_keys_transition_boundaries_candidate"
    return "rise_grit", "sparse_source_keys_transition_boundaries_candidate"


def set_expression(face, frame, shot="rise"):
    """Select a source-timed surface state without moving it in screen space.

    Head rotation/translation belongs to the character rig. This function
    does not edit that transform or camera. The returned name and timing
    status can be copied into render receipts and QA reports.
    """
    if isinstance(frame, bool) or int(frame) != frame:
        raise ValueError("Facial timing requires a global integer source frame")
    frame = int(frame)
    group_name, timing_status = _select_group(face, frame, shot)
    for name, objects in face["groups"].items():
        hidden = name != group_name
        for obj in objects:
            obj.hide_render = hidden
            obj.hide_viewport = hidden
            if face.get("keyframe_expressions"):
                obj.keyframe_insert(data_path="hide_render", frame=frame)
                obj.keyframe_insert(data_path="hide_viewport", frame=frame)
                action = obj.animation_data.action if obj.animation_data else None
                if action is not None and hasattr(action, "fcurves"):
                    for fcurve in action.fcurves:
                        for key in fcurve.keyframe_points:
                            key.interpolation = "CONSTANT"
    for obj in face["always"]:
        obj.hide_render = False
        obj.hide_viewport = False
    face["active"] = group_name
    face["timing_status"] = timing_status
    face["head"]["gravity_face_active_state"] = group_name
    face["head"]["gravity_face_source_frame"] = frame
    face["head"]["gravity_face_timing_status"] = timing_status
    return {"group": group_name, "timing_status": timing_status,
            "source_frame": frame, "shot": shot}
