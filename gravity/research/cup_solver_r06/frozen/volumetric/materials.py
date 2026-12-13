"""Native, image-free NPR materials for the Gravity V1 volumetric proof.

Target: Blender 4.3.2, Cycles CPU, Standard / None, exposure 0, gamma 1.
Palette values are *display sRGB* and are converted to scene-linear exactly
once. No Shader-to-RGB node, image input, or reference-frame texture is used.

The normal/light palette controls form shading. It does NOT calculate cast
shadows or self-shadowing: those need real geometry/lights/receivers or a
separately verified shadow pass. Non-camera rays see a diffuse surface so a
body can block light without behaving as an emissive lamp. Ink is camera-only
and has no shadow or indirect-light contribution.

The outer-line helper uses an inflated, outward-normal duplicate and renders
only its backfaces. This is the material equivalent of an inverted hull:
the near shell is transparent; the real body hides the far shell except at
the silhouette. It never alters the source mesh or its modifiers.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence

import bpy


MATERIAL_VERSION = "gravity_volumetric_npr_3"
INK_SRGB = "090817"

# R02 established continuous form shading. R03 F8117 source/render inspection
# found a 5--6 px warm skin rim against only ~2 px in R02b, and a dark right
# cheek despite matching left shadows. Change the angular response of shared
# skin only; the first three skin colors and other material palettes stay put.
# Values are candidate material parameters, not recovered source shaders.
# The gold cup is kept from the source-specific cup correction.
PALETTES = {
    "skin": ("3b3d56", "55566d", "817d8e", "b9afb4", "d5c9c7"),
    "shirt": ("292d43", "363b51", "474a5e", "5b5d70", "737281"),
    "pants": ("252637", "2e3144", "3b3e50", "4b4c5d", "626171"),
    "cup": ("5e402b", "927044", "b58a4f", "d0a76b", "edd095"),
    "metal": ("242b42", "4c5772", "727e95", "a8aab2", "d2cfbb"),
}

CHAMBER_KEY_WORLD = (.42, -.40, .82)
RIM_PALETTES = {
    "skin": ("f2d3b4", 1.0),
    "shirt": ("dac7a8", .78),
    "pants": ("e4cea8", .86),
    "cup": ("ffe3a7", .88),
    "metal": ("ebd6b3", .72),
}


def _srgb_channel(value):
    """IEC sRGB transfer, input in [0, 1], output scene-linear."""
    value = float(value)
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("sRGB channels must be finite values in [0, 1]")
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def linear_rgba(color):
    """Return linear RGBA from hex RRGGBB[AA] or normalized sRGB RGB[A].

    Alpha is linear coverage and is not passed through the sRGB transfer.
    Exposed for facial/line modules that need identical color management.
    """
    if isinstance(color, str):
        value = color.removeprefix("#")
        if len(value) not in (6, 8):
            raise ValueError("Hex colors require RRGGBB or RRGGBBAA")
        try:
            channels = tuple(int(value[i:i + 2], 16) / 255.0
                             for i in range(0, len(value), 2))
        except ValueError as exc:
            raise ValueError("Invalid hexadecimal color") from exc
    elif isinstance(color, Sequence):
        channels = tuple(float(value) for value in color)
    else:
        raise TypeError("Color must be a hex string or an sRGB RGB[A] sequence")
    if len(channels) not in (3, 4):
        raise ValueError("Color requires three or four channels")
    alpha = channels[3] if len(channels) == 4 else 1.0
    if not math.isfinite(alpha) or not 0.0 <= alpha <= 1.0:
        raise ValueError("Alpha must be finite and in [0, 1]")
    return (*(_srgb_channel(value) for value in channels[:3]), alpha)


def _unit_vector(values):
    values = tuple(float(value) for value in values)
    if len(values) != 3 or not all(math.isfinite(value) for value in values):
        raise ValueError("Light direction requires three finite components")
    length = math.sqrt(sum(value * value for value in values))
    if length <= 1.0e-12:
        raise ValueError("Light direction cannot be zero")
    return tuple(value / length for value in values)


def _material(name, signature):
    """Reuse only this module's exact material; never mutate a predecessor."""
    serialized = json.dumps(signature, sort_keys=True, separators=(",", ":"))
    existing = bpy.data.materials.get(name)
    if (existing is not None
            and existing.get("gravity_material_version") == MATERIAL_VERSION
            and existing.get("gravity_material_signature") == serialized):
        return existing, False
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.node_tree.nodes.clear()
    material["gravity_material_version"] = MATERIAL_VERSION
    material["gravity_material_signature"] = serialized
    material["gravity_color_input"] = "sRGB_converted_once_to_scene_linear"
    material["gravity_image_inputs"] = 0
    return material, True


def _node(nodes, kind, name, location):
    node = nodes.new(kind)
    node.name = name
    node.label = name
    node.location = location
    return node


def _palette_ramp(nodes, colors, name, location, interpolation):
    node = _node(nodes, "ShaderNodeValToRGB", name, location)
    ramp = node.color_ramp
    ramp.interpolation = interpolation
    # Only continuous interpolation is used in R02. These broad intervals
    # avoid highlighting every normal band on the head and joint volumes.
    # Positions are editable proof parameters, not source measurements.
    if len(colors) == 5:
        positions = (0.0, 0.26, 0.54, 0.84, 1.0)
    else:
        positions = tuple(i / (len(colors) - 1) for i in range(len(colors)))
    while len(ramp.elements) > 2:
        ramp.elements.remove(ramp.elements[-1])
    ramp.elements[0].position = positions[0]
    ramp.elements[0].color = colors[0]
    ramp.elements[1].position = positions[-1]
    ramp.elements[1].color = colors[-1]
    for position, color in zip(positions[1:-1], colors[1:-1]):
        element = ramp.elements.new(position)
        element.color = color
    return node


def _smooth_gate(nodes, links, input_socket, low, high, name, location):
    """Cubic smoothstep; node-only and supported by the pinned Cycles build.

    Unlike a CONSTANT ramp, it has no intensity jump as animated normals
    cross a threshold. The output is clamped before the polynomial.
    """
    x, y = location
    offset = _node(nodes, "ShaderNodeMath", name + " offset", (x, y))
    offset.operation = "SUBTRACT"
    offset.inputs[1].default_value = low
    links.new(input_socket, offset.inputs[0])
    scale = _node(nodes, "ShaderNodeMath", name + " range", (x + 160, y))
    scale.operation = "DIVIDE"
    scale.inputs[1].default_value = high - low
    scale.use_clamp = True
    links.new(offset.outputs[0], scale.inputs[0])
    squared = _node(nodes, "ShaderNodeMath", name + " squared", (x + 320, y + 60))
    squared.operation = "MULTIPLY"
    links.new(scale.outputs[0], squared.inputs[0])
    links.new(scale.outputs[0], squared.inputs[1])
    twice = _node(nodes, "ShaderNodeMath", name + " twice", (x + 320, y - 100))
    twice.operation = "MULTIPLY"
    twice.inputs[1].default_value = 2.0
    links.new(scale.outputs[0], twice.inputs[0])
    shoulder = _node(nodes, "ShaderNodeMath", name + " shoulder", (x + 480, y - 100))
    shoulder.operation = "SUBTRACT"
    shoulder.inputs[0].default_value = 3.0
    links.new(twice.outputs[0], shoulder.inputs[1])
    result = _node(nodes, "ShaderNodeMath", name, (x + 640, y))
    result.operation = "MULTIPLY"
    links.new(squared.outputs[0], result.inputs[0])
    links.new(shoulder.outputs[0], result.inputs[1])
    return result.outputs[0]


def make_toon(name, palette, light_direction=(-.45, -.65, .65),
              rim_color=None, rim_strength=0.0, *,
              rim_facing=(.06, .34), right_fill_strength=0.0):
    """Build a Cycles-compatible normal/palette material.

    ``palette`` is a dark-to-light sequence of at least two sRGB colors.
    ``light_direction`` points from the surface towards a directional key in
    world space. It is independent of the camera. ``rim_strength`` is [0, 1].
    Camera color follows a continuous cool palette with one soft shadow
    shoulder. There is no multi-step CONSTANT ramp. Optional warm rim is a
    narrow grazing-angle mask gated by a world-space upper/back key; it does
    not light the lower/unlit silhouette. It is an authored NPR approximation,
    not a claim of physically recovered source lighting.
    ``rim_facing`` gives the full-rim/falloff thresholds in abs(N dot V).
    ``right_fill_strength`` is a bounded soft +world-X fill, gated to already
    lit normals so left/unlit shadows do not receive a global exposure lift.
    Its default is zero; the R03 correction is requested only for shared skin.
    Roughness belongs to the non-camera diffuse surface, not the drawn color.
    """
    colors = tuple(linear_rgba(color) for color in palette)
    if len(colors) < 2:
        raise ValueError("A toon palette needs at least two colors")
    if any(abs(color[3] - 1.0) > 1.0e-8 for color in colors):
        raise ValueError("Toon body palettes must be opaque; use separate FX materials")
    direction = _unit_vector(light_direction)
    rim_strength = float(rim_strength)
    if not math.isfinite(rim_strength) or not 0.0 <= rim_strength <= 1.0:
        raise ValueError("Rim strength must be in [0, 1]")
    rim_facing = tuple(float(value) for value in rim_facing)
    if (len(rim_facing) != 2 or not all(math.isfinite(value) for value in rim_facing)
            or not 0.0 <= rim_facing[0] < rim_facing[1] <= 1.0):
        raise ValueError("Rim facing interval must satisfy 0 <= low < high <= 1")
    right_fill_strength = float(right_fill_strength)
    if not math.isfinite(right_fill_strength) or not 0.0 <= right_fill_strength <= 1.0:
        raise ValueError("Right fill strength must be in [0, 1]")
    rim_linear = linear_rgba(rim_color) if rim_color is not None else None
    # A key behind the actor separates the edge without putting a bright
    # front-facing specular patch on the forehead. Keep it in world space so
    # the rim changes coherently when actor/camera turn.
    rim_direction = _unit_vector((direction[0], abs(direction[1]) * .65,
                                  max(direction[2], .1)))
    signature = {
        "kind": "normal_palette", "palette_linear": colors,
        "key_world": direction, "rim_linear": rim_linear,
        "rim_strength": rim_strength, "rim_key_world": rim_direction,
        "shadow_shoulder_strength": .10,
        "rim_facing_interval": rim_facing,
        "rim_direction_interval": (.02, .26),
        "right_fill_strength": right_fill_strength,
        "right_fill_normal_interval": (.15, .85),
        "right_fill_lit_interval": (.10, .40),
    }
    material, created = _material(name, signature)
    if not created:
        return material
    material.diffuse_color = colors[len(colors) // 2]
    material["gravity_shading_limit"] = "form_shading_only_no_cast_or_self_shadow"
    material["gravity_key_world"] = direction
    material["gravity_rim_key_world"] = rim_direction
    material["gravity_style_revision"] = (
        "R03_skin_angular_rim_and_lit_side_fill" if right_fill_strength > 0.0
        else "R02_continuous_form_directional_warm_rim")
    material["gravity_visual_status"] = "CANDIDATE_REQUIRES_GITHUB_COMPARISON"
    nodes, links = material.node_tree.nodes, material.node_tree.links

    geometry = _node(nodes, "ShaderNodeNewGeometry", "World surface geometry", (-960, 200))
    normal = _node(nodes, "ShaderNodeVectorMath", "Unit world normal", (-750, 200))
    normal.operation = "NORMALIZE"
    links.new(geometry.outputs["Normal"], normal.inputs[0])
    light = _node(nodes, "ShaderNodeVectorMath", "Directional form shading", (-550, 200))
    light.operation = "DOT_PRODUCT"
    light.inputs[1].default_value = direction
    links.new(normal.outputs["Vector"], light.inputs[0])
    positive = _node(nodes, "ShaderNodeClamp", "Diffuse hemisphere", (-350, 200))
    positive.inputs["Min"].default_value = 0.0
    positive.inputs["Max"].default_value = 1.0
    links.new(light.outputs["Value"], positive.inputs["Value"])
    form_socket = positive.outputs["Result"]
    if right_fill_strength > 0.0:
        components = _node(nodes, "ShaderNodeSeparateXYZ", "World normal components", (-1720, 1040))
        links.new(normal.outputs["Vector"], components.inputs[0])
        right_gate = _smooth_gate(nodes, links, components.outputs["X"], .15, .85,
                                 "Right-side illumination", (-1500, 1040))
        lit_gate = _smooth_gate(nodes, links, positive.outputs["Result"], .10, .40,
                               "Fill only existing lit hemisphere", (-1500, 760))
        gate = _node(nodes, "ShaderNodeMath", "Right fill angular gate", (-650, 1050))
        gate.operation = "MULTIPLY"
        links.new(right_gate, gate.inputs[0]); links.new(lit_gate, gate.inputs[1])
        weight = _node(nodes, "ShaderNodeMath", "Right fill strength", (-450, 1050))
        weight.operation = "MULTIPLY"
        weight.inputs[1].default_value = right_fill_strength
        links.new(gate.outputs[0], weight.inputs[0])
        headroom = _node(nodes, "ShaderNodeMath", "Bounded form headroom", (-650, 820))
        headroom.operation = "SUBTRACT"; headroom.inputs[0].default_value = 1.0
        links.new(positive.outputs["Result"], headroom.inputs[1])
        lift = _node(nodes, "ShaderNodeMath", "Directional form lift", (-230, 1050))
        lift.operation = "MULTIPLY"
        links.new(weight.outputs[0], lift.inputs[0]); links.new(headroom.outputs[0], lift.inputs[1])
        filled = _node(nodes, "ShaderNodeMath", "Bounded lit-side form", (-30, 1050))
        filled.operation = "ADD"; filled.use_clamp = True
        links.new(positive.outputs["Result"], filled.inputs[0])
        links.new(lift.outputs[0], filled.inputs[1])
        form_socket = filled.outputs[0]
    smooth = _palette_ramp(nodes, colors, "Continuous palette", (-120, 400), "LINEAR")
    links.new(form_socket, smooth.inputs["Fac"])
    # One broad painted shadow shoulder, rather than five complete rings.
    shadow_gate = _smooth_gate(nodes, links, positive.outputs["Result"],
                               .04, .28, "Soft shadow shoulder", (-950, -140))
    inverse = _node(nodes, "ShaderNodeMath", "Shadow region", (-110, -140))
    inverse.operation = "SUBTRACT"
    inverse.inputs[0].default_value = 1.0
    links.new(shadow_gate, inverse.inputs[1])
    amount = _node(nodes, "ShaderNodeMath", "Toon shadow amount", (80, -140))
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = .10
    links.new(inverse.outputs[0], amount.inputs[0])
    mix = _node(nodes, "ShaderNodeMixRGB", "Continuous form and single shadow zone", (300, 270))
    mix.blend_type = "MIX"
    links.new(amount.outputs[0], mix.inputs[0])
    links.new(smooth.outputs["Color"], mix.inputs[1])
    mix.inputs[2].default_value = colors[0]
    color_socket = mix.outputs["Color"]

    if rim_linear is not None and rim_strength > 0.0:
        facing = _node(nodes, "ShaderNodeVectorMath", "Surface view angle", (-950, -500))
        facing.operation = "DOT_PRODUCT"
        links.new(normal.outputs["Vector"], facing.inputs[0])
        links.new(geometry.outputs["Incoming"], facing.inputs[1])
        absolute = _node(nodes, "ShaderNodeMath", "Absolute facing", (-760, -500))
        absolute.operation = "ABSOLUTE"
        links.new(facing.outputs["Value"], absolute.inputs[0])
        facing_gate = _smooth_gate(nodes, links, absolute.outputs[0], *rim_facing,
                                  "Rim facing falloff", (-950, -730))
        edge = _node(nodes, "ShaderNodeMath", "Grazing edge", (-110, -650))
        edge.operation = "SUBTRACT"
        edge.inputs[0].default_value = 1.0
        edge.use_clamp = True
        links.new(facing_gate, edge.inputs[1])
        rim_key = _node(nodes, "ShaderNodeVectorMath", "World rim direction", (-950, -1100))
        rim_key.operation = "DOT_PRODUCT"
        rim_key.inputs[1].default_value = rim_direction
        links.new(normal.outputs["Vector"], rim_key.inputs[0])
        direction_gate = _smooth_gate(nodes, links, rim_key.outputs["Value"], .02, .26,
                                     "Rim lit side", (-740, -1100))
        lit = _node(nodes, "ShaderNodeMath", "Key-side rim only", (120, -650))
        lit.operation = "MULTIPLY"
        links.new(edge.outputs[0], lit.inputs[0])
        links.new(direction_gate, lit.inputs[1])
        strength = _node(nodes, "ShaderNodeMath", "Rim strength", (320, -650))
        strength.operation = "MULTIPLY"
        strength.inputs[1].default_value = rim_strength
        links.new(lit.outputs[0], strength.inputs[0])
        rim_mix = _node(nodes, "ShaderNodeMixRGB", "Bounded rim color", (540, 270))
        rim_mix.blend_type = "MIX"
        rim_mix.inputs[2].default_value = rim_linear
        links.new(strength.outputs[0], rim_mix.inputs[0])
        links.new(color_socket, rim_mix.inputs[1])
        color_socket = rim_mix.outputs["Color"]

    emission = _node(nodes, "ShaderNodeEmission", "Camera drawn color", (760, 280))
    emission.inputs["Strength"].default_value = 1.0
    links.new(color_socket, emission.inputs["Color"])
    diffuse = _node(nodes, "ShaderNodeBsdfDiffuse", "Non-emissive physical surface", (760, 20))
    diffuse.inputs["Roughness"].default_value = 0.7
    links.new(color_socket, diffuse.inputs["Color"])
    path = _node(nodes, "ShaderNodeLightPath", "Camera contribution", (760, -230))
    contribution = _node(nodes, "ShaderNodeMixShader", "Camera color with opaque body", (1020, 210))
    links.new(path.outputs["Is Camera Ray"], contribution.inputs[0])
    links.new(diffuse.outputs["BSDF"], contribution.inputs[1])
    links.new(emission.outputs["Emission"], contribution.inputs[2])
    output = _node(nodes, "ShaderNodeOutputMaterial", "Material output", (1260, 210))
    links.new(contribution.outputs["Shader"], output.inputs["Surface"])
    return material


def _make_ink(name="GRAVITY_VOL_ink", backfaces_only=False):
    """Camera-only ink; optional backface gate for outward-normal hulls."""
    color = linear_rgba(INK_SRGB)
    material, created = _material(name, {
        "kind": "camera_ink", "color_linear": color,
        "backfaces_only": bool(backfaces_only),
    })
    if not created:
        return material
    material.diffuse_color = color
    material["gravity_ink_camera_only"] = True
    material["gravity_hull_backfaces_only"] = bool(backfaces_only)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    transparent = _node(nodes, "ShaderNodeBsdfTransparent", "No indirect ink", (0, 100))
    transparent.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    emission = _node(nodes, "ShaderNodeEmission", "Ink camera color", (0, -100))
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = 1.0
    path = _node(nodes, "ShaderNodeLightPath", "Camera rays only", (-430, 240))
    gate_socket = path.outputs["Is Camera Ray"]
    if backfaces_only:
        geometry = _node(nodes, "ShaderNodeNewGeometry", "Outward shell sidedness", (-430, -80))
        gate = _node(nodes, "ShaderNodeMath", "Far shell only", (-190, 260))
        gate.operation = "MULTIPLY"
        links.new(path.outputs["Is Camera Ray"], gate.inputs[0])
        links.new(geometry.outputs["Backfacing"], gate.inputs[1])
        gate_socket = gate.outputs[0]
    mix = _node(nodes, "ShaderNodeMixShader", "Transparent near shell", (250, 110))
    links.new(gate_socket, mix.inputs[0])
    links.new(transparent.outputs["BSDF"], mix.inputs[1])
    links.new(emission.outputs["Emission"], mix.inputs[2])
    output = _node(nodes, "ShaderNodeOutputMaterial", "Ink output", (480, 110))
    links.new(mix.outputs["Shader"], output.inputs["Surface"])
    return material


def make_materials():
    """Return the six shared proof materials without changing scene settings."""
    materials = {
        key: make_toon("GRAVITY_VOL_" + key, palette,
                       light_direction=CHAMBER_KEY_WORLD,
                       rim_color=RIM_PALETTES[key][0],
                       rim_strength=RIM_PALETTES[key][1],
                       rim_facing=(.24, .48) if key == "skin" else (.06, .34),
                       right_fill_strength=.45 if key == "skin" else 0.0)
        for key, palette in PALETTES.items()
    }
    materials["ink"] = _make_ink()
    return materials


def add_outline(obj, thickness=.015):
    """Return an animated backface shell copy of a mesh, leaving it intact.

    The displacement is appended after the copied deformation modifiers, so
    the shell follows the same armature/shape keys before being inflated.
    ``thickness`` is in object-local/model units. Apply non-uniform scale in
    the authored asset for predictable width; this helper records any scale
    difference instead of silently changing the source geometry or rig.
    Curves already drawn with ink should not be passed to this function.
    """
    if obj.type != "MESH":
        raise TypeError("add_outline expects a mesh, not a curve or armature")
    thickness = float(thickness)
    if not math.isfinite(thickness) or thickness <= 0.0:
        raise ValueError("Outline thickness must be positive and finite")
    if obj.get("gravity_outline_source"):
        raise ValueError("Cannot add an outline to another outline")

    outline = obj.copy()
    outline.data = obj.data.copy()
    outline.name = obj.name + "_outline"
    outline.data.name = obj.data.name + "_outline_mesh"
    collections = tuple(obj.users_collection) or (bpy.context.scene.collection,)
    for collection in collections:
        collection.objects.link(outline)

    hull_material = _make_ink("GRAVITY_VOL_outline_backfaces", backfaces_only=True)
    if len(outline.data.materials) == 0:
        outline.data.materials.append(hull_material)
    else:
        for index in range(len(outline.data.materials)):
            outline.data.materials[index] = hull_material
    # A texture-free Displace has uniform value 1. With mid_level 0, strength
    # equals the normal offset. Outward normals are retained, and the material
    # explicitly renders the backfaces; no ambiguous double Solidify shell.
    inflate = outline.modifiers.new("Gravity outline normal inflation", "DISPLACE")
    inflate.direction = "NORMAL"
    inflate.mid_level = 0.0
    inflate.strength = thickness
    inflate.texture = None
    outline_group = obj.get("gravity_outline_vertex_group")
    if outline_group:
        if not isinstance(outline_group, str) or obj.vertex_groups.get(outline_group) is None:
            raise ValueError("Declared outline weight group is absent on " + obj.name)
        inflate.vertex_group = outline_group

    for property_name in ("visible_shadow", "visible_diffuse", "visible_glossy",
                          "visible_transmission", "visible_volume_scatter"):
        setattr(outline, property_name, False)
    outline.visible_camera = obj.visible_camera
    outline.hide_select = True
    outline["gravity_outline_source"] = obj.name
    outline["gravity_outline_mode"] = "outward_shell_backfaces_only"
    outline["gravity_outline_thickness"] = thickness
    outline["gravity_outline_vertex_group"] = outline_group or ""
    outline["gravity_outline_thickness_space"] = "object_local_after_deformation"
    scale = tuple(abs(float(value)) for value in obj.matrix_world.to_scale())
    outline["gravity_outline_nonuniform_scale"] = max(scale) - min(scale) > 1.0e-6
    outline["gravity_outline_note"] = "candidate_needs_occlusion_and_temporal_QA"
    return outline
