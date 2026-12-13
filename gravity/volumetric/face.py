"""Surface-bound facial geometry for the Gravity V1 volumetric candidate.

The head is supplied by ``character.py`` and has its sphere centre at local
origin. Its local front is -Y, right is +X, and crown is +Z. Authored V1
facial paths are tessellated once, attached to semantic surface anchors and
parented to that head. No source image, raster mask, screen-facing billboard,
or per-frame geometry rebuild is used.

R02 replaces the R01 orthographic XY-to-sphere mapping. That mapping enlarged
temple marks close to the silhouette and made the authored eye, brow and mouth
contours acquire different projection distortion. Each semantic feature now
has one fixed head-local longitude/latitude and an arc-length tangent chart.
The same anchors survive expression changes, camera changes and head turns.
Only authored contours change with expression; there is no view-facing patch.
R08 tests one fixed inverse projection metric for the eye, brow and mouth
charts in the rise family. V1 glyphs already contain the authored source-view
foreshortening; this calibration avoids applying that compression twice.
Matrices are baked into head-local geometry at build, never recomputed from
the current camera. R10 changes only the cup closing-lid state construction
and verified source timing; fixed cup pose controls remain unchanged.
Actual source likeness and other views remain unapproved.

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
import bmesh
from mathutils import Matrix, Quaternion

try:
    from ..native_canvas import Canvas
    from .. import head_native as legacy
except ImportError:  # Entry points add gravity/ directly to sys.path.
    from native_canvas import Canvas
    import head_native as legacy


FACE_VERSION = "gravity_v1_r10_source_blink_timing_candidate"
DESIGN_RADIUS = 56.5
FACE_CENTRE_X = 22.0
INK = legacy.INK

# One semantic facial rig, in head-local angular coordinates. These anchors
# were calibrated once against the recovered source F8058 and the actual R01
# GitHub render, with the existing head yaw .29/pitch .035 held fixed. They are
# modelling parameters, not per-frame screen coordinates. R02 still requires
# the cup angle change and the late-rise keys to pass visual/motion review.
# Value: (authored design origin, longitude/latitude radians, arc scale XY).
SURFACE_ANCHORS = {
    "eye_near": ((-15.5, 0.0), (-.220348, .107591), (1.0, 1.0)),
    "eye_far": ((18.0, 0.0), (.401054, .076434), (1.0, 1.0)),
    "brow_near": ((-16.55, -20.1), (-.225457, .425825), (.96, .96)),
    "brow_far": ((17.4, -20.1), (.472566, .403522), (1.0, .96)),
    "mouth": ((.8, 18.35), (.069538, -.220310), (1.0, 1.0)),
    "cheek_near": ((-29.5, 13.0), (-.441468, -.117458), (1.0, 1.0)),
    "cheek_far": ((24.0, 12.1), (.607603, -.146690), (1.0, 1.0)),
    "sweat_large": ((-42.1, -27.0), (-1.316126, .495353), (1.25, .95)),
    "sweat_small": ((-54.0, -8.9), (-1.596526, .143554), (1.35, .70)),
    "sweat_residual": ((-44.4, -26.9), (-1.355, .490), (1.20, 1.0)),
    "vein": ((-26.9, -33.6), (-.931715, .670447), (1.05, 1.0)),
}

# One fixed reference-view tangent metric; stored in head-local authored
# geometry. No per-frame camera-facing projection or contour regeneration.
RISE_CHART_CORRECTIONS = {'eye_near': [[0.9529125094413757, 0.00821476336568594], [0.0, 0.9474360346794128]], 'eye_far': [[1.3470993041992188, -0.0314880795776844], [0.12693631649017334, 0.9603863954544067]], 'brow_near': [[0.9930955767631531, -0.03093755804002285], [0.0, 1.0271269083023071]], 'brow_far': [[1.4121686220169067, -0.39899367094039917], [0.13449223339557648, 1.0086917877197266]], 'mouth': [[1.0577937364578247, 0.13552983105182648], [0.05950090289115906, 1.037960171699524]]}

# Cup has a drawn, view-dependent expression layout. Preserve the shared
# head and rise anchors; cup-only glyphs are shaped once in the same surface
# charts. The pose corrective below is an actual head-local angular rig,
# never a camera-facing patch or a per-frame contour reconstruction.
# Values come from source7954/7969/7994 and actual R03 geometry reprojected
# through the bounded fixed-hatch R04 camera. Rim-occluded far brows have
# higher uncertainty. These are candidates pending actual GitHub review.
CUP_ARC_SCALES = {
    'cup_neutral': {'eye_near': (.88, .78), 'eye_far': (.65, .85),
                    'brow_near': (1., 1.20), 'brow_far': (.36, .60),
                    'mouth': (.96, .78)},
    'cup_worried': {'eye_near': (.84, .84), 'eye_far': (.78, .92),
                    'brow_near': (.91, .93), 'brow_far': (.38, .46),
                    'mouth': (.92, .80)},
    'cup_half_smile': {'eye_near': (.94, .82), 'eye_far': (.94, .86),
                       'brow_near': (.94, 1.27), 'brow_far': (1.01, 1.28),
                       'mouth': (.94, .82)},
    'cup_closed': {'eye_near': (1.02, .81), 'eye_far': (1.07, .84),
                   'brow_near': (.94, 1.27), 'brow_far': (1.01, 1.28),
                   'mouth': (.94, .82)},
}

CUP_ARC_SCALES["cup_low_lid"] = dict(CUP_ARC_SCALES["cup_half_smile"])

# (camera-relative head yaw, feature longitude/latitude correction). These
# continuous pose controls move eyes/brows independently from mouth; a
# single rigid yaw/pitch previously displaced the correct mouth by20px.
CUP_POSE_CONTROLS = (
    (.24, {'eye_near': (.048309, .008356), 'eye_far': (-.024881, .032261),
           'brow_near': (.067479, -.064992), 'brow_far': (-.063681, -.034191),
           'mouth': (-.003458, .011978)}),
    (.52, {'eye_near': (.046478, -.023491), 'eye_far': (-.050828, .012961),
           'brow_near': (.055472, -.106421), 'brow_far': (-.141383, .010629),
           'mouth': (-.040913, -.031008)}),
    (.64, {'eye_near': (.054200, -.037684), 'eye_far': (-.053860, .000516),
           'brow_near': (.068781, -.139938), 'brow_far': (-.152173, -.043282),
           'mouth': (-.034682, -.041763)}),
)


class _FeatureCanvas(Canvas):
    """Tag emitted native contours by anatomical feature before projection.

    The legacy helpers may emit a pupil, its lid and its highlight separately.
    They receive the same semantic anchor, so changing contour topology cannot
    accidentally recenter or rescale one part of an expression.
    """

    _semantic_family = None

    def _emit(self, *args, **kwargs):
        obj = super()._emit(*args, **kwargs)
        if obj is None:
            return None
        xs = [float(v.co.x) for v in obj.data.vertices]
        ys = [float(-v.co.y) for v in obj.data.vertices]
        cx, cy = (min(xs) + max(xs)) * .5, (min(ys) + max(ys)) * .5
        family = self._semantic_family
        if family == "eyes_brows":
            kind = "brow" if cy < -11.0 else "eye"
            feature = kind + ("_near" if cx < 0 else "_far")
        elif family == "cheeks":
            feature = "cheek_near" if cx < 0 else "cheek_far"
        elif family == "sweat":
            feature = "sweat_small" if cx < -50.0 else "sweat_large"
        else:
            feature = family
        if feature not in SURFACE_ANCHORS:
            raise ValueError("Facial contour emitted without semantic anchor: " + str(feature))
        obj["gravity_face_feature"] = feature
        return obj


def _draw_feature(pad, family, draw, *args, **kwargs):
    previous = pad._semantic_family
    pad._semantic_family = family
    try:
        return draw(pad, *args, **kwargs)
    finally:
        pad._semantic_family = previous


def _state_signature(state):
    return json.dumps(state, sort_keys=True, separators=(",", ":"))


def _draw_rise_state(pad, state):
    """Reuse V1 authored features, without the old flat head or background."""
    with legacy._tx(pad, -FACE_CENTRE_X, 0):
        if state["cheeks"]:
            _draw_feature(pad, "cheeks", legacy._pant_cheeks, state["cheeks"])
        if state["eyes"] == "early":
            _draw_feature(pad, "eyes_brows", legacy._pant_eyes, False)
        elif state["eyes"] == "weary":
            _draw_feature(pad, "eyes_brows", legacy._pant_eyes, True)
        elif state["eyes"] == "relax":
            _draw_feature(pad, "eyes_brows", legacy._relaxing_eyes,
                          state["eye_relax"], state["brow_relax"])
        else:
            _draw_feature(pad, "eyes_brows", legacy._grit_eyes,
                          draw_brows=state["brows"] == "grit")
            if state["brows"] == "early":
                _draw_feature(pad, "eyes_brows", legacy._pant_brows, False)
        if state["mouth"] == "pant":
            _draw_feature(pad, "mouth", legacy._pant_mouth, state["weary"])
        else:
            _draw_feature(pad, "mouth", legacy._grit_mouth)
    # Forehead/temple contours have their own semantic origin and arc chart.
    if state["vein"] != "none":
        _draw_feature(pad, "vein", legacy._anger_mark, small=state["vein"] == "small")
    if state["sweat"] == "pair":
        _draw_feature(pad, "sweat", legacy._sweat_marks, True)
    elif state["sweat"] == "reduced":
        _draw_feature(pad, "sweat", legacy._sweat_marks, True,
                      large_scale=.55, small_drop=False)
    elif state["sweat"] == "tiny":
        _draw_feature(pad, "sweat_residual", legacy._sweat_marks, False)


def _draw_heavy_eyes(pad, blink=0.0, close_from_top=False):
    """Cup/lying source: heavy graphic upper lids and compact pupils."""
    blink = min(1.0, max(0.0, float(blink)))
    for x in (-18.0, 18.0):
        if blink >= .99:
            pad.line([x - 6.6, -2.1,
                      (x - 3.8, 1.1, x + 3.4, 1.5, x + 6.4, -2.0)],
                     INK, 2.6)
            continue
        height = 11.6 * (1.0 - blink)
        # A closing upper lid descends; the pupil bottom remains anchored.
        top = -4.6 + (11.6 * blink if close_from_top else 0.0)
        pad.path([x - 5.5, top, (x + 5.6, top),
                  (x + 5.3, top + height * .73,
                   x + 2.7, top + height,
                   x, top + height),
                  (x - 3.1, top + height,
                   x - 5.1, top + height * .66,
                   x - 5.5, top), "Z"], INK, None)
        pad.line([x - 7.0, top - .7, (x + 6.8, top - .7)], INK, 2.8)
        if blink < .4:
            # Tiny cool highlight, not a large white eyeball.
            pad.el(x + 1.3, -3.2, 1.0, .46, "b1abbc", None)


def _brow_paths(mood):
    if mood == "calm":
        return (([-29, -22, (-24, -24.3, -17, -25.3, -11, -24.8)], 3.1),
                ([11, -24.8, (17, -25.3, 24, -24.3, 29, -22)], 3.1))
    elif mood == "worried":
        return (([-29, -19, (-24, -21.6, -16, -25.0, -10, -27)], 3.2),
                ([10, -27, (16, -25.0, 24, -21.6, 29, -19)], 3.2))
    else:
        return (([-28, -22, (-11, -24)], 3.2),
                ([11, -24, (28, -22)], 3.2))


def _draw_brows(pad, mood):
    for path, pen in _brow_paths(mood):
        pad.line(path, INK, pen)


def _draw_simple_face(pad, kind):
    pad._semantic_family = "eyes_brows"
    if kind == "surprised":
        _draw_brows(pad, "worried")
        for x in (-18, 18):
            pad.el(x, -1, 3.5, 5.8, INK, None)
            pad.el(x + .8, -2.7, .85, 1.15, "b8b3c3", None)
    elif kind == "cup_closed":
        _draw_heavy_eyes(pad, 1.0)
        _draw_brows(pad, "calm")
    elif kind in ("cup_half_smile", "cup_low_lid"):
        _draw_heavy_eyes(pad, .40 if kind == "cup_half_smile" else .78, close_from_top=True)
        _draw_brows(pad, "calm")
    else:
        _draw_heavy_eyes(pad)
        _draw_brows(pad, "worried" if kind in ("cup_worried", "lying") else "neutral")
    pad._semantic_family = "mouth"
    if kind in ("cup_closed", "cup_half_smile", "cup_low_lid"):
        pad.line([-6.0, 16.8, (-2.2, 19.3, 2.7, 19.4, 6.1, 16.8)], INK, 2.9)
    elif kind == "lying":
        pad.line([-5.5, 19.6, (-4.5, 14.0, 2.8, 13.5, 6.3, 17.8)], INK, 2.7)
    else:
        pad.line([-5.0, 17.0, (5.0, 17.0)], INK, 2.8)
    pad._semantic_family = None


def _midpoint(a, b):
    return tuple((x + y) * .5 for x, y in zip(a, b))


def _refined_triangles(triangle, max_edge=3.4, depth=0):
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


def _surface_point(x_design, y_design, feature, radius, group_name=None,
                   arc_scale_override=None):
    """Exponential-map an authored contour around one fixed spherical anchor.

    Arc length, unlike orthographic X/Y projection, has a bounded derivative
    at the head silhouette. A temple drop keeps its authored size in model
    space, and can naturally foreshorten or disappear behind the real head.
    No camera or source-frame argument is accepted here.
    """
    (origin_x, origin_y), (longitude, latitude), (scale_x, scale_y) = SURFACE_ANCHORS[feature]
    sl, cl = math.sin(longitude), math.cos(longitude)
    sp, cp = math.sin(latitude), math.cos(latitude)
    normal = (sl * cp, -cl * cp, sp)
    tangent_x = (cl, sl, 0.0)
    tangent_z = (-sl * sp, cl * sp, cp)
    dx, dy = x_design - origin_x, y_design - origin_y
    if group_name and group_name.startswith("rise_") and feature in RISE_CHART_CORRECTIONS:
        chart = RISE_CHART_CORRECTIONS[feature]
        dx, dy = chart[0][0]*dx + chart[0][1]*dy, chart[1][0]*dx + chart[1][1]*dy
    u = dx * scale_x / DESIGN_RADIUS
    v = -dy * scale_y / DESIGN_RADIUS
    cup_scale = (arc_scale_override if arc_scale_override is not None else
                 CUP_ARC_SCALES.get(group_name, {}).get(feature, (1.0, 1.0)))
    u *= cup_scale[0]
    v *= cup_scale[1]
    angle = math.hypot(u, v)
    cosine = math.cos(angle)
    sinc = math.sin(angle) / angle if angle > 1.e-10 else 1.0
    return tuple(radius * (cosine * n + sinc * (u * tx + v * tz))
                 for n, tx, tz in zip(normal, tangent_x, tangent_z))


def _project_object(obj, head, radius, group_name):
    old = obj.data
    source_uv = old.uv_layers.get("CanvasUV")
    feature = obj["gravity_face_feature"]
    # Give separate stroke/fill layers a small true radial offset. It avoids
    # coplanar z fighting while preserving occlusion by the actual head.
    offset = radius * (.0045 + float(obj.get("canvas_order", 0)) * .00012)
    vertices, faces, uvs, vertex_ids = [], [], [], {}
    for polygon in old.polygons:
        if len(polygon.loop_indices) != 3:
            raise ValueError("V1 facial emitter must output triangles")
        triangle = []
        for loop_index in polygon.loop_indices:
            vertex = old.vertices[old.loops[loop_index].vertex_index].co
            uv = source_uv.data[loop_index].uv if source_uv else (vertex.x, -vertex.y)
            triangle.append((float(vertex.x), float(-vertex.y), float(uv[0]), float(uv[1])))
        for refined in _refined_triangles(tuple(triangle)):
            face = []
            for x_design, y_design, u, v in refined:
                # Preserve UV seams, but share identical contour/refinement
                # vertices. R01 stored three copies for every triangle.
                key = tuple(round(value, 8) for value in (x_design, y_design, u, v))
                index = vertex_ids.get(key)
                if index is None:
                    index = len(vertices)
                    vertex_ids[key] = index
                    vertices.append(_surface_point(x_design, y_design, feature, radius + offset, group_name))
                    uvs.append((u, v))
                face.append(index)
            if len(set(face)) == 3:
                faces.append(tuple(face))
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
    obj["gravity_face_projection"] = "head_local_semantic_anchor_arc_length_exponential_map"
    obj["gravity_face_source_module"] = "gravity/head_native.py"
    obj["gravity_face_surface_offset"] = offset
    obj["gravity_face_design_anchor"] = SURFACE_ANCHORS[feature][0]
    obj["gravity_face_anchor_radians"] = SURFACE_ANCHORS[feature][1]
    obj["gravity_face_arc_scale"] = SURFACE_ANCHORS[feature][2]
    obj["gravity_face_fixed_metric"] = [value for row in
        (RISE_CHART_CORRECTIONS.get(feature, ((1.,0.),(0.,1.)))
         if group_name.startswith("rise_") else ((1.,0.),(0.,1.))) for value in row]
    obj['gravity_face_cup_glyph_scale'] = CUP_ARC_SCALES.get(group_name, {}).get(feature, (1., 1.))
    obj["gravity_face_role"] = "surface_mark"
    obj["gravity_face_edge_fit_vertices"] = 0
    for property_name in ("visible_shadow", "visible_diffuse", "visible_glossy",
                          "visible_transmission", "visible_volume_scatter"):
        if hasattr(obj, property_name):
            setattr(obj, property_name, False)
    return obj


def _round_brow_cap(curve_object, point, stroke_radius, ink, endpoint):
    """A real round endpoint inheriting the brow's head-local rotation."""
    mesh = bpy.data.meshes.new(curve_object.name + "_cap_mesh_" + str(endpoint))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=stroke_radius)
    bm.to_mesh(mesh)
    bm.free()
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.append(ink)
    cap = bpy.data.objects.new(curve_object.name + "_cap_" + str(endpoint), mesh)
    curve_object.users_collection[0].objects.link(cap)
    cap.parent = curve_object
    cap.matrix_parent_inverse = Matrix.Identity(4)
    cap.location = point
    cap["gravity_face_state_group"] = curve_object["gravity_face_state_group"]
    cap["gravity_face_feature"] = curve_object["gravity_face_feature"]
    cap["gravity_face_version"] = FACE_VERSION
    cap["gravity_face_role"] = "round_brow_endpoint"
    cap["gravity_brow_endpoint"] = endpoint
    return cap


def _build_round_cup_brows(head, radius, name, collection, ink):
    """Separate authored centreline shape from real 3D pen radius.

    R04 F7954/7969/7974 actual GitHub images show hairline far brows even
    where bbox projection passed. Scaling a complete flat glyph shrank its
    ink as well as its extent. The source F7974 instead has a thick rounded
    stroke. Reuse the authored centreline, round pen and the unchanged R04
    angular controls; the head itself performs occlusion. This candidate does
    not establish the original renderer or its exact pen construction.
    """
    mood = ("calm" if name in ("cup_closed", "cup_half_smile", "cup_low_lid") else
            "worried" if name == "cup_worried" else "neutral")
    objects = []
    for feature, (path, pen) in zip(("brow_near", "brow_far"), _brow_paths(mood)):
        points, _ = legacy._flatten(path, tolerance=.05)
        # Subdivide straight segments too: a long chord would enter the head.
        samples = [points[0]]
        for a, b in zip(points, points[1:]):
            steps = max(1, int(math.ceil(math.dist(a, b) / .7)))
            samples.extend(tuple(a[k] + (b[k] - a[k]) * i / steps for k in (0, 1))
                           for i in range(1, steps + 1))
        curve = bpy.data.curves.new("GravityFace_" + name + "_" + feature, "CURVE")
        curve.dimensions = "3D"
        curve.resolution_u = 1
        curve.bevel_depth = radius * (pen * .5) / DESIGN_RADIUS
        curve.bevel_resolution = 3
        curve.use_fill_caps = True
        spline = curve.splines.new("POLY")
        spline.points.add(len(samples) - 1)
        offset = radius * .0045
        for control, (x, y) in zip(spline.points, samples):
            control.co = (*_surface_point(x, y, feature, radius + offset, name), 1.)
        curve.materials.append(ink)
        obj = bpy.data.objects.new(curve.name, curve)
        collection.objects.link(obj)
        obj.parent = head
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj["gravity_face_version"] = FACE_VERSION
        obj["gravity_face_state_group"] = name
        obj["gravity_face_feature"] = feature
        obj["gravity_face_role"] = "round_surface_brow"
        obj["gravity_face_surface_offset"] = offset
        obj["gravity_face_projection"] = "head_surface_centreline_independent_round_pen"
        obj["gravity_face_design_anchor"] = SURFACE_ANCHORS[feature][0]
        obj["gravity_face_anchor_radians"] = SURFACE_ANCHORS[feature][1]
        obj["gravity_brow_design_points"] = json.dumps(samples, separators=(",", ":"))
        obj["gravity_brow_head_radius"] = radius
        obj["gravity_brow_stroke_radius"] = curve.bevel_depth
        obj["gravity_brow_original_pen_design_units"] = pen
        obj["gravity_brow_control_provenance"] = "R04 actual F7954/7969/7974; source F7974 rounded broad far brow; angular anchors unchanged"
        obj["gravity_brow_control_uncertainty"] = "Source rim bounds F7954/7969 uncertain 6-7px; length recovery yaw .52-.40 is bounded candidate, not unique recovery"
        objects.append(obj)
        for endpoint, control in ((0, spline.points[0]), (1, spline.points[-1])):
            objects.append(_round_brow_cap(obj, control.co[:3], curve.bevel_depth, ink, endpoint))
    for obj in objects:
        for property_name in ("visible_shadow", "visible_diffuse", "visible_glossy",
                              "visible_transmission", "visible_volume_scatter"):
            if hasattr(obj, property_name):
                setattr(obj, property_name, False)
    return objects


def _set_round_brow_shape(obj, head_view_yaw, frame, keyframe):
    """Deform a fixed centreline topology, without scaling its round pen.

    The R04 worried glyph retained a shortened far brow until F7987. Source
    F7974 already reveals a broad rounded brow. Restore the authored extent
    continuously with head turn; no screen positions or camera fit enter the
    surface map. The .52--.40 angular interval is provisional art direction.
    """
    name, feature = obj["gravity_face_state_group"], obj["gravity_face_feature"]
    scale = CUP_ARC_SCALES[name][feature]
    if name == "cup_worried" and feature == "brow_far":
        t = max(0., min(1., (.52 - head_view_yaw) / .12))
        t = t * t * (3. - 2. * t)
        scale = tuple(value + (1. - value) * t for value in scale)
    radius = obj["gravity_brow_head_radius"] + obj["gravity_face_surface_offset"]
    points = json.loads(obj["gravity_brow_design_points"])
    spline = obj.data.splines[0]
    for control, (x, y) in zip(spline.points, points):
        control.co = (*_surface_point(x, y, feature, radius, name, scale), 1.)
        if keyframe:
            control.keyframe_insert(data_path="co", frame=frame)
    for cap in obj.children:
        endpoint = int(cap["gravity_brow_endpoint"])
        cap.location = spline.points[0 if endpoint == 0 else -1].co[:3]
        if keyframe:
            cap.keyframe_insert(data_path="location", frame=frame)
    obj["gravity_brow_active_centreline_scale"] = scale


def _build_group(head, radius, name, draw, ink=None):
    pad = _FeatureCanvas(name="GravityFace_" + name, depth=0, layer_step=.001,
                         tolerance=.10)
    draw(pad)
    pad.finalize()
    objects = []
    for obj in tuple(pad.collection.all_objects):
        if obj.type != "MESH":
            raise TypeError("Facial expression must use authored native mesh paths")
        if name.startswith("cup_") and obj.get("gravity_face_feature", "").startswith("brow_"):
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
            continue
        _project_object(obj, head, radius, name)
        objects.append(obj)
    if name.startswith("cup_"):
        objects.extend(_build_round_cup_brows(head, radius, name, pad.collection, ink))
    for obj in objects:
        obj.hide_render = True
        obj.hide_viewport = True
    return tuple(objects)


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
    obj["gravity_face_role"] = "crown_curl"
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
    cup_ink = materials["ink"].copy()
    cup_ink.name = "GravityCupBrowCameraInk"
    _camera_only_material(cup_ink)
    groups, signature_to_group = {}, {}
    for frame, name in ((8058, "rise_pant"), (8068, "rise_eye_lead"),
                        (8070, "rise_grit_early"), (8072, "rise_grit"),
                        (8112, "rise_relax_65"), (8113, "rise_relax_85"),
                        (8114, "rise_relax_full"), (8116, "rise_weary")):
        state = legacy.source_face_state(frame)
        signature_to_group[_state_signature(state)] = name
        groups[name] = _build_group(head, radius, name,
                                   lambda pad, state=state: _draw_rise_state(pad, state))
    for name in ("neutral", "cup_neutral", "cup_worried", "cup_half_smile", "cup_low_lid", "cup_closed",
                 "lying", "surprised"):
        groups[name] = _build_group(head, radius, name,
                                   lambda pad, name=name: _draw_simple_face(pad, name), cup_ink)
    curl = _build_curl(head, radius, materials["ink"])
    face = {
        "head": head, "radius": radius, "groups": groups,
        "always": (curl,), "signature_to_group": signature_to_group,
        "keyframe_expressions": False, "active": None,
        "objects": tuple(obj for group in groups.values() for obj in group) + (curl,),
        "version": FACE_VERSION,
    }
    face["stats"] = {
        "expression_groups": len(groups),
        "surface_objects": sum(len(objects) for objects in groups.values()),
        "surface_vertices": sum(len(obj.data.vertices) for objects in groups.values()
                                for obj in objects if obj.type == "MESH"),
        "surface_triangles": sum(len(obj.data.polygons) for objects in groups.values()
                                 for obj in objects if obj.type == "MESH"),
        "cup_brow_curves": sum(obj.type == "CURVE" for objects in groups.values() for obj in objects),
        "semantic_anchors": len(SURFACE_ANCHORS),
        "rise_fixed_metric_calibration_frame": 8087,
        "rise_fixed_metric_is_live_camera_dependent": False,
        "head_meshes_created_by_face_module": 0,
        "always_visible_curves": 1,
        "per_frame_geometry_rebuilds": 0,
        "projection": "fixed_semantic_surface_arc_charts_plus_cup_head_local_pose_controls",
        "cup_pose_controls": "continuous_camera_relative_head_yaw; immutable_surface_glyphs",
        "cup_brow_pen": "constant_world_radius; centreline_length_independent; real_head_occlusion",
        "validation": "R08_RISE_METRIC_CHARTS_REQUIRE_GITHUB_KEYS_AND_MOTION",
    }
    head["gravity_face_version"] = FACE_VERSION
    head["gravity_face_local_front"] = "-Y"
    head["gravity_face_reuses_v1"] = "head_native authored feature paths and 8058-8117 timing"
    head["gravity_face_structure"] = json.dumps(face["stats"], sort_keys=True)
    head["gravity_face_anchor_calibration"] = "rise_R08_fixed_metric_at8087; cup_R04_controls_preserved; multiview_QA_pending"
    set_expression(face, 8058)
    face["keyframe_expressions"] = True
    return face


def _select_group(face, frame, shot):
    if shot in ("cup", "cup_reference"):
        if not 7954 <= frame <= 7994:
            raise ValueError("Cup face is authored only for global frames 7954-7994")
        if frame >= 7991:
            return "cup_closed", "dense_source_boundary_7987_7994_geometry_pending"
        if frame >= 7990:
            return "cup_low_lid", "dense_source_boundary_7987_7994_geometry_pending"
        if frame >= 7989:
            return "cup_half_smile", "dense_source_boundary_7987_7994_geometry_pending"
        if frame >= 7968:
            return "cup_worried", "source_keys_verified_transition_boundaries_candidate"
        return "cup_neutral", "source_keys_verified_transition_boundaries_candidate"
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


def _cup_pose_rotation(feature, head_view_yaw):
    """Continuous local angular control; rotations preserve radial binding."""
    if feature not in CUP_POSE_CONTROLS[0][1]:
        return Quaternion((1., 0., 0., 0.))
    if head_view_yaw <= CUP_POSE_CONTROLS[0][0]:
        delta = CUP_POSE_CONTROLS[0][1][feature]
    elif head_view_yaw >= CUP_POSE_CONTROLS[-1][0]:
        delta = CUP_POSE_CONTROLS[-1][1][feature]
    else:
        for (a, pa), (b, pb) in zip(CUP_POSE_CONTROLS, CUP_POSE_CONTROLS[1:]):
            if a <= head_view_yaw <= b:
                t = (head_view_yaw-a)/(b-a)
                t = t*t*(3.-2.*t)
                delta = tuple(x+(y-x)*t for x, y in zip(pa[feature], pb[feature]))
                break
    longitude = SURFACE_ANCHORS[feature][1][0]
    tangent = (math.cos(longitude), math.sin(longitude), 0.)
    return Quaternion((0, 0, 1), delta[0]) @ Quaternion(tangent, -delta[1])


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
    is_cup = shot in ('cup', 'cup_reference')
    if is_cup:
        from .cup_stage import cup_state
        stage = cup_state(frame)
        head_view_yaw = stage['head_world_yaw'] + math.atan2(
            stage['camera']['forward'][0], stage['camera']['forward'][1])
    # Include any later child/shell copy carrying an expression-group tag.
    # In the present driver actor outline shells are built BEFORE build_face,
    # so face groups contain native fill/stroke meshes and no outline clones.
    owned = {obj.name: obj for objects in face["groups"].values() for obj in objects}
    for obj in face["head"].children_recursive:
        if obj.get("gravity_face_state_group") is not None:
            owned[obj.name] = obj
    visible_groups, visible_objects = set(), []
    for obj in owned.values():
        name = obj.get("gravity_face_state_group")
        hidden = name != group_name
        obj.hide_render = hidden
        obj.hide_viewport = hidden
        obj.rotation_mode = 'QUATERNION'
        feature = obj.get('gravity_face_feature')
        is_brow_cap = obj.get("gravity_face_role") == "round_brow_endpoint"
        obj.rotation_quaternion = (_cup_pose_rotation(feature, head_view_yaw)
                                   if is_cup and not is_brow_cap else Quaternion((1., 0., 0., 0.)))
        if is_cup and obj.get("gravity_face_role") == "round_surface_brow":
            _set_round_brow_shape(obj, head_view_yaw, frame,
                                 bool(face.get("keyframe_expressions")))
        if not hidden:
            visible_groups.add(name)
            visible_objects.append(obj)
        if face.get("keyframe_expressions"):
            obj.keyframe_insert(data_path="hide_render", frame=frame)
            obj.keyframe_insert(data_path="hide_viewport", frame=frame)
            obj.keyframe_insert(data_path='rotation_quaternion', frame=frame)
            action = obj.animation_data.action if obj.animation_data else None
            if action is not None and hasattr(action, "fcurves"):
                for fcurve in action.fcurves:
                    for key in fcurve.keyframe_points:
                        key.interpolation = ("CONSTANT" if fcurve.data_path in
                                             ('hide_render', 'hide_viewport') else 'LINEAR')
    if visible_groups != {group_name} or not visible_objects:
        raise RuntimeError("Exactly one complete facial expression group must be visible")
    for obj in face["always"]:
        obj.hide_render = False
        obj.hide_viewport = False
    face["active"] = group_name
    face["timing_status"] = timing_status
    face["head"]["gravity_face_active_state"] = group_name
    face["head"]["gravity_face_source_frame"] = frame
    face["head"]["gravity_face_timing_status"] = timing_status
    face["head"]["gravity_face_visible_group_count"] = len(visible_groups)
    face["head"]["gravity_face_active_surface_objects"] = len(visible_objects)
    face["head"]["gravity_face_inactive_surface_objects"] = len(owned) - len(visible_objects)
    return {"group": group_name, "timing_status": timing_status,
            "source_frame": frame, "shot": shot,
            "visible_group_count": len(visible_groups),
            "active_surface_objects": len(visible_objects),
            "surface_rig_version": FACE_VERSION}
