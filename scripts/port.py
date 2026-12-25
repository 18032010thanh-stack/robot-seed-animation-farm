"""fight-kit: a calm fighter walks through a port or forest at night in the rain. A pendulum, robots, gunmen,
bullets in slow motion, a door as a shield, an exploding truck, a second wave, a giant robot from the sky,
and his aura crushes the ground into a crater.
  blender --background --python port.py -- PLAN.json OUT_DIR [--width 1920] [--part 0/4] [--frames a:b] [--stills 1.0,2.5] [--grey] [--save scene.blend]
Writes w/f/d files per frame, then post.py adds the effects (render.sh does all of it).
With --save it renders nothing: it sets up the first moment asked for and saves it as a Blender file to finish by hand.
Plans: examples/port_night.json and examples/forest_night.json from scripts/port_plan.py. Recorded clips in motions/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

W_ = P.get('world', {}); rnd = random.Random(W_.get('seed', 7)); CART = W_.get('style') == 'cartoon'
FOREST = W_.get('place', 'port') == 'forest'
AISLE = P.get('aisle', dict(x0=-40, x1=64, y=5.62))
def wm(name, col, rough=.5, noise=None, hatch=True, rim=None, **kw):
    """world material: cartoon bands (style "cartoon") or real-looking surface"""
    if CART: return cel(name, col, darker(col, .55), rim, hatch=hatch, tint=kw.get('tint', .35), windows=kw.get('windows'))
    return pbr(name, col, rough, noise=noise, puddles=kw.get('puddles'), emit=kw.get('emit'), haze=kw.get('haze', '#c87090'))
SNOW = None                                                                    # lying snow: "snow_cover": 1 in the plan's world makes this material (port only)
if W_.get('snow_cover') and not FOREST:
    SNOW = cel('Snow', '#eef3ff', '#8f9ed0', hatch=False, tint=.2) if CART else pbr('Snow', '#e6ecf8', .85, noise=(2.2, '#b9c4de'))
    if CART and not GREY: SNOW.node_tree.nodes['Emission'].inputs[1].default_value = 2.5          # brighter than a paint color can be: it stays white in the night
def overlay(m, mask, color):
    """paint a color over a cartoon material where mask(N, L) is 1"""
    if GREY: return None                                                       # the grey clay check has plain materials: nothing to paint on
    N, L = m.node_tree.nodes, m.node_tree.links; em = next(n for n in N if n.type == 'EMISSION'); src = em.inputs[0].links[0].from_socket
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mask(N, L), mx.inputs[0]); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = lin(color) if isinstance(color, str) else color; L.new(mx.outputs[2], em.inputs[0]); return mx
def lines_mask(scale, width, axis='X', coords='Object'):
    def f(N, L):
        co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L.new(co.outputs[coords], mp.inputs[0])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = axis; wv.inputs['Distortion'].default_value = 0; L.new(mp.outputs[0], wv.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 1 - width; r.inputs['From Max'].default_value = 1 - width * .6; L.new(wv.outputs['Fac'], r.inputs[0]); return r.outputs[0]
    return f
def noise_mask(scale, cut, soft=.02):
    def f(N, L):
        co = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2; L.new(co.outputs['Object'], nz.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = cut; r.inputs['From Max'].default_value = cut + soft; L.new(nz.outputs['Fac'], r.inputs[0]); return r.outputs[0]
    return f


# ---------------------------------------------------------------------------- world: port at night
def night_sky():
    wo = bpy.data.worlds.new('Night'); S.world = wo; wo.use_nodes = True; N, L = wo.node_tree.nodes, wo.node_tree.links; bg = N['Background']
    if GREY: bg.inputs[0].default_value = lin('#8a8a96'); bg.inputs[1].default_value = .8; return
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    if FOREST:
        stops = [(0, '#6b8bae'), (.10, '#415e88'), (.32, '#203458'), (.68, '#090e26')]
    else:
        stops = [(0, '#6a3440'), (.05, '#34203f'), (.2, '#121530'), (.55, '#06071a')]   # city glow at the horizon, deep night above
    while len(el) < len(stops): el.new(.5)
    for e, (p_, c_) in zip(el, stops): e.position = p_; e.color = lin(c_)
    L.new(sep.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = W_.get('sky_strength', 1.0)
def cont_mat(col, cache={}):
    """container steel: color, dirt, and the typical ribs"""
    if col in cache: return cache[col]
    if CART:                                                                   # cartoon: flat bands, dark rib lines, a few rust spots
        m = cel('Cont' + col, col, darker(col, .6), hatch=True); overlay(m, lines_mask(3.0, .10), darker(col, .5)); overlay(m, noise_mask(1.1, .68), darker(col, .75)); cache[col] = m; return m
    c = Vector(lin(col)[:3]) * .45; m = pbr('Cont' + col, col, .5, noise=(1.3, '#%02x%02x%02x' % tuple(int(min(1, v) ** (1 / 2.2) * 255) for v in c)))
    if not GREY:
        N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); co = N.new('ShaderNodeTexCoord')
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 1.0; wv.inputs['Distortion'].default_value = 0; L.new(co.outputs['Object'], wv.inputs['Vector'])
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.2, 3.2, 3.2); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], wv.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; L.new(wv.outputs['Fac'], bp.inputs['Height'])
        old = [l for l in L if l.to_socket == b.inputs['Normal']]
        if old: L.new(old[0].from_socket, bp.inputs['Normal'])
        L.new(bp.outputs[0], b.inputs['Normal'])
    cache[col] = m; return m
CCOL = ['#8a2f22', '#1f4f7a', '#2f6a3a', '#c8742a', '#6a6e74', '#d8c9a8', '#3a3a6a', '#7a1f2a', '#245a5a']
BEACONS, LAMPS = [], []
HOLE = None
def add_hole(m):
    """a round hole in the ground material (the crater mesh shows through): returns (center node, radius node)"""
    if GREY: return None
    N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
    g = N.new('ShaderNodeNewGeometry'); c = N.new('ShaderNodeCombineXYZ'); r = N.new('ShaderNodeValue'); r.outputs[0].default_value = 0
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; L.new(g.outputs['Position'], d.inputs[0]); L.new(c.outputs[0], d.inputs[1])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L.new(d.outputs['Value'], lt.inputs[0]); L.new(r.outputs[0], lt.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); L.new(lt.outputs[0], ms.inputs[0]); L.new(src, ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
    return c, r
def container(x, y, z, col, length=12.19):
    o = box('Container', (x, y, z + 1.295), (length, 2.44, 2.59), cont_mat(col), .02); WORLD.append(o)
    if CART: ink(o, .045)
    return o
def snow_caps():
    """a cap of snow on every container that has nothing standing on it"""
    cs = [o for o in WORLD if o.name.startswith('Container')]; taken = {tuple(round(v, 1) for v in o.location) for o in cs}
    for o in cs:
        (x, y, z), (sx, sy, sz) = o.location, o.dimensions
        if (round(x, 1), round(y, 1), round(z + 2.6, 1)) in taken: continue
        cap = box('ContainerSnow', (x, y, z + sz / 2 + .05), (sx + .1, sy + .1, .14), SNOW, .05); cap.visible_shadow = False; WORLD.append(cap)
        if CART: ink(cap, .03)
def build_port():
    night_sky()
    gm = SNOW.copy() if SNOW else wm('Asphalt', '#3c3c4a', .55, noise=(2.2, '#131318'), hatch=False, tint=.55, puddles=(.22, W_.get('wet', .85)))   # snow_cover: white ground, no puddles
    if CART and SNOW: overlay(gm, noise_mask(.22, .58), '#c3d0f0')                                                       # drifts in the snow, a little bluer
    elif CART:                                                                 # puddles: lighter, bluish, a bright core. "wet" in the plan: 0 = dry ground, 0.9 = the example, 1 = a little more
        dry = (.9 - min(1., max(0., W_.get('wet', .9)))) * .44; overlay(gm, noise_mask(.22, .58 + dry), '#55628a'); overlay(gm, noise_mask(.22, .66 + dry), '#7a86b0')
    global HOLE; HOLE = add_hole(gm); WORLD.append(mesh('Ground', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], gm))
    paint = wm('Paint', '#d9d3a4' if SNOW else '#d8b032', .5, noise=(4, '#6a5a20'), hatch=False)                 # under snow the yellow only shows through
    for yy in (-3.9, 3.9): WORLD.append(box('Line', (10, yy, .004), (120, .14, .008), paint, 0))
    for i in range(10): WORLD.append(box('Dash', (-40 + i * 11, 0, .004), (4, .14, .008), paint, 0))
    A = AISLE
    for side in (-1, 1):                                                       # the aisle: stacks left and right, a second row behind, more blocks further out
        x = A['x0']
        while x < A['x1']:
            h = rnd.choice((1, 2, 2, 3))
            if side == 1 and abs(x + 6.2 - A.get('door_x', 999)) < 7.5: x += 12.45; continue        # room for the containers that face the aisle
            if any(side == g_[0] and abs(x + 6.2 - g_[1]) < 2 for g_ in A.get('gaps', [])): x += 12.45; continue   # a side alley: enemies come out of it
            for lv in range(h): container(x + 6.2, side * A['y'], lv * 2.6, rnd.choice(CCOL))
            for lv in range(rnd.choice((2, 3, 4))): container(x + 6.2, side * (A['y'] + 2.5), lv * 2.6, rnd.choice(CCOL))
            if rnd.random() < .45: BEACONS.append(Vector((x + 6.2 + rnd.uniform(-4, 4), side * A['y'], h * 2.6 + .15)))
            x += 12.45
        dp = P.get('props', {}).get('door')
        if dp and side == 1:                                                   # three short containers standing across, doors to the aisle
            for i, dx in enumerate((-2.6, 0, 2.6)):
                box_ = box('Container', (dp['rest'][0] + dx, A['y'] - 1.22 + 3.03, 1.295), (2.44, 6.06, 2.59), cont_mat(dp.get('color', '#1f4f7a') if dx == 0 else CCOL[i * 3 % len(CCOL)]), .02); WORLD.append(box_)
                if dx: WORLD.append(box('Door', (dp['rest'][0] + dx, A['y'] - 1.22 - .03, 1.295), (2.3, .06, 2.4), cont_mat(CCOL[i * 3 % len(CCOL)]), .01))
        for j in range(26):
            cx, cy = rnd.uniform(A['x0'], A['x1'] + 30), side * rnd.uniform(12, 60)
            for lv in range(rnd.choice((1, 2, 3, 4))): container(cx, cy, lv * 2.6, rnd.choice(CCOL))
    if SNOW: snow_caps()
    crane = wm('Crane', '#c23a2a', .45, noise=(3, '#5a1a14')); white = wm('CraneW', '#d8d8d2', .45, noise=(3, '#7a7a74'))
    for cx, cy in P.get('cranes', [(30, -22), (52, 24)]):                    # big gantry cranes in the back, with red lights on top
        for dx in (-9, 9):
            for dy in (-6, 6): WORLD.append(ink(box('Leg', (cx + dx, cy + dy, 14), (1.0, 1.0, 28), crane if dy < 0 else white, 0), .08))
        for dy in (-6, 6): WORLD.append(ink(box('Girder', (cx, cy + dy, 28.5), (22, 1.4, 1.6), crane, 0), .08))
        WORLD.append(box('Boom', (cx, cy, 31), (2.2, 46, 1.8), white, 0)); WORLD.append(box('Cab', (cx + 2, cy - 3, 29.8), (3, 3, 2.4), white, 0))
        for p_ in ((cx - 9, cy - 6, 28.2), (cx + 9, cy + 6, 28.2), (cx, cy + 23, 32), (cx, cy - 23, 32)): BEACONS.append(Vector(p_))
    pole = wm('Pole', '#6a6c74', .4)
    for i_, px_ in enumerate(P.get('lamps_x', list(range(-36, 70, 12)))):      # sodium lamps: pools of orange light on the wet ground, left and right in turn
        for side in ((1,) if i_ % 2 else (-1,)):
            bpy.ops.mesh.primitive_cylinder_add(radius=.14, depth=14, location=(px_, side * 4.15, 7)); o = bpy.context.object; o.data.materials.append(pole); WORLD.append(o)
            WORLD.append(box('Arm', (px_, side * 3.4, 13.9), (.2, 1.6, .2), pole, 0)); hd_ = box('Lamp', (px_, side * 2.7, 13.8), (.8, .5, .18), flat('LampOn', '#ffd08a'), 0); WORLD.append(hd_)
            if not GREY: hd_.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = 12
            li = bpy.data.lights.new('Sodium', 'SPOT'); li.energy = W_.get('lamp', 16000) if not GREY else 3000; li.color = lin('#ffad55')[:3]; li.spot_size = math.radians(115); li.spot_blend = .7; li.shadow_soft_size = .4
            lo = bpy.data.objects.new('Sodium', li); S.collection.objects.link(lo); lo.location = (px_, side * 2.7, 13.6); lo.rotation_euler = (0, 0, 0); LAMPS.append(lo)
    city = cel('City', '#1d1b30', '#141226', hatch=False, tint=0, windows=('#ffc27a', .14)) if CART else pbr('City', '#14131f', .5, noise=(1.2, '#0b0a12'), emit=(1.2, .0, '#ffc27a', .14), haze=W_.get('haze', '#1e1a34'))
    for i in range(140):                                                       # skyline far away
        a = rnd.uniform(-1.1, 1.1) + (0 if i % 2 else math.pi); d = rnd.uniform(160, 420); h = rnd.uniform(10, 25 + d * .12); b_ = rnd.uniform(10, 26)
        WORLD.append(box('Tower', (d * math.cos(a) + 20, d * math.sin(a), h / 2), (b_, b_ * rnd.uniform(.7, 1.3), h), city, 0))
    bm = flat('Beacon', '#ff2a1a')
    if not GREY: bm.node_tree.nodes['Emission'].inputs[1].default_value = 10
    for i, p_ in enumerate(BEACONS):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=tuple(p_)); o = bpy.context.object; o.data.materials.append(bm); o.visible_shadow = False; WORLD.append(o)
    moon = bpy.data.lights.new('Moon', 'SUN'); moon.energy = W_.get('moon', 1.1); moon.color = lin('#8ea4ff')[:3]; moon.angle = math.radians(3)
    mo = bpy.data.objects.new('Moon', moon); S.collection.objects.link(mo); mo.rotation_euler = (Vector((.4, -.6, -1))).to_track_quat('-Z', 'Y').to_euler()
    try: S.view_settings.view_transform = 'AgX' if not GREY else 'Standard'; S.view_settings.look = 'AgX - Punchy' if not GREY else 'None'
    except Exception: pass
    try: S.eevee.use_raytracing = True
    except Exception: pass


# ---------------------------------------------------------------------------- props
class Rifle:
    """a rifle held with both hands: barrel along the line from the right hand to the left hand"""
    def __init__(s):
        m = toon('Gun', '#3a3c42', '#121317', '#8a90a0'); s.c = [Capsule(m, .010) for _ in range(4)]
    def place(s, J):
        R, L_ = J['hand_r'], J['hand_l']; d = (L_ - R).normalized(); up = perp(Vector((0, 0, 1)), d)
        s.c[0].set(R - d * .28, .045, R + d * .15, .045); s.c[1].set(R + d * .15, .026, R + d * .62, .022)          # stock + body, barrel
        s.c[2].set(R + d * .05 - up * .02, .03, R + d * .07 - up * .16, .026); s.c[3].set(R - d * .05, .02, R - d * .04 - up * .1, .02)    # magazine, grip
        s.muzzle = R + d * .66
    def objects(s): return [c.o for c in s.c]
class Hook:
    """crane hook on a long cable: swings like a pendulum"""
    def __init__(s):
        steel = toon('Hook', '#c9a227', '#5a4410', '#ffe08a'); cable = toon('Cable', '#2a2a2e', '#0c0c0f', '#6a6a72')
        s.cable = Capsule(cable, .006); s.parts = [Capsule(steel, .014) for _ in range(9)]
    def place(s, pivot, length, ang):
        pv = Vector(pivot); d = Vector((0, -math.sin(math.radians(ang)), -math.cos(math.radians(ang)))); end = pv + d * length; s.cable.set(pv, .035, end, .035)
        s.parts[0].set(end, .30, end + d * .75, .34)                                                            # pulley block
        side = Vector((0, d.z, -d.y)).normalized(); b0 = end + d * 1.0; b1 = b0 + d * .55; s.parts[1].set(b0, .11, b1, .10)        # shank
        r_ = .36; c_ = b1 + side * r_; th = [math.pi - (math.pi + .7) * i / 6 for i in range(7)]                  # the J: half circle down and up to the tip
        pts = [c_ + side * (r_ * math.cos(a)) + d * (r_ * math.sin(a)) for a in th]
        for i in range(6): s.parts[2 + i].set(pts[i], .10 - .009 * i, pts[i + 1], .10 - .009 * (i + 1))
        s.parts[8].set(pts[-1], .046, pts[-1] - d * .12 + side * .05, .012); s.tip = pts[3]
    def objects(s): return [s.cable.o] + [p.o for p in s.parts]
class Bullets:
    """glowing tracers: each flies from a muzzle to a target point"""
    def __init__(s, n):
        m = flat('Tracer', '#ffd27a')
        if not GREY: m.node_tree.nodes['Emission'].inputs[1].default_value = 14
        s.o = [Capsule(m, 0) for _ in range(n)]
        for c in s.o: c.o.visible_shadow = False
    def place(s, shots, t):
        live = []
        for sh in shots:
            a, b = Vector(muzzle_of(sh)), Vector(sh['to']); d = b - a; u = (t - sh['t']) * sh.get('v', 70.) / max(d.length, .01)
            if 0 <= u <= 1: live.append((a + d * u, d.normalized()))
        for c, lv in zip(s.o, live + [None] * max(0, len(s.o) - len(live))):
            if lv is None: c.o.hide_render = True; continue
            p, dn = lv; c.o.hide_render = (p - cam.location).length < 1.0; c.set(p - dn * .45, .018, p, .03)
    def objects(s): return [c.o for c in s.o]
class Chunks:
    """flying pieces after a hit or an explosion"""
    def __init__(s, n, mat, seed, size):
        g = random.Random(seed); s.items = []
        for i in range(n):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.data.materials.append(mat); sc = g.uniform(*size)
            o.scale = (sc * g.uniform(.6, 1.5), sc * g.uniform(.5, 1.2), sc * g.uniform(.3, .9)); o.hide_render = True
            s.items.append((o, Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(.2, 1.2))).normalized() * g.uniform(3, 9), Vector((g.uniform(-9, 9), g.uniform(-9, 9), g.uniform(-9, 9)))))
    def place(s, age, at):
        for o, v, sp in s.items:
            if age < 0 or age > 3: o.hide_render = True; continue
            p = Vector(at) + v * age + Vector((0, 0, -4.9 * age * age)); o.hide_render = False; o.location = (p.x, p.y, max(p.z, .08)); o.rotation_euler = tuple(sp * age)
    def objects(s): return [i[0] for i in s.items]
def glass_mat():
    """the wet ground turned to glass: mirror-smooth, faint blue cracks"""
    m = bpy.data.materials.new('GlassGround'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin('#3a4a5c'); b.inputs['Roughness'].default_value = .03; b.inputs['Metallic'].default_value = .75
    if GREY: return m
    co = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 5.5; L.new(co.outputs['Object'], vo.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .012; mr.inputs['From Max'].default_value = 0; L.new(vo.outputs['Distance'], mr.inputs[0])
    b.inputs['Emission Color'].default_value = lin('#9fdcff'); st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 3; L.new(mr.outputs[0], st.inputs[0]); L.new(st.outputs[0], b.inputs['Emission Strength'])
    return m


# ---------------------------------------------------------------------------- build
PROPS = P.get('props', {})
SCENERY_HOLDOUTS = []
if FOREST:
    from forest import build_forest, SwingingLog
    night_sky()
    ground, SCENERY_HOLDOUTS = build_forest(W_, AISLE, PROPS, P.get('hits', []))
    HOLE = add_hole(ground.data.materials[0])
    WORLD.append(ground)
    WORLD.extend(SCENERY_HOLDOUTS)
else:
    build_port()
from enemies import Soldier, Robot, soldier_muzzle, crisp_lights               # gunmen and combat robots that look nothing like the hero (enemies.py)
def make(look):
    kind = look.get('kind') or ('soldier' if look.get('gun') else 'robot' if look.get('face') == 'visor' else 'hero')
    return Soldier(look) if kind == 'soldier' else Robot(look) if kind == 'robot' else Fighter(look)
names = list(P['fighters']); F = {n: make(P['fighters'][n]) for n in names}
GUNS = {}
HOOK = None
if 'hook' in PROPS:
    HOOK = SwingingLog() if FOREST else Hook()
BUL = None
DOOR, DOOR_PARTS = None, []
if 'door' in PROPS and FOREST:
    from shed import build_shed
    shed, DOOR, DOOR_PARTS = build_shed(PROPS['door']['rest'])
    WORLD.extend(shed)
    SCENERY_HOLDOUTS.extend(shed)
elif 'door' in PROPS:                                                          # the container door he rips off
    dp = PROPS['door']; DOOR = box('Door', tuple(dp['rest']), (2.3, .06, 2.4), cont_mat(dp.get('color', '#e0702a')), .01); rodm = wm('Rod', '#b8bcc4', .3, hatch=False)
    if CART: ink(DOOR, .03)
    for rx in (-.78, -.3, .3, .78):                                          # locking bars and handles: it has to read as a container door
        for ry in (-.06, .06):
            r_ = box('Rod', (0, 0, 0), (.05, .05, 2.25), rodm, 0); r_.parent = DOOR; r_.location = (rx, ry, 0)
            h_ = box('Handle', (0, 0, 0), (.22, .05, .05), rodm, 0); h_.parent = DOOR; h_.location = (rx + .1, ry * 1.3, -.1)
            DOOR_PARTS += [r_, h_]
EXP = PROPS.get('explosion'); TRUCK = []
TR = None
if 'truck' in PROPS:                                                         # the gunmen's box truck (truck.py), blown apart by the explosion
    from truck import build_truck, explode_truck
    tp_ = PROPS['truck']; TR = build_truck(tuple(tp_['at']), yaw_deg=tp_.get('yaw', 180), color=tp_.get('color', '#c23a2a'), snow=SNOW); TRUCK = TR['objects']; WORLD.extend(TRUCK)
CH = Chunks(60, wm('Scrap', '#4a4a50', .5, noise=(4, '#1a1a1e')), 3, (.06, .28)) if EXP else None
GL = None
if 'glass' in PROPS:
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1, fill_type='NGON', location=(0, 0, .012)); GL = bpy.context.object; GL.data.materials.append(glass_mat()); GL.hide_render = True
class Aura:
    """his aura pushes the ground down: a crater sinks, cracks run outwards, stones float up, then a shock wave throws them away"""
    def __init__(s, a):
        s.a = a; R = a['radius']; s.R = R; s.ro = R * 1.35; NR, NS = 22, 72; g = random.Random(5); s.c = Vector((a['at'][0], a['at'][1], 0))
        s.base = []; vs = []; fs = []
        for i in range(NR + 1):
            for j in range(NS):
                r = s.ro * i / NR; an = math.tau * j / NS + (g.uniform(-.02, .02) if 0 < i < NR else 0); jag = g.uniform(-.08, .08) if 0 < i < NR else 0
                s.base.append((r, an, jag)); vs.append((s.c.x + r * math.cos(an), s.c.y + r * math.sin(an), 0))
        for i in range(NR):
            for j in range(NS): fs.append((i * NS + j, i * NS + (j + 1) % NS, (i + 1) * NS + (j + 1) % NS, (i + 1) * NS + j))
        s.m = crater_mat(); s.o = mesh('Crater', vs, fs, s.m[0]); s.o.data.polygons.foreach_set('use_smooth', [False] * len(fs)); s.o.hide_render = True
        crack = flat('Crack', '#120f18'); s.cracks = []
        for k in range(14):                                                    # jagged cracks running out over the asphalt
            an = math.tau * k / 14 + g.uniform(-.15, .15); L_ = s.ro * g.uniform(.9, 2.2); pts = [];
            for q in range(9): u = q / 8; pts.append((s.ro * .95 + L_ * u, an + g.uniform(-.06, .06) * (q > 0), .05 * (1 - u) + .012))
            o = mesh('CrackLine', [(0, 0, .007)] * 18, [(i, i + 1, 17 - i - 1, 17 - i) for i in range(8)], crack); o.hide_render = True; s.cracks.append((o, pts))
        slab = wm('Slab', '#694e43' if FOREST else '#3c3c4a', .6, hatch=True); s.slabs = []   # plates around the rim
        for k in range(16):
            o = box('Slab', (0, 0, 0), (g.uniform(1.1, 1.8), g.uniform(.8, 1.3), .16), slab, .02)
            if CART: ink(o, .025)
            o.hide_render = True; s.slabs.append((o, math.tau * k / 16 + g.uniform(-.12, .12), R * g.uniform(.92, 1.12), math.radians(g.uniform(22, 58)), g.uniform(-.25, .25)))
        rock = wm('Rock', '#4a4858', .6, hatch=True); s.rocks = []
        for k in range(26):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.data.materials.append(rock); sc = g.uniform(.07, .26); o.scale = (sc * g.uniform(.7, 1.4), sc * g.uniform(.6, 1.2), sc * g.uniform(.5, 1.))
            if CART: ink(o, .02)
            o.hide_render = True; s.rocks.append((o, g.uniform(.3, 1.25) * R, g.uniform(0, math.tau), g.uniform(.4, 1.6), g.uniform(5, 11), Vector((g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(-3, 3)))))
    def objects(s): return [s.o] + [c[0] for c in s.cracks] + [r[0] for r in s.rocks] + [q[0] for q in s.slabs]
    def update(s, t):
        a = s.a; on = t >= a['t_sink']; s.o.hide_render = not on
        if HOLE: HOLE[0].inputs[0].default_value, HOLE[0].inputs[1].default_value = s.c.x, s.c.y; HOLE[1].outputs[0].default_value = s.ro * .985 if on else 0
        g = 0 if not on else min(1, (t - a['t_sink']) / a['sink']); g = g * g * (3 - 2 * g); sh = t - a['t_shock']
        if sh > 0: g = min(1.25, g + .25 * min(1, sh / .15))                   # the blast punches it deeper
        d = a['depth'] * g; co = []
        for r, an, jag in s.base:
            if r < s.R: z = -d * (1 - (r / s.R) ** 2) ** .7 + jag * g
            else: z = d * .22 * math.sin(math.pi * (r - s.R) / (s.ro - s.R)) + jag * g * .5 * (r < s.ro * .99)
            co += [s.c.x + r * math.cos(an), s.c.y + r * math.sin(an), z]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
        if s.m[1]: s.m[1].outputs[0].default_value = aura_level(t)
        gc = 0 if not on else min(1, max(0, (t - a['t_sink'] - .1) / (a['sink'] * 1.2)))   # cracks grow outwards
        for o, pts in s.cracks:
            o.hide_render = gc <= 0
            if gc <= 0: continue
            P_ = [(s.c.x + (pts[0][0] + (r - pts[0][0]) * gc) * math.cos(an), s.c.y + (pts[0][0] + (r - pts[0][0]) * gc) * math.sin(an), w) for r, an, w in pts]
            vs = []
            for i, (x, y, w) in enumerate(P_):
                nx, ny = (P_[min(i + 1, 8)][0] - P_[max(i - 1, 0)][0], P_[min(i + 1, 8)][1] - P_[max(i - 1, 0)][1]); ln = math.hypot(nx, ny) or 1; px, py = -ny / ln * w, nx / ln * w
                vs.append((x + px, y + py, .008))
            vs += [(x - (vs[i][0] - x), y - (vs[i][1] - y), .008) for i, (x, y, w) in reversed(list(enumerate(P_)))]
            o.data.vertices.foreach_set('co', [c for v in vs for c in v]); o.data.update()
        for o, an, r, tilt, tw in s.slabs:                                    # rim plates tilt up as the ground sinks: inner edge down, outer edge up
            o.hide_render = not on
            if not on: continue
            tl = tilt * g; o.location = (s.c.x + math.cos(an) * r, s.c.y + math.sin(an) * r, .05 + .45 * math.sin(tl)); o.rotation_euler = (tw * g, -tl, an)
        for o, r, an, sp, v, rot in s.rocks:                                   # stones float up in the aura, then fly away with the shock wave
            if t < a['t_sink'] + .2: o.hide_render = True; continue
            o.hide_render = False; up = min(1.6, (t - a['t_sink'] - .2) * .55 * sp); p = s.c + Vector((math.cos(an) * r, math.sin(an) * r, .1 + up + .06 * math.sin(t * 3 + an * 5)))
            if sh > 0: dirv = Vector((math.cos(an), math.sin(an), .35)).normalized(); p = p + dirv * v * sh + Vector((0, 0, -4.9 * sh * sh))
            o.location = (p.x, p.y, max(p.z, .05)); o.rotation_euler = tuple(rot * (t - a['t_sink']) * (.3 if sh < 0 else 2))
def aura_level(t):
    a = PROPS.get('aura')
    if not a: return 0.
    up = min(1., max(0., (t - a['t_glow']) / .6)); down = max(0., 1 - max(0., t - a['t_shock'] - .4) / 1.2); return up * down
def crater_mat():
    """Broken ground inside the crater."""
    m = wm('CraterGround', '#594439' if FOREST else '#3a3a48', .6, hatch=True, tint=.5); val = None
    if CART and not GREY:                                                      # big broken plates: lighter and darker slabs, deep dark cracks between them
        def plates(N, L):
            co = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .9; L.new(co.outputs['Object'], vo.inputs['Vector'])
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .45; r.inputs['From Max'].default_value = .46; sep = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sep.inputs[0]); L.new(sep.outputs[0], r.inputs[0]); return r.outputs[0]
        overlay(m, plates, '#382b2c' if FOREST else '#2b2b37')
        overlay(m, lambda N, L: voronoi_lines(N, L, .9, .045), '#0d0b12')
    return m, val
def voronoi_lines(N, L, scale, width):
    co = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale; L.new(co.outputs['Object'], vo.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = width; r.inputs['From Max'].default_value = width * .5; L.new(vo.outputs['Distance'], r.inputs[0]); return r.outputs[0]
AURA_COL = P.get('aura_color', '#9ff0ff')
AU = Aura(PROPS['aura']) if 'aura' in PROPS else None
if P.get('shots'):                                                           # cartoon bullets, flashes and casings (bullets.py), drawn with the figures so their colors stay clean
    from bullets import BulletFX
    BUL = BulletFX(max_bullets=P.get('max_bullets', 90), max_casings=40, size=P.get('bullet_size', 1.4), view='standard')
SPARK_LIGHT = None
HOLD_SET = set(TRUCK) | set(HOOK.objects() if HOOK else []) | set(CH.objects() if CH else [])
HOLD_SET.update(SCENERY_HOLDOUTS)
if DOOR:
    HOLD_SET.update([DOOR] + DOOR_PARTS)
if not GREY:
    li = bpy.data.lights.new('Flash', 'POINT'); li.color = lin('#ffb060')[:3]; li.shadow_soft_size = .5; SPARK_LIGHT = bpy.data.objects.new('Flash', li); S.collection.objects.link(SPARK_LIGHT)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); S.collection.objects.link(cam); S.camera = cam; cd.clip_start = .05; cd.clip_end = 1200
from bpy_extras.object_utils import world_to_camera_view as w2c
def screen(p): c = w2c(S, cam, Vector(p)); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 3)]
SHAKE = (1.0, -1.4, .1, .75, -.7, .2, .35, -.4, .1)
MZ = {}
def muzzle_of(sh):
    """where a shot starts: the gun's muzzle of the shooter at the moment of the shot (or a fixed point)"""
    if 'from' in sh: return sh['from']
    key = (sh['who'], sh['t'])
    if key not in MZ:
        J0, _ = joints_at(P['keys'][sh['who']], sh['t']); Jh, _ = joints_at(P['keys'][FOLLOW], sh['t'])
        MZ[key] = tuple(soldier_muzzle(J0, F[sh['who']].k, Jh['chest'])) if isinstance(F[sh['who']], Soldier) else tuple(J0['hand_r'] + (J0['hand_l'] - J0['hand_r']).normalized() * .66)
    return MZ[key]
FOLLOW = P.get('cam_follow', names[0])
def follow_at(t):
    """the followed fighter's hips, smoothed so the camera does not bob with every step"""
    return sum((joints_at(P['keys'][FOLLOW], t + d)[0]['chest'] for d in (-.15, 0, .15)), Vector()) / 3 - Vector((0, 0, .5))      # chest, so the camera stays on him when he dives low
def cam_port(t):
    """like cam_at, but a key with "follow": 1 gives pos and look relative to the followed fighter (he can walk, the shot stays)"""
    ks = sorted(P['camera'], key=lambda k_: k_['t']); base = follow_at(t)
    def pl(k_): b = base if k_.get('follow') else Vector(); return b + Vector(k_['pos']), b + Vector(k_['look'])
    def cr(p0, p1, p2, p3, u): return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    if t <= ks[0]['t']: p, l = pl(ks[0]); return p, l, ks[0].get('lens', 28), 0
    if t >= ks[-1]['t']: p, l = pl(ks[-1]); return p, l, ks[-1].get('lens', 28), 0
    i = max(j for j, k_ in enumerate(ks) if k_['t'] <= t); g = lambda j: ks[min(max(j, 0), len(ks) - 1)]
    u = ease((t - ks[i]['t']) / max(ks[i + 1]['t'] - ks[i]['t'], 1e-6), ks[i + 1].get('ease', 'smooth')); P4 = [pl(g(j)) for j in (i - 1, i, i + 1, i + 2)]
    return cr(*[q[0] for q in P4], u), cr(*[q[1] for q in P4], u), g(i).get('lens', 28) + (g(i + 1).get('lens', 28) - g(i).get('lens', 28)) * u, 0
def at_hand(J, side='r'):
    """a spot just in front of the hand and its orientation (for held things)"""
    h = J['hand_' + side]; e = J['elbow_' + side]; d = (h - e).normalized(); return h + d * .08, d
SAVE = opt('--save')
def save_blend(path):
    """--save: this moment as a Blender file to finish by hand. World and people stand in one picture (no passes, no holdouts),
    sorted into collections. What the film hides right now is hidden in the viewport too. The 3D view looks through the plan's camera
    with lights and colors on, and F12 renders the whole picture, without the effects of post.py. One color setting has to serve
    world and people here: Standard (the people keep their film colors) with the High Contrast look and exposure -0.3 (the night stays dark)."""
    done = set()
    def group(name, objs, parent=None):
        c = bpy.data.collections.new(name); (parent or S.collection).children.link(c); done.update(objs)
        for o in objs:
            for u in o.users_collection: u.objects.unlink(o)
            c.objects.link(o)
        return c
    people = group('People', [])
    for n, fi in F.items(): group(n, fi.objects() + (GUNS[n].objects() if n in GUNS else []), people)
    if BUL: group('Bullets', BUL.objects())
    group('Lights', [o for o in S.objects if o.type == 'LIGHT']); group('World', [o for o in S.objects if o.type == 'MESH' and o not in done])
    for c in [c for c in bpy.data.collections if not c.all_objects]: bpy.data.collections.remove(c)
    for o in S.objects: o.hide_viewport = o.hide_render
    for sp in [sp for sc in bpy.data.screens for a in sc.areas for sp in a.spaces]:
        try:
            if sp.type == 'VIEW_3D': sp.shading.type = 'MATERIAL'; sp.shading.use_scene_lights = sp.shading.use_scene_world = True; sp.region_3d.view_perspective = 'CAMERA'
            if sp.type == 'FILE_BROWSER': sp.params.directory = b'/' * 1000; sp.params.directory = b'//'      # Blender keeps your home folder here: overwrite it
        except Exception: pass
    S.render.film_transparent = False; S.render.image_settings.color_mode = 'RGB'; S.render.filepath = '//'
    for m in [m for m in bpy.data.materials if m.name.startswith('Snow') and 'Emission' in m.node_tree.nodes]: m.node_tree.nodes['Emission'].inputs[1].default_value = 1   # lying snow is brighter than white for the film: Standard would burn it out
    try: V = S.view_settings; V.view_transform = 'Standard'; V.look = 'None' if GREY else 'High Contrast'; V.exposure = 0 if GREY else -.3; S.eevee.taa_render_samples = 64
    except Exception: pass
    try: bpy.ops.file.pack_all()                                               # a builder of your own may have loaded pictures: they go into the file
    except Exception: pass
    path = os.path.abspath(path); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print('saved', path); return True

def frame(film_t, name):
    t = remap(film_t); data = dict(film=film_t, scene=t, fighters={}, hits=[], puffs=[], muzzles=[], rain=W_.get('rain', 0), speed=scene_speed(film_t)); JJ = {}; PW = []
    def later(kind, X, **kw): PW.append((kind, X, kw))                       # screen positions are taken after the camera moved
    for n, fi in F.items():
        JJ[n], power = joints_at(P['keys'][n], t)
        if isinstance(fi, Soldier): fi.aim_at = joints_at(P['keys'][FOLLOW], t)[0]['chest'] if P['keys'].get(n) and t < P['fighters'][n].get('aim_until', 99) else None
        fi.pose(JJ[n]); data['fighters'][n] = dict(power=0, kind='none')
        if n in GUNS: GUNS[n].place(JJ[n])
    if HOOK:
        hp = PROPS['hook']; u = (t - hp['t0']) / (hp['t1'] - hp['t0']); u = min(max(u, 0), 1.25); ang = hp['a0'] + (hp['a1'] - hp['a0']) * (u * u * (3 - 2 * u) if u <= 1 else 1 + (u - 1) * .2)
        HOOK.place(hp['pivot'], hp['length'], ang)
    for sh in P.get('shots', []):
        pass                                                                   # muzzle flashes are 3D now (bullets.py)
    if DOOR:                                                                   # ripped off, held as a shield, thrown
        dp = PROPS['door']; hero = JJ[dp.get('who', names[0])]
        DOOR.hide_render = False                                               # stills can be requested out of order
        if t < dp['rip']: DOOR.location = dp['rest']; DOOR.rotation_euler = (0, 0, 0)
        elif t < dp['throw']:
            u = min(1., (t - dp['rip']) / .25); fw = Vector(dp['target']) - hero['hips']; fw.z = 0; fw.normalize()        # shield: right in front of him, facing the shooters
            tgt = hero['hips'] + fw * .62; tgt.z = 1.25; DOOR.location = Vector(dp['rest']).lerp(tgt, u * u * (3 - 2 * u))
            DOOR.rotation_euler = (0, 0, (math.atan2(fw.y, fw.x) - math.pi / 2) * u)
        else:
            a, b = Vector(dp['throw_from']), Vector(dp['target']); u = min(1., (t - dp['throw']) / dp['fly']); DOOR.hide_render = u >= 1
            DOOR.location = a.lerp(b, u) + Vector((0, 0, math.sin(math.pi * u) * .6)); DOOR.rotation_euler = (.25, (t - dp['throw']) * 18, 0)          # spins around its thin axis like a thrown shield, face to the side
    if DOOR and os.environ.get('DOORDBG') == '2': print('DOOR', round(t, 2), tuple(round(v, 2) for v in DOOR.location), tuple(round(v, 2) for v in DOOR.rotation_euler), DOOR.hide_render, tuple(round(v, 2) for v in DOOR.dimensions), 'hand', tuple(round(v, 2) for v in JJ['hero']['hand_r']))
    for o in DOOR_PARTS: o.hide_render = DOOR.hide_render
    if EXP:
        age = t - EXP['t']
        if TR: explode_truck(TR, age, PROPS['truck'].get('blast_from', EXP['at']))           # where the panels fly away from
        if CH: CH.place(age, EXP['at'])
        if 0 <= age < 2.2: later('puffs', Vector(EXP['at']) + Vector((0, 0, 1.0 + age * 1.5)), r=.06 + .13 * min(age, 1.5) ** .5, a=max(0., min(.8, (age - .25) * 2.5)) * max(0., 1 - (age - 1.2) / 1.0), c=[.22, .2, .24])
    if AU: AU.update(t)
    if AU and 0 <= t - PROPS['aura']['t_shock'] < 1.4:                       # dust wave running outwards on the ground
        sh = t - PROPS['aura']['t_shock']
        for k_ in range(18): an = math.tau * k_ / 18; R_ = AU.ro + 11 * sh ** .7; later('puffs', AU.c + Vector((math.cos(an) * R_, math.sin(an) * R_, .4)), r=.035 + .05 * sh, a=max(0., .75 - sh * .55), c=[.62, .64, .74])
    if AU and FOLLOW in data['fighters']: data['fighters'][FOLLOW]['kind'] = 'aura'; data['fighters'][FOLLOW]['power'] = round(aura_level(t), 3); data['aura_color'] = AURA_COL
    if GL:
        gp = PROPS['glass']; u = (t - gp['t']) / gp['grow']
        GL.hide_render = u <= 0
        if u > 0: r = gp['radius'] * min(1, u) ** .6; GL.location = (gp['at'][0], gp['at'][1], .012); GL.scale = (r, r, 1)
    if SPARK_LIGHT:                                                           # one light that flashes with every big hit and every muzzle
        e = 0; at = None
        for h in P.get('hits', []):
            a_ = t - h['t']
            if 0 <= a_ < .25 and h['strength'] * (1 - a_ / .25) > e: e = h['strength'] * (1 - a_ / .25); at = h['at']
        for sh in P.get('shots', []):
            if 0 <= t - sh['t'] < .05 and .8 > e: e = .8; at = muzzle_of(sh)
        SPARK_LIGHT.data.energy = 2500 * e; SPARK_LIGHT.location = at or (0, 0, -50)
    blink = .5 + .5 * math.sin(t * 5.0)
    pos, look, lens, roll = cam_port(t)
    hd_ = JJ[FOLLOW]['head']; dv = pos - hd_                                    # never inside his head
    if dv.length < P.get('cam_min', .95): pos = hd_ + dv.normalized() * P.get('cam_min', .95)
    for sh in P.get('shake', []):
        k_ = int(round((t - sh['t']) * FPS))
        if 0 <= k_ < len(SHAKE): look = look + Vector((0, 0, SHAKE[k_] * sh['amp'] * .01 * (look - pos).length))
    cam.location = pos; cd.lens = lens; q = (look - pos).to_track_quat('-Z', 'Y'); cam.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(roll))).to_euler(); bpy.context.view_layer.update()
    if W_.get('snow'):
        # Give post.py the live camera (including shake) so snow stays in the port as we move.
        data.update(rain=0, snow=W_['snow'], snow_camera=[list(row) for row in cam.matrix_world],
                    snow_focal=cd.lens / cd.sensor_width)
    if BUL: sp_ = scene_speed(film_t) if not opt('--stills') else P.get('still_speed', 1.); BUL.place(P['shots'], t, cam.location, sp_, muzzle_of, near=(.3 if sp_ < .05 else None))      # near freeze: bullets may come close to the lens
    for kind_, X_, kw_ in PW: data[kind_].append(dict(kw_, at=screen(X_)))
    for n in F: data['fighters'][n]['joints'] = {k: screen(v) for k, v in JJ[n].items() if not VEC(k)}
    for hh in P.get('hits', []):
        if -0.05 <= t - hh['t'] <= 1.2: data['hits'].append(dict(hh, age=round(t - hh['t'], 3), at=screen(hh['at'])))
    figs = [o for fi in F.values() for o in fi.objects()] + [o for g in GUNS.values() for o in g.objects()] + (BUL.objects() if BUL else [])
    props = (HOOK.objects() if HOOK else []) + ([DOOR] + DOOR_PARTS if DOOR else []) + (CH.objects() if CH else []) + ([GL] if GL else []) + (AU.objects() if AU else [])
    world = WORLD + props
    if SAVE: return save_blend(SAVE)
    for o in figs: o.visible_camera = False
    hidden = {o: o.hide_render for o in world}
    S.render.film_transparent = False
    try: S.view_settings.view_transform = 'AgX' if not GREY else 'Standard'; S.view_settings.look = 'AgX - Punchy' if not GREY else 'None'
    except Exception: pass
    S.render.filepath = os.path.join(OUT, 'w' + name + '.png'); bpy.ops.render.render(write_still=True)
    for o in figs: o.visible_camera = True
    hold = [o for o in world if not o.hide_render and (o in HOLD_SET or o.name.startswith(('Container', 'Door', 'Rod', 'Handle')))]      # things in front of the figures must cover them
    for o in world: o.hide_render = True
    for o in hold: o.hide_render = False; o.is_holdout = True
    S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.render.image_settings.color_mode = 'RGBA'
    crisp_lights(); S.render.filepath = os.path.join(OUT, 'f' + name + '.png'); bpy.ops.render.render(write_still=True); S.render.image_settings.color_mode = 'RGB'; crisp_lights(False)   # hard light edges on the figures
    for o in hold: o.is_holdout = False
    for o, hd in hidden.items(): o.hide_render = hd
    json.dump(data, open(os.path.join(OUT, 'd' + name + '.json'), 'w'))
def scene_speed(film_t, dt=1 / 60):
    """how fast scene time runs at this film moment (1 = normal, small = slow motion): rain and blur use it"""
    return max(0., (remap(film_t + dt) - remap(film_t - dt)) / (2 * dt))

if opt('--stills'):
    for i, t in enumerate(float(x) for x in opt('--stills').split(',')):
        P['time'] = [[0, 0], [1, 1]]
        if frame(t, f'still{i:02d}'): break
else:
    total = int(round(P['film_seconds'] * FPS)); a, b = (int(x) for x in opt('--frames', f'0:{total}').split(':')); k, n = (int(x) for x in opt('--part', '0/1').split('/'))
    for f in range(a, b):
        if f % n == k and frame(f / FPS, f'{f:04d}'): break
