"""fight-kit prop (truck.py): a cartoon box truck (cel-shaded, black ink outlines) and its explosion.

  import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
  from kit import *
  from truck import build_truck, explode_truck
  T = build_truck((15.5, 0, 0), yaw_deg=180, color='#c23a2a')    # yaw 0: the cab points along +x, 180: along -x
  WORLD.extend(T['objects'])                                      # lights are in T['lights']
  ... every frame: explode_truck(T, t - t_blast, (15.5, 0, 1.8))  # age < 0: whole truck, age >= 0: panels fly, paint chars

Look: every surface is lit by the scene lamps in three hard bands (Diffuse -> Shader to RGB -> constant ramp): cool shade, cool moonlight, warm lamp light,
with a hard white gloss spot on paint, chrome and glass, a thin bright rim on the lit side and ink outlines (inverted hull with kit's INK).
Size: 6.65 m long, 2.55 m wide (3.05 m with mirrors), 3.66 m high. The origin is on the ground under the middle of the truck.
Only built-in Blender data (bmesh, modifiers, node materials): nothing to download.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion
from kit import lin, INK, GREY, S, flat

# ---------------------------------------------------------------------------- toon light bands
# Shader-to-RGB brightness where the bands change: below STEP[0] = shade (no lamp reaches it), up to STEP[1] = mid (moon only),
# above = full light (a sodium lamp, the headlights). Works for port.py's lamps (16000 W spots 13 m up, 1.1 sun). Change here if a scene is brighter.
STEP = (.045, .40)
BANDS = (.40, .66, 1.0)          # how bright shade / mid / light are, times the paint color
TINT = ((.66, .70, 1.0), (.80, .84, 1.0), (1.0, .90, .76))   # flat color of each band: cool shade, cool moonlight, warm lamp light
CHAR = '#2e2520'                 # burnt paint


def _ramp(N, L, src, stops):
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; el = r.color_ramp.elements
    while len(el) < len(stops): el.new(.99)
    for e, (p_, v) in zip(el, stops): e.position = p_; e.color = (v, v, v, 1) if isinstance(v, (int, float)) else v
    L.new(src, r.inputs[0]); return r


def _mix(N, L, kind, a, b, fac=1.):
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = kind; m.clamp_result = False
    if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
    else: L.new(fac, m.inputs[0])
    for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = v
        else: L.new(v, sock)
    return m.outputs[2]


def _math(N, L, op, a, b=None, clamp=False):
    m = N.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: L.new(v, m.inputs[i])
    return m.outputs[0]


def cel(name, base, gloss=0., gloss_rough=.32, rim=.35, tint=1., dirt=0., bands=BANDS):
    """Cartoon surface lit by the scene lamps in three hard bands. gloss: hard white highlight (paint .35, chrome 1, glass 1).
    dirt: mud splashes towards the bottom (uses the 'tz' height on the mesh). A Value node 'char' (0..1) spreads soot from the point in the node 'blast'."""
    if GREY: base = '#a4a4ac'
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0])
    dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1); s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
    tb = [tuple(b * (1 - tint + tint * t) for t in tc) + (1,) for b, tc in zip(bands, TINT)]
    band = _ramp(N, L, bw.outputs[0], [(0, tb[0]), (STEP[0], tb[1]), (STEP[1], tb[2])])            # shade / mid / light, each one flat color
    lt = tuple(1 - tint + tint * t for t in TINT[2]) + (1,)                                        # color of the lamp light (gloss, rim)
    co = N.new('ShaderNodeTexCoord')
    col = lin(base)
    if dirt and not GREY:                                                         # mud: low on the truck, in blotches with hard edges
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'tz'
        hi = N.new('ShaderNodeMapRange'); hi.inputs['From Min'].default_value = .45; hi.inputs['From Max'].default_value = 1.55; hi.inputs['To Min'].default_value = 1; hi.inputs['To Max'].default_value = 0; L.new(at.outputs[2], hi.inputs[0])
        nd = N.new('ShaderNodeTexNoise'); nd.inputs['Scale'].default_value = 6.5; nd.inputs['Detail'].default_value = 6; L.new(co.outputs['Object'], nd.inputs['Vector'])
        msk = _math(N, L, 'GREATER_THAN', _math(N, L, 'ADD', _math(N, L, 'MULTIPLY', hi.outputs[0], .55), nd.outputs['Fac']), 1.02)
        col = _mix(N, L, 'MIX', col, lin('#5a4a3a'), _math(N, L, 'MULTIPLY', msk, dirt))
    ch = N.new('ShaderNodeValue'); ch.name = ch.label = 'char'; ch.outputs[0].default_value = 0.
    bl = N.new('ShaderNodeCombineXYZ'); bl.name = bl.label = 'blast'                                  # blast point in truck space (set by explode_truck)
    tpa = N.new('ShaderNodeAttribute'); tpa.attribute_name = 'tp'
    ds = N.new('ShaderNodeVectorMath'); ds.operation = 'DISTANCE'; L.new(tpa.outputs['Vector'], ds.inputs[0]); L.new(bl.outputs[0], ds.inputs[1])
    ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .9; ns.inputs['Detail'].default_value = 5; ns.inputs['Roughness'].default_value = .62; L.new(tpa.outputs['Vector'], ns.inputs['Vector'])
    reach = _math(N, L, 'SUBTRACT', _math(N, L, 'MULTIPLY', ch.outputs[0], 2.3), ds.outputs['Value'])        # soot reaches about 2.3 m from the blast at char 1
    burn = _math(N, L, 'MULTIPLY', _math(N, L, 'ADD', reach, _math(N, L, 'MULTIPLY', _math(N, L, 'SUBTRACT', ns.outputs['Fac'], .5), 2.6)), 12, True)
    col = _mix(N, L, 'MIX', col, lin(CHAR), _math(N, L, 'MULTIPLY', burn, .85))
    col = _mix(N, L, 'MULTIPLY', col, _mix(N, L, 'MIX', (1, 1, 1, 1), (.78, .74, .70, 1), ch.outputs[0]))       # and everything a bit darker
    col = _mix(N, L, 'MULTIPLY', col, band.outputs[0])
    nb = _math(N, L, 'SUBTRACT', 1., burn)
    if gloss:                                                                     # hard highlight from the lamps
        gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = gloss_rough; gl.inputs['Color'].default_value = (1, 1, 1, 1); g2 = N.new('ShaderNodeShaderToRGB'); L.new(gl.outputs[0], g2.inputs[0])
        gb = N.new('ShaderNodeRGBToBW'); L.new(g2.outputs['Color'], gb.inputs[0]); gm = _ramp(N, L, gb.outputs[0], [(0, 0.), (.9, 1.)])
        col = _mix(N, L, 'ADD', col, lt, _math(N, L, 'MULTIPLY', _math(N, L, 'MULTIPLY', gm.outputs[0], gloss), nb))
    if rim:                                                                       # thin bright edge where the surface turns away, only where light hits
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; rm = _ramp(N, L, lw.outputs['Facing'], [(0, 0.), (.80, 1.)])
        lit = _math(N, L, 'GREATER_THAN', bw.outputs[0], STEP[0])
        col = _mix(N, L, 'ADD', col, _mix(N, L, 'MULTIPLY', lt, col_lin(base, .8)), _math(N, L, 'MULTIPLY', _math(N, L, 'MULTIPLY', _math(N, L, 'MULTIPLY', rm.outputs[0], lit), rim), nb))
    L.new(col, em.inputs['Color']); em.inputs['Strength'].default_value = 1.
    return m


def col_lin(h, lift=0.):
    """paint color lifted towards white (for rims)"""
    c = lin(h); return tuple(c[i] + (1 - c[i]) * lift for i in range(3)) + (1,)


def glow(name, hexc, strength):
    m = flat(name, hexc); m.node_tree.nodes['Emission'].inputs[1].default_value = strength; m['on'] = strength; return m


# ---------------------------------------------------------------------------- geometry: one bmesh per part, many materials
FACES8 = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def corners(c, size):
    c = Vector(c); h = [s / 2 for s in size]
    return [c + Vector((sx * h[0], sy * h[1], sz * h[2])) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def span(x0, x1, y0, y1, z0, z1):
    """box from its limits -> (center, size)"""
    return ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


class Part:
    """One object of the truck. All points are given in truck space (x forward, y left, z up, ground = 0)."""
    def __init__(s, name, pivot, bevel=.02, segs=2, ink=.022):
        s.name, s.pv, s.bevel, s.segs, s.ink = name, Vector(pivot), bevel, segs, ink
        s.bm = bmesh.new(); s.dl = s.bm.verts.layers.deform.verify(); s.tz = s.bm.verts.layers.float.new('tz'); s.tp = s.bm.verts.layers.float_vector.new('tp'); s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def v(s, p, ink):
        p = Vector(p); q = s.bm.verts.new(p - s.pv); q[s.dl][0] = ink; q[s.tz] = p.z; q[s.tp] = p; return q
    def face(s, vs, m, smooth=False):
        f = s.bm.faces.new(vs); f.material_index = s.mi(m); f.smooth = smooth; return f
    def hexa(s, pts, m, ink=1.):
        vs = [s.v(p, ink) for p in pts]
        for f in FACES8: s.face([vs[i] for i in f], m)
    def box(s, c, size, m, ink=1.): s.hexa(corners(c, size), m, ink)
    def lim(s, x0, x1, y0, y1, z0, z1, m, ink=1.): s.box(*span(x0, x1, y0, y1, z0, z1), m, ink)
    def both(s, x0, x1, y0, y1, z0, z1, m, ink=1.):
        """the same box on the left (y > 0) and the mirrored one on the right"""
        s.lim(x0, x1, y0, y1, z0, z1, m, ink); s.lim(x0, x1, -y0, -y1, z0, z1, m, ink)
    def loft(s, rings, m, ink=1., smooth=False):
        """closed solid through rings of points (same count, same order)"""
        R = [[s.v(p, ink) for p in r] for r in rings]; n = len(rings[0])
        for a, b in zip(R, R[1:]):
            for j in range(n): s.face([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], m, smooth)
        s.face(R[0][::-1], m); s.face(R[-1], m)
    def bar(s, a, b, w, h, m, ink=1., up=(0, 0, 1)):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); sd = d.cross(Vector(up)); sd = sd.normalized() if sd.length > 1e-6 else d.orthogonal().normalized(); u = sd.cross(d)
        s.hexa([p + sd * (sy * w / 2) + u * (sz * h / 2) for p in (a, b) for sy in (-1, 1) for sz in (-1, 1)], m, ink)
    def lathe(s, c, axis, prof, m, seg=24, ink=1., smooth=True, sharp=()):
        """surface of revolution: prof = closed loop of (radius, along the axis)"""
        c, ax = Vector(c), Vector(axis).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u)
        R = [[s.v(c + ax * a + (u * math.cos(t) + w * math.sin(t)) * r, ink) for t in (math.tau * k / seg for k in range(seg))] for r, a in prof]
        n = len(R)
        for i in range(n):
            A, B = R[i], R[(i + 1) % n]
            for k in range(seg):
                f = s.face([A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], m, smooth and i not in sharp)
    def cyl(s, c, axis, r, a0, a1, m, seg=24, ink=1., smooth=True):
        """cylinder along axis from a0 to a1 (flat caps, smooth side)"""
        c, ax = Vector(c), Vector(axis).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u)
        A = [s.v(c + ax * a0 + (u * math.cos(t) + w * math.sin(t)) * r, ink) for t in (math.tau * k / seg for k in range(seg))]
        B = [s.v(c + ax * a1 + (u * math.cos(t) + w * math.sin(t)) * r, ink) for t in (math.tau * k / seg for k in range(seg))]
        for k in range(seg): s.face([A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], m, smooth)
        for f in (s.face(A[::-1], m), s.face(B, m)):
            for e in f.edges: e.smooth = False
    def arch(s, cx, cz, r0, r1, y0, y1, a0, a1, m, seg=16, ink=1.):
        """thick arch around a wheel (angles in degrees from +x towards +z)"""
        rings = []
        for k in range(seg + 1):
            t = math.radians(a0 + (a1 - a0) * k / seg); cs, sn = math.cos(t), math.sin(t)
            rings.append([(cx + r * cs, y, cz + r * sn) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))])
        s.loft(rings, m, ink, smooth=True)
    def skin(s, q, uvs, off, thick, m, ink=0., out=None):
        """a thin plate lying on the surface quad q (p00, p10, p11, p01), inside the (u, v) corners uvs, off = gap to the surface"""
        q = [Vector(p) for p in q]; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
        if out is not None and n.dot(Vector(out)) < 0: n = -n
        P = lambda u, v: q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v)
        a = [P(u, v) for u, v in uvs]                                              # order: 00, 10, 11, 01
        lay = lambda p, d: p + n * d
        pts = [None] * 8
        for i, (iu, iv) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            for iz, d in ((0, off), (1, off + thick)): pts[iu * 4 + iv * 2 + iz] = lay(a[i], d)
        s.hexa(pts, m, ink); return n
    def build(s, T):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
        me = bpy.data.meshes.new('Truck' + s.name); s.bm.to_mesh(me); s.bm.free()
        o = bpy.data.objects.new('Truck' + s.name, me); S.collection.objects.link(o)
        for m in s.mats: me.materials.append(m)
        o.vertex_groups.new(name='ink')
        if s.bevel:
            b = o.modifiers.new('Bevel', 'BEVEL'); b.width = s.bevel; b.segments = s.segs; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.use_clamp_overlap = True
        if s.ink and not GREY:                                                     # ink outline: a shell behind the surface (kit's INK, back faces hidden)
            me.materials.append(INK); k = o.modifiers.new('Ink', 'SOLIDIFY'); k.thickness = -s.ink; k.offset = -1; k.use_flip_normals = True; k.use_rim = False
            k.material_offset = 64; k.vertex_group = 'ink'; k.thickness_vertex_group = 0.
        o.matrix_world = T['_M'] @ Matrix.Translation(s.pv); T['objects'].append(o); return o


# ---------------------------------------------------------------------------- the truck
def build_truck(at, yaw_deg=0, color='#c23a2a', seed=5, snow=None):
    """Cartoon box truck. at = ground point under its middle, yaw_deg = where the cab points (0 = +x). snow = a material: snow lies on the roofs and the hood.
    Returns dict(objects=[...], lights=[...], parts={name: object}). Loose parts for the explosion:
    door_l, door_r, hood, box_l, box_r, box_roof, box_door, crate0..2. They stay: cab, nose, frame, box_base, box_front, wheel_fl/fr/rl/rr."""
    T = dict(objects=[], lights=[], parts={}, _M=Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw_deg), 4, 'Z'), _seed=seed, _cache={})
    paint = cel('TruckPaint', color, gloss=.45, gloss_rough=.28, rim=.45, dirt=.75)
    white = cel('TruckBox', '#e2ddd2', gloss=.12, rim=.35, dirt=.6)
    steel = cel('TruckSteel', '#b4bac4', gloss=.7, gloss_rough=.25, rim=.4, dirt=.4)
    chrome = cel('TruckChrome', '#dfe4ec', gloss=1.2, gloss_rough=.2, rim=.6, tint=.4)
    dark = cel('TruckTrim', '#34343c', gloss=.25, rim=.35, dirt=.3)
    chassis = cel('TruckChassis', '#232329', rim=.2, dirt=.5)
    tire = cel('TruckTire', '#2c2c33', gloss=.12, gloss_rough=.45, rim=.45, tint=.35, bands=(.42, .70, 1.0))
    rimc = cel('TruckRim', '#d6dae2', gloss=.9, gloss_rough=.22, rim=.5)
    glass = cel('TruckGlass', '#1b2438', gloss=1.4, gloss_rough=.12, rim=.5, tint=.35, bands=(.55, .75, 1.0))
    wood = cel('TruckWood', '#9a6a3c', rim=.3)
    plate = cel('TruckPlate', '#eee8cf', rim=.2)
    inside = flat('TruckInside', '#0d0d12'); line = flat('TruckLine', '#17141c'); shine = glow('TruckShine', '#e4f1ff', .95)
    head = glow('TruckHeadlight', '#fff3d6', 7.); amber = glow('TruckAmber', '#ff8a10', 2.2); red = glow('TruckTail', '#ff1a10', 3.0)
    T['_cel'] = [paint, white, steel, chrome, dark, chassis, tire, rimc, glass, wood, plate]; T['_glow'] = [head, amber, red, shine]
    parts = {}

    # ---- frame: rails, axles, tank, steps, exhaust, mud flaps, rear bumper (stays)
    f = Part('Frame', (0, 0, .6), bevel=.012, ink=.02)
    f.both(-3.05, 2.95, .38, .50, .62, .88, chassis)
    for x in (-2.8, -.9, .9, 2.2): f.lim(x - .05, x + .05, -.5, .5, .66, .84, chassis)
    f.cyl((2.45, 0, .5), (0, 1, 0), .07, -.82, .82, chassis, 12); f.cyl((-1.85, 0, .5), (0, 1, 0), .085, -.66, .66, chassis, 12)
    f.cyl((-1.85, 0, .5), (1, 0, 0), .2, -.17, .17, chassis, 16); f.cyl((0, 0, .56), (1, 0, 0), .05, -1.7, 1.9, chassis, 10)
    f.cyl((-.1, .84, .62), (1, 0, 0), .25, -.55, .55, chrome, 24)                       # fuel tank (left) with straps
    for x in (-.4, .2): f.cyl((x, .84, .62), (1, 0, 0), .264, -.025, .025, dark, 24, .4)
    f.lim(-.6, .3, -.55, -1.05, .42, .86, dark); f.lim(-.58, .28, -1.05, -1.055, .78, .80, line, 0)   # battery box (right) with lid line
    for sg in (1, -1):
        f.lim(.95, 1.75, sg * 1.0, sg * 1.22, .42, .50, steel); f.lim(1.05, 1.15, sg * .5, sg * 1.0, .44, .62, chassis, .3)   # cab steps
        f.lim(-2.51, -2.47, sg * .62, sg * 1.22, .16, .98, chassis, .7)                  # mud flaps
        f.lim(-3.14, -3.02, sg * .38, sg * .50, .52, .88, chassis, .5)                   # bumper brackets
    f.lim(-3.18, -3.02, -1.06, 1.06, .40, .62, dark)                                    # rear bumper
    f.lim(-3.195, -3.18, -.24, .24, .43, .59, plate, .4)
    for i in range(6): f.lim(-3.199, -3.194, -.19 + i * .066, -.15 + i * .066, .47, .55, line, 0)
    f.cyl((.585, -1.0, 0), (0, 0, 1), .06, .9, 3.3, chrome, 16)                         # exhaust stack behind the cab with heat shield
    f.cyl((.585, -1.0, 0), (0, 0, 1), .082, 1.75, 2.75, steel, 16, .6)
    f.bar((.585, -1.0, .95), (1.1, -1.0, .72), .1, .1, chrome, .4)
    parts['frame'] = f.build(T)

    # ---- nose: engine block, fenders, grille, headlights, bumper, plate (stays)
    n = Part('Nose', (2.6, 0, .9), bevel=.05, segs=3, ink=.03)
    n.loft([[(2.03, -.82, .62), (3.08, -.80, .62), (3.08, .80, .62), (2.03, .82, .62)], [(2.03, -.80, 1.40), (3.06, -.76, 1.40), (3.06, .76, 1.40), (2.03, .80, 1.40)]], paint)
    for sg in (1, -1): n.arch(2.45, .5, .585, .73, sg * .79, sg * 1.21, -9, 166, paint, 18)
    n.lim(3.06, 3.13, -.47, .47, .70, 1.33, chrome); n.lim(3.12, 3.135, -.40, .40, .76, 1.27, inside, 0)   # grille frame and its dark inside
    for z in (.83, .93, 1.03, 1.13, 1.22): n.lim(3.12, 3.15, -.40, .40, z - .017, z + .017, chrome, .35)
    n.lim(3.12, 3.15, -.022, .022, .76, 1.27, chrome, .35)
    n.lim(3.12, 3.16, -.09, .09, 1.27, 1.33, steel, .4)                                 # badge
    for sg in (1, -1):
        n.cyl((3.07, sg * .645, 1.07), (1, 0, 0), .165, 0, .08, chrome, 28)              # round headlight: chrome ring, glowing lens
        n.cyl((3.07, sg * .645, 1.07), (1, 0, 0), .125, .07, .105, head, 28, 0)
        n.lim(3.08, 3.14, sg * .55, sg * .75, .78, .88, amber, .4)                       # turn signal
    n.lim(3.05, 3.32, -1.18, 1.18, .34, .62, chrome); n.lim(3.20, 3.30, -.9, .9, .26, .36, dark, .5)   # bumper, valance
    n.lim(3.32, 3.335, -.25, .25, .39, .57, plate, .4)
    for i in range(6): n.lim(3.335, 3.34, -.20 + i * .068, -.16 + i * .068, .43, .53, line, 0)
    parts['nose'] = n.build(T)

    # ---- hood (flies)
    h = Part('Hood', (2.56, 0, 1.47), bevel=.05, segs=3, ink=.03)
    h.hexa([(2.01, -.85, 1.37), (2.01, -.85, 1.54), (2.01, .85, 1.37), (2.01, .85, 1.54), (3.11, -.82, 1.37), (3.09, -.79, 1.46), (3.11, .82, 1.37), (3.09, .79, 1.46)], paint)
    h.bar((2.1, 0, 1.543), (3.0, 0, 1.473), .025, .012, line, 0)                         # center crease
    for sg in (1, -1):
        for i in range(3): h.bar((2.25 + i * .14, sg * .55, 1.527 - i * .011), (2.25 + i * .14, sg * .72, 1.527 - i * .011), .035, .012, line, 0)   # vents
    parts['hood'] = h.build(T)

    # ---- cab shell with windshield, visor, marker lights, mirrors, dark door openings (stays)
    yB, yT, zB, zM, zT = 1.12, 1.0, .72, 1.56, 2.52
    c = Part('Cab', (1.4, 0, 1.6), bevel=.06, segs=3, ink=.03)
    c.loft([[(.72, -yB, zB), (2.05, -yB, zB), (2.05, yB, zB), (.72, yB, zB)], [(.72, -yB, zM), (2.05, -yB, zM), (2.05, yB, zM), (.72, yB, zM)],
            [(.76, -yT, zT), (1.80, -yT, zT), (1.80, yT, zT), (.76, yT, zT)]], paint)
    front = [(2.05, -yB, zM), (2.05, yB, zM), (1.80, yT, zT), (1.80, -yT, zT)]
    c.skin(front, [(.06, .07), (.94, .07), (.94, .9), (.06, .9)], .003, .01, glass, 0, (1, 0, 0))                         # windshield
    c.skin(front, [(.20, .10), (.33, .10), (.43, .86), (.30, .86)], .014, .004, shine, 0, (1, 0, 0))                      # white reflection stripes
    c.skin(front, [(.37, .10), (.41, .10), (.51, .86), (.47, .86)], .014, .004, shine, 0, (1, 0, 0))
    P = lambda q, u, v: Vector(q[0]).lerp(Vector(q[1]), u).lerp(Vector(q[3]).lerp(Vector(q[2]), u), v)
    for u0 in (.16, .55):                                                              # wipers resting on the glass
        a = P(front, u0, .1) + Vector((.025, 0, 0)); b = P(front, u0 + .3, .17) + Vector((.025, 0, 0)); c.bar(a, b, .025, .02, line, 0, (1, 0, 0))
    c.bar((1.86, -.98, 2.50), (1.86, .98, 2.50), .2, .05, dark, .6, (0, 0, 1))                         # sun visor over the windshield
    for y in (-.4, -.2, 0, .2, .4): c.lim(1.84, 1.92, y - .05, y + .05, 2.525, 2.575, amber, .4)            # marker lights on the cab roof
    for sg in (1, -1):
        lo = [(.72, sg * yB, zB), (2.05, sg * yB, zB), (2.05, sg * yB, zM), (.72, sg * yB, zM)]
        up = [(.72, sg * yB, zM), (2.05, sg * yB, zM), (1.80, sg * yT, zT), (.76, sg * yT, zT)]
        c.skin(lo, [(.06, .09), (.94, .09), (.94, 1), (.06, 1)], .0006, .002, inside, 0, (0, sg, 0))           # dark opening, seen when the door is gone
        c.skin(up, [(.06, 0), (.94, 0), (.94, .87), (.06, .87)], .0006, .002, inside, 0, (0, sg, 0))
        r1, r2 = Vector((1.98, sg * 1.10, 1.72)), Vector((1.85, sg * 1.03, 2.28)); m_ = Vector((2.03, sg * 1.45, 2.0))
        c.bar(r1, m_ + Vector((0, -sg * .03, -.18)), .035, .035, chrome, .5); c.bar(r2, m_ + Vector((0, -sg * .03, .18)), .035, .035, chrome, .5)
        c.box(m_, (.08, .17, .50), dark, 1.); c.lim(1.985, 1.99, m_.y - .065, m_.y + .065, 1.78, 2.22, glass, 0)    # tall mirror
        if sg == 1: c.bar(m_ + Vector((0, 0, .25)), m_ + Vector((0, 0, 1.25)), .016, .016, line, .3)               # CB antenna
    parts['cab'] = c.build(T)

    # ---- doors (fly): lower panel, window frame with glass and reflections, handle; their outline draws the door seam
    for sg, nm in ((1, 'door_l'), (-1, 'door_r')):
        d = Part('Door' + ('L' if sg == 1 else 'R'), (1.38, sg * 1.14, 1.6), bevel=.018, ink=.026)
        lo = [(.72, sg * yB, zB), (2.05, sg * yB, zB), (2.05, sg * yB, zM), (.72, sg * yB, zM)]
        up = [(.72, sg * yB, zM), (2.05, sg * yB, zM), (1.80, sg * yT, zT), (.76, sg * yT, zT)]
        d.skin(lo, [(.06, .10), (.94, .10), (.94, 1), (.06, 1)], .004, .036, paint, 1., (0, sg, 0))
        d.skin(up, [(.06, 0), (.94, 0), (.94, .87), (.06, .87)], .004, .036, paint, 1., (0, sg, 0))
        d.skin(up, [(.12, .09), (.89, .09), (.89, .80), (.12, .80)], .041, .006, glass, 0, (0, sg, 0))
        d.skin(up, [(.30, .12), (.42, .12), (.56, .77), (.44, .77)], .048, .003, shine, 0, (0, sg, 0))
        d.skin(up, [(.47, .12), (.51, .12), (.65, .77), (.61, .77)], .048, .003, shine, 0, (0, sg, 0))
        d.skin(lo, [(.12, .78), (.26, .78), (.26, .86), (.12, .86)], .04, .025, dark, .5, (0, sg, 0))           # handle
        d.skin(lo, [(.07, .56), (.93, .56), (.93, .575), (.07, .575)], .04, .003, line, 0, (0, sg, 0))         # body crease
        parts[nm] = d.build(T)

    # ---- cargo box: base with floor, cross members, rear posts and tail lights (stays)
    X0, X1, W, ZF, ZR = -3.25, .45, 1.24, 1.26, 3.62
    b = Part('BoxBase', (-1.4, 0, 1.15), bevel=.015, ink=.026)
    b.both(-3.2, .45, .38, .52, .88, 1.06, chassis)
    for i in range(9): x = -3.05 + i * .42; b.lim(x - .04, x + .04, -1.20, 1.20, 1.06, 1.18, chassis, .6)
    b.lim(X0, X1, -W + .01, W - .01, 1.18, ZF, dark, .6)
    b.lim(-3.28, -3.12, -1.25, 1.25, 1.06, 1.30, steel)
    for sg in (1, -1):
        b.lim(-3.30, -3.14, sg * 1.10, sg * 1.27, 1.06, ZR + .02, steel)
        b.lim(-3.318, -3.295, sg * 1.13, sg * 1.25, 1.36, 1.68, dark, .5); b.lim(-3.33, -3.31, sg * 1.145, sg * 1.235, 1.39, 1.65, red, 0)   # tail lights
        b.lim(-3.33, -3.31, sg * 1.145, sg * 1.235, 1.72, 1.80, amber, 0)
    b.lim(-3.30, -3.14, -1.27, 1.27, 3.46, ZR + .02, steel)
    for y in (-.2, 0, .2): b.lim(-3.32, -3.30, y - .05, y + .05, 3.52, 3.58, red, 0)
    parts['box_base'] = b.build(T)
    bf = Part('BoxFront', (.43, 0, 2.4), bevel=.015, ink=.028)
    bf.lim(.40, .46, -W + .02, W - .02, ZF - .08, ZR, white)
    for sg in (1, -1):
        bf.lim(.38, .48, sg * 1.15, sg * 1.27, 1.06, ZR + .02, steel); bf.lim(.48, .50, sg * 1.18, sg * 1.24, 3.40, 3.48, amber, 0)
    bf.lim(.38, .48, -1.27, 1.27, 3.50, ZR + .02, steel)
    parts['box_front'] = bf.build(T)

    # ---- box walls with ribs, rails, stripe and reflective tape (fly)
    for sg, nm in ((1, 'box_l'), (-1, 'box_r')):
        w = Part('BoxWall' + ('L' if sg == 1 else 'R'), (-1.38, sg * 1.23, 2.4), bevel=.014, ink=.028)
        w.lim(-3.14, .38, sg * 1.20, sg * W, ZF, 3.50, white)
        for i in range(8): x = -2.86 + i * .44; w.lim(x - .03, x + .03, sg * W, sg * (W + .024), 1.32, 3.44, steel, .35)
        w.lim(-3.14, .38, sg * (W - .005), sg * (W + .034), 3.44, 3.60, steel, .6)
        w.lim(-3.14, .38, sg * (W - .005), sg * (W + .038), 1.14, 1.34, steel, .6)
        w.lim(-3.0, .25, sg * W, sg * (W + .008), 1.62, 1.82, paint, 0); w.lim(-3.0, .25, sg * W, sg * (W + .008), 1.88, 1.92, line, 0)
        for i in range(11):
            x = -3.0 + i * .31; w.lim(x, x + .15, sg * (W + .038), sg * (W + .044), 1.21, 1.27, red if i % 2 else plate, 0)
        parts[nm] = w.build(T)
    r = Part('BoxRoof', (-1.4, 0, 3.64), bevel=.012, ink=.028)
    r.lim(-3.30, .48, -1.27, 1.27, ZR - .02, ZR + .04, white)
    for i in range(7): x = -2.95 + i * .5; r.lim(x - .025, x + .025, -1.2, 1.2, ZR + .04, ZR + .055, steel, .3)
    parts['box_roof'] = r.build(T)
    rd = Part('BoxDoor', (-3.19, 0, 2.38), bevel=.01, ink=.026)                            # roll-up door with slats, handle, latch
    rd.lim(-3.21, -3.17, -1.10, 1.10, 1.30, 3.46, white)
    for i in range(1, 8): z = 1.30 + i * .27; rd.lim(-3.216, -3.209, -1.09, 1.09, z - .007, z + .007, line, 0)
    rd.lim(-3.245, -3.21, -.22, .22, 1.42, 1.47, chrome, .4); rd.lim(-3.235, -3.21, -.06, .06, 1.33, 1.42, dark, .4)
    parts['box_door'] = rd.build(T)
    for i, (x, y, sz) in enumerate(((-2.45, .45, (.9, .8, .8)), (-1.4, -.5, (.8, .9, .7)), (-2.5, -.35, (.6, .6, .55)))):
        k = Part('Crate%d' % i, (x, y, ZF + sz[2] / 2), bevel=.01, ink=.018)
        k.box((x, y, ZF + sz[2] / 2), sz, wood); k.lim(x - sz[0] / 2 - .005, x + sz[0] / 2 + .005, y - .03, y + .03, ZF + .02, ZF + sz[2] - .02, line, 0)
        parts['crate%d' % i] = k.build(T)

    if snow:                                                                      # snow on the box, the cab roof and the hood (the blast blows it away)
        sn = Part('Snow', (-1.4, 0, 3.7), bevel=.045, segs=3, ink=.026)
        sn.lim(X0 - .09, X1 + .07, -W - .07, W + .07, ZR + .02, ZR + .16, snow); sn.lim(.74, 1.78, -yT - .02, yT + .02, zT - .01, zT + .10, snow)
        sn.hexa([(2.04, -.86, 1.52), (2.04, -.86, 1.61), (2.04, .86, 1.52), (2.04, .86, 1.61), (3.06, -.82, 1.44), (3.06, -.82, 1.52), (3.06, .82, 1.44), (3.06, .82, 1.52)], snow)
        parts['snow'] = sn.build(T); parts['snow'].visible_shadow = False

    # ---- wheels: chunky rounded tires, light rims with hub and nuts (stay)
    tp = [(.335, -.15), (.44, -.157), (.50, -.142), (.525, -.10), (.525, .10), (.50, .142), (.44, .157), (.335, .15)]
    for nm, x, sg, dual in (('wheel_fl', 2.45, 1, False), ('wheel_fr', 2.45, -1, False), ('wheel_rl', -1.85, 1, True), ('wheel_rr', -1.85, -1, True)):
        yc = sg * (.98 if not dual else 1.06); wv = Part('Wheel' + nm[-2:].upper(), (x, yc, .5), bevel=0, ink=.024); ax = Vector((0, sg, 0)); cc = Vector((x, yc, .5))
        for dy in ((0,) if not dual else (0, -.3)):
            ctr = cc + ax * dy; wv.lathe(ctr, ax, tp, tire, 28)
            for gz in (-.05, .05): wv.cyl(ctr + ax * gz, ax, .528, -.012, .012, line, 28, 0)          # tread grooves
        wv.cyl(cc, ax, .345, -.12, .115, rimc, 28, .5)
        wv.cyl(cc, ax, .27, .10, .125, steel, 24, 0); wv.cyl(cc, ax, .13, .11, .19, rimc, 20, .6); wv.cyl(cc, ax, .07, .19, .205, dark, 16, 0)
        for k_ in range(6):
            t = math.tau * k_ / 6; p = cc + Vector((math.cos(t) * .18, 0, math.sin(t) * .18)); wv.cyl(p, ax, .022, .12, .16, dark, 8, 0)
        parts[nm] = wv.build(T)

    # ---- headlight beams
    M = T['_M']; R3 = M.to_3x3()
    for sg in (1, -1):
        li = bpy.data.lights.new('TruckBeam', 'SPOT'); li.energy = 1800; li.color = lin('#fff0d2')[:3]; li.spot_size = math.radians(52); li.spot_blend = .55; li.shadow_soft_size = .08
        lo = bpy.data.objects.new('TruckBeam', li); S.collection.objects.link(lo); lo.location = M @ Vector((3.22, sg * .645, 1.07))
        lo.rotation_euler = (R3 @ Vector((1, 0, -.24))).to_track_quat('-Z', 'Y').to_euler(); lo['on'] = 1800.; T['lights'].append(lo)

    T['parts'] = parts
    T['_rest'] = {k_: o.matrix_world.copy() for k_, o in parts.items()}
    T['_fly'] = ['door_l', 'door_r', 'hood', 'box_l', 'box_r', 'box_roof', 'box_door', 'crate0', 'crate1', 'crate2']
    T['_thin'] = {}                                                               # the thinnest local axis of each loose part, for landing flat
    for k_ in T['_fly']:
        o = parts[k_]; bb = [Vector(v) for v in o.bound_box]; ext = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]; i = ext.index(min(ext))
        T['_thin'][k_] = (i, ext[i] / 2, max(ext) / 2)
    return T


# ---------------------------------------------------------------------------- explosion
SPEED = dict(door_l=(8.5, .45, 9.), door_r=(8.5, .45, 9.), hood=(10.5, 1.4, 11.), box_l=(6.0, .35, 3.0), box_r=(6.0, .35, 3.0), box_roof=(7.5, 1.6, 2.6),
             box_door=(6.5, .4, 4.0), crate0=(4.0, .8, 6.), crate1=(4.5, .8, 7.), crate2=(5.0, .9, 8.))     # speed m/s, extra lift, spin rad/s
G = 9.81


def _launch(T, center):
    key = tuple(round(v, 3) for v in center)
    if key in T['_cache']: return T['_cache'][key]
    rnd = random.Random(T['_seed']); out = {}
    for k_ in T['_fly']:
        p0 = T['_rest'][k_].translation; d = p0 - Vector(center); d.z = max(d.z, 0.) + SPEED[k_][1]
        if d.length < 1e-4: d = Vector((0, 0, 1))
        d.normalize(); jit = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, .6))) * .18
        v = (d + jit).normalized() * SPEED[k_][0] * rnd.uniform(.85, 1.15)
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); out[k_] = (v, ax, SPEED[k_][2] * rnd.uniform(.8, 1.2))
    T['_cache'][key] = out; return out


def explode_truck(truck, age, center):
    """Pose the truck `age` seconds after the blast at `center` (world). age < 0: everything in place, lights on.
    Loose panels fly out with spin and gravity and land flat; the rest jumps a little; paint chars, lights go out."""
    T = truck; rest = T['_rest']
    if 'snow' in T['parts']: T['parts']['snow'].hide_render = age >= 0            # the blast blows the snow off
    if age < 0:
        for k_, o in T['parts'].items(): o.matrix_world = rest[k_]
        for m in T['_cel']: m.node_tree.nodes['char'].outputs[0].default_value = 0.
        for m in T['_glow']: m.node_tree.nodes['Emission'].inputs[1].default_value = m['on']
        for lo in T['lights']: lo.data.energy = lo['on']
        return
    ch = min(1., age / .45) * .9; cl = T['_M'].inverted() @ Vector(center)
    for m in T['_cel']:
        m.node_tree.nodes['char'].outputs[0].default_value = ch
        for i in range(3): m.node_tree.nodes['blast'].inputs[i].default_value = cl[i]
    for m in T['_glow']:
        m.node_tree.nodes['Emission'].inputs[1].default_value = m['on'] * (1.6 if age < .04 else 0.)          # one flare, then lamps dead and glass blown
    for lo in T['lights']: lo.data.energy = 0. if age > .04 else lo['on'] * 1.5
    jump = max(0., 2.4 * age - G / 2 * age * age); tilt = math.radians(5) * math.sin(min(age / .49, 1.) * math.pi)    # the body hops and rocks
    hop = Matrix.Translation(Vector((0, 0, jump))) @ Matrix.Translation(Vector(center)) @ Matrix.Rotation(tilt, 4, (rest['cab'].to_3x3() @ Vector((0, 1, 0)))) @ Matrix.Translation(-Vector(center))
    for k_, o in T['parts'].items():
        if k_ not in T['_fly']: o.matrix_world = hop @ rest[k_]
    L = _launch(T, center)
    for k_ in T['_fly']:
        o = T['parts'][k_]; R0 = rest[k_]; p0 = R0.translation; v, ax, w = L[k_]; ti, half, big = T['_thin'][k_]
        land_h = half + .02 + big * .35                                            # where the center is when the first edge touches
        disc = v.z * v.z + 2 * G * max(p0.z - land_h, 0.); tl = (v.z + math.sqrt(disc)) / G
        t = min(age, tl); p = p0 + v * t + Vector((0, 0, -G / 2 * t * t)); q = Quaternion(ax, w * t) @ R0.to_quaternion()
        if age > tl:                                                                # landed: slide a little, settle flat
            dt = age - tl; u = min(dt / .22, 1.); u = u * u * (3 - 2 * u)
            vh = Vector((v.x, v.y, 0)) * .35; p = p + vh * (1 - math.exp(-dt * 5)) / 5
            Rm = q.to_matrix(); a = Rm.col[ti]; tgt = Vector((0, 0, 1 if a.z >= 0 else -1)); qf = a.rotation_difference(tgt) @ q
            q = q.slerp(qf, u); p.z = land_h + (half + .02 - land_h) * u
        o.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4()
