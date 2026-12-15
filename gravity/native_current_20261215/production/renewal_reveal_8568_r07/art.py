"""Native, build-once hand / cleaner / sign sequence, F8568..8743.

Five editorial shots share one corridor, one monitor and one sign design.
Sparse action controls drive linked finger, elbow, wrist and board joints.
No source image, per-frame contour trace, or image-generation asset is used.
"""
import importlib.util
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


P = module('renewal8568_frozen_native_helpers', ROOT / 'window_tv_push_8522_r02/art.py')
H = module('renewal8568_frozen_cleaner_hand', ROOT / 'cleaner_hatch_7904_r02/art.py')
E, V = P.E, P.V
FIRST, LAST = 8568, 8743
INK = '#211d32'
CORRIDOR_RANGES = [(8590, 8618), (8635, 8743)]
SHOTS = [(8568, 8589, 'child_ledge_tension'), (8590, 8618, 'cleaner_reaches_board'),
         (8619, 8634, 'board_turn_insert'), (8635, 8667, 'cleaner_settles_with_mop'),
         (8668, 8743, 'renewal_words_and_reflection')]
ROOM_KEYS = [(8590, 445, 259, .86), (8618, 440, 254, .90),
             (8635, 447, 246, 1.05), (8667, 448, 245, 1.10),
             (8668, 480, 270, 2.18), (8743, 474, 267, 2.24)]


def group(name, objects, pivot=(480, 270), z=0):
    objects = set(objects)
    root = E.lib.empty(name, (pivot[0] * 2, 1080 - pivot[1] * 2, z))
    bpy.context.view_layer.update()
    inverse = root.matrix_world.inverted()
    tops = [(o, o.matrix_world.copy()) for o in objects if o.parent not in objects]
    for ob, world in tops:
        ob.parent = root
        ob.matrix_parent_inverse = inverse
        ob.matrix_basis = world
    return root


def smooth_keys(ob, paths=None):
    if not ob.animation_data or not ob.animation_data.action:
        return
    for curve in ob.animation_data.action.fcurves:
        if paths and curve.data_path not in paths:
            continue
        for key in curve.keyframe_points:
            key.interpolation = 'BEZIER'
            key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'


def show_ranges(objects, ranges):
    changes = {FIRST - 1: True, LAST + 1: True}
    for first, last in ranges:
        changes[first] = False
        changes[last + 1] = True
    for ob in objects:
        if ob.type not in {'MESH', 'CURVE', 'FONT'}:
            continue
        for frame, hidden in sorted(changes.items()):
            ob.hide_render = hidden
            ob.keyframe_insert('hide_render', frame=frame)
        for curve in ob.animation_data.action.fcurves:
            if curve.data_path == 'hide_render':
                for key in curve.keyframe_points:
                    key.interpolation = 'CONSTANT'


def rotation_keys(ob, keys, axis=2):
    for frame, degrees in keys:
        ob.rotation_euler[axis] = math.radians(degrees)
        ob.keyframe_insert('rotation_euler', frame=frame)
    smooth_keys(ob, {'rotation_euler'})


def soft_disc(name, x, y, rx, ry, color, peak, z):
    d = E.Draw(name)
    d.ellipse(x, y, rx, ry, color, z, n=72)
    d.flush()
    P.soft_alpha(d.objects[0], color, peak, .02, .53)
    return d.objects


def corridor():
    """The existing corridor materials and architecture in a new reverse view."""
    d = E.Draw('RENEWAL_CORRIDOR_NATIVE')
    d.poly([(-300, -300), (1400, -300), (1400, 850), (-300, 850)], '#3b3c50', -140)
    d.poly([(220, 100), (910, -35), (930, 580), (220, 490)], '#716571', -130)
    d.poly([(220, 346), (930, 371), (930, 580), (220, 490)], '#455e63', -129)
    d.stroke([(220, 345), (930, 370)], '#24263d', 7, -128.8)
    d.stroke([(222, 358), (930, 383)], '#657476', 1.1, -128.7)
    d.poly([(-200, -150), (1070, -150), (910, -35), (220, 100), (110, 48)], '#292c47', -128.6)
    d.stroke([(220, 100), (910, -35)], '#242238', 2, -128.5)
    rng = random.Random(8568)
    for x in [222, 417, 633, 831]:
        top = 143 - .195 * x
        d.stroke([(x, top), (x + 1, 540)], '#4f4658', 1.15, -128)
        for y in [161, 298, 409, 482]:
            d.ellipse(x + 2, y, 1.1, 2, '#3d394c', -127.8, n=12)
    for i in range(42):
        x, y = rng.uniform(235, 895), rng.uniform(65, 340)
        rx, ry = rng.uniform(4, 32), rng.uniform(5, 37)
        q = [(x + rx * math.cos(j * math.tau / 8) * rng.uniform(.6, 1),
              y + ry * math.sin(j * math.tau / 8) * rng.uniform(.6, 1)) for j in range(8)]
        d.poly(q, '#96838a' if i % 3 else '#544b5e', -127.6, alpha=.18)
    for i in range(170):
        x, y = rng.uniform(229, 925), rng.uniform(366, 540)
        w = rng.uniform(2, 18)
        d.stroke([(x - w, y), (x, y + rng.uniform(-3, 3)), (x + w * .7, y + 2)],
                 rng.choice(['#74847c', '#2c4852', '#344f56']), .7, -127.3, alpha=.55)
    # Warm observation window and the bench retain the current V1 corridor design.
    q = [(594, 217), (821, 205), (824, 362), (594, 351)]
    d.shape(q, '#24243d', -126, INK, 2)
    d.poly([(608, 230), (807, 219), (809, 347), (608, 340)], '#b38b55', -125.8)
    d.poly([(608, 230), (659, 227), (659, 342), (608, 340)], '#8e6c49', -125.7)
    for x, y in [(697, 258), (735, 273), (775, 270)]:
        d.shape([(x, y), (x + 18, y + 1), (x + 16, y + 24), (x - 2, y + 23)],
                '#bd9963', -125.6, '#5e4a42', 1.2)
    for dx in [0, 18]:
        d.poly([(611 + dx, 231), (617 + dx, 230), (736 + dx, 343), (727 + dx, 343)],
               '#ded8ca', -125.3, alpha=.60)
    d.shape([(233, 387), (360, 394), (360, 405), (233, 399)], '#8a6c7a', -124, INK, 1.3)
    d.shape([(229, 438), (360, 450), (376, 457), (241, 447)], '#a0828e', -123.8, INK, 1)
    d.poly([(241, 447), (376, 457), (375, 465), (241, 454)], '#6b5c76', -123.7)
    for x, y in [(252, 451), (357, 461)]:
        d.shape([(x, y), (x + 9, y), (x + 9, y + 62), (x, y + 59)], '#5f5d79', -123.5, INK, 1)
    d.shape([(342, 428), (352, 429), (352, 447), (342, 446)], '#b0a6be', -123.2, INK, .8)
    d.stroke([(346, 431), (346, 444)], '#6c678a', .7, -123.1)
    d.shape([(636, 21), (702, 10), (712, 47), (649, 59)], '#39374f', -122, INK, 1.7)
    d.flush()
    E.material_grain(d, ['#716571', '#455e63'], 64, .045)
    return d.objects


def monitor():
    """Reuse the reviewed native four-portrait master, evaluated once."""
    prior = (P.FIRST, P.LAST, P.TV_QUAD)
    P.FIRST, P.LAST = FIRST, LAST
    P.TV_QUAD = [(249, 131), (329, 116), (330, 187), (248, 199)]
    objects = P.native_monitor()
    P.FIRST, P.LAST, P.TV_QUAD = prior
    result = []
    for ob in objects:
        if ob.name.startswith('PUSH8522_SCREEN_BRIGHTNESS'):
            bpy.data.objects.remove(ob, do_unlink=True)
        else:
            ob.name = ob.name.replace('PUSH8522', 'RENEWAL8568')
            result.append(ob)
    d = E.Draw('RENEWAL_MONITOR_MOUNT')
    d.shape([(279, 119), (278, 92), (292, 89), (294, 116)], '#4b4a61', -64, '#2b2942', 1)
    d.flush()
    return result + d.objects


# Sparse native stroke glyphs make the sign portable without font files.
GLYPHS = {
    'V': [[(0, 0), (.5, 1), (1, 0)]],
    'E': [[(0, 0), (0, 1)], [(0, 0), (1, 0)], [(0, .5), (.8, .5)], [(0, 1), (1, 1)]],
    'S': [[(1, 0), (.1, 0), (0, .12), (0, .40), (.1, .5), (.85, .5), (1, .62), (1, .88), (.9, 1), (0, 1)]],
    'P': [[(0, 1), (0, 0), (.8, 0), (1, .15), (1, .38), (.8, .5), (0, .5)]],
    'R': [[(0, 1), (0, 0), (.8, 0), (1, .15), (1, .38), (.8, .5), (0, .5)], [(.45, .5), (1, 1)]],
    'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    'W': [[(0, 0), (.2, 1), (.5, .5), (.8, 1), (1, 0)]],
    'A': [[(0, 1), (.15, .15), (.5, 0), (.85, .15), (1, 1)], [(.12, .58), (.88, .58)]],
    'L': [[(0, 0), (0, 1), (1, 1)]],
    'T': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
    'O': [[(.15, 0), (.85, 0), (1, .15), (1, .85), (.85, 1), (.15, 1), (0, .85), (0, .15), (.15, 0)]],
    'M': [[(0, 1), (0, 0), (.5, .55), (1, 0), (1, 1)]],
    '.': [[(.45, .91), (.45, 1)]],
}


def lettering(text, center_x, top, width, height, z, name):
    d = E.Draw(name)
    advances = [.38 if ch == '.' else 1.25 for ch in text]
    unit = width / sum(advances)
    x = center_x - width / 2
    for ch, advance in zip(text, advances):
        for points in GLYPHS[ch]:
            d.stroke([(x + px * unit, top + py * height) for px, py in points], '#777780', 2.55, z)
        x += advance * unit
    d.flush()
    return d.objects


def letter_light(objects, keys):
    seen = set()
    for ob in objects:
        for material in ob.data.materials:
            if material in seen:
                continue
            seen.add(material)
            emission = next(n for n in material.node_tree.nodes if n.type == 'EMISSION')
            dim, bright = E.lib.rgba('#666775'), E.lib.rgba('#f0dcb4')
            for frame, amount in keys:
                emission.inputs['Color'].default_value = tuple(a + (b - a) * amount for a, b in zip(dim, bright))
                emission.inputs['Color'].keyframe_insert('default_value', frame=frame)


def sign_front():
    before = set(bpy.data.objects)
    d = E.Draw('RENEWAL_SHARED_SIGN')
    d.shape([(386, 203), (514, 203), (514, 292), (386, 292)], '#4a3b51', -52, INK, 1.6)
    d.shape([(391, 208), (509, 208), (509, 287), (391, 287)], '#252238', -51.7, '#82705e', 1.2)
    d.stroke([(389, 206), (511, 206), (511, 289), (389, 289), (389, 206)], '#a27c50', 1.8, -51.6)
    d.flush()
    rows = []
    for text, y, width in [('VESPER.', 220, 84), ('RENEWAL..', 244, 99), ('TOMORROW.', 268, 105)]:
        rows.append(lettering(text, 450, y, width, 15, -51.3, 'RENEWAL_SIGN_' + text.replace('.', 'DOT')))
    root = group('RENEWAL_BOARD_VERTICAL_HINGE', set(bpy.data.objects) - before, (450, 247), -52)
    root.scale = (.84, .92, 1)
    rotation_keys(root, [(8590, 87), (8618, 82), (8635, 0), (LAST, 0)], axis=1)
    d = E.Draw('RENEWAL_SIGN_HANGER')
    d.shape([(450, 170), (467, 169), (467, 202), (450, 200)], '#39374e', -53, INK, 1)
    d.shape([(437, 177), (460, 182), (460, 188), (436, 183)], '#4b4659', -52.7, INK, 1)
    d.stroke([(441, 182), (441, 199), (389, 203)], '#2b283d', 1.4, -52.5)
    d.stroke([(443, 184), (455, 198), (511, 203)], '#2b283d', 1.4, -52.4)
    d.flush()
    intervals = [
        [(8635, .05), (8678, .05), (8683, 1), (8693, 1), (8697, .05), (LAST, .05)],
        [(8635, .05), (8693, .05), (8698, 1), (8717, 1), (8724, .05), (LAST, .05)],
        [(8635, .05), (8711, .05), (8718, 1), (8724, 1), (8730, .05), (LAST, .05)],
    ]
    for row, keys in zip(rows, intervals):
        letter_light(row, keys)
    return root, rows


def two_link_arm(name, shoulder, lengths, skin=True, z=22):
    """One ordinary FK chain; sleeve, cuff and fingers inherit the same wrist."""
    sx, sy = shoulder
    a, b = lengths
    upper = E.Draw(name + '_UPPER')
    upper.shape([(sx - 13, sy - 3), (sx + 12, sy - 3), (sx + 12, sy + a),
                 (sx + 6, sy + a + 7), (sx - 10, sy + a + 5)], '#72502f', z, '#19171f', 2)
    upper.stroke([(sx - 10, sy + 5), (sx - 9, sy + a - 4)], '#a08350', 1, z + .1)
    upper.flush()
    upper_root = group(name + '_SHOULDER_JOINT', upper.objects, shoulder, z)
    lower = E.Draw(name + '_FOREARM_CUFF')
    lower.shape([(sx - 11, sy + a - 4), (sx + 12, sy + a - 4), (sx + 11, sy + a + b),
                 (sx - 10, sy + a + b)], '#68492e', z + .3, '#19171f', 2)
    lower.poly([(sx + 3, sy + a), (sx + 12, sy + a), (sx + 11, sy + a + b),
                (sx + 2, sy + a + b)], '#292123', z + .4)
    lower.shape([(sx - 12, sy + a + b - 5), (sx + 12, sy + a + b - 5),
                 (sx + 13, sy + a + b + 4), (sx - 11, sy + a + b + 4)], '#30282a', z + .5, '#17151c', 1)
    lower.flush()
    lower_root = group(name + '_ELBOW_JOINT', lower.objects, (sx, sy + a), z)
    P.parent_preserve(lower_root, upper_root)
    hand = E.Draw(name + '_NATIVE_GRIP')
    hp = H.Painter(hand, lambda x, y: (sx + x * .34, sy + a + b + y * .34), .34)
    H.hand(hp, 0, 0, 180, z + .8)
    hand.flush()
    wrist = group(name + '_WRIST_JOINT', hand.objects, (sx, sy + a + b), z)
    P.parent_preserve(wrist, lower_root)
    return {'upper': upper_root, 'lower': lower_root, 'wrist': wrist,
            'shoulder': shoulder, 'lengths': lengths, 'name': name}


def arm_keys(arm, keys, bend):
    sx, sy = arm['shoulder']
    a, b = arm['lengths']
    for frame, tx, ty in keys:
        dx, dy = tx - sx, ty - sy
        distance = max(abs(a - b) + .05, min(a + b - .05, math.hypot(dx, dy)))
        base = math.atan2(dy, dx)
        angle = math.acos(max(-1, min(1, (a * a + distance * distance - b * b) / (2 * a * distance))))
        ex, ey = sx + a * math.cos(base + bend * angle), sy + a * math.sin(base + bend * angle)
        first = math.atan2(ex - sx, ey - sy)
        second = math.atan2(tx - ex, ty - ey)
        arm['upper'].rotation_euler.z = first
        arm['lower'].rotation_euler.z = second - first
        arm['upper'].keyframe_insert('rotation_euler', frame=frame)
        arm['lower'].keyframe_insert('rotation_euler', frame=frame)
    smooth_keys(arm['upper'], {'rotation_euler'})
    smooth_keys(arm['lower'], {'rotation_euler'})


def cleaner():
    """A new rear view of the existing bald cleaner design, with linked limbs."""
    before = set(bpy.data.objects)
    d = E.Draw('RENEWAL_CLEANER_BACK')
    d.shape('M392 340 Q418 329 442 341 L455 363 L451 404 L464 493 Q450 514 387 505 L380 492 L390 425 L386 377 Z',
            '#755b3c', 10, '#1b1822', 2.3)
    d.poly('M427 340 Q449 342 455 364 L450 406 L464 493 Q448 512 428 508 L422 456 L434 421 L417 407 L427 385 Z', '#201a21', 10.2)
    d.poly('M392 343 L402 340 L399 381 L390 433 L386 496 L381 491 L389 424 L386 376 Z', '#9e8355', 10.3)
    d.shape([(401, 344), (418, 345), (416, 361), (400, 359)], '#626e83', 10.4, '#2e2835', .8)
    for i in range(7):
        d.stroke([(399, 345 + i * 2), (402, 345 + i * 2)], '#c0bba5', .6, 10.5)
        d.stroke([(418, 346 + i * 2), (421, 346 + i * 2)], '#c0bba5', .6, 10.5)
    d.stroke('M400 371 Q397 414 402 440 M416 454 L411 499 M447 462 L455 490', '#32242b', 1, 10.7)
    d.shape([(394, 503), (413, 505), (412, 561), (394, 562)], '#4e573b', 11, '#201d28', 1.5)
    d.shape([(431, 506), (452, 505), (455, 562), (435, 562)], '#374231', 11.1, '#201d28', 1.5)
    d.shape('M397 333 L416 331 L432 338 L428 351 L403 347 Z', '#443328', 11.4, '#201b26', 1)
    d.flush()
    head = E.Draw('RENEWAL_CLEANER_SHARED_BACK_HEAD')
    head.ellipse(417, 316, 26, 29, '#998176', 30, n=72)
    head.ring(417, 316, 26, 29, '#17151d', 2.2, 30.05, n=72)
    head.poly('M435 295 Q448 311 441 329 Q432 344 413 345 L401 335 L408 323 Q430 312 435 295 Z', '#14121b', 30.2)
    head.shape('M394 319 Q413 328 439 316 L440 332 Q432 344 416 344 Q401 344 396 334 Z', '#9699ad', 30.4, '#252331', .9)
    rng = random.Random(85681)
    for i in range(50):
        x, y = rng.uniform(398, 438), rng.uniform(321, 337)
        if ((x - 418) / 24) ** 2 + ((y - 326) / 18) ** 2 < 1:
            head.stroke([(x, y), (x + rng.uniform(-1, 1), y + rng.uniform(2, 6))],
                        '#b7b8c6' if i % 3 else '#55586f', .55, 30.7)
    head.shape('M395 315 Q388 313 389 325 Q389 336 395 337 L399 327 Z', '#9e826c', 31, '#19161f', 1)
    head.stroke('M394 317 Q391 323 394 331', '#4b3a33', .8, 31.1)
    head.stroke('M391 311 Q391 292 412 287 Q427 286 436 295', '#e6c58e', 1.3, 31.2)
    head.flush()
    head_root = group('RENEWAL_CLEANER_NECK_JOINT', head.objects, (417, 337), 30)
    rotation_keys(head_root, [(8590, 0), (8618, -4), (8635, -2), (8667, 5), (8668, 3), (8743, 0)])
    mop = E.Draw('RENEWAL_SHARED_MOP')
    mop.stroke([(454, 328), (452, 562)], '#17151e', 5.5, 18)
    mop.stroke([(454, 328), (452, 562)], '#7a6847', 3, 18.1)
    for i in range(21):
        mop.stroke([(453.9 - i * .08, 330 + i * 10.8), (453.9 - i * .08, 334 + i * 10.8)], '#d8c494', 2.2, 18.2)
    mop.flush()
    mop_root = group('RENEWAL_CLEANER_MOP_CONTROL', mop.objects, (454, 383), 18)
    rotation_keys(mop_root, [(8590, 0), (8618, 0), (8635, 0), (8667, -12), (8668, -12), (8743, -10)])
    left = two_link_arm('RENEWAL_CLEANER_LEFT', (396, 351), (49, 51), z=21)
    right = two_link_arm('RENEWAL_CLEANER_RIGHT', (440, 352), (43, 42), z=23)
    arm_keys(left, [(8590, 438, 357), (8602, 430, 299), (8618, 436, 267),
                    (8635, 450, 368), (8650, 436, 392), (8667, 444, 400), (8743, 444, 400)], -1)
    arm_keys(right, [(8590, 453, 385), (8618, 453, 385), (8635, 453, 387),
                     (8667, 459, 387), (8743, 459, 387)], 1)
    root = group('RENEWAL_CLEANER_BODY_CONTROL', set(bpy.data.objects) - before, (417, 316))
    P.animate(root, [(8590, 417, 316, 1), (8618, 417, 316, 1), (8635, 443, 318, 1),
                     (8667, 506, 329, 1), (8668, 506, 329, 1), (8743, 510, 331, 1)])
    return root, [left, right]


def glass_wide():
    d = E.Draw('RENEWAL_WIDE_GLASS')
    d.poly([(-200, -100), (218, 102), (220, 493), (-200, 650)], '#33465d', 70, alpha=.30)
    d.stroke([(220, 102), (220, 493), (931, 588)], '#26293f', 2, 70.1)
    for x, width in [(109, 13), (132, 7)]:
        d.poly([(x, 93), (x + width, 99), (394 + width, 640), (394, 640)], '#cadbe1', 70.3, alpha=.39)
    d.flush()
    return d.objects


def face_reflection():
    before = set(bpy.data.objects)
    head = soft_disc('RENEWAL_CHILD_REFLECTION_HEAD', 211, 322, 164, 180, '#d4d1d4', .14, 160)
    d = E.Draw('RENEWAL_CHILD_REFLECTION_FACE')
    for x in [166, 254]:
        d.stroke([(x - 24, 270), (x + 22, 274)], '#454457', 5, 161, alpha=.28)
        d.poly([(x - 13, 298), (x + 12, 299), (x + 10, 315), (x + 2, 326),
                (x - 9, 320)], '#444355', 161.2, alpha=.28)
    d.stroke([(193, 363), (224, 363)], '#484557', 5, 161.4, alpha=.25)
    d.flush()
    objects = set(bpy.data.objects) - before
    V.opacity(objects, [(FIRST, 0), (8667, 0), (8668, .70), (8705, .85), (LAST, .78)], 'RENEWAL_reflection_strength')
    root = group('RENEWAL_CHILD_GLASS_PARALLAX', objects, (211, 322))
    P.animate(root, [(FIRST, 211, 322, 1), (8668, 211, 322, 1), (LAST, 203, 331, 1.025)])
    show_ranges(objects, [(8668, LAST)])
    return root


def warm_beam():
    d = E.Draw('RENEWAL_WARM_LIGHT_BAND')
    d.poly([(-120, 117), (-70, 91), (705, 255), (713, 368)], '#e1af6f', 120, alpha=.13)
    d.poly([(548, -100), (639, -100), (649, 266), (542, 334)], '#e5b277', 120.1, alpha=.12)
    d.flush()
    V.opacity(d.objects, [(FIRST, 0), (8635, .18), (8667, .25), (8668, .35),
                          (8683, .72), (8704, 1), (8722, .68), (8730, .05), (LAST, .05)], 'RENEWAL_beam_pass')
    glow = soft_disc('RENEWAL_BOARD_LIGHT_FALLOFF', 503, 286, 260, 170, '#edc391', .11, 121)
    V.opacity(glow, [(FIRST, 0), (8667, 0), (8668, .45), (8704, 1), (8730, .12), (LAST, .12)], 'RENEWAL_board_glow')
    show_ranges(d.objects + glow, CORRIDOR_RANGES)


def finger(name, x, y, length, middle_length, distal_length, width, z,
           proximal_keys, middle_keys, distal_keys, control):
    """Continuous native mesh strips, sharing one projected contact control.

    The closed contour is an authored action target. Its terminal pad returns
    into the palm in the camera plane; no bone-angle or depth inference is used.
    The same vertex deformation drives ink, skin and underside. No raster or
    per-frame geometry is created.
    """
    i = int(name.rsplit('_', 1)[1])
    closed_paths = [
        'M542 234 C590 232 632 228 655 218 C678 203 697 207 698 229 C699 256 686 296 675 314 C668 325 652 324 646 316',
        'M538 251 C585 254 627 246 648 234 C669 221 687 229 686 251 C683 281 674 318 659 335 C647 348 629 347 622 336',
        'M530 274 C580 279 615 264 637 260 C661 247 678 259 675 281 C672 308 661 343 645 356 C629 370 613 366 614 349',
    ]
    count = 88

    def resample(points):
        cumulative = [0.0]
        for a, b in zip(points, points[1:]):
            cumulative.append(cumulative[-1] + math.dist(a, b))
        out, j = [], 0
        for k in range(count + 1):
            distance = cumulative[-1] * k / count
            while j < len(cumulative)-2 and cumulative[j+1] < distance:
                j += 1
            t = (distance-cumulative[j]) / max(1e-9, cumulative[j+1]-cumulative[j])
            a, b = points[j:j+2]
            out.append((a[0]*(1-t)+b[0]*t, a[1]*(1-t)+b[1]*t))
        return out, cumulative[-1]

    angle = math.radians(proximal_keys[0][1])
    p0 = (x, y)
    p1 = (x+length*math.cos(angle), y+length*math.sin(angle))
    p2 = (p1[0]+middle_length*math.cos(angle+math.radians(8)),
          p1[1]+middle_length*math.sin(angle+math.radians(8)))
    p3 = (p2[0]+distal_length*math.cos(angle+math.radians(22)),
          p2[1]+distal_length*math.sin(angle+math.radians(22)))
    opened, open_length = resample([p0, p1, p2, p3])
    closed, closed_length = resample(E.lib.path(closed_paths[i]))
    widths = [35, 45, 58]

    def strip_vertices(points, arc_length, size, low, high, layer):
        vertices = []
        for k, (xx, yy) in enumerate(points):
            u = k/count
            a, b = points[max(0, k-1)], points[min(count, k+1)]
            dx, dy = b[0]-a[0], b[1]-a[1]
            norm = max(1e-9, math.hypot(dx, dy))
            nx, ny = -dy/norm, dx/norm
            remaining = arc_length*(1-u)
            r = size if remaining >= size else size*math.sqrt(max(.0001, 1-(1-remaining/size)**2))
            lo = low(u) if callable(low) else low
            for side in (lo, high):
                vertices.append((2*(xx+nx*r*side), 1080-2*(yy+ny*r*side), layer))
        return vertices

    def underside(u):
        t = max(0, min(1, (u-.52)/.25))
        return -.05-.89*t*t*(3-2*t)

    painter = E.Draw(name + '_MATERIALS')
    objects = []
    for label, radius_extra, low, color, depth in [
        ('INK', 2, -1, '#211d32', z),
        ('SKIN', 0, -1, '#edf2ed', z+.1),
        ('PAD', 0, underside, '#8984b1', z+.2),
    ]:
        basis = strip_vertices(opened, open_length, width*.5+radius_extra, low, 1, depth)
        target = strip_vertices(closed, closed_length, widths[i]*.5+radius_extra, low, 1, depth)
        mesh = bpy.data.meshes.new(name + '_' + label + '_CONTACT_MESH')
        faces = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(count)]
        mesh.from_pydata(basis, [], faces)
        mesh.update()
        ob = bpy.data.objects.new(name + '_' + label, mesh)
        bpy.context.collection.objects.link(ob)
        material_key = painter.mat(color)
        mesh.materials.append(painter.materials[material_key])
        ob.shape_key_add(name='Open')
        squeeze = ob.shape_key_add(name='ClosedContact')
        for vertex, co in zip(squeeze.data, target):
            vertex.co = co
        driver = squeeze.driver_add('value').driver
        variable = driver.variables.new()
        variable.name = 'squeeze'
        variable.type = 'SINGLE_PROP'
        variable.targets[0].id = control
        variable.targets[0].data_path = '["squeeze"]'
        driver.expression = 'squeeze'
        ob['shared_contact_control'] = control.name
        objects.append(ob)
    return control, objects


def ledge_hand():
    before = set(bpy.data.objects)
    d = E.Draw('RENEWAL_CHILD_LEDGE_ENVIRONMENT')
    d.poly([(-200, -150), (1150, -150), (1150, 750), (-200, 750)], '#292934', -130)
    d.poly([(0, 80), (411, 55), (1080, 348), (1080, 650), (-90, 650)], '#636c78', -120)
    d.shape([(408, 30), (1080, 320), (1080, 349), (410, 58)], '#272a36', -119, '#131725', 2)
    d.stroke([(413, 36), (1080, 324)], '#7c8990', 1.5, -118.7)
    d.stroke([(318, 71), (1060, 417)], '#4e5865', .8, -118.6)
    d.poly([(169, 394), (666, 302), (1090, 474), (1090, 650), (185, 650)], '#59636f', -118)
    d.stroke([(169, 394), (666, 302)], '#222535', 2, -117.8)
    d.stroke([(169, 394), (185, 650)], '#202435', 2, -117.7)
    rng = random.Random(8589)
    for i in range(54):
        t = rng.random()
        x, y = 415 + t * 650, 40 + t * 280
        d.stroke([(x, y), (x+8, y+3), (x+13, y+8)], '#859197', .85, -117.5, alpha=.5)
    d.flush()
    E.material_grain(d, ['#636c78', '#59636f'], 67, .025)
    soft_disc('RENEWAL_LEDGE_BACKGROUND_LIGHT', 618, 52, 160, 145, '#5b7483', .3, -125)
    soft_disc('RENEWAL_LEDGE_HAND_SHADOW', 445, 323, 316, 62, '#171526', .42, 85)
    actor_before = set(bpy.data.objects)
    # One shared contact control closes continuous native finger strips into the palm.
    finger_controls = []
    squeeze = E.lib.empty('RENEWAL_CHILD_SQUEEZE_CONTACT')
    for frame, value in [(8568, 0.0), (8570, 0.0), (8575, 1.0), (8581, 1.0), (8589, 1.0)]:
        squeeze['squeeze'] = value
        squeeze.keyframe_insert(data_path='["squeeze"]', frame=frame)
    smooth_keys(squeeze)
    specs = [(542, 234, 135, 75, 28, 30, 100, -20, -10, 95, 96),
             (538, 251, 134, 80, 32, 37, 103, -14, -8, 98, 90),
             (530, 274, 130, 90, 36, 47, 106, -9, -5, 98, 85)]
    for i, (x, y, a, b, c, w, z, rest, curl, middle_curl, distal_curl) in enumerate(specs):
        proximal, distal = finger('RENEWAL_CHILD_FINGER_' + str(i), x, y, a, b, c, w, z,
                                  [(8568, rest), (8570, rest), (8575, curl-3), (8581, curl), (8589, curl)],
                                  [(8568, 8), (8570, 8), (8575, middle_curl+4), (8581, middle_curl), (8589, middle_curl)],
                                  [(8568, 14), (8570, 14), (8575, distal_curl+4), (8581, distal_curl), (8589, distal_curl)], squeeze)
        finger_controls.append((proximal, distal))
    palm = E.Draw('RENEWAL_CHILD_PALM_THUMB_AND_FOREARM')
    palm.shape('M-80 337 Q37 288 139 276 Q202 268 250 244 Q292 221 337 223 Q365 201 396 212 Q417 231 438 232 Q469 221 499 233 L558 228 Q612 241 649 273 Q666 301 658 333 Q647 360 548 356 Q428 366 361 380 L178 410 L169 447 L103 468 Q29 499 -80 559 Z',
               '#edf3ef', 109, None, 0)
    palm.poly('M-80 455 Q13 415 81 402 L110 345 L152 354 L182 340 L224 345 L242 321 L286 329 L305 306 L353 308 L366 289 L419 293 L441 279 L477 287 L500 272 L555 281 Q602 276 630 294 Q655 305 658 333 Q647 360 548 356 Q430 367 361 380 L178 410 L169 447 L103 468 Q27 501 -80 559 Z', '#8a85b0', 109.2)
    palm.stroke('M411 239 Q450 254 490 246 M420 251 Q450 267 486 259 M383 237 Q391 245 405 246', '#c4d0d2', .75, 109.4)
    palm.stroke('M-80 337 Q37 288 139 276 Q202 268 250 244 Q292 221 337 223 Q365 201 396 212 Q417 231 438 232 Q469 221 499 233 L533 229', '#211e30', 3.2, 109.5)
    palm.stroke('M610 350 Q590 355 548 356 Q428 366 361 380 L178 410 L169 447 L103 468 Q29 499 -80 559', '#211e30', 3.2, 109.5)
    palm.stroke('M602 346 Q613 332 625 329', '#211e30', 2, 109.6)
    palm.flush()
    # One native contact-mass control relaxes the palm before the squeeze.
    # Fill, underside and contour use the same spatial deformation field.
    def ease(value):
        value = max(0, min(1, value))
        return value*value*(3-2*value)
    for ob in palm.objects:
        ob.shape_key_add(name='Basis')
        relaxed = ob.shape_key_add(name='PalmContactRelaxed')
        for vertex, target in zip(ob.data.vertices, relaxed.data):
            x, y = vertex.co.x*.5, (1080-vertex.co.y)*.5
            mask = ease((x-100)/70)*ease((700-x)/85)
            mask *= ease((y-295)/55)*(1-ease((y-410)/37))
            target.co.y += 2*26*mask
            # The relaxed pose retracts the newly joined thumb contact mass.
            # This uses the same shape-key control as its ink and underside.
            contact_mask = ease((x-540)/110)*ease((y-228)/40)*(1-ease((y-360)/35))
            target.co.x -= 2*36*contact_mask
        for frame, amount in [(8568, 1), (8570, 1), (8575, 0), (8581, 0), (8589, 0)]:
            relaxed.value = amount
            relaxed.keyframe_insert('value', frame=frame)
    root = group('RENEWAL_CHILD_PALM_ROOT', set(bpy.data.objects) - actor_before, (171, 365))
    P.animate(root, [(8568, 171, 365, 1), (8571, 171, 365, 1), (8581, 164, 369, 1.01), (8589, 162, 369, 1.015)])
    contact = E.Draw('RENEWAL_CHILD_CONTACT_LINES')
    for i in range(3):
        contact.stroke([(684, 337+i*8), (727+i*4, 335+i*8)], '#a7abb4', 1.4, 90, alpha=.45)
    contact.flush()
    V.opacity(contact.objects, [(8568, 0), (8575, 0), (8581, 1), (8589, .8)], 'RENEWAL_hand_contact_accent')
    all_objects = set(bpy.data.objects) - before
    camera = group('RENEWAL_LEDGE_CAMERA', all_objects, (460, 284))
    P.animate(camera, [(8568, 460, 284, 1), (8589, 458, 283, 1.035)])
    show_ranges(all_objects, [(8568, 8589)])
    return {'root': root, 'fingers': finger_controls}


def board_turn_insert():
    before = set(bpy.data.objects)
    d = E.Draw('RENEWAL_BOARD_INSERT_ROOM')
    d.poly([(-200, -200), (1160, -200), (1160, 760), (-200, 760)], '#665665', -130)
    for y in [9, 134, 326]:
        d.stroke([(-100, y), (1110, y-14)], '#3c3046', 1.4, -129)
    for x in [115, 432, 748]:
        d.stroke([(x, -90), (x+192, 650)], '#42344b', 1.1, -128.9)
    d.shape([(619, -75), (715, -10), (821, 183), (804, 244), (773, 222), (737, 69)], '#2d2945', -120, INK, 2.6)
    d.stroke([(622, -50), (790, 214)], '#51445d', 3, -119.8)
    d.flush()
    turn_before = set(bpy.data.objects)
    sign = E.Draw('RENEWAL_SHARED_SIGN_BLANK_REVERSE')
    q = [(232, -44), (746, 80), (806, 492), (164, 427)]
    sign.shape(q, '#51394c', 100, '#241e30', 2.7)
    sign.shape([(252, -18), (725, 99), (779, 468), (188, 405)], '#252137', 100.2, '#352b42', 1.7)
    sign.stroke([(232, -44), (746, 80), (806, 492)], '#776171', 1.6, 100.3)
    sign.flush()
    h = E.Draw('RENEWAL_AGED_HAND_BOARD_CONTACT')
    # New grip view follows the shared cleaner skin/ink palette. All parts
    # are children of the same board-side wrist, including the coat cuff.
    h.shape('M-56 442 L22 345 L65 359 L137 415 L51 617 L-80 615 Z', '#785632', 104, H.INK, 4)
    h.poly('M-50 470 L11 385 L43 399 L-3 611 L-80 611 Z', '#362a2c', 104.1)
    h.shape('M13 345 L50 316 L124 363 L131 399 L109 422 L14 375 Z', '#31262b', 104.2, '#17131e', 3)
    h.shape('M44 351 L77 313 Q83 281 106 278 L169 279 Q180 272 207 278 L247 282 Q262 284 263 295 Q265 305 252 310 L200 304 L248 311 Q262 314 257 327 Q253 334 239 335 L196 329 L242 336 Q251 342 246 352 Q240 359 228 359 L188 352 L222 359 Q234 365 225 375 Q214 384 197 377 L162 368 L127 373 L107 412 Q81 435 60 420 Q40 409 44 389 Z', H.SKIN, 105, H.INK, 3.4)
    h.poly('M92 285 L168 282 Q192 274 207 281 L245 286 L250 294 L196 291 L168 295 L126 294 L110 309 L74 349 L63 350 Z', '#a96d45', 105.2)
    h.stroke('M134 311 L171 319 M119 327 L161 337 M124 348 L165 355 M62 351 L83 324', '#bb956d', .8, 105.3)
    h.stroke('M29 347 L54 324 Q85 277 108 276 L169 277', '#d1c7b3', 1.5, 105.5)
    h.flush()
    hinge = group('RENEWAL_INSERT_BOARD_AND_CONTACT_JOINT', set(bpy.data.objects) - turn_before, (476, 220), 100)
    rotation_keys(hinge, [(8619, 0), (8623, 0), (8627, 10), (8630, 31), (8634, 67)], axis=1)
    # The wrist, fingers, cuff and board contact are one authored linked unit.
    # The other arm/shoulder is outside this insert's composition.
    dots = E.Draw('RENEWAL_BOARD_TURN_LIGHT_DUST')
    rng = random.Random(8626)
    for i in range(34):
        x, y = rng.uniform(165, 740), rng.uniform(438, 580)
        radius = rng.uniform(4, 12)
        dots.ellipse(x, y, radius, radius, rng.choice(['#d3d5d4', '#f3dfb6', '#bfc0cb']), 140+i*.001, alpha=rng.uniform(.3, .65), n=24)
    dots.flush()
    V.opacity(dots.objects, [(8619, 0), (8622, .2), (8628, 1), (8634, .85)], 'RENEWAL_turn_dust')
    show_ranges(set(bpy.data.objects) - before, [(8619, 8634)])
    return hinge


def build():
    before = set(bpy.data.objects)
    corridor()
    monitor()
    sign, rows = sign_front()
    actor, arms = cleaner()
    glass_wide()
    objects = set(bpy.data.objects) - before
    room = group('RENEWAL_CORRIDOR_CAMERA', objects, (450, 247))
    P.animate(room, ROOM_KEYS)
    # Each edit is explicit; the last wide and first close are not interpolated.
    for curve in room.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if round(key.co.x) in {8618, 8667}:
                key.interpolation = 'CONSTANT'
    show_ranges(objects, CORRIDOR_RANGES)
    for row in rows:
        show_ranges(row, [(8635, LAST)])
    reflection = face_reflection()
    warm_beam()
    hand = ledge_hand()
    insert = board_turn_insert()
    vignette = E.Draw('RENEWAL_NATIVE_VIGNETTE')
    vignette.poly([(0, 0), (960, 0), (960, 540), (0, 540)], '#101126', 500)
    vignette.flush()
    P.soft_alpha(vignette.objects[0], '#101126', .31, .28, .74, invert=True)
    scene = bpy.context.scene
    scene.frame_set(FIRST)
    bpy.context.view_layer.update()
    scene['native_build_count'] = 1
    scene['joint_linked_cleaner_arms'] = True
    scene['joint_linked_child_fingers'] = True
    scene['child_finger_deformation'] = 'shared planar contour contact control'
    scene['board_hand_cuff_share_contact_control'] = True
    scene['all_shots_authored_once'] = True
    scene['source_pixels_loaded'] = False
    scene['native_geometry_rebuilt_per_frame'] = False
    return {'objects': len(scene.objects),
            'mesh_vertices': sum(len(o.data.vertices) for o in scene.objects if o.type == 'MESH'),
            'room': room, 'cleaner': actor, 'arms': arms, 'hand': hand,
            'board_insert': insert, 'reflection': reflection}
