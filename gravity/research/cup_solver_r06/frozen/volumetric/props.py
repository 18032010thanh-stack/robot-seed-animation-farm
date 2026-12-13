"""Native volumetric props retained from the Gravity V1 source evidence.

The first asset is the small gold food bowl at the chamber aperture in
F7954--7994. The source shows a faceted flared lip, rounded lower body and no
handle. The interior and hidden dimensions are reconstruction hypotheses;
neither the annotated full bounding boxes nor this mesh constitute approval.

Blender 4.3.2 / Cycles. No image input, local rendering, camera calibration or
actor animation is performed here. Local +Z is the open mouth, -Y is the
nominal viewer/finger side. Origin is the middle of the outer vertical bounds.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler, Quaternion, Vector

from .materials import add_outline, linear_rgba, make_toon


VERSION = "gravity_v1_gold_bowl_candidate_1"
SOURCE_FRAMES = (7954, 7969, 7994)
SEGMENTS = 32
FACETS = 8

# (radius/inradius, local Z, blend from circular section to octagonal section).
# Walk from the external bottom centre up the outside, across the thick lip,
# down the inside and finally to the separate internal bottom centre. The
# resulting material shell is closed/manifold while the cavity stays open.
# At the top an inradius of .210 gives a .420-wide vessel; total height .270.
PROFILE = (
    (0.000, -.112, 0.00),
    (.052, -.112, 0.00),
    (.079, -.116, 0.00),
    (.092, -.132, 0.00),
    (.104, -.127, 0.00),
    (.128, -.108, 0.00),
    (.155, -.066, 0.00),
    (.178, -.014, 0.35),
    (.194, +.047, 1.00),
    (.210, +.133, 1.00),
    (.210, +.138, 1.00),
    (.190, +.136, 1.00),
    (.185, +.126, 1.00),
    (.174, +.055, 1.00),
    (.154, -.008, 0.35),
    (.131, -.057, 0.00),
    (.102, -.089, 0.00),
    (.060, -.104, 0.00),
    (0.000, -.104, 0.00),
)


def _radius(radius, angle, polygon_mix):
    """Regular octagon with flat front face, blended into a round lower bowl."""
    sector = 2.0 * math.pi / FACETS
    local = (angle + sector / 2.0) % sector - sector / 2.0
    polygon_radius = radius / math.cos(local)
    return radius + (polygon_radius - radius) * polygon_mix


def _point(radius, z, polygon_mix, angle):
    radius = _radius(radius, angle, polygon_mix)
    return Vector((radius * math.cos(angle), radius * math.sin(angle), z))


def _outer_at(z, angle):
    """Surface point and approximate outward normal for a grip anchor.

    The nominal grips lie below the planar faceted lip. Their positions are
    on the generated radial profile, not detached symmetric wrist offsets.
    """
    for lower, upper in zip(PROFILE[3:10], PROFILE[4:11]):
        if lower[1] <= z <= upper[1] and upper[1] > lower[1]:
            t = (z - lower[1]) / (upper[1] - lower[1])
            radius = lower[0] + (upper[0] - lower[0]) * t
            polygon_mix = lower[2] + (upper[2] - lower[2]) * t
            point = _point(radius, z, polygon_mix, angle)
            dr_dz = (_radius(upper[0], angle, upper[2])
                     - _radius(lower[0], angle, lower[2])) / (upper[1] - lower[1])
            normal = Vector((math.cos(angle), math.sin(angle), -dr_dz)).normalized()
            return point, normal
    raise ValueError("Grip height lies outside the bowl's external wall")


def _camera_ink(backfaces=False):
    """Warm brown prop ink; deliberately contributes no shadow or GI."""
    name = "GRAVITY_VOL_bowl_ink" + ("_backfaces" if backfaces else "")
    old = bpy.data.materials.get(name)
    if old is not None and old.get("gravity_prop_material_version") == VERSION:
        return old
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = linear_rgba("51403a")
    mat["gravity_prop_material_version"] = VERSION
    mat["gravity_image_inputs"] = 0
    mat["gravity_ink_camera_only"] = True
    mat["gravity_hull_backfaces_only"] = bool(backfaces)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    path = nodes.new("ShaderNodeLightPath")
    gate = path.outputs["Is Camera Ray"]
    if backfaces:
        geometry = nodes.new("ShaderNodeNewGeometry")
        sidedness = nodes.new("ShaderNodeMath")
        sidedness.operation = "MULTIPLY"
        links.new(gate, sidedness.inputs[0])
        links.new(geometry.outputs["Backfacing"], sidedness.inputs[1])
        gate = sidedness.outputs[0]
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    transparent.inputs["Color"].default_value = (1, 1, 1, 1)
    color = nodes.new("ShaderNodeEmission")
    color.inputs["Color"].default_value = mat.diffuse_color
    color.inputs["Strength"].default_value = 1.0
    mix = nodes.new("ShaderNodeMixShader")
    links.new(gate, mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(color.outputs[0], mix.inputs[2])
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(mix.outputs[0], output.inputs["Surface"])
    return mat


def _ink_curve(name, points, radius, material, root, collection, cyclic=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 1
    data.bevel_depth = radius
    data.bevel_resolution = 2
    data.use_fill_caps = not cyclic
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, position in zip(spline.points, points):
        point.co = (*position, 1.0)
    spline.use_cyclic_u = cyclic
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.parent = root
    for property_name in ("visible_shadow", "visible_diffuse", "visible_glossy",
                          "visible_transmission", "visible_volume_scatter"):
        setattr(obj, property_name, False)
    obj["gravity_no_outline"] = True
    obj["gravity_prop_role"] = "surface_bound_native_prop_line"
    return obj


def _anchor(name, point, root, collection, normal=None):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.parent = root
    obj.location = point
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = .012
    obj.hide_render = True
    if normal is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = Vector(normal).to_track_quat("Z", "Y")
        obj["gravity_local_surface_normal"] = tuple(normal)
    obj["gravity_prop_role"] = "prop_local_landmark_not_anatomical_side_inference"
    return obj


def build_bowl(materials):
    """Build one gold bowl and return its editable hierarchy/contact anchors.

    Required material key: ``cup``. ``objects`` contains rendered geometry,
    including this asset's thin outline/linework. Do not outline it again.
    ``grip_L`` / ``grip_R`` mean negative/positive *prop-local X*, not an
    inferred anatomical left/right hand in the occluded source footage.

    Nominal geometry: width .420, height .270, origin at Z=.003 relative to
    the profile below. The root starts at (0,0,0); all returned local points
    use the root frame. Uniform scale/trajectory fitting belongs to the caller.
    """
    if "cup" not in materials:
        raise KeyError("build_bowl requires materials['cup']")
    collection = bpy.data.collections.new("GravityGoldBowl")
    bpy.context.scene.collection.children.link(collection)
    root = bpy.data.objects.new("GravityGoldBowlRoot", None)
    collection.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = .08
    root["gravity_prop_version"] = VERSION
    root["gravity_visual_status"] = "CANDIDATE_NOT_REVIEWED"
    root["gravity_reference_image_inputs"] = 0
    root["gravity_source_frames"] = SOURCE_FRAMES
    root["gravity_source_evidence"] = "qa/cup_projection_targets.json"
    root["gravity_shape_evidence"] = "faceted_flared_gold_lip_rounded_body_no_visible_handle"
    root["gravity_uncertainty"] = "hidden_interior_and_depth_inferred; hand_occlusion_limits_full_bbox"
    root["gravity_prop_axes"] = "+Z_opening;-Y_nominal_front;X_sides"

    inner = make_toon(
        "GRAVITY_VOL_bowl_inner",
        ("66482b", "8a683d", "a8884c", "c0a264", "ddc38c"),
        light_direction=(.42, -.40, .82),
        rim_color="ebd09d", rim_strength=.45,
    )
    vertices, rings, faces, material_indices, smoothing = [], [], [], [], []
    # Centre the asymmetric profile's outer bounds without moving the root.
    center_z = .003
    for radius, z, polygon_mix in PROFILE:
        if radius == 0:
            ring = [len(vertices)]
            vertices.append((0.0, 0.0, z - center_z))
        else:
            ring = []
            for i in range(SEGMENTS):
                point = _point(radius, z - center_z, polygon_mix, i * math.tau / SEGMENTS)
                ring.append(len(vertices))
                vertices.append(tuple(point))
        rings.append(ring)
    for band, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(SEGMENTS):
            j = (i + 1) % SEGMENTS
            if len(lower) == 1:
                face = (lower[0], upper[j], upper[i])
            elif len(upper) == 1:
                face = (lower[i], lower[j], upper[0])
            else:
                face = (lower[i], lower[j], upper[j], upper[i])
            faces.append(face)
            material_indices.append(1 if band >= 11 else 0)
            smoothing.append(band < 7 or band >= 14)
    mesh = bpy.data.meshes.new("GravityGoldBowlClosedShellMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(materials["cup"])
    mesh.materials.append(inner)
    for polygon, material_index, smooth in zip(mesh.polygons, material_indices, smoothing):
        polygon.material_index = material_index
        polygon.use_smooth = smooth
    body = bpy.data.objects.new("GravityGoldBowlClosedShell", mesh)
    collection.objects.link(body)
    body.parent = root
    body["gravity_prop_version"] = VERSION
    body["gravity_geometry_role"] = "closed_thick_bowl_shell_with_open_cavity"
    body["gravity_reference_image_inputs"] = 0
    body["gravity_visual_status"] = "CANDIDATE_NOT_REVIEWED"
    body["gravity_outline_thickness"] = .004
    body["gravity_no_outline"] = True
    outline = add_outline(body, .004)
    outline.data.materials.clear()
    outline.data.materials.append(_camera_ink(backfaces=True))
    for polygon in outline.data.polygons:
        polygon.material_index = 0
    outline["gravity_no_outline"] = True
    objects = [body, outline]

    ink = _camera_ink()
    for name, radius, z, polygon_mix, width in (
        ("BowlOuterLipInk", .210, .139, 1.0, .0022),
        ("BowlInnerLipInk", .190, .137, 1.0, .0016),
        ("BowlFootRingInk", .092, -.1325, 0.0, .0013),
    ):
        points = [_point(radius, z - center_z, polygon_mix, i * math.tau / SEGMENTS)
                  for i in range(SEGMENTS)]
        objects.append(_ink_curve(name, points, width, ink, root, collection, cyclic=True))
    # Lines follow the eight actual panel corners. Hidden lines are occluded
    # by the opaque shell; there is no camera-space seam drawing.
    for k in range(FACETS):
        angle = (k + .5) * math.tau / FACETS
        points = []
        for z in (.047, .090, .133):
            point, normal = _outer_at(z, angle)
            point += normal * .0006
            point.z -= center_z
            points.append(point)
        objects.append(_ink_curve("BowlPanelSeam_%02d" % k, points, .0012,
                                  ink, root, collection))

    landmarks = {}
    local_points, local_normals = {}, {}
    for side, angle in (("L", -math.pi / 2 - .56), ("R", -math.pi / 2 + .56)):
        for prefix, z in (("grip", -.035), ("thumb", .106)):
            point, normal = _outer_at(z, angle)
            point.z -= center_z
            name = prefix + "_" + side
            landmarks[name] = _anchor("Bowl_" + name, point, root, collection, normal)
            local_points[name] = tuple(point)
            local_normals[name] = tuple(normal)
    for name, point in {
        "rim_center": (0, 0, .138 - center_z),
        "inner_bottom": (0, 0, -.104 - center_z),
        "support_center": (0, 0, -.132 - center_z),
        "steam_origin": (0, 0, .152 - center_z),
    }.items():
        landmarks[name] = _anchor("Bowl_" + name, point, root, collection)
        local_points[name] = point
    root["gravity_nominal_dimensions"] = (.420, .420, .270)
    root["gravity_grip_definition"] = "surface_contacts;L=negative_local_X;R=positive_local_X"
    return {
        "root": root, "body": body, "objects": objects, "collection": collection,
        "grip_L": landmarks["grip_L"], "grip_R": landmarks["grip_R"],
        "gripL": landmarks["grip_L"], "gripR": landmarks["grip_R"],
        "landmarks": landmarks, "landmarks_local": local_points,
        "grip_normals_local": local_normals, "outline": outline,
        "outline_objects": [], "materials": {"outer": materials["cup"], "inner": inner, "ink": ink},
        "nominal_dimensions": (.420, .420, .270),
        "status": "CANDIDATE_NOT_REVIEWED",
        "limitations": ["interior/depth inferred from occluded source",
                        "hand contact and wall placement require scene fitting",
                        "no actual render or motion approval"],
    }


def set_bowl_pose(root, pos, rotation=(0.0, 0.0, 0.0)):
    """Set a prop-root pose without rebuilding geometry or writing keyframes.

    ``rotation`` accepts XYZ Euler radians (length 3), a wxyz quaternion
    (length 4), or the corresponding mathutils type. The caller owns timing,
    hand constraints and animation keys. Existing root scale is preserved.
    """
    if root.get("gravity_prop_version") != VERSION:
        raise ValueError("Expected a root returned by build_bowl")
    values = tuple(float(value) for value in pos)
    if len(values) != 3 or not all(math.isfinite(value) for value in values):
        raise ValueError("Bowl position needs three finite coordinates")
    if isinstance(rotation, Quaternion):
        quaternion = rotation.copy()
    elif isinstance(rotation, Euler):
        quaternion = rotation.to_quaternion()
    else:
        angles = tuple(float(value) for value in rotation)
        if not all(math.isfinite(value) for value in angles):
            raise ValueError("Bowl rotation must be finite")
        if len(angles) == 3:
            quaternion = Euler(angles, "XYZ").to_quaternion()
        elif len(angles) == 4:
            quaternion = Quaternion(angles)
        else:
            raise ValueError("Bowl rotation needs XYZ Euler or wxyz quaternion")
    if not all(math.isfinite(value) for value in quaternion) or quaternion.magnitude < 1e-12:
        raise ValueError("Bowl rotation requires a nonzero finite quaternion")
    quaternion.normalize()
    root.location = values
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = quaternion
    return root
