"""Native, build-once observation-window push, global frames 8522..8567.

The child, room, monitor and glass reflection have separate parent controls.
Only five camera/parallax beats are authored; no per-frame geometry is rebuilt.
The immutable four-portrait master supplies editable native television art.
"""
import importlib.util
import math
import random
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


W = module('push8522_frozen_window_helpers', ROOT / 'window_tv_reflection_7632_r01/art.py')
E, V = W.E, W.V
INK = '#202035'
FIRST, LAST = 8522, 8567
TV_QUAD = [(520, 157), (591, 142), (591, 206), (520, 213)]

# These are action controls, not a frame-by-frame silhouette reconstruction.
ROOM_BEATS = [(8522, 555, 178, 1.0), (8527, 554, 181, 1.10),
              (8537, 517, 237, 3.60), (8545, 451, 295, 4.85),
              (8567, 432, 314, 5.12)]
CHILD_BEATS = [(8522, 380, 327, 1.0), (8527, 346, 390, 1.25),
               (8532, 175, 655, 2.65), (8537, -350, 1140, 5.1),
               (8541, -900, 2350, 8.0), (8567, -900, 2350, 8.0)]


def xy(p):
    return (p[0] * 2, 1080 - p[1] * 2, 0)


def parent_preserve(ob, parent):
    bpy.context.view_layer.update()
    world = ob.matrix_world.copy()
    ob.parent = parent
    ob.matrix_world = world


def parent_group(name, objects, pivot):
    objects = set(objects)
    root = E.lib.empty(name, xy(pivot))
    bpy.context.view_layer.update()
    tops = [(ob, ob.matrix_world.copy()) for ob in sorted(objects, key=lambda ob: ob.name)
            if ob.parent not in objects]
    inverse = root.matrix_world.inverted()
    # Evaluate once for the complete group, rather than once per TV contour.
    for ob, world in tops:
        ob.parent = root
        ob.matrix_parent_inverse = inverse
        ob.matrix_basis = world
    return root


def animate(root, keys, interpolation='BEZIER'):
    for frame, x, y, scale in keys:
        root.location = xy((x, y))
        root.scale = (scale, scale, 1)
        root.keyframe_insert('location', frame=frame)
        root.keyframe_insert('scale', frame=frame)
    for fc in root.animation_data.action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = interpolation
            if interpolation == 'BEZIER':
                key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'


def gradient_material(ob, colors):
    # Shared child-master lighting, generated from native object coordinates.
    return V.H.disk_material(ob, colors)


def soft_alpha(ob, color, peak, inner=0.0, outer=.53, invert=False):
    """A native radial transparency ramp; no texture image is involved."""
    mat = ob.data.materials[0].copy()
    ob.data.materials[0] = mat
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = E.lib.rgba(color)
    transparent = nodes.new('ShaderNodeBsdfTransparent')
    coord = nodes.new('ShaderNodeTexCoord')
    dist = nodes.new('ShaderNodeVectorMath')
    dist.operation = 'DISTANCE'
    dist.inputs[1].default_value = (.5, .5, 0)
    flat = nodes.new('ShaderNodeVectorMath')
    flat.operation = 'MULTIPLY'
    flat.inputs[1].default_value = (1, 1, 0)
    links.new(coord.outputs['Generated'], flat.inputs[0])
    links.new(flat.outputs['Vector'], dist.inputs[0])
    ramp = nodes.new('ShaderNodeMapRange')
    ramp.clamp = True
    ramp.interpolation_type = 'SMOOTHSTEP'
    ramp.inputs['From Min'].default_value = inner
    ramp.inputs['From Max'].default_value = outer
    ramp.inputs['To Min'].default_value = 0 if invert else peak
    ramp.inputs['To Max'].default_value = peak if invert else 0
    links.new(dist.outputs['Value'], ramp.inputs['Value'])
    mix = nodes.new('ShaderNodeMixShader')
    links.new(ramp.outputs['Result'], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs[0])
    return mat


def metal_shell():
    """The shared chamber palette, rivets and vault with new shot framing."""
    p = E.Draw('PUSH8522_CHAMBER_METAL')
    rng = random.Random(8522)
    p.poly([(-200, -400), (1400, -400), (1400, 1000), (-200, 1000)], '#35354d', -120)
    for col in range(-1, 8):
        x = col * 150
        for row in range(-1, 5):
            y = row * 160 - .20 * x
            q = [(x, y), (x + 150, y - 30), (x + 150, y + 130), (x, y + 160)]
            p.shape(q, rng.choice(['#38374d', '#3d3c53', '#414058']), -119, '#26273d', 1.3)
            for unused in range(7):
                px = x + rng.uniform(12, 138)
                py = y + rng.uniform(10, 146) - .2 * (px - x)
                radius = rng.uniform(2, 8)
                pts = [(px + math.cos(i * math.tau / 8) * radius * rng.uniform(.5, 1.3),
                        py + math.sin(i * math.tau / 8) * radius * rng.uniform(.6, 1.4)) for i in range(8)]
                p.poly(pts, rng.choice(['#666171', '#746975', '#5b4350', '#292d44']), -118.8)
    # An oblique, edge-on chamber door. Its depth and hinges are stable geometry.
    def oval(rx, ry):
        return [(127 + rx * math.cos(i * math.tau / 120) - .12 * ry * math.sin(i * math.tau / 120),
                 330 + ry * math.sin(i * math.tau / 120)) for i in range(120)]
    for j, (rx, ry, color) in enumerate([(52, 254, '#1d223a'), (48, 249, '#a08435'),
                                        (44, 242, '#44445e'), (35, 225, '#252b43')]):
        p.shape(oval(rx, ry), color, -117 + j * .1, '#191f34', 1.7)
    for y in [124, 226, 335, 444]:
        p.shape([(86, y), (103, y - 5), (108, y + 23), (91, y + 28)], '#4b4c66', -115, INK, 1)
        p.stroke([(90, y + 3), (103, y)], '#74768d', .7, -114.8)
    for j in range(25):
        a = j * math.tau / 25
        x = 127 + 43 * math.cos(a) - .12 * 241 * math.sin(a)
        y = 330 + 241 * math.sin(a)
        p.ellipse(x, y, 2, 5, '#7d7e91', -114.6, n=14)
    for row in range(12):
        for col in range(8):
            x, y = 186 + col * 6.8, 368 + row * 13.8 + col * 2.4
            for j in range(4):
                p.stroke([(x + j, y), (x + j, y + 6.5)], '#9c9bac', .6, -114.3)
            p.stroke([(x - .3, y + 5.7), (x + 3.9, y + 1.2)], '#9c9bac', .6, -114.3)
    p.flush()
    E.material_grain(p, ['#38374d', '#3d3c53', '#414058'], 70, .07)
    return p.objects


def corridor():
    p = E.Draw('PUSH8522_CORRIDOR_AND_WINDOW')
    # The opening, ceiling and corridor share a single perspective construction.
    p.poly([(270, 139), (611, 6), (611, 700), (250, 700)], '#6c606c', -100)
    p.poly([(270, 139), (611, 6), (611, 95), (270, 185)], '#292c45', -99)
    p.poly([(270, 185), (611, 95), (611, 143), (270, 207)], '#4d526d', -98.9)
    p.poly([(270, 207), (611, 143), (611, 700), (250, 700)], '#766b76', -98.8)
    p.stroke([(270, 207), (611, 143)], '#525067', .8, -98.7)
    p.stroke([(270, 203), (611, 139)], '#67637a', .7, -98.6)
    for x in [325, 484, 603]:
        top = 257.5 - .188 * x
        p.stroke([(x, top), (x - 1, 650)], '#595564', .55, -98.5)
        for y in [270, 358, 455, 558]:
            p.ellipse(x, y, 1.3, 2.2, '#676170', -98.4, n=12)
    # The bench/rails sit below the screen and leave the frame during the push.
    p.poly([(270, 330), (611, 327), (611, 402), (262, 380)], '#334258', -98)
    for y, color in [(340, '#776078'), (352, '#28374e'), (388, '#897c85')]:
        p.shape([(268, y), (611, y + 13), (611, y + 19), (268, y + 5)], color, -97.5, '#28283e', 1)
    for x in [310, 472, 589]:
        p.poly([(x, 395), (x + 7, 396), (x + 7, 465), (x, 463)], '#394254', -97)
    p.shape([(257, 108), (614, -41), (708, -37), (708, 700), (611, 700), (611, 6), (270, 139), (260, 700), (245, 700)], '#64768a', -70, '#26283f', 1.5)
    p.poly([(271, 138), (611, 6), (611, 16), (278, 145), (269, 700), (260, 700)], '#4b5c73', -69.8)
    p.poly([(611, -50), (676, -50), (676, 700), (611, 700)], '#65788c', -69.7)
    p.stroke([(677, -50), (678, 700)], '#4b536a', .7, -69.6)
    p.stroke([(708, -50), (709, 700)], '#22273d', 2, -69.5)
    for x, y, rx, ry in [(643, 37, 15, 16), (752, 279, 10, 12), (813, 280, 10, 11), (264, 178, 5, 7)]:
        p.ellipse(x, y, rx, ry, '#2f3853', -69.4, n=36)
        p.ellipse(x + 1, y + 1, rx * .78, ry * .78, '#617187', -69.3, n=36)
    p.flush()
    E.material_grain(p, ['#766b76', '#64768a', '#65788c'], 50, .035)
    return p.objects


def native_monitor():
    """Evaluate the frozen master once and retain its native mesh geometry."""
    p = E.Draw('PUSH8522_MONITOR_BEZEL')
    cx = sum(x for x, y in TV_QUAD) / 4
    cy = sum(y for x, y in TV_QUAD) / 4
    expanded = lambda scale, dx=0, dy=0: [(cx + (x - cx) * scale + dx, cy + (y - cy) * scale + dy) for x, y in TV_QUAD]
    p.poly(expanded(1.08, 6, 3.8), '#37354e', -60)
    p.poly(expanded(1.035), '#414159', -59.8)
    p.stroke(expanded(1.035), '#a5a3ae', .36, -59.7, closed=True)
    p.flush()
    before = set(bpy.data.objects)
    V.D.MATS = {}; V.D.BATCH = {}; V.D.Z = 0
    V.four_portraits(FIRST, LAST, lowerthird=False, progress=False, logo=False)
    V.D.flush_batches()
    original = set(bpy.data.objects) - before
    bpy.context.scene.frame_set(FIRST)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    h = W.homography(TV_QUAD)
    baked = []
    for ob in sorted(original, key=lambda ob: ob.name):
        if ob.type not in ('MESH', 'CURVE', 'FONT') or ob.hide_render:
            continue
        evaluated = ob.evaluated_get(dg)
        mesh = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=dg)
        if not len(mesh.vertices):
            bpy.data.meshes.remove(mesh)
            continue
        world = np.asarray([evaluated.matrix_world @ vertex.co for vertex in mesh.vertices], dtype=float)
        unit_xy = np.c_[(world[:, 0] + 960) / 1920, (540 - world[:, 1]) / 1080]
        projected = W.project_points(h, unit_xy)
        for vertex, (x, y), z in zip(mesh.vertices, projected, world[:, 2]):
            vertex.co = (2 * x, 1080 - 2 * y, -55 + z * .025)
        mesh.update()
        new = bpy.data.objects.new('PUSH8522_NATIVE_TV_' + ob.name, mesh)
        bpy.context.collection.objects.link(new)
        baked.append(new)
    for ob in original:
        bpy.data.objects.remove(ob, do_unlink=True)
    clip = W.clip_e(baked, TV_QUAD, 'PUSH8522_native_monitor_aperture')
    dark = E.Draw('PUSH8522_SCREEN_BRIGHTNESS')
    dark.poly(TV_QUAD, '#2c344d', -50, alpha=.20)
    dark.flush()
    V.opacity(dark.objects, [(FIRST, 1), (8537, .9), (8555, .15), (LAST, .08)], 'PUSH8522_TV_reveal')
    return list(p.objects) + baked + [clip] + list(dark.objects)


def child_profile():
    """A shared round-head master with one profile eye; all pieces are joint linked."""
    all_before = set(bpy.data.objects)
    body = E.Draw('PUSH8522_CHILD_TORSO')
    body.shape('M302 477 Q302 499 282 512 L260 540 L247 596 L457 596 L427 548 Q406 524 414 480 Z', '#b5b5c0', 100, '#191b2d', 5.5)
    body.poly('M302 477 L321 486 Q316 514 297 526 L272 567 L258 563 Q267 528 282 512 Q302 500 302 477 Z', '#8e8da1', 100.1)
    body.shape('M279 528 Q341 548 401 531 L432 546 L455 615 L251 615 L261 551 Z', '#747b8c', 101, '#25263b', 3)
    body.stroke('M282 533 Q341 552 400 536', '#44495e', 2.5, 101.2)
    body.flush()
    neck = E.lib.empty('PUSH8522_NECK_JOINT', xy((378, 475)))
    before = set(bpy.data.objects)
    head = E.Draw('PUSH8522_CHILD_ROUND_HEAD')
    head.ellipse(380, 327, 160, 159, '#c9c9d6', 110, n=160)
    head.poly('M224 295 Q230 394 301 430 Q389 474 467 416 Q518 380 536 324 Q541 416 467 463 Q388 511 296 461 Q225 419 224 295 Z', '#a29bb3', 110.1)
    head.ring(380, 327, 160, 159, '#17192a', 7.2, 110.3, n=160)
    head.flush()
    disc = next(ob for ob in head.objects if ob.data.materials[0] == head.materials[(str('#c9c9d6'), 1, 1)])
    gradient_material(disc, [(0, '#e0e0e8'), (.42, '#ccccd8'), (.80, '#b7b2c6'), (1.10, '#a39cb5')])
    head_root = parent_group('PUSH8522_HEAD_JOINT', set(bpy.data.objects) - before, (380, 327))
    parent_preserve(head_root, neck)
    # Eye, eyelid, brow and mouth are separate native contours, not a screen plate.
    face = E.Draw('PUSH8522_CHILD_PROFILE_FEATURES')
    face.stroke('M485 274 L510 268', '#17192b', 7.4, 112)
    face.poly('M489 307 L512 307 Q510 336 501 338 Q491 334 489 307 Z', '#151627', 112.1)
    face.stroke('M489 306 L512 306', '#151627', 6.5, 112.2)
    face.ellipse(505.6, 311, 2.1, 2.2, '#e3dfe8', 112.3, n=20)
    face.stroke('M489 378 L501 378', '#19192c', 6.6, 112.4)
    face.flush()
    face_root = parent_group('PUSH8522_PROFILE_FACE_JOINT', face.objects, (380, 327))
    parent_preserve(face_root, head_root)
    curl = E.Draw('PUSH8522_CHILD_SINGLE_CURL')
    curl.stroke('M414 168 Q395 136 423 121 Q454 105 463 135 Q466 157 445 156 Q430 155 437 139', '#151729', 11.5, 113)
    curl.stroke('M416 165 Q401 135 425 124 Q451 111 459 135 Q461 152 446 152 Q434 152 440 140', '#25263d', 4.8, 113.1)
    curl.flush()
    curl_root = parent_group('PUSH8522_CURL_JOINT', curl.objects, (380, 327))
    parent_preserve(curl_root, head_root)
    root = parent_group('PUSH8522_CHILD_PARALLAX', set(bpy.data.objects) - all_before, (380, 327))
    animate(root, CHILD_BEATS)
    return {'root': root, 'neck_joint': neck, 'head_joint': head_root,
            'face_joint': face_root, 'curl_joint': curl_root,
            'objects': set(bpy.data.objects) - all_before}


def glass_reflection():
    before = set(bpy.data.objects)
    p = E.Draw('PUSH8522_GLASS_REFLECTED_FACE')
    p.ellipse(775, 277, 155, 181, '#d4e0e1', 210, n=120)
    p.flush()
    soft_alpha(p.objects[0], '#d9e4e6', .50, .07, .52)
    features = E.Draw('PUSH8522_GLASS_REFLECTED_FEATURES')
    for x, y in [(720, 232), (823, 230)]:
        features.stroke([(x - 29, y), (x + 24, y + 1)], '#42495e', 7.6, 211, alpha=.38)
        features.poly([(x - 27, y + 28), (x + 22, y + 30), (x + 10, y + 56),
                       (x - 2, y + 61), (x - 14, y + 53)], '#42495e', 211.1, alpha=.38)
    features.stroke([(751, 339), (783, 340)], '#42495e', 7, 211.2, alpha=.36)
    features.flush()
    objects = set(bpy.data.objects) - before
    V.opacity(objects, [(FIRST, 0), (8537, .03), (8545, .50), (8555, .92), (LAST, 1)], 'PUSH8522_reflection_visibility')
    root = parent_group('PUSH8522_REFLECTION_PARALLAX', objects, (775, 277))
    animate(root, [(FIRST, 627, 238, .38), (8537, 762, 275, .92), (LAST, 775, 277, 1)])
    return root


def glass_and_grade():
    p = E.Draw('PUSH8522_GLASS_SHEEN')
    p.poly([(-100, 160), (-50, 129), (445, 750), (349, 750)], '#8c9cb4', 205, alpha=.035)
    p.poly([(676, -100), (704, -100), (1080, 670), (998, 670)], '#b2c8d0', 205.1, alpha=.055)
    p.flush()
    soft = E.Draw('PUSH8522_SOFT_WINDOW_AIR')
    soft.ellipse(554, 270, 535, 380, '#97b3d4', 206, n=100)
    soft.flush()
    soft_alpha(soft.objects[0], '#9bafc8', .13, 0, .56)
    V.opacity(soft.objects, [(FIRST, .12), (8537, .65), (LAST, 1)], 'PUSH8522_air_push')
    vignette = E.Draw('PUSH8522_NATIVE_VIGNETTE')
    vignette.poly([(0, 0), (960, 0), (960, 540), (0, 540)], '#11152c', 250)
    vignette.flush()
    soft_alpha(vignette.objects[0], '#11152c', .31, .28, .74, invert=True)


def foreground_softening(objects):
    """Depth-specific native compositing during the observed rapid push."""
    scene = bpy.context.scene
    scene.view_layers[0].use_pass_object_index = True
    for ob in objects:
        if ob.type == 'MESH':
            ob.pass_index = 1
    nodes, links = scene.node_tree.nodes, scene.node_tree.links
    render = next(n for n in nodes if n.type == 'R_LAYERS')
    composite = next(n for n in nodes if n.type == 'COMPOSITE')
    incoming = composite.inputs['Image'].links[0].from_socket
    mask = nodes.new('CompositorNodeIDMask')
    mask.index = 1
    mask.use_antialiasing = True
    links.new(render.outputs['IndexOB'], mask.inputs['ID value'])
    matte = nodes.new('CompositorNodeBlur')
    matte.filter_type = 'GAUSS'
    matte.size_x = matte.size_y = max(2, round(scene.render.resolution_x * 6 / 1920))
    links.new(mask.outputs['Alpha'], matte.inputs['Image'])
    blur = nodes.new('CompositorNodeBlur')
    blur.filter_type = 'GAUSS'
    blur.size_x = blur.size_y = max(2, round(scene.render.resolution_x * 18 / 1920))
    links.new(incoming, blur.inputs['Image'])
    strength = nodes.new('CompositorNodeMath')
    strength.operation = 'MULTIPLY'
    links.new(matte.outputs['Image'], strength.inputs[0])
    for frame, amount in [(FIRST, 0), (8527, 0), (8532, .40), (8537, 1), (LAST, 1)]:
        strength.inputs[1].default_value = amount
        strength.inputs[1].keyframe_insert('default_value', frame=frame)
    mix = nodes.new('CompositorNodeMixRGB')
    mix.blend_type = 'MIX'
    links.new(strength.outputs[0], mix.inputs[0])
    links.new(incoming, mix.inputs[1])
    links.new(blur.outputs['Image'], mix.inputs[2])
    links.new(mix.outputs[0], composite.inputs['Image'])


def build():
    before = set(bpy.data.objects)
    metal_shell()
    corridor()
    native_monitor()
    room = parent_group('PUSH8522_CAMERA_APPROACH', set(bpy.data.objects) - before, (555, 178))
    animate(room, ROOM_BEATS)
    child = child_profile()
    foreground_softening(child['objects'])
    reflection = glass_reflection()
    glass_and_grade()
    scene = bpy.context.scene
    scene.frame_set(FIRST)
    bpy.context.view_layer.update()
    scene['native_build_count'] = 1
    scene['joint_linked_child'] = True
    scene['static_meshes_animated_by_controls'] = True
    scene['frozen_four_portrait_master_reused'] = True
    scene['source_pixels_loaded'] = False
    scene['camera_control_key_count'] = len(ROOM_BEATS)
    scene['foreground_control_key_count'] = len(CHILD_BEATS)
    return {'room': room, 'child': child, 'reflection': reflection,
            'objects': len(scene.objects), 'mesh_vertices': sum(len(o.data.vertices) for o in scene.objects if o.type == 'MESH')}
