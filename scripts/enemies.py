"""fight-kit enemies (enemies.py): a tactical gunman and an armored combat robot, driven by the same joints as kit.Fighter.

    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit import *
    from enemies import Soldier, Robot
    g = Soldier(dict(light=[.35, -.55, .75], shade_edge=-.72))     # same look keys as the hero, all optional
    r = Robot({})
    J, _ = joints_at(keys, t); g.aim_at = hero_chest; g.pose(J); r.pose(J2)
    objects: g.objects(), r.objects()   (the soldier's rifle is part of his objects)
    g.muzzle   world position of the rifle muzzle after pose()      r.eye   world position of the eye slit

Both are rigid hard parts (one mesh per body segment, built once) that only get a new matrix every frame, so pose() is cheap.
Look keys (all optional): light, shade_edge, shading ('cel' = same lamp-lit bands and hatching as the hero via kit.cel), hatch, scale (soldier 1.07, robot 1.12: they stand taller than the hero),
lighting ('lamps' = flat color bands from the scene lights on top of the fixed cartoon light, 'fixed' = only the fixed light),
lamp_gain (how strong the scene lamps count, default 1), colors: see SOLDIER / ROBOT below (light, shade, rim).
Soldier only: variant (0 helmet + pack, 1 no pack + amber goggles + olive vest, 2 soft cap + red goggles), pack, cap.
For clean light bands render the figure pass with hard lamp shadows: crisp_lights() before it, crisp_lights(False) after.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

TAU = math.tau
SOLDIER = dict(cloth=['#6e7848', '#353b22', '#c8d48c'],     # olive shirt and sleeves
               pants=['#4c5057', '#1d1f24', '#a2aabb'],     # dark grey cargo pants
               vest=['#373a40', '#141518', '#8e98aa'],      # charcoal plate carrier, knee pads
               gear=['#626a44', '#2c311d', '#b8c486'],      # olive pouches, pack, helmet
               black=['#34363c', '#121317', '#8a90a0'],     # balaclava, gloves, boots, belt
               sole=['#1c1c20', '#09090b', '#55585f'],
               lens=['#4fe0c8', '#0e6a62', '#e8fff8'],      # goggles
               metal=['#3c3f46', '#141519', '#9aa2b2'],     # rifle steel
               furn=['#8c7c58', '#3e3424', '#e0cc9c'])      # rifle stock, grip, handguard (tan)
SOLDIER_VARIANTS = (dict(),                                                                    # helmet, teal goggles, pack with radio
                    dict(pack=False, lens=['#ffb43a', '#8a4a0c', '#fff0c8'], vest=['#4f5538', '#23271a', '#aab47c']),   # no pack, amber goggles, olive vest
                    dict(cap=True, lens=['#ff5a4a', '#7a1410', '#ffd0c8'], gear=['#4a4d52', '#1c1e22', '#9aa2b4']))     # soft cap, red goggles, grey gear
ROBOT = dict(armor=['#3a3f4c', '#101116', '#ff3b2a'],        # glossy black plates, red rim
             dark=['#17181e', '#070709', '#ff3b2a'],        # face band, slots
             joint=['#5a606c', '#1a1c22', '#c8ccd8'],       # dark metal joints
             piston=['#a8b0c0', '#4a505c', '#ffffff'],      # bright pistons
             red=['#d42a20', '#5e0a0a', '#ff9a88'],         # red accents
             glow='#ff2a14', core='#ffd8c8')


# ---------------------------------------------------------------------------- materials
def add_gloss(m, color, key=(.35, -.55, .75), thr=.972):
    """a hard view-dependent highlight on top of any emission material (glossy armor, glass)"""
    N, L = m.node_tree.nodes, m.node_tree.links; em = next(n for n in N if n.type == 'EMISSION')
    src = em.inputs[0].links[0].from_socket if em.inputs[0].links else None; g = N.new('ShaderNodeNewGeometry')
    ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L.new(g.outputs['Incoming'], ad.inputs[0]); ad.inputs[1].default_value = Vector(key).normalized()
    nz = N.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; L.new(ad.outputs[0], nz.inputs[0])
    dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(g.outputs['Normal'], dt.inputs[0]); L.new(nz.outputs[0], dt.inputs[1])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr; L.new(dt.outputs['Value'], gt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(gt.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = lin(color)
    if src: L.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = em.inputs[0].default_value
    L.new(mx.outputs[2], em.inputs[0]); return m
def tmat(name, light, shade, rim, look, gloss=None, hot=.6, rim_t=.72):
    """Cartoon color in flat bands.
    shading 'cel' (like the hero in the port scene): kit.cel, lit by the scene lamps, comic hatching in the shadows, rim on the lit edge.
    Otherwise the hero's fixed light (look['light'], look['shade_edge']), and lighting 'lamps' adds a third, warmer band where the scene lamps hit hard.
    gloss = color of a hard view-dependent highlight (glossy armor). Rim = thin light band on the silhouette, never on the underside."""
    if GREY: return toon(name, '#b4afbe', '#77727f', '#d8d4de')                 # grey clay check: enemies a step darker than the hero
    if look.get('shading') == 'cel' and 'cel' in globals():
        m = cel(name, light, shade, rim, hatch=look.get('hatch', True)); return add_gloss(m, gloss, look.get('light', (.35, -.55, .75))) if gloss else m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0]); g = N.new('ShaderNodeNewGeometry')
    def vm(op, a, b):
        n = N.new('ShaderNodeVectorMath'); n.operation = op
        for i, x in enumerate((a, b)):
            if hasattr(x, 'links'): L.new(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs['Value'] if op == 'DOT_PRODUCT' else n.outputs['Vector']
    def mt(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b)):
            if hasattr(x, 'links'): L.new(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    def mix(f, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if hasattr(x, 'links'): L.new(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[2]
    key = Vector(look.get('light', (.35, -.55, .75))).normalized(); edge = look.get('shade_edge', -.72)
    lit = mt('GREATER_THAN', vm('DOT_PRODUCT', g.outputs['Normal'], key), edge)
    lamps = look.get('lighting', 'lamps') == 'lamps'
    if lamps:
        df = N.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (1, 1, 1, 1); sr = N.new('ShaderNodeShaderToRGB'); L.new(df.outputs[0], sr.inputs[0])
        bw = N.new('ShaderNodeRGBToBW'); L.new(sr.outputs['Color'], bw.inputs[0]); v = mt('MULTIPLY', bw.outputs[0], look.get('lamp_gain', 1.))
        lit = mt('MAXIMUM', lit, mt('GREATER_THAN', v, look.get('lamp_lit', .25)))
        sp = N.new('ShaderNodeSeparateColor'); L.new(sr.outputs['Color'], sp.inputs[0])
        mx = mt('MAXIMUM', mt('MAXIMUM', sp.outputs[0], sp.outputs[1]), mt('MAXIMUM', sp.outputs[2], 1e-4))
        cx = N.new('ShaderNodeCombineXYZ'); [L.new(mx, cx.inputs[i]) for i in range(3)]
        tint = vm('DIVIDE', sr.outputs['Color'], cx.outputs[0])                                       # the lamp's own color, full brightness
        hl = Vector(lin(light)[:3]); hotc = vm('ADD', vm('MULTIPLY', tint, (hot, hot, hot)), tuple(hl * 1.3))
    col = mix(lit, lin(shade), lin(light))
    if lamps: col = mix(mt('GREATER_THAN', v, look.get('lamp_hot', 1.6)), col, hotc)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    rb = mt('MULTIPLY', mt('GREATER_THAN', lw.outputs['Facing'], rim_t), mt('GREATER_THAN', vm('DOT_PRODUCT', g.outputs['Normal'], (0, 0, 1)), -.25))
    col = mix(rb, col, lin(rim)); L.new(col, em.inputs[0]); return add_gloss(m, gloss, key) if gloss else m
def toon_lamps(name, light, shade, rim, sun=(-.66, -.52, .46), back=None, edge=.02):
    """drop-in for kit.toon with lamp bands (to light the hero the same way: import kit; kit.toon = enemies.toon_lamps)"""
    return tmat(name, light, shade, rim, dict(light=sun, shade_edge=edge))
def crisp_lights(on=True, _keep={}):
    """Soft lamp shadows make the edges of the light bands on the figures grainy. crisp_lights() before the figure pass gives
    every lamp a hard shadow edge, crisp_lights(False) after it puts the old softness back."""
    for o in S.objects:
        if o.type != 'LIGHT': continue
        a = 'angle' if o.data.type == 'SUN' else 'shadow_soft_size'
        if on: _keep.setdefault(o.name, getattr(o.data, a)); setattr(o.data, a, 0.)
        elif o.name in _keep: setattr(o.data, a, _keep.pop(o.name))
def glow(name, color, strength=4.):
    m = flat(name, color)
    if not GREY: m.node_tree.nodes['Emission'].inputs[1].default_value = strength
    return m


# ---------------------------------------------------------------------------- geometry: one bmesh per body part, built once
def _fr(z, ref):
    """rotation with Z along z, X towards ref"""
    z = Vector(z); z = z.normalized() if z.length > 1e-8 else Vector((0, 0, 1)); x = perp(ref, z); return Matrix((x, z.cross(x), z)).transposed()
def _fx(x, zref):
    """rotation with X along x, Z towards zref"""
    x = Vector(x).normalized(); z = perp(zref, x); return Matrix((x, z.cross(x), z)).transposed()
def _rot(ax, deg): return Matrix.Rotation(math.radians(deg), 3, ax)

class Geo:
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def _new(s, fn, m, smooth, normals=False):
        before = set(s.bm.faces); fn(); new = [f for f in s.bm.faces if f not in before]
        if normals: bmesh.ops.recalc_face_normals(s.bm, faces=new)
        if m not in s.mats: s.mats.append(m)
        for f in new: f.material_index = s.mats.index(m); f.smooth = smooth
        return new
    def box(s, m, c, size, rot=None, bevel=0., seg=2, smooth=None):
        M = Matrix.Translation(c) @ (rot or Matrix()).to_4x4() @ Matrix.Diagonal((*size, 1))
        def f():
            v = bmesh.ops.create_cube(s.bm, size=1., matrix=M)['verts']
            if bevel: bmesh.ops.bevel(s.bm, geom=list({e for x in v for e in x.link_edges}) + v, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        return s._new(f, m, bool(bevel) if smooth is None else smooth)
    def bar(s, m, a, b, w, t, ref=(0, 0, 1), bevel=.004, smooth=False):
        """box from a to b: width w (sideways), thickness t (towards ref)"""
        a, b = Vector(a), Vector(b); R = _fr(b - a, ref); return s.box(m, (a + b) / 2, (t, w, (b - a).length), R, bevel, 1, smooth)
    def capsule(s, m, a, ra, b, rb, sx=1., sy=1., ref=(1, 0, 0), n=16, k=4):
        """smooth capsule from a (radius ra) to b (radius rb), cross section scaled sx (towards ref) and sy"""
        a, b = Vector(a), Vector(b); d = b - a; L_ = max(d.length, 1e-6); z = d / L_; x = perp(ref, z); y = z.cross(x)
        def f():
            bm = s.bm; rings = []
            for i in range(1, k + 1): w = -math.pi / 2 + math.pi / 2 * i / k; rings.append((a, ra * math.cos(w), ra * math.sin(w)))
            for i in range(0, k): w = math.pi / 2 * i / k; rings.append((b, rb * math.cos(w), rb * math.sin(w)))
            V = [[bm.verts.new(c + z * h + x * (r * sx * math.cos(t)) + y * (r * sy * math.sin(t))) for t in (TAU * j / n for j in range(n))] for c, r, h in rings]
            s0, s1 = bm.verts.new(a - z * ra), bm.verts.new(b + z * rb)
            for r0, r1 in zip(V, V[1:]):
                for j in range(n): bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
            for j in range(n): bm.faces.new((s0, V[0][(j + 1) % n], V[0][j])); bm.faces.new((s1, V[-1][j], V[-1][(j + 1) % n]))
        return s._new(f, m, True, True)
    def cyl(s, m, a, b, r1, r2=None, n=14, sx=1., sy=1., ref=(1, 0, 0), smooth=True):
        a, b = Vector(a), Vector(b); R = _fr(b - a, ref); L_ = (b - a).length
        M = Matrix.Translation((a + b) / 2) @ R.to_4x4() @ Matrix.Diagonal((sx, sy, 1, 1))
        return s._new(lambda: bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=n, radius1=r1, radius2=r1 if r2 is None else r2, depth=L_, matrix=M), m, smooth, True)
    def sphere(s, m, c, r, scale=(1, 1, 1), rot=None, n=16, cut=None, smooth=True):
        """ellipsoid; cut = (point, normal): keep only the side the normal points to, the cut is closed flat"""
        M = Matrix.Translation(c) @ (rot or Matrix()).to_4x4() @ Matrix.Diagonal((r * scale[0], r * scale[1], r * scale[2], 1))
        def f():
            v = bmesh.ops.create_uvsphere(s.bm, u_segments=n, v_segments=max(6, n // 2 + 2), radius=1., matrix=M)['verts']
            if cut:
                geom = list(v) + list({e for x in v for e in x.link_edges}) + list({fa for x in v for fa in x.link_faces})
                bmesh.ops.bisect_plane(s.bm, geom=geom, dist=1e-5, plane_co=Vector(cut[0]), plane_no=Vector(cut[1]), clear_inner=True)
                edges = [e for e in s.bm.edges if e.is_boundary]
                if edges:
                    cap = bmesh.ops.holes_fill(s.bm, edges=edges, sides=0)['faces']
                    for e in edges: e.smooth = False
        return s._new(f, m, smooth, True)
    def hull(s, m, pts, bevel=0., seg=1, smooth=False):
        """convex block through the points (armor plates, wedges, visors)"""
        def f():
            v = [s.bm.verts.new(Vector(p)) for p in pts]; r = bmesh.ops.convex_hull(s.bm, input=v, use_existing_faces=False)
            bad = list({x for x in r['geom_interior'] + r['geom_unused'] if isinstance(x, bmesh.types.BMVert) and x.is_valid and not x.link_faces})
            if bad: bmesh.ops.delete(s.bm, geom=bad, context='VERTS')
            fs = [x for x in r['geom'] if isinstance(x, bmesh.types.BMFace) and x.is_valid]
            if fs: bmesh.ops.dissolve_limit(s.bm, angle_limit=.02, verts=list({x for fa in fs for x in fa.verts}), edges=list({e for fa in fs for e in fa.edges}))
            if bevel:
                fs = [fa for fa in s.bm.faces if fa.is_valid and fa not in before_]; ed = list({e for fa in fs for e in fa.edges})
                bmesh.ops.bevel(s.bm, geom=ed + list({x for e in ed for x in e.verts}), offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        before_ = set(s.bm.faces); return s._new(f, m, smooth, True)
    def band(s, m, c, rx, ry, a0, a1, z0, z1, n=10, depth=.6, bevel=.0):
        """curved strip on a head (goggles, visor): an arc of an ellipse around local Z from angle a0 to a1 (0 = +X)"""
        P = []
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            for z in (z0, z1): P.append(Vector(c) + Vector((rx * math.cos(t), ry * math.sin(t), z)))
        for t in (math.radians(a0), math.radians(a1)):
            for z in (z0, z1): P.append(Vector(c) + Vector((rx * math.cos(t) * depth, ry * math.sin(t) * depth, z)))
        return s.hull(m, P, bevel, 1, True)
    def done(s, name, M, ink):
        for e in s.bm.edges:                                          # sharp creases stay sharp, round parts stay smooth
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > .62: e.smooth = False
        me = bpy.data.meshes.new(name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for k in s.mats: me.materials.append(M[k])
        o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
        if ink:
            n = len(s.mats)
            for _ in range(n): me.materials.append(INK)
            md = o.modifiers.new('Ink', 'SOLIDIFY'); md.thickness = -ink; md.offset = -1; md.use_flip_normals = True; md.use_rim = False; md.material_offset = n; md.use_quality_normals = True
        return o

class Part:
    def __init__(s, name, build, M, ink=.012):
        g = Geo(); build(g); s.o = g.done(name, M, ink)
    def put(s, origin, R, k=1.): s.o.matrix_world = Matrix.Translation(origin) @ R.to_4x4() @ Matrix.Scale(k, 4)


# ---------------------------------------------------------------------------- shared joint helpers
def grow(J, k):
    """the same pose, k times bigger, standing on the same spot (the lower foot stays where it is)"""
    if abs(k - 1) < 1e-6: return dict(J)
    al, ar = J['ankle_l'], J['ankle_r']; zm = min(al.z, ar.z); wl, wr = math.exp(-(al.z - zm) / .04), math.exp(-(ar.z - zm) / .04)
    b = (al * wl + ar * wr) / (wl + wr); base = Vector((b.x, b.y, zm - .07))
    return {n: (v if VEC(n) else base + (v - base) * k) for n, v in J.items()}
def _ref(u, z, fb):
    """a steady sideways direction: the part of u across z, falling back to fb when u runs along z"""
    w = u - z * u.dot(z); f = perp(fb, z); return w + f * .25 * max(u.length, 1e-3)
def ik(S_, T, a, b, pole):
    d = T - S_; L_ = d.length; dn = d / L_ if L_ > 1e-6 else Vector((0, 0, -1)); L_ = min(max(L_, abs(a - b) + 1e-3), a + b - 1e-4)
    x = (a * a - b * b + L_ * L_) / (2 * L_); h = math.sqrt(max(a * a - x * x, 0.)); E = S_ + dn * x + perp(pole, dn) * h; return E, S_ + dn * L_
FOOT_PITCH = Matrix.Rotation(math.radians(-27), 3, 'Y')                              # the clips' toe line points 27 degrees down when the foot is flat
def smooth01(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------- the rifle
RIFLE_BUTT = Vector((-.33, 0, .045)); RIFLE_GRIP = Vector((-.012, 0, -.03)); RIFLE_MUZZLE = Vector((.70, 0, .07))
def build_rifle(g):
    """carbine in its own frame: x along the barrel, z up, origin at the top of the pistol grip. About 1 m long."""
    g.box('metal', (.08, 0, .07), (.27, .048, .07), bevel=.008)                                     # receiver
    g.box('metal', (.08, 0, .115), (.24, .03, .018), bevel=.003)                                    # top rail
    g.cyl('metal', (.06, 0, .145), (.15, 0, .145), .024, ref=(0, 0, 1), n=12)                       # red-dot sight
    g.box('metal', (.10, 0, .128), (.03, .022, .03))
    g.hull('furn', [(-.03, s_ * .016, .04) for s_ in (-1, 1)] + [(.005, s_ * .016, .04) for s_ in (-1, 1)] + [(-.045, s_ * .015, -.095) for s_ in (-1, 1)] + [(-.015, s_ * .015, -.10) for s_ in (-1, 1)], .006)   # pistol grip
    g.hull('furn', [(.045, s_ * .016, .04) for s_ in (-1, 1)] + [(.105, s_ * .016, .04) for s_ in (-1, 1)] + [(.07, s_ * .015, -.11) for s_ in (-1, 1)] + [(.125, s_ * .015, -.10) for s_ in (-1, 1)], .006)    # curved magazine
    g.cyl('metal', (-.05, 0, .075), (-.21, 0, .07), .017, ref=(0, 0, 1), n=10)                      # buffer tube
    g.hull('furn', [(-.20, s_ * .022, z) for s_ in (-1, 1) for z in (.10, .0)] + [(-.345, s_ * .024, z) for s_ in (-1, 1) for z in (.115, -.015)] + [(-.16, s_ * .02, .085) for s_ in (-1, 1)], .008)   # stock
    g.box('sole', (-.348, 0, .05), (.014, .05, .135), bevel=.004)                                    # butt pad
    g.box('furn', (.32, 0, .07), (.24, .054, .062), bevel=.012)                                     # handguard
    for i in range(4): g.box('metal', (.23 + i * .06, 0, .07), (.03, .058, .012), bevel=.002)       # grip ribs
    g.cyl('metal', (.43, 0, .07), (.63, 0, .07), .011, ref=(0, 0, 1), n=10)                          # barrel
    g.cyl('metal', (.625, 0, .07), (.70, 0, .07), .017, ref=(0, 0, 1), n=10)                         # flash hider
    g.box('metal', (.42, 0, .112), (.03, .012, .03))                                                # front sight
class Rifle:
    """carbine for the Soldier: x along the barrel, origin at the grip. place(O, R, k) puts it, muzzle is the world muzzle"""
    def __init__(s, M): s.p = Part('Rifle', build_rifle, M, .009); s.muzzle = Vector()
    def place(s, O, R, k=1.): s.p.put(O, R, k); s.muzzle = O + R @ RIFLE_MUZZLE * k
    def objects(s): return [s.p.o]


# ---------------------------------------------------------------------------- the soldier
UPPER = ('chest', 'head', 'shoulder_l', 'shoulder_r', 'elbow_l', 'elbow_r', 'hand_l', 'hand_r')
def soldier_rig(J, k=1.07, aim_at=None, max_twist=75.):
    """where the soldier's hands, elbows and rifle are. Returns (J, rifle origin, rifle rotation, hold 0..1, aim direction).
    With aim_at the upper body turns at the waist (up to max_twist degrees) so the rifle points at it; J['fwd_low'], J['up_low'] keep the hips' own direction."""
    J = grow(J, k); J['fwd_low'], J['up_low'] = J['fwd'], J['up']
    a_, b_ = BONE['upper'] * k, BONE['fore'] * k; hd = (J['hand_l'] - J['hand_r']).length
    hold = (1 - smooth01(.62 * k, .80 * k, hd)) * smooth01(-.25, .05, (J['hand_r'] - J['hips']).dot(J['up']) / k)
    d0 = (J['hand_l'] - J['hand_r']); d0 = d0.normalized() if d0.length > 1e-6 else J['fwd']
    flat_ = lambda v, fb: Vector((v.x, v.y, 0)).normalized() if Vector((v.x, v.y)).length > 1e-4 else fb
    if aim_at is not None and hold > 0:                                 # turn at the waist so the clip's own rifle line points at the target
        hz = flat_(d0, flat_(J['fwd'], Vector((1, 0, 0)))); wz = flat_(Vector(aim_at) - J['chest'], hz)
        tw = math.atan2(hz.cross(wz).z, hz.dot(wz)); tw = max(-math.radians(max_twist), min(math.radians(max_twist), tw)) * hold
        Rt = Matrix.Rotation(tw, 3, 'Z'); hp = J['hips']; J = dict(J)
        for n_ in UPPER: J[n_] = hp + Rt @ (J[n_] - hp)
        for n_ in ('fwd', 'up', 'handup_l', 'handup_r'): J[n_] = Rt @ J[n_]
        d0 = Rt @ d0
    fw, up = J['fwd'], J['up']; sh_r, sh_l, ch = J['shoulder_r'], J['shoulder_l'], J['chest']
    if aim_at is not None:                                              # the rest of the way with the arms (35 degrees at most)
        want = (Vector(aim_at) - (sh_r + fw * .3 * k)).normalized(); hz = flat_(d0, flat_(fw, Vector((1, 0, 0)))); wz = flat_(want, hz)
        ang = math.atan2(hz.cross(wz).z, hz.dot(wz)); ang = max(-.61, min(.61, ang)); hz = Matrix.Rotation(ang, 3, 'Z') @ hz
        pz = max(-.6, min(.6, want.z)); A = (hz * math.sqrt(1 - pz * pz) + Vector((0, 0, pz))).normalized()
    else:
        pz = max(-.55, min(.2, d0.z)); h_ = flat_(d0, flat_(fw, Vector((1, 0, 0)))); A = (h_ * math.sqrt(1 - pz * pz) + Vector((0, 0, pz))).normalized()
    U = perp(Vector((0, 0, 1)), A); Rh = Matrix((A, U.cross(A), U)).transposed()
    Pk = sh_r + (ch - sh_r) * .30 + fw * .05 * k - up * .01 * k                                         # shoulder pocket: the butt sits here
    Oh = Pk - Rh @ RIFLE_BUTT * k
    P0 = Oh + U * .03 * k; Sl = sh_l; r_ = (a_ + b_) * .93; bq = A.dot(P0 - Sl); cq = (P0 - Sl).length_squared - r_ * r_; disc = bq * bq - cq
    xs = (-bq + math.sqrt(disc)) if disc > 0 else -bq; xs = max(.20 * k, min(.42 * k, xs))
    E_r, H_r = ik(sh_r, Oh + Rh @ RIFLE_GRIP * k, a_, b_, J['elbow_r'] - sh_r + Vector((0, 0, -.1)))
    E_l, H_l = ik(sh_l, P0 + A * xs - U * .005 * k, a_, b_, J['elbow_l'] - sh_l + Vector((0, 0, -.15)))
    side = Rh.col[1]                                                                                    # rifle's left
    # free: the rifle hangs in the right hand along the forearm
    u = (J['hand_r'] - J['elbow_r']).normalized(); thumb = perp(u.cross(J['handup_r']) * -1, u); Rf = _fx(u, thumb)
    Of = J['hand_r'] - Rf @ RIFLE_GRIP * k
    q = Rf.to_quaternion().slerp(Rh.to_quaternion(), hold); R = q.to_matrix(); O = Of.lerp(Oh, hold)
    J = dict(J)
    for n_, v in (('elbow_r', E_r), ('hand_r', H_r), ('elbow_l', E_l), ('hand_l', H_l)): J[n_] = J[n_].lerp(v, hold)
    J['handup_r'] = J['handup_r'].lerp(perp(-side + U * .35, J['hand_r'] - J['elbow_r']), hold).normalized()
    J['handup_l'] = J['handup_l'].lerp(perp(-U + side * .7, J['hand_l'] - J['elbow_l']), hold).normalized()
    return J, O, R, hold, A
def soldier_muzzle(J, k=1.07, aim_at=None):
    """the muzzle without posing anything (for shots planned ahead)"""
    _, O, R, _, _ = soldier_rig(J, k, aim_at); return O + R @ RIFLE_MUZZLE * k

def _glove(g, o):
    """closed gloved fist around a grip: frame X = back of the hand, Z = along the forearm, o = thumb side (+1/-1 on Y)"""
    g.box('black', (.0, 0, -.005), (.042, .084, .086), bevel=.016)                                        # back and palm
    g.box('black', (-.018, 0, .045), (.05, .082, .036), bevel=.015)                                       # curled fingers
    for i in range(4): g.capsule('black', (.02, -.03 + .02 * i, .05), .0105, (-.03, -.03 + .02 * i, .06), .0095, n=8, k=2)   # knuckle bumps
    g.capsule('black', (-.012, o * .038, -.03), .016, (-.035, o * .036, .03), .014, n=10, k=2)             # thumb
    g.box('vest', (.016, 0, -.012), (.012, .06, .05), bevel=.004)                                         # knuckle guard
    g.capsule('black', (0, 0, -.075), .040, (0, 0, -.04), .043, n=12, k=2)                                 # cuff
def _boot(g, o):
    """boot in a foot frame: X = toe, Z = up, ankle at the origin"""
    g.hull('black', [(x, y * .056, z) for x in (-.075, .0) for y in (-1, 1) for z in (-.054, .035)] + [(x, y * .058, z) for x in (.125, .17) for y in (-1, 1) for z in (-.054, -.006)] + [(.05, y * .056, .014) for y in (-1, 1)], .02, 2, True)
    g.box('sole', (.047, 0, -.06), (.265, .12, .022), bevel=.007)                                         # thick sole
    g.box('sole', (.155, 0, -.034), (.045, .112, .045), bevel=.014)                                       # toe cap
    for i in range(3): g.bar('sole', (.02 + i * .03, -.045, .015 - i * .012), (.02 + i * .03, .045, .015 - i * .012), .006, .006, (1, 0, .6))   # laces

class Soldier:
    """a gunman in tactical gear: helmet, goggles, balaclava, plate carrier with pouches, pack with radio, gloves, knee pads, boots, carbine.
    Taller and slimmer than the hero, small head. Set .aim_at (world point) before pose() to aim, else he aims along the clip's hands."""
    def __init__(s, look=None):
        look = dict(look or {}); v = SOLDIER_VARIANTS[look.get('variant', 0) % len(SOLDIER_VARIANTS)]; look = dict(v, **look)
        s.look = look; s.k = look.get('scale', 1.07); s.aim_at = None; s.hold = 0.; pack, cap = look.get('pack', True), look.get('cap', False)
        C = dict(SOLDIER); C.update({n: look[n] for n in SOLDIER if n in look})
        s.M = {n: tmat('Sd' + n, *c, dict(look, shading='fixed', lighting='fixed') if n == 'lens' else look, gloss='#f4fffc' if n == 'lens' else None) for n, c in C.items()}   # glass keeps its own light
        s.P = {}
        def torso(g):
            g.capsule('cloth', (0, 0, .06), .138, (0, 0, .385), .158, sx=.70, ref=(1, 0, 0))                  # shirt
            g.capsule('cloth', (0, -.16, .435), .076, (0, .16, .435), .076, ref=(1, 0, 0), sx=.9)            # shoulder line
            g.cyl('cloth', (0, 0, .47), (0, 0, .535), .072, sx=.92, ref=(1, 0, 0), n=16)                     # collar
            g.cyl('vest', (0, 0, .13), (0, 0, .29), .158, sx=.80, ref=(1, 0, 0), n=20)                        # cummerbund
            g.box('vest', (.096, 0, .315), (.07, .30, .30), bevel=.026)                                     # front plate
            g.box('vest', (-.098, 0, .32), (.065, .30, .32), bevel=.026)                                    # back plate
            for y in (-1, 1): g.capsule('vest', (.09, y * .11, .43), .03, (-.09, y * .11, .43), .03, sx=.6, ref=(0, 0, 1), n=10, k=2)   # shoulder straps
            for y in (-.08, 0, .08):                                                                        # three magazine pouches with flaps
                g.box('gear', (.145, y, .225), (.045, .072, .115), bevel=.012); g.box('gear', (.165, y, .275), (.016, .076, .045), bevel=.007)
            g.box('gear', (.142, 0, .405), (.032, .19, .075), bevel=.012)                                   # admin pouch
            g.box('black', (.152, -.05, .405), (.008, .05, .03), bevel=.003)                                 # patch
            g.box('black', (.01, .165, .30), (.085, .05, .14), bevel=.014)                                   # radio
            if pack:
                g.capsule('black', (-.01, .17, .37), .007, (-.05, .2, .74), .005, n=6, k=1)                  # antenna
                g.sphere('black', (-.05, .2, .745), .012, n=8)
                g.box('gear', (-.175, 0, .29), (.09, .25, .27), bevel=.035)                                 # pack
                g.box('gear', (-.18, 0, .42), (.10, .26, .03), bevel=.012)                                  # pack lid
                for y in (-1, 1): g.capsule('black', (-.2, y * .07, .17), .012, (-.2, y * .07, .38), .012, n=8, k=1)   # straps on the pack
            else:
                g.box('gear', (-.135, .03, .36), (.03, .2, .13), bevel=.012)                               # pouches on the back plate instead
                g.box('black', (-.14, -.1, .25), (.035, .06, .09), bevel=.01)
        s.P['torso'] = Part('SdTorso', torso, s.M)
        def pelvis(g):                                                                                      # stays with the legs when he turns at the waist
            g.capsule('pants', (0, -.095, -.01), .118, (0, .095, -.01), .118, ref=(1, 0, 0), sx=.86)         # seat of the pants
            g.cyl('black', (0, 0, .015), (0, 0, .09), .16, sx=.76, ref=(1, 0, 0), n=20)                      # battle belt
            g.box('metal', (.124, 0, .052), (.018, .06, .04), bevel=.005)                                    # buckle
            g.box('gear', (-.06, -.17, .02), (.09, .05, .10), bevel=.015)                                   # dump pouch on the hip
            g.box('gear', (.02, .16, .03), (.05, .04, .09), bevel=.012)                                     # mag pouch on the belt
        s.P['pelvis'] = Part('SdPelvis', pelvis, s.M)
        def head(g):
            g.capsule('black', (-.012, 0, -.19), .054, (-.005, 0, -.05), .052, sx=.95, ref=(1, 0, 0), n=14)  # neck in the balaclava
            g.capsule('pants', (-.012, 0, -.17), .07, (-.006, 0, -.12), .066, sx=.95, ref=(1, 0, 0), n=16, k=3)   # neck gaiter
            g.sphere('black', (.004, 0, -.006), 1., (.102, .088, .118))                                     # head in the balaclava
            g.sphere('black', (.094, 0, -.04), 1., (.024, .02, .03), n=10)                                  # nose under the cloth
            cut = ((0, 0, .028), Vector((-.34, 0, 1)).normalized())
            if cap:                                                                                         # soft patrol cap with a stiff brim
                g.sphere('gear', (-.008, 0, .03), 1., (.116, .106, .10), cut=((0, 0, .035), Vector((-.12, 0, 1)).normalized()), n=24)
                g.hull('gear', [(.06, y * .075, .045) for y in (-1, 1)] + [(.175, y * .06, .028) for y in (-1, 1)] + [(.10, y * .085, .04) for y in (-1, 1)] + [(.06, y * .075, .06) for y in (-1, 1)] + [(.17, y * .055, .038) for y in (-1, 1)], .004, 1, True)
                g.box('vest', (.0, 0, .128), (.06, .05, .012))                                              # patch on top
            else:
                g.sphere('gear', (-.006, 0, .03), 1., (.128, .118, .124), cut=cut, n=24)                     # helmet, cut high above the ears
                g.box('vest', (.116, 0, .075), (.022, .05, .034), rot=_rot('Y', -25), bevel=.006)             # night vision mount
                for y in (-1, 1): g.box('metal', (-.015, y * .117, .055), (.075, .01, .016), rot=_rot('Y', 12), bevel=.003)   # side rails
                g.box('vest', (-.02, 0, .143), (.07, .06, .012), rot=_rot('Y', 8))                          # velcro patch on top
            g.band('black', (0, 0, 0), .118, .104, -66, 66, -.028, .036, 14)                                 # goggle frame
            for a0, a1 in ((-60, -8), (8, 60)): g.band('lens', (0, 0, 0), .123, .108, a0, a1, -.019, .027, 8)   # lenses
            for y in (-1, 1):                                                                               # headset over the ears, boom mic
                g.cyl('vest', (-.008, y * .078, -.01), (-.008, y * .112, -.01), .042, ref=(1, 0, 0), n=16)
                g.cyl('black', (-.008, y * .112, -.01), (-.008, y * .118, -.01), .03, ref=(1, 0, 0), n=14)
            g.capsule('black', (.0, .112, -.035), .006, (.085, .06, -.072), .006, n=6, k=1); g.sphere('black', (.09, .055, -.074), .014, n=8)
        s.P['head'] = Part('SdHead', head, s.M, .010)
        for sd, o in (('l', -1), ('r', 1)):
            def upper(g, o=o):
                g.capsule('cloth', (0, 0, 0), .068, (0, 0, .29), .056, sx=.95, ref=(1, 0, 0))
                g.box('gear', (0, o * .056, .09), (.06, .02, .075), bevel=.008)                              # sleeve pocket
                g.box('black', (0, o * .066, .09), (.035, .006, .03))                                       # patch
            def fore(g, o=o):
                g.capsule('cloth', (0, 0, 0), .057, (0, 0, .17), .048, sx=.92, ref=(1, 0, 0))
                g.cyl('cloth', (0, 0, .15), (0, 0, .185), .052, ref=(1, 0, 0), n=14)                         # rolled cuff
            def thigh(g, o=o):
                g.capsule('pants', (0, 0, 0), .106, (0, 0, .43), .078, sx=.97, ref=(1, 0, 0))
                g.box('pants', (0, o * .094, .23), (.08, .034, .12), bevel=.014); g.box('pants', (0, o * .108, .182), (.084, .014, .034), bevel=.005)   # cargo pocket + flap
                if o > 0: g.box('black', (.01, .105, .11), (.065, .045, .15), bevel=.012); g.box('black', (.01, .105, .03), (.045, .032, .04), bevel=.008)   # holster on the right leg
            def shin(g, o=o):
                g.capsule('pants', (0, 0, -.01), .078, (0, 0, .29), .066, sx=.97, ref=(1, 0, 0))
                g.box('vest', (.07, 0, .03), (.05, .112, .13), bevel=.022); g.box('black', (.054, 0, .03), (.022, .14, .032), bevel=.006)   # knee pad
                g.capsule('black', (0, 0, .27), .064, (0, 0, .43), .06, sx=1.05, ref=(1, 0, 0)); g.cyl('black', (0, 0, .265), (0, 0, .30), .069, ref=(1, 0, 0), n=16)   # boot shaft
            s.P['upper_' + sd] = Part('SdUpper', upper, s.M); s.P['fore_' + sd] = Part('SdFore', fore, s.M)
            s.P['hand_' + sd] = Part('SdHand', lambda g, o=o: _glove(g, o), s.M, .009)
            s.P['thigh_' + sd] = Part('SdThigh', thigh, s.M); s.P['shin_' + sd] = Part('SdShin', shin, s.M)
            s.P['foot_' + sd] = Part('SdFoot', lambda g, o=o: _boot(g, o), s.M, .010)
        s.gun = Rifle(s.M); s.muzzle = Vector()
    def pose(s, J0):
        k = s.k; J, O, R, s.hold, s.aim = soldier_rig(J0, k, s.aim_at); s.gun.place(O, R, k); s.muzzle = s.gun.muzzle
        hp, ch, fw = J['hips'], J['chest'], J['fwd']
        s.P['torso'].put(hp, _fr(ch - hp, fw), k); s.P['pelvis'].put(hp, _fr(J['up_low'], J['fwd_low']), k)
        hdir = (J['head'] - ch).normalized(); face = fw.lerp(Vector((s.aim.x, s.aim.y, s.aim.z * .5)), .55 * s.hold)
        s.P['head'].put(ch + hdir * .208 * k, _fr(hdir, face), k)
        for sd in 'lr':
            S_, E, H = J['shoulder_' + sd], J['elbow_' + sd], J['hand_' + sd]; u = H - E; z = (E - S_).normalized()
            s.P['upper_' + sd].put(S_, _fr(E - S_, _ref(u, z, fw)), k)
            hu = J['handup_' + sd]; s.P['fore_' + sd].put(E, _fr(u, hu), k); s.P['hand_' + sd].put(H, _fr(u, hu), k)
            Hp, K, A_ = J['hip_' + sd], J['knee_' + sd], J['ankle_' + sd]; toe = J['toe_' + sd]; lf = toe + J['fwd_low'] * .5
            s.P['thigh_' + sd].put(Hp, _fr(K - Hp, lf), k); s.P['shin_' + sd].put(K, _fr(A_ - K, lf), k); s.P['foot_' + sd].put(A_, _fx(toe, K - A_) @ FOOT_PITCH, k)
    def objects(s): return [p.o for p in s.P.values()] + s.gun.objects()


# ---------------------------------------------------------------------------- the robot
def _plate(c, w, d, h, taper=1., chamfer=.25):
    """8-sided block: w wide (y), d deep (x), h tall (z), the top is taper times as wide; chamfered corners"""
    P = []
    for z, f in ((-h / 2, 1.), (h / 2, taper)):
        for sx, sy in ((1, 1 - chamfer), (1 - chamfer, 1), (-(1 - chamfer), 1), (-1, 1 - chamfer), (-1, -(1 - chamfer)), (-(1 - chamfer), -1), (1 - chamfer, -1), (1, -(1 - chamfer))):
            P.append(Vector(c) + Vector((sx * d / 2 * f, sy * w / 2 * f, z)))
    return P
def _robo_fist(g, o):
    g.box('armor', (.0, 0, -.01), (.05, .095, .09), bevel=.008)                                           # back of the hand
    g.box('joint', (-.02, 0, -.012), (.03, .085, .08), bevel=.006)                                        # palm
    for i in range(4):
        y = -.034 + .0227 * i
        g.box('joint', (-.002, y, .048), (.04, .019, .03), bevel=.004)                                    # first segment
        g.box('armor', (-.03, y, .05), (.025, .019, .03), bevel=.004)                                     # curled tip
    g.box('red', (.027, 0, .03), (.008, .09, .016), bevel=.002)                                           # knuckle stripe
    g.box('joint', (-.012, o * .052, -.02), (.03, .022, .045), rot=_rot('X', o * 12), bevel=.004)         # thumb
    g.box('armor', (-.03, o * .05, .022), (.025, .02, .035), bevel=.004)
    g.cyl('joint', (0, 0, -.085), (0, 0, -.05), .043, ref=(1, 0, 0), n=12)                                  # wrist
def _robo_foot(g, o):
    g.hull('armor', [(-.075, y * .055, z) for y in (-1, 1) for z in (-.052, .025)] + [(.04, y * .06, .045) for y in (-1, 1)] + [(.12, y * .062, -.052) for y in (-1, 1)] + [(.10, y * .055, -.004) for y in (-1, 1)], .008)
    g.hull('red', [(.115, y * .058, -.056) for y in (-1, 1)] + [(.205, y * .05, -.056) for y in (-1, 1)] + [(.112, y * .056, -.006) for y in (-1, 1)] + [(.19, y * .045, -.034) for y in (-1, 1)], .006)   # toe block
    g.box('joint', (.06, 0, -.061), (.30, .12, .018), bevel=.004)                                         # sole
    g.sphere('joint', (0, 0, 0), .048, n=12)                                                              # ankle
class Robot:
    """an angular combat robot: chest plate with a glowing core, big shoulder plates, segmented arms and legs, pistons,
    a small head with a glowing red eye slit. Glossy black with red accents."""
    def __init__(s, look=None):
        look = dict(look or {}); s.look = look; s.k = look.get('scale', 1.12); s.eye = Vector()
        C = dict(ROBOT); C.update({n: look[n] for n in ROBOT if n in look})
        s.M = {n: tmat('Rb' + n, *C[n], look, gloss={'armor': '#8e9ab8', 'red': '#ff9a88', 'piston': '#ffffff', 'joint': '#b4bccc', 'dark': '#4a5066'}[n], hot=.42 if n in ('armor', 'dark') else .55)
               for n in ('armor', 'joint', 'piston', 'red', 'dark')}
        s.M['glow'] = glow('RbGlow', C['glow'], 2.2); s.M['core'] = glow('RbCore', C['core'], 3.); s.P = {}
        def torso(g):
            g.cyl('joint', (0, 0, .0), (0, 0, .28), .07, n=14)                                                       # spine
            for i, z in enumerate((.07, .135, .20)): g.hull('armor', _plate((.025 + .004 * i, 0, z), .20 + .03 * i, .15 + .01 * i, .055, 1.04), .006)   # belly segments
            g.hull('armor', _plate((-.005, 0, .25), .27, .19, .02, 1.) + _plate((.0, 0, .36), .43, .25, .02, 1., .3) + _plate((-.01, 0, .49), .40, .22, .02, 1., .35)
                   + [(.165, 0, .37), (.15, 0, .44)], .012)                                                         # chest
            g.hull('armor', [(.12, y * .02, .40) for y in (-1, 1)] + [(.14, y * .14, .46) for y in (-1, 1)] + [(.17, y * .11, .34) for y in (-1, 1)] + [(.162, y * .02, .28) for y in (-1, 1)], .008)   # front plate
            for y in (-1, 1):
                g.bar('red', (.155, y * .03, .29), (.155, y * .125, .345), .02, .02, (1, 0, 0))                      # red chevrons
                g.bar('red', (.15, y * .045, .43), (.14, y * .16, .465), .016, .02, (1, 0, 0))
            g.cyl('joint', (.16, 0, .375), (.19, 0, .375), .045, ref=(0, 0, 1), n=6, smooth=False)                   # core housing
            g.cyl('glow', (.185, 0, .375), (.196, 0, .375), .03, ref=(0, 0, 1), n=6, smooth=False); g.cyl('core', (.193, 0, .375), (.199, 0, .375), .014, ref=(0, 0, 1), n=6, smooth=False)
            g.hull('joint', _plate((0, 0, .50), .16, .14, .04, .85), .006)                                           # collar
            g.hull('armor', _plate((-.17, 0, .37), .26, .10, .22, .9), .012)                                         # power pack on the back
            for y in (-1, 1):
                g.cyl('joint', (-.2, y * .075, .43), (-.24, y * .085, .56), .028, n=10); g.cyl('red', (-.24, y * .085, .56), (-.243, y * .086, .57), .03, n=10)   # exhausts
            for z in (.31, .35, .39): g.box('glow', (-.222, 0, z), (.006, .13, .012))                                 # vents
            g.hull('armor', _plate((0, 0, -.03), .30, .20, .10, 1.08), .01)                                         # pelvis
            g.hull('armor', [(.1, y * .07, .0) for y in (-1, 1)] + [(.13, y * .05, -.04) for y in (-1, 1)] + [(.1, y * .03, -.12) for y in (-1, 1)] + [(.07, 0, -.13)], .006)   # cod plate
            g.hull('red', [(.128, y * .045, -.035) for y in (-1, 1)] + [(.125, y * .03, -.06) for y in (-1, 1)] + [(.112, y * .02, -.095) for y in (-1, 1)], .003)
            for y in (-1, 1): g.hull('armor', [(x, y * .155, z) for x in (-.07, .08) for z in (.0, -.02)] + [(x, y * .19, z) for x in (-.06, .07) for z in (-.14, -.12)], .006)   # hip plates
        s.P['torso'] = Part('RbTorso', torso, s.M, .014)
        def head(g):
            g.cyl('joint', (0, 0, -.2), (0, 0, -.06), .045, n=12); g.cyl('piston', (0, 0, -.165), (0, 0, -.14), .055, n=12); g.cyl('piston', (0, 0, -.12), (0, 0, -.097), .052, n=12)   # neck rings
            g.hull('armor', [(.104, y * .066, z) for y in (-1, 1) for z in (-.035, .045)] + [(.118, y * .07, .062) for y in (-1, 1)] + [(.06, y * .062, .108) for y in (-1, 1)]
                   + [(-.07, y * .066, .112) for y in (-1, 1)] + [(-.112, y * .06, .055) for y in (-1, 1)] + [(-.112, y * .052, -.045) for y in (-1, 1)]
                   + [(.02, y * .092, .0) for y in (-1, 1)] + [(-.045, y * .092, .035) for y in (-1, 1)] + [(-.04, y * .082, -.06) for y in (-1, 1)]
                   + [(.092, y * .042, -.085) for y in (-1, 1)] + [(.03, y * .056, -.098) for y in (-1, 1)] + [(-.06, y * .05, -.085) for y in (-1, 1)], .007)   # head: brow, flat face, cheeks, narrow jaw
            g.hull('dark', [(.109, y * .064, z) for y in (-1, 1) for z in (-.004, .044)] + [(.07, y * .062, z) for y in (-1, 1) for z in (-.004, .044)], .003)   # face band
            g.hull('glow', [(.1135, y * .056, z) for y in (-1, 1) for z in (.01, .03)] + [(.10, y * .058, z) for y in (-1, 1) for z in (.01, .03)])         # red eye slit
            g.hull('core', [(.116, y * .042, z) for y in (-1, 1) for z in (.0172, .0228)] + [(.108, y * .046, z) for y in (-1, 1) for z in (.0172, .0228)])   # hot center line
            for z in (-.03, -.047, -.064): g.box('dark', (.1, 0, z), (.012, .062 - (z + .03) * .6, .009))                              # mouth grill
            g.hull('red', [(.118, y * .009, .064) for y in (-1, 1)] + [(.07, y * .009, .118) for y in (-1, 1)] + [(-.06, y * .009, .128) for y in (-1, 1)] + [(-.118, y * .009, .07) for y in (-1, 1)], .003)   # red crest
            for y in (-1, 1): g.cyl('joint', (-.02, y * .084, .005), (-.02, y * .104, .005), .032, n=8, smooth=False); g.cyl('red', (-.02, y * .104, .005), (-.02, y * .109, .005), .018, n=8, smooth=False)   # ear modules
            g.cyl('joint', (-.03, .1, .03), (-.06, .11, .13), .005, n=6); g.sphere('glow', (-.06, .11, .133), .011, n=8)               # short antenna
        s.P['head'] = Part('RbHead', head, s.M, .011)
        for sd, o in (('l', -1), ('r', 1)):
            def upper(g, o=o):
                g.sphere('joint', (0, 0, 0), .07, n=14)
                g.hull('armor', [(x, o * y, z) for x in (-.11, .11) for y, z in ((-.03, -.10), (.08, -.085), (.125, .0), (.12, .12))] + [(x, o * y, z) for x in (-.08, .08) for y, z in ((.04, .13), (-.03, -.04))], .012)   # shoulder plate
                g.bar('red', (.105, o * .128, .0), (.105, o * .122, .11), .018, .02, (1, 0, 0)); g.bar('red', (-.105, o * .128, .0), (-.105, o * .122, .11), .018, .02, (-1, 0, 0))
                g.hull('armor', _plate((0, 0, .17), .085, .09, .16, .9), .008)                                       # upper arm
                g.cyl('piston', (.05, 0, .08), (.05, 0, .25), .012, n=8); g.cyl('joint', (.05, 0, .08), (.05, 0, .14), .019, n=8)
                g.sphere('joint', (0, 0, .31), .052, n=12)                                                           # elbow
            def fore(g, o=o):
                g.hull('armor', _plate((0, 0, .13), .11, .11, .19, 1.18, .3), .01)                                    # gauntlet, wider at the wrist
                g.hull('red', [(-.02, o * .062, .06), (.03, o * .062, .06), (-.03, o * .072, .2), (.04, o * .072, .2), (-.01, o * .08, .14), (.02, o * .08, .14)], .003)   # red fin
                g.cyl('joint', (0, 0, .225), (0, 0, .25), .05, n=12)
            def thigh(g, o=o):
                g.sphere('joint', (0, 0, 0), .082, n=14)
                g.hull('armor', _plate((.008, 0, .2), .15, .165, .30, .80), .013)
                g.hull('armor', [(.08, y * .05, .08) for y in (-1, 1)] + [(.09, y * .04, .3) for y in (-1, 1)] + [(.06, y * .06, .1) for y in (-1, 1)] + [(.065, y * .045, .32) for y in (-1, 1)], .006)   # front plate
                g.bar('red', (0, o * .072, .12), (0, o * .062, .32), .016, .02, (0, o, 0))
                g.sphere('joint', (0, 0, .46), .058, n=12)
            def shin(g, o=o):
                g.hull('red', [(.06, y * .05, -.05) for y in (-1, 1)] + [(.09, y * .055, .02) for y in (-1, 1)] + [(.07, y * .045, .09) for y in (-1, 1)] + [(.11, 0, .02), (.03, 0, -.07)], .006)   # knee cap
                g.hull('armor', _plate((.0, 0, .14), .12, .13, .14, 1.12) + _plate((.0, 0, .34), .09, .10, .12, 1.), .012)   # shin, big calf
                g.cyl('piston', (-.075, 0, .06), (-.075, 0, .36), .013, n=8); g.cyl('joint', (-.075, 0, .2), (-.075, 0, .36), .02, n=8)
                g.bar('red', (.072, 0, .2), (.058, 0, .38), .03, .01, (1, 0, 0))
            s.P['upper_' + sd] = Part('RbUpper', upper, s.M, .013); s.P['fore_' + sd] = Part('RbFore', fore, s.M, .013)
            s.P['hand_' + sd] = Part('RbHand', lambda g, o=o: _robo_fist(g, o), s.M, .009)
            s.P['thigh_' + sd] = Part('RbThigh', thigh, s.M, .013); s.P['shin_' + sd] = Part('RbShin', shin, s.M, .013)
            s.P['foot_' + sd] = Part('RbFoot', lambda g, o=o: _robo_foot(g, o), s.M, .011)
    def pose(s, J0):
        k = s.k; J = grow(J0, k); hp, ch, fw = J['hips'], J['chest'], J['fwd']
        s.P['torso'].put(hp, _fr(ch - hp, fw), k)
        hdir = (J['head'] - ch).normalized(); hc = ch + hdir * .205 * k; Rh = _fr(hdir, fw); s.P['head'].put(hc, Rh, k); s.eye = hc + Rh @ Vector((.116, 0, .02)) * k
        for sd in 'lr':
            S_, E, H = J['shoulder_' + sd], J['elbow_' + sd], J['hand_' + sd]; u = H - E; z = (E - S_).normalized()
            s.P['upper_' + sd].put(S_, _fr(E - S_, _ref(u, z, fw)), k)
            hu = J['handup_' + sd]; s.P['fore_' + sd].put(E, _fr(u, hu), k); s.P['hand_' + sd].put(H, _fr(u, hu), k)
            Hp, K, A_ = J['hip_' + sd], J['knee_' + sd], J['ankle_' + sd]; toe = J['toe_' + sd]; lf = toe + fw * .5
            s.P['thigh_' + sd].put(Hp, _fr(K - Hp, lf), k); s.P['shin_' + sd].put(K, _fr(A_ - K, lf), k); s.P['foot_' + sd].put(A_, _fx(toe, K - A_) @ FOOT_PITCH, k)
    def objects(s): return [p.o for p in s.P.values()]
