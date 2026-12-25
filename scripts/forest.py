"""The forest night set for port.py. All distances are in the fight's world space."""
import math
import random

import bpy
from mathutils import Vector

from kit import GREY, S, Capsule, cel, flat, lin, mesh
from forest_mesh import Shapes


def _paint(mat, mask, color, mode='MIX'):
    """Keep the kit's light bands and hatch pattern underneath a surface treatment."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    emission = next(n for n in nodes if n.type == 'EMISSION')
    mix = nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = mode
    links.new(mask, mix.inputs[0])
    links.new(emission.inputs[0].links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin(color)
    links.new(mix.outputs[2], emission.inputs[0])


def _ramp(mat, source, start, end, amount=1.0):
    node = mat.node_tree.nodes.new('ShaderNodeMapRange')
    node.clamp = True
    node.inputs['From Min'].default_value = start
    node.inputs['From Max'].default_value = end
    node.inputs['To Max'].default_value = amount
    mat.node_tree.links.new(source, node.inputs[0])
    return node.outputs[0]


def _mist(mat, haze):
    # Distance tint on scenery only. Clear air around the fighters and their props.
    if not GREY:
        camera = mat.node_tree.nodes.new('ShaderNodeCameraData')
        _paint(mat, _ramp(mat, camera.outputs['View Distance'], 5, 45, .90), haze)
    return mat


def _noise(mat, scale, stretch=(1, 1, 1)):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 3
    co = nodes.new('ShaderNodeVectorMath')
    co.operation = 'MULTIPLY'
    co.inputs[1].default_value = stretch
    links.new(nodes.new('ShaderNodeNewGeometry').outputs['Position'], co.inputs[0])
    links.new(co.outputs[0], tex.inputs['Vector'])
    return tex.outputs['Fac']


def _floor(world, half, haze):
    """One continuous surface at foot level, including the path and its ragged edges.

    port.add_hole() cuts through the whole surface when the ground caves in.
    """
    mat = cel('Earth', '#926e54', '#63474a', deep='#383042', tint=.26)
    if not GREY:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        pos = nodes.new('ShaderNodeNewGeometry').outputs['Position']

        # Worn ochre soil gives way to moss and decomposing needles at the verge.
        xy = nodes.new('ShaderNodeSeparateXYZ')
        links.new(pos, xy.inputs[0])
        distance = nodes.new('ShaderNodeMath')
        distance.operation = 'ABSOLUTE'
        links.new(xy.outputs['Y'], distance.inputs[0])
        border = nodes.new('ShaderNodeMath')
        border.operation = 'MULTIPLY_ADD'
        links.new(_noise(mat, .36), border.inputs[0])
        border.inputs[1].default_value = 3.4
        links.new(distance.outputs[0], border.inputs[2])
        edge = half * .69 + 1.7
        _paint(mat, _ramp(mat, border.outputs[0], edge - .2, edge + .1), '#529eaf', 'MULTIPLY')
        _paint(mat, _ramp(mat, _noise(mat, .65, (1, 1.8, 1)), .52, .55), '#cdc3d1', 'MULTIPLY')
        _paint(mat, _ramp(mat, _noise(mat, 6), .65, .68), '#b5a5a2', 'MULTIPLY')
        wet = min(1., max(0., world.get('wet', .9)))
        if wet:
            pools = _noise(mat, .56, (1, 2.8, 1))
            _paint(mat, _ramp(mat, pools, .61, .63, wet * .64), '#455675')
            _paint(mat, _ramp(mat, pools, .69, .70, wet * .86), '#93b6cc')
    return mesh('ForestFloor', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)],
                [(0, 1, 2, 3)], _mist(mat, haze))


def _lighting(world, door):
    def light(name, kind, color, power, origin):
        data = bpy.data.lights.new(name, kind)
        data.energy = power
        data.color = lin(color)[:3]
        obj = bpy.data.objects.new(name, data)
        S.collection.objects.link(obj)
        obj.location = origin
        if kind == 'SUN':
            obj.rotation_euler = (-Vector(origin)).to_track_quat('-Z', 'Y').to_euler()
            data.angle = math.radians(3)
        return data

    # Let the moon rake down the path. A soft sky fill keeps faces legible under boughs.
    direction = Vector((-1, -.035, .40)).normalized()
    power = world.get('moon', 1.1)
    light('Moon', 'SUN', '#a8ceff', power, direction)
    fill = light('Skylight', 'SUN', '#d2e3ff', power * .55, (.55, -.65, .76))
    fill.use_shadow = False
    if door:
        window = Vector(door['rest']) + Vector((1.96, .28, .205))
        light('Window spill', 'POINT', '#ffb060', 155, window).shadow_soft_size = .35
    if not GREY and power > 0:
        disk = flat('Moonlight', '#ddf7ff')
        disk.node_tree.nodes['Emission'].inputs[1].default_value = 2.3 * power
        rim = [(14 * math.cos(i * math.tau / 64), 14 * math.sin(i * math.tau / 64), 0)
               for i in range(64)]
        moon = mesh('MoonDisc', rim, [tuple(range(64))], disk)
        moon.location = direction * 360
        moon.rotation_euler = (-direction).to_track_quat('Z', 'Y').to_euler()
        moon.visible_shadow = False
        return moon


def _trunk(batch, rng, x, y, radius, height, bark, detailed, width):
    """Flared foot, tapered bole and snapped branches below the living crown."""
    n = 12 if detailed else 6
    phase = rng.random() * math.tau
    ribs = []
    for i in range(n):
        a = phase + math.tau * i / n
        r = radius * rng.uniform(.87, 1.1)
        ribs.append((r * math.cos(a), r * math.sin(a)))
    profile = [(-.08, 1.48), (.56, 1.04), (height * .38, .79), (height * .95, .18)]
    batch.solid([[(x + dx * scale, y + dy * scale, z) for dx, dy in ribs]
                 for z, scale in profile], bark)
    if not detailed:
        return
    for i in range(5):
        a = phase + i * 2.4
        z = rng.uniform(1.7, 4.2)
        reach = min(width, radius * rng.uniform(1.45, 2.6))
        tip = (x + reach * math.cos(a), y + reach * math.sin(a), z + rng.uniform(.15, .55))
        batch.taper((x, y, z), tip, radius * .24, radius * .055, bark, 5)


def _crown(batch, rng, x, y, base, height, width, needles, detailed):
    """Overlap broken, drooping whorls. Alternate long tips and high notches."""
    layers = rng.randint(6, 8) if detailed else 5
    n = 22 if detailed else 12
    step = (height - base) / (layers + 1)
    for level in range(layers):
        z = base + level * step
        w = width * (1 - .74 * level / layers) * rng.uniform(.86, 1.10)
        phase = rng.random() * math.tau
        hem, shoulder, top = [], [], []
        for i in range(n):
            angle = phase + i * math.tau / n
            dx, dy = math.cos(angle), math.sin(angle)
            reach = w * rng.uniform(.8, 1.2) * (1 if i % 2 else .65)
            drop = rng.uniform(.12, .48) if i % 2 else -.10
            hem.append((x + dx * reach, y + dy * reach, z - drop * step))
            shoulder.append((x + dx * reach * .64, y + dy * reach * .64, z + .59 * step))
            top.append((x + dx * .05, y + dy * .05, z + 2 * step))
        batch.solid([hem, shoulder, top], needles)


def _roots(batch, rng, x, y, radius, bark, half, aura):
    """Branching roots dive into the bank, clear of the lane and the crater rim."""
    for i in range(6):
        a = i * math.tau / 6 + rng.uniform(-.3, .3)
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        length = radius * rng.uniform(2.7, 4.6)
        p = Vector((x, y, 0))
        knee = p + d * length * .56 + side * rng.uniform(-.18, .18)
        end = p + d * length
        if abs(end.y) < half + .68 or not _clear(end.x, end.y, .65, aura):
            continue
        batch.taper(p + Vector((0, 0, .34)), knee, radius * .46, .116, bark)
        batch.taper(knee, end + Vector((0, 0, -.045)), .125, .024, bark)
        batch.taper(knee, end - d * .24 + side * .31, .088, .014, bark, 5)


def _clear(x, y, margin, aura):
    """Static litter would float when the aura lowers the floor."""
    return not aura or math.dist((x, y), aura['at'][:2]) > 1.35 * aura['radius'] + margin


def _gap_distance(x, y, gaps, half):
    """Distance from a tree to the open approach used by the second wave."""
    return min((math.hypot(max(0, abs(x - centre) - 4.0), max(0, abs(y) - half - 7.6))
                for side, centre in gaps if side * y > 0), default=math.inf)


def _grove(rng, aisle, props, hits, half, haze):
    trunks, boughs, distant, roots = Shapes(), Shapes(), Shapes(), Shapes()
    bark = []
    for lit, shade in (('#725453', '#493447'), ('#826455', '#553e48')):
        mat = cel('Bark', lit, shade, '#8994a1', deep='#292236', tint=.25)
        if not GREY:
            grain = _noise(mat, 4.5, (1, 1, .09))
            _paint(mat, _ramp(mat, grain, .56, .58), '#ad99a4', 'MULTIPLY')
            _paint(mat, _ramp(mat, grain, .36, .34, .35), '#bc9574')
        bark.append(_mist(mat, haze))
    needles = [_mist(cel('Fir', lit, shade, deep='#12192d', tint=.25), haze)
               for lit, shade in (('#245356', '#172b39'), ('#316160', '#223849'),
                                  ('#20414c', '#19273c'))]
    far_bark = _mist(cel('Distant trunks', '#373449', '#242338', hatch=False), haze)
    far_fir = _mist(cel('Distant fir', '#1d3b4c', '#15243a', hatch=False), haze)
    hook, door = props.get('hook'), props.get('door')
    gaps = aisle.get('gaps', [])
    near_trees = []
    if hook:
        px, py, pz = hook['pivot']
        span = hook['length'] + 2.6

    def tree(x, y, r, h, width, base, detailed):
        # Allow for the longest irregular branch tips (up to 1.32 times width).
        width = min(width, _gap_distance(x, y, gaps, half) / 1.32)
        if hook:
            clearance = math.hypot(abs(x - px), max(0, abs(y - py) - (span - 2.3)))
            width = min(width, (clearance - .67) / 1.32)
        if width < r:
            return
        wood = rng.choice(bark) if detailed else far_bark
        green = rng.choice(needles) if detailed else far_fir
        _trunk(trunks if detailed else distant, rng, x, y, r, h, wood, detailed and h > 8, width)
        _crown(boughs if detailed else distant, rng, x, y, base, h, width, green, detailed)
        if detailed and h > 8:
            near_trees.append((x, y))
            _roots(roots, rng, x, y, r, wood, half, props.get('aura'))

    # Anchor the cable above the entire swept arc, including the follow-through.
    if hook:
        hemp = cel('Suspension', '#c49765', '#765045', deep='#3d2c37')
        for sign in (-1, 1):
            anchor_y = py + sign * span
            tree(px, anchor_y, .72, pz + 9, 2.45, 8, True)
            trunks.taper((px, anchor_y, pz + 1.4), hook['pivot'], .10, .09, hemp)

    # Offset the boles slightly behind the wall hits to clear the fallen bodies.
    for hit in hits:
        x, y, _ = hit['at']
        if hit['kind'] == 'floor' and abs(y + half) < .35:
            tree(x - .56, -half - 1.02, .49, rng.uniform(15, 20), 1.6, 5.5, True)

    def reserved(x, y):
        if door:
            dx, dy = x - door['rest'][0], y - door['rest'][1]
            if abs(dx) < 3.95 and -.8 < dy < 5.6:
                return True
        if hook and abs(x - px) < 2.55 and abs(y - py) < span + 1:
            return True
        return _gap_distance(x, y, gaps, half) < 1.25

    x0, x1 = aisle['x0'], aisle['x1']
    for side in (-1, 1):
        # Tall first row, low young firs in the gaps, then receding layers of forest.
        for offset, spacing in ((1.05, 2.95), (2.9, 2.25), (5.7, 3.1), (10, 3.3),
                                (15, 3.7), (22, 4.1), (31, 4.8)):
            x = x0 - 4
            while x < x1 + 4:
                x += spacing * rng.uniform(.66, 1.36)
                y = side * (half + offset * rng.uniform(.84, 1.22))
                if reserved(x, y) or any(math.hypot(x - u, y - v) < 1.55 for u, v in near_trees):
                    continue
                if offset == 1.05:
                    tree(x, y, rng.uniform(.28, .58), rng.uniform(13, 23),
                         rng.uniform(1.4, 2.35), rng.uniform(4.2, 7.4), True)
                elif offset == 2.9:
                    tree(x, y, .13, rng.uniform(3.1, 7), rng.uniform(.91, 1.68), .52, True)
                else:
                    tree(x, y, rng.uniform(.21, .5), rng.uniform(10, 24),
                         rng.uniform(1.8, 3.3), rng.uniform(.8, 4.2), False)
        # Close both sightlines down the road, with a dip under the rising moon.
        for depth in (5, 14):
            for y in range(-32, 33, 3):
                x = (x0 if side < 0 else x1) + side * (depth + rng.uniform(-2, 2))
                height = rng.uniform(7, 10) if side < 0 and abs(y) < 5 else rng.uniform(12, 24)
                tree(x, y + rng.uniform(-1, 1), .36, height, 2.7, rng.uniform(.6, 2.5), False)
    if hook:
        # Frame the dodge with slim pines either side of the rope instead of a bare slot.
        for dx, y, r, h in ((-1.72, half + .68, .47, 16), (1.86, half + 1.4, .30, 13),
                            (-1.88, -half - 1.13, .39, 18)):
            tree(px + dx, y, r, h, 1.45, 5.2, True)
    return [batch.finish(name, width) for batch, name, width in (
        (trunks, 'Pines', .028), (boughs, 'Fir boughs', .018),
        (roots, 'Exposed roots', .012), (distant, 'Tree line', 0)) if batch.faces]


def _litter(rng, aisle, props, half, haze):
    leaves, grass, rocks = Shapes(), Shapes(), Shapes()
    leaf_colors = [_mist(cel('Leaf', lit, shade, hatch=False), haze)
                   for lit, shade in (('#ce8449', '#8d4a39'), ('#a05236', '#542e32'),
                                      ('#d0a557', '#77523a'), ('#787443', '#3e4131'))]
    greens = [_mist(cel('Sedge', lit, shade, hatch=False), haze)
              for lit, shade in (('#638467', '#284541'), ('#416957', '#193039'))]
    stone = _mist(cel('Slate', '#697386', '#373b55', '#9dacc2', deep='#272239'), haze)
    aura = props.get('aura')
    x0, x1 = aisle['x0'], aisle['x1']
    for sign in (-1, 1):
        for i in range(int((x1 - x0) * 2.5)):
            # Windrows of folded leaves, thinning out towards the middle of the track.
            x = rng.uniform(x0, x1)
            y = sign * rng.uniform(.25 if i % 6 == 0 else half * .66, half + .95)
            for _ in range(rng.randint(2, 6)):
                p = Vector((x + rng.uniform(-.7, .7), y + rng.uniform(-.34, .34), rng.uniform(.006, .013)))
                if not _clear(p.x, p.y, .2, aura):
                    continue
                a = rng.random() * math.tau
                d = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(.05, .135)
                w = Vector((-d.y, d.x, 0)) * .39
                mid = p + Vector((0, 0, .018))
                leaves.add([p - d, p - w, p + d, p + w, mid],
                           [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rng.choice(leaf_colors))

            # Keep all raised clutter out of the side entrance and the shed.
            # The knocked-back robots and soldier land on the negative bank.
            inset = 1.4 if sign < 0 else .45
            y = sign * rng.uniform(half + inset, half + 2.5)
            if _gap_distance(x, y, aisle.get('gaps', []), half) < .8:
                continue
            if 'door' in props and sign > 0 and abs(x - props['door']['rest'][0]) < 3.2:
                continue
            if not _clear(x, y, .85, aura):
                continue
            for j in range(10):
                a = j * 2.4
                d = Vector((math.cos(a), math.sin(a), 0))
                w = Vector((-d.y, d.x, 0)) * rng.uniform(.023, .06)
                p = Vector((x, y, -.015)) + d * rng.uniform(.02, .25)
                bend = p + d * .09 + Vector((0, 0, rng.uniform(.11, .33)))
                tip = bend + d * rng.uniform(.12, .29) + Vector((0, 0, rng.uniform(-.1, .18)))
                grass.add([p - w, p + w, bend + w * .62, bend - w * .62, tip],
                          [(0, 1, 2, 3), (3, 2, 4)], rng.choice(greens))
            if rng.random() < .08:
                r = rng.uniform(.17, .49)
                profile = [(-.1, 1), (.32, .94), (.76, .58)]
                rings = []
                for z, size in profile:
                    ring = []
                    for j in range(7):
                        a = j * math.tau / 7
                        q = r * size * rng.uniform(.78, 1.18)
                        ring.append((x + q * math.cos(a), y + .81 * q * math.sin(a),
                                     r * (z + rng.uniform(-.09, .09))))
                    rings.append(ring)
                rocks.solid(rings, stone)
    return [batch.finish(name, outline) for batch, name, outline in (
        (leaves, 'Fallen leaves', 0), (grass, 'Undergrowth', 0), (rocks, 'Stones', .012)) if batch.faces]


def build_forest(world, aisle, props, hits):
    """Return the cuttable floor and the scenery that can occlude the figure pass."""
    rng = random.Random(world.get('seed', 7))
    half = aisle['y'] - 1.22  # original inside face of the stacks
    haze = world.get('haze', '#587798')
    ground = _floor(world, half, haze)
    scenery = _grove(rng, aisle, props, hits, half, haze)
    scenery.extend(_litter(rng, aisle, props, half, haze))
    moon = _lighting(world, props.get('door'))
    if moon:
        scenery.append(moon)
    return ground, scenery


class SwingingLog:
    """Same pivot, cable length and angles as Hook. The bridle moves with the log."""
    def __init__(self):
        rope = cel('Hemp', '#e4b676', '#966040', '#ffe1a0', deep='#573639')
        bark = cel('Log bark', '#985333', '#653839', '#d78a4e', deep='#432938')
        wood = cel('Heartwood', '#ffcf83', '#d78447', deep='#935539')
        rings = cel('Growth rings', '#ab5730', '#8e472f', deep='#612e2d')
        self.cable = Capsule(rope, .006)
        log = Shapes()
        centre = Vector((0, 0, -.98))
        axis = Vector((.145, 1, 0)).normalized()
        cross = Vector((axis.y, -axis.x, 0))
        up = Vector((0, 0, 1))
        log.taper(centre - axis * 1.52, centre + axis * 1.52, .31, .33, bark, 16)
        for side in (-1, 1):
            end = centre + axis * 1.52 * side
            for i, radius in enumerate((.276, .205, .18, .088, .067)):
                a = end + axis * (side * .005 * i)
                log.taper(a, a + axis * (side * .005), radius, radius, rings if i % 2 else wood, 16)
            anchor = centre + axis * (.94 * side)
            log.taper((0, 0, 0), anchor + up * .32, .044, .044, rope)
            for offset in (-.08, 0, .08):
                p = anchor + axis * offset
                log.taper(p - axis * .036, p + axis * .036, .357, .357, rope, 16)
        # Long broken strips of bark on the broad side visible during the dodge.
        for i in range(10):
            a = math.tau * i / 10
            normal = cross * math.cos(a) + up * math.sin(a)
            p = centre + normal * .30 + axis * (.25 * math.sin(3 * i))
            log.taper(p - axis * .56, p + axis * .42, .037, .016, rings, 5)
        self.log = log.finish('SwingingLog', .012)

    def place(self, pivot, length, ang):
        angle = math.radians(ang)
        end = Vector(pivot) + Vector((0, -math.sin(angle), -math.cos(angle))) * length
        self.cable.set(pivot, .042, end, .042)
        self.log.location = end
        self.log.rotation_euler = (-angle, 0, 0)

    def objects(self):
        return [self.cable.o, self.log]
