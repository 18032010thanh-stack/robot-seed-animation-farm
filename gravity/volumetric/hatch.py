"""A real recessed dispenser hatch for the Gravity V1 cup-shot candidate.

Source evidence: F7954/F7994 and qa/cup_projection_targets.json. Four round
corner bolts, a blue-grey metal border and a warm tan pane are visible. Hidden
depth is inferred. This module builds native geometry and can cut an opening
in the explicit runtime room-object list; it never changes the wide V1 source.

Contract: center is the OUTER FRONT frame-plane centre. right x up = normal;
normal points into the room. The cavity extends along -normal. Local X/Y/Z
are respectively right/up/outward. No image inputs or rendering occur here.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

from .materials import add_outline, linear_rgba, make_toon


VERSION = "gravity_v1_cup_hatch_candidate_1"


def _vector(value, name):
    numbers = tuple(float(v) for v in value)
    if len(numbers) != 3 or not all(math.isfinite(v) for v in numbers):
        raise ValueError(name + " must contain three finite coordinates")
    return Vector(numbers)


def _contract(config):
    center = _vector(config["center"], "center")
    normal = _vector(config["normal"], "normal")
    right = _vector(config["right"], "right")
    up = _vector(config["up"], "up")
    if min(normal.length, right.length, up.length) < 1e-8:
        raise ValueError("Hatch basis vectors must be nonzero")
    normal.normalize(); right.normalize(); up.normalize()
    if max(abs(normal.dot(right)), abs(normal.dot(up)), abs(right.dot(up))) > 1e-4:
        raise ValueError("Hatch basis must be orthogonal")
    if right.cross(up).dot(normal) < .9999:
        raise ValueError("Hatch contract requires right x up = outward normal")
    width, height, depth = (float(config[k]) for k in ("width", "height", "depth"))
    if not all(math.isfinite(v) and v > 0 for v in (width, height, depth)):
        raise ValueError("Hatch width/height/depth must be positive and finite")
    inner_width = float(config.get("inner_width", width * .80))
    inner_height = float(config.get("inner_height", height * .74))
    if not (0 < inner_width < width and 0 < inner_height < height):
        raise ValueError("Hatch opening must lie strictly inside the frame")
    tolerance = float(config.get("aperture_plane_tolerance", .05))
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Aperture plane tolerance must be positive")
    # Total clearance is .004 by default. The metal annulus still determines
    # the smaller optical opening; removing pigment under its whole footprint
    # prevents ordered wall paint from sitting in front of a flush frame.
    clearance = float(config.get("installation_clearance_per_side", .002))
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("Hatch installation clearance must be nonnegative")
    return dict(center=center, normal=normal, right=right, up=up,
                width=width, height=height, depth=depth,
                inner_width=inner_width, inner_height=inner_height,
                cut_width=width+2*clearance, cut_height=height+2*clearance,
                clearance=clearance, tolerance=tolerance)


def _root_matrix(c):
    right, up, normal, center = (c[k] for k in ("right", "up", "normal", "center"))
    return Matrix(((right.x, up.x, normal.x, center.x),
                   (right.y, up.y, normal.y, center.y),
                   (right.z, up.z, normal.z, center.z),
                   (0, 0, 0, 1)))


def _rect(width, height, z):
    return [(-width/2, -height/2, z), (width/2, -height/2, z),
            (width/2, height/2, z), (-width/2, height/2, z)]


def _mesh(name, vertices, faces, materials, indices, root, collection):
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces); mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
        polygon.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj); obj.parent = root
    obj["gravity_hatch_version"] = VERSION
    obj["gravity_reference_image_inputs"] = 0
    obj["gravity_no_outline"] = True
    return obj


def _pane_material():
    name = "GRAVITY_VOL_hatch_warm_pane"
    existing = bpy.data.materials.get(name)
    if existing is not None and existing.get("gravity_hatch_version") == VERSION:
        return existing
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    mat["gravity_hatch_version"] = VERSION
    mat["gravity_image_inputs"] = 0
    mat["gravity_emission_role"] = "warm_tan_recessed_pane_native_surface"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    coordinates = nodes.new("ShaderNodeTexCoord")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coordinates.outputs["Generated"], separate.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    ramp.color_ramp.elements[0].color = linear_rgba("e5b17b")
    ramp.color_ramp.elements[1].color = linear_rgba("d49f6e")
    links.new(separate.outputs["Y"], ramp.inputs[0])
    emission = nodes.new("ShaderNodeEmission")
    emission.name = "Hatch pane emission"
    emission.inputs["Strength"].default_value = 1.0
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(emission.outputs[0], output.inputs["Surface"])
    mat.diffuse_color = linear_rgba("d8a571")
    return mat


def _line(name, points, radius, ink, root, collection, cyclic=True):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"; data.bevel_depth = radius; data.bevel_resolution = 1
    spline = data.splines.new("POLY"); spline.points.add(len(points)-1)
    for target, point in zip(spline.points, points):
        target.co = (*point, 1.0)
    spline.use_cyclic_u = cyclic
    data.materials.append(ink)
    obj = bpy.data.objects.new(name, data); collection.objects.link(obj); obj.parent = root
    for key in ("visible_shadow", "visible_diffuse", "visible_glossy",
                "visible_transmission", "visible_volume_scatter"):
        setattr(obj, key, False)
    obj["gravity_no_outline"] = True
    return obj


def build_hatch(scene, required_hatch, materials):
    """Build the contracted aperture frame, reveal, recessed pane and 4 bolts.

    This function does not cut or mutate the room. For the cup scene only,
    separately call ``carve_aperture(room['objects'], required_hatch)`` so the
    retained wall pigment cannot cover the pane behind the front plane.
    The return contains native render objects and an explicit candidate status.
    """
    if "ink" not in materials:
        raise KeyError("build_hatch requires materials['ink']")
    c = _contract(required_hatch)
    collection = bpy.data.collections.new("GravityCupHatch")
    scene.collection.children.link(collection)
    root = bpy.data.objects.new("GravityCupHatchRoot", None)
    collection.objects.link(root); root.matrix_world = _root_matrix(c)
    root["gravity_hatch_version"] = VERSION
    root["gravity_source_frames"] = (7954, 7994)
    root["gravity_reference_image_inputs"] = 0
    root["gravity_visual_status"] = "CANDIDATE_NOT_REVIEWED"
    root["gravity_hatch_contract"] = "front_center;right_x_up=normal;recess=-normal"
    root["gravity_depth_status"] = "inferred_not_source_measured"
    root["gravity_background_fit"] = required_hatch.get("fit", "candidate_requires_source_comparison")
    root["gravity_opening_ratio"] = (c["inner_width"]/c["width"], c["inner_height"]/c["height"])

    front = make_toon("GRAVITY_VOL_hatch_frame",
        ("2b3244", "363f54", "454d62", "59647b", "727d94"),
        light_direction=(.42, -.40, .82))
    reveal = make_toon("GRAVITY_VOL_hatch_reveal",
        ("403b4a", "5a4d58", "7d696c", "b39b89", "e1c9ae"),
        light_direction=(.42, -.40, .82))
    edge = make_toon("GRAVITY_VOL_hatch_edge",
        ("242a3d", "30384e", "424b61", "596179", "707b90"),
        light_direction=(.42, -.40, .82))
    bolt_mat = make_toon("GRAVITY_VOL_hatch_bolts",
        ("535b70", "656e83", "838ba0", "9ba3b4", "b1b8c5"),
        light_direction=(.42, -.40, .82))
    width, height, depth = c["width"], c["height"], c["depth"]
    iw, ih = c["inner_width"], c["inner_height"]
    vertices = _rect(width, height, 0) + _rect(iw, ih, 0)
    vertices += _rect(width, height, -depth) + _rect(iw, ih, -depth)
    faces, indices = [], []
    for i in range(4):
        j = (i+1) % 4
        faces += [(i, j, 4+j, 4+i), (8+j, 8+i, 12+i, 12+j),
                  (j, i, 8+i, 8+j), (4+i, 4+j, 12+j, 12+i)]
        indices += [0, 2, 2, 1]
    frame = _mesh("GravityCupHatchClosedFrame", vertices, faces,
                  [front, reveal, edge], indices, root, collection)
    frame["gravity_geometry_role"] = "closed_metal_annulus_with_real_reveal_hole"
    bevel = frame.modifiers.new("Small physical frame chamfer", "BEVEL")
    bevel.width = min(.0035, (width-iw)*.04, (height-ih)*.04, depth*.04)
    bevel.segments = 1; bevel.limit_method = "ANGLE"; bevel.angle_limit = .6
    bevel.use_clamp_overlap = True
    outline = add_outline(frame, .003)
    outline["gravity_no_outline"] = True
    objects = [frame, outline]
    # A closed thin pane sits at the back of the real tunnel. Only its front
    # emits; its sides/back use the opaque frame-edge material.
    pane_front, pane_back = -depth+.003, -depth-.009
    pane_vertices = _rect(iw+.008, ih+.008, pane_front) + _rect(iw+.008, ih+.008, pane_back)
    pane_faces = [(0,1,2,3), (7,6,5,4), (1,0,4,5), (2,1,5,6), (3,2,6,7), (0,3,7,4)]
    pane = _mesh("GravityCupHatchRecessedPane", pane_vertices, pane_faces,
                 [_pane_material(), edge], [0,1,1,1,1,1], root, collection)
    pane["gravity_geometry_role"] = "closed_recessed_emissive_pane_front_only"
    objects.append(pane)
    objects.append(_line("HatchOpeningEdge", _rect(iw, ih, .001), .0016,
                         materials["ink"], root, collection))
    # Four bolts are visible in F7994; no unseen extra fasteners or slots.
    bolts = []
    bx, by = (width+iw)/4, (height+ih)/4
    radius = min(.020, (width-iw)*.14, (height-ih)*.12)
    for k, (x, y) in enumerate(((-bx,-by), (bx,-by), (bx,by), (-bx,by))):
        segments = 24
        ring = [(x+radius*math.cos(i*math.tau/segments),
                 y+radius*math.sin(i*math.tau/segments)) for i in range(segments)]
        verts = [(a,b,.003) for a,b in ring] + [(a,b,.013) for a,b in ring]
        fs = [tuple(reversed(range(segments))), tuple(range(segments, segments*2))]
        fs += [(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
        bolt = _mesh("HatchCornerBolt_%02d" % k, verts, fs,
                     [bolt_mat, edge], [1,0]+[1]*segments, root, collection)
        bolt["gravity_geometry_role"] = "round_plain_bolt_head_source_visible"
        bolts.append(bolt); objects.append(bolt)
        objects.append(_line("HatchBoltInk_%02d" % k,
                             [(a,b,.0138) for a,b in ring], .0013,
                             materials["ink"], root, collection))
    return {
        "root": root, "objects": objects, "frame": frame, "pane": pane,
        "bolts": bolts, "collection": collection,
        "status": "HATCH_CANDIDATE_NOT_VISUALLY_APPROVED",
        "aperture": {"center": tuple(c["center"]), "normal": tuple(c["normal"]),
                     "right": tuple(c["right"]), "up": tuple(c["up"]),
                     "width": iw, "height": ih, "depth": depth,
                     "wall_cut_width": c["cut_width"], "wall_cut_height": c["cut_height"],
                     "installation_clearance_per_side": c["clearance"],
                     "plane_tolerance": c["tolerance"]},
        "stats": {"objects": len(objects), "bolts": 4, "reference_images": 0,
                  "closed_frame": True, "pane_recess": -pane_front,
                  "wall_aperture_carved": False,
                  "status": "CANDIDATE_NOT_VISUALLY_APPROVED"},
        "limitations": ["recess depth and opening proportions are inferred",
                        "scene-local room aperture must be carved separately",
                        "later-frame camera/background perspective residual remains",
                        "no source visual or motion approval"],
    }


def _clip_polygon(poly, axis, threshold, keep_greater):
    """Clip payload rows with linear interpolation; keep the boundary exact."""
    if not poly:
        return []
    result = []
    previous = poly[-1]
    previous_d = previous[axis]-threshold
    previous_in = previous_d >= 0 if keep_greater else previous_d <= 0
    for current in poly:
        current_d = current[axis]-threshold
        current_in = current_d >= 0 if keep_greater else current_d <= 0
        if current_in != previous_in:
            t = previous_d/(previous_d-current_d)
            result.append(tuple(a+t*(b-a) for a,b in zip(previous,current)))
        if current_in:
            result.append(current)
        previous, previous_d, previous_in = current, current_d, current_in
    return result


def _outside_aperture(poly, half_width, half_height):
    """Partition the complement into four disjoint half-plane pieces.

    Each iteration emits only the outside of the remaining polygon. The
    final inside is discarded; corners are never emitted twice.
    """
    remaining, pieces = poly, []
    for axis, threshold, inside_greater in (
        (0,-half_width,True), (0,half_width,False),
        (1,-half_height,True), (1,half_height,False),
    ):
        outside = _clip_polygon(remaining,axis,threshold,not inside_greater)
        if len(outside) >= 3:
            pieces.append(outside)
        remaining = _clip_polygon(remaining,axis,threshold,inside_greater)
        if len(remaining) < 3:
            break
    return pieces


def _point_attribute_specs(mesh):
    specs = []
    for attribute in mesh.attributes:
        if attribute.domain != "POINT" or attribute.name == "position":
            continue
        dtype = attribute.data_type
        if dtype in ("FLOAT", "INT", "BOOLEAN"):
            field, size = "value", 1
        elif dtype == "FLOAT_VECTOR":
            field, size = "vector", 3
        elif dtype in ("FLOAT_COLOR", "BYTE_COLOR"):
            field, size = "color", 4
        else:
            raise TypeError("Unsupported POINT attribute during lossless aperture cut: "
                            +attribute.name+" ("+dtype+")")
        specs.append((attribute.name, dtype, field, size, attribute))
    return specs


def _area3(rows):
    a, b, c = (Vector(row[2:5]) for row in rows)
    return (b-a).cross(c-a).length*.5


def carve_aperture(room_objects, required_hatch):
    """Cut only the explicit room-object list in a newly built cup scene.

    Triangles within .05 of the contracted wall plane are clipped against the
    full outer frame footprint plus .002 installation clearance per side. The
    metal annulus fills the border and defines the smaller visible opening.
    Other planes/floors are retained. UVs already containing
    ``u*w`` and all supported POINT attributes (including design depth ``w``)
    interpolate along exactly the same 3D edges; no second projective warp is
    performed. Per-polygon material indices and smooth flags are retained.

    New mesh datablocks replace only affected runtime objects. Original mesh
    datablocks and V1 source files are untouched. This is not a global shader
    mask, a camera-space patch or a boolean applied to unrelated scene objects.
    """
    c = _contract(required_hatch)
    half_width, half_height = c["cut_width"]*.5, c["cut_height"]*.5
    changed, before, after, removed_area = [], 0, 0, 0.0
    supplied = list(room_objects)
    for obj in supplied:
        if obj is None or obj.type != "MESH" or obj.hide_render:
            continue
        if obj.get("gravity_hatch_version"):
            raise ValueError("carve_aperture accepts the room list, not hatch geometry")
        if obj.get("gravity_cup_aperture_carved"):
            continue
        mesh = obj.data
        matrix, inverse = obj.matrix_world.copy(), obj.matrix_world.inverted()
        projected = []
        for vertex in mesh.vertices:
            world = matrix @ vertex.co
            relative = world-c["center"]
            projected.append((relative.dot(c["right"]), relative.dot(c["up"]),
                              world.x,world.y,world.z,relative.dot(c["normal"])))
        if not projected:
            continue
        xs, ys = [v[0] for v in projected], [v[1] for v in projected]
        if (max(xs)<=-half_width or min(xs)>=half_width or
                max(ys)<=-half_height or min(ys)>=half_height):
            continue
        uv_names = [layer.name for layer in mesh.uv_layers]
        specs = _point_attribute_specs(mesh)
        rows_out, faces, face_materials, face_smooth = [], [], [], []
        changed_this = False
        area_before, area_after = 0.0, 0.0
        for polygon in mesh.polygons:
            poly = []
            for loop_index in polygon.loop_indices:
                vertex_index = mesh.loops[loop_index].vertex_index
                row = list(projected[vertex_index])
                for name in uv_names:
                    row.extend(mesh.uv_layers[name].data[loop_index].uv)
                for name,dtype,field,size,attribute in specs:
                    value = getattr(attribute.data[vertex_index],field)
                    row.extend((float(value),) if size==1 else tuple(value))
                poly.append(tuple(row))
            # Runtime chamber meshes are triangles; convex polygons are also
            # accepted through a fan without discarding face material identity.
            for k in range(1,len(poly)-1):
                tri = [poly[0],poly[k],poly[k+1]]
                original_area = _area3(tri)
                area_before += original_area
                near_plane = max(abs(row[5]) for row in tri) <= c["tolerance"]
                if near_plane:
                    pieces = _outside_aperture(tri,half_width,half_height)
                else:
                    pieces = [tri]
                kept_area = 0.0
                for piece in pieces:
                    for j in range(1,len(piece)-1):
                        output_tri = [piece[0],piece[j],piece[j+1]]
                        area = _area3(output_tri)
                        if area <= 1e-14:
                            continue
                        start = len(rows_out); rows_out.extend(output_tri)
                        faces.append((start,start+1,start+2))
                        face_materials.append(polygon.material_index)
                        face_smooth.append(polygon.use_smooth)
                        kept_area += area
                area_after += kept_area
                if original_area-kept_area > 1e-10:
                    changed_this = True
        if not changed_this:
            continue
        if obj.vertex_groups:
            raise ValueError("Aperture cut is limited to static chamber artwork, not rigged geometry")
        replacement = bpy.data.meshes.new(mesh.name+"_cup_aperture")
        coordinates = [tuple(inverse @ Vector(row[2:5])) for row in rows_out]
        replacement.from_pydata(coordinates, [], faces); replacement.update()
        for material in mesh.materials:
            replacement.materials.append(material)
        for polygon, index, smooth in zip(replacement.polygons,face_materials,face_smooth):
            polygon.material_index = index; polygon.use_smooth = smooth
        for uv_index,name in enumerate(uv_names):
            layer = replacement.uv_layers.new(name=name)
            offset = 6+uv_index*2
            for loop in replacement.loops:
                layer.data[loop.index].uv = rows_out[loop.vertex_index][offset:offset+2]
            layer.active_render = mesh.uv_layers[name].active_render
        if uv_names:
            replacement.uv_layers.active_index = mesh.uv_layers.active_index
        offset = 6+len(uv_names)*2
        for name,dtype,field,size,source_attribute in specs:
            attribute = replacement.attributes.new(name=name,type=dtype,domain="POINT")
            for index,row in enumerate(rows_out):
                value = row[offset:offset+size]
                if size==1:
                    value = value[0]
                    if dtype=="INT": value = int(round(value))
                    elif dtype=="BOOLEAN": value = value>=.5
                setattr(attribute.data[index],field,value)
            offset += size
        for key,value in mesh.items():
            replacement[key] = value
        before += len(mesh.polygons); after += len(replacement.polygons)
        removed_area += max(0.0,area_before-area_after)
        obj.data = replacement
        obj["gravity_cup_aperture_carved"] = VERSION
        obj["gravity_cup_aperture_original_mesh"] = mesh.name
        changed.append(obj.name)
    return {
        "status": "RUNTIME_APERTURE_CANDIDATE_NOT_VISUALLY_APPROVED",
        "supplied_room_objects": len(supplied), "changed_objects": changed,
        "affected_faces_before": before, "affected_faces_after": after,
        "removed_world_area_sum": removed_area,
        "plane_tolerance": c["tolerance"],
        "wall_cut_width": half_width*2, "wall_cut_height": half_height*2,
        "installation_clearance_per_side": c["clearance"],
        "visible_opening_width": c["inner_width"], "visible_opening_height": c["inner_height"],
        "uv_and_design_depth": "linearly_preserved_in_3D_no_double_warp",
        "canonical_source_modified": False,
    }
