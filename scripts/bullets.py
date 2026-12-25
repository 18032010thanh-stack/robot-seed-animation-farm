"""fight-kit bullets.py: cartoon bullets for gunfights in slow motion (3D anime look).

What one shot shows
  bullet   brass body + copper tip in flat cel bands, a crisp white highlight stripe, thin black ink outline, spins (rifling lines show it)
  streak   white tapered speed streak + two thin speed lines; short in slow motion, long at normal speed
  ripple   air rings and an air cone around the tip, only in slow motion
  glint    a small four-point star on the bullet (slow motion, near the camera)
  flash    3D muzzle flash: flat star + forward flame tongues, first 0.05 s of a shot
  casing   empty brass case tumbles out to the right of the gun, bounces once, lies on the ground

Use it in a scene script that did `from kit import *`:
    from bullets import BulletFX
    FX = BulletFX(max_bullets=90, max_casings=40)        # build once, after the scene's view transform is set (see view)
    # every frame, after the camera is placed and bpy.context.view_layer.update():
    FX.place(P['shots'], t, cam.location, scene_speed(film_t), muzzle_of)
    # then render FX.objects() with the world pass (or with the figure pass, see view)

shots: [{t, who or from, to, v}]: t = scene second the bullet leaves the muzzle, to = world point where it ends, v = m/s (70).
Per shot, optional: casing (default: True for shots with 'who'), flash (default True).
Colors are written as screen colors. view='auto' reads the scene's view transform when FX is built:
  'agx'       world pass with AgX + Punchy: colors are calibrated for it, but AgX can not show bright saturated tones (they come out paler)
  'standard'  figure pass (Standard): exact cartoon colors; bullets then also overlap the figures correctly
              (port.py: add FX.objects() to `figs` instead of `props`, build with view='standard')
Hidden or shown per frame only with hide_render, so a two-pass renderer can save and restore it.
"""
import bpy, math, random
from mathutils import Vector, Matrix
from kit import S, INK, GREY, lin

UP = Vector((0, 0, 1))
KEY = Vector((-.45, .62, -.64)).normalized()        # cartoon key light in camera space (x right, y up, z into the screen): upper left, from the front

PAL = dict(                                           # dark, mid, light, highlight stripe, warm bounce on the shadow edge
    brass=('#7c4a16', '#d99e30', '#f8d66c', '#fffcee', '#ffb066'),
    copper=('#6a2612', '#cd6634', '#f5a56e', '#fff3e6', '#ff9e66'),
    groove=('#26120a', '#43230f', '#5c3418', '#8a3a1c', '#5c3418'),
    rifling='#8a3a1c', streak='#f7fbff', ripple='#eaf6ff', glint='#fdfdfd',
    flash=('#ff5c1a', '#ffc640', '#fffbea'))
# screen color -> linear emission that shows it under AgX + Punchy (measured in EEVEE, Blender 5.2). Bright saturated tones are outside AgX: these are the closest it gets.
AGX = {'#7c4a16': (.35648, .13569, .0404), '#d99e30': (1.4481, .65717, .02817), '#f8d66c': (2.92927, 1.86459, .10727), '#fffcee': (19.12838, 17.19739, 7.01343),
       '#ffb066': (3.45129, .96523, .09459), '#6a2612': (.26451, .05367, .03475), '#cd6634': (1.41886, .21425, .03565), '#f5a56e': (3.33433, .78731, .12517),
       '#fff3e6': (17.9586, 10.68297, 4.67817), '#ff9e66': (3.64388, .64836, .09479), '#8a3a1c': (.45202, .08734, .04581), '#26120a': (.05858, .02853, .02099),
       '#43230f': (.12116, .05141, .0285), '#5c3418': (.2011, .08131, .03962), '#f7fbff': (12.10975, 15.19645, 19.33906), '#fdfdfd': (17.32904, 17.33011, 17.32721),
       '#eaf6ff': (5.46171, 11.53825, 18.61447), '#ff5c1a': (2.02742, .14105, .01429), '#ffc640': (2.27188, 1.15081, .03018), '#fffbea': (19.05096, 16.42985, 5.47382)}
# see-through parts under AgX: how much of the bright color to mix in, so it looks like this opacity on screen (measured over black)
AGX_ALPHA = ((0., 0.), (.03, .001), (.15, .0032), (.34, .01), (.58, .0316), (.775, .1), (.9, .316), (.965, .75), (1., 1.))


def _view():
    try: return 'agx' if S.view_settings.view_transform == 'AgX' else 'standard'
    except Exception: return 'standard'
def _rng(sh, salt):
    """the same random numbers for a shot in every frame and every render process"""
    return random.Random(f"{salt}|{sh.get('who', sh.get('from'))}|{float(sh['t']):.4f}")
def _frame(x, y, z, at, sx=1., sy=1., sz=1.):
    """object matrix from three axes, a position and a scale per axis"""
    m = Matrix((x * sx, y * sy, z * sz)).transposed().to_4x4(); m.translation = at; return m


# ---------------------------------------------------------------------------- materials
class _Nodes:
    def __init__(s, name, blend=False):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.N, s.L = s.mat.node_tree.nodes, s.mat.node_tree.links; s.N.clear()
        s.out = s.N.new('ShaderNodeOutputMaterial')
        if blend:
            try: s.mat.surface_render_method = 'BLENDED'
            except Exception: s.mat.blend_method = 'BLEND'
            s.mat.use_backface_culling = False
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.L.new(v, sock)
        else: sock.default_value = v
    def n(s, kind, *ins, **props):
        x = s.N.new(kind)
        for k, v in props.items(): setattr(x, k, v)
        for i, v in enumerate(ins):
            if v is not None: s.put(x.inputs[i], v)
        return x
    def m(s, op, a, b=0.): return s.n('ShaderNodeMath', a, b, operation=op).outputs[0]
    def v(s, op, a, b=None, out=0): return s.n('ShaderNodeVectorMath', a, b, operation=op).outputs[out]
    def mix(s, f, a, b):
        x = s.N.new('ShaderNodeMix'); x.data_type = 'RGBA'; s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def ramp(s, val, a, b, c, d, smooth=True):
        x = s.n('ShaderNodeMapRange', val, a, b, c, d); x.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'; return x.outputs[0]
    def emit(s, col, alpha=None):
        e = s.n('ShaderNodeEmission', col, 1.)
        if alpha is None: s.L.new(e.outputs[0], s.out.inputs[0]); return s.mat
        tr = s.N.new('ShaderNodeBsdfTransparent'); mx = s.N.new('ShaderNodeMixShader'); s.put(mx.inputs[0], alpha)
        s.L.new(tr.outputs[0], mx.inputs[1]); s.L.new(e.outputs[0], mx.inputs[2]); s.L.new(mx.outputs[0], s.out.inputs[0]); return s.mat
    def obj_alpha(s): return s.N.new('ShaderNodeObjectInfo').outputs['Alpha']
    def coords(s, kind='Object'):
        tc = s.N.new('ShaderNodeTexCoord'); return s.n('ShaderNodeSeparateXYZ', tc.outputs[kind]).outputs


class _Look:
    """all materials of the effect, in the colors of one view transform"""
    def __init__(s, view, size):
        s.view = view; c = s.c
        s.brass = s.cel('BulletBrass', PAL['brass'])
        s.copper = s.cel('BulletCopper', PAL['copper'], extra=lambda T, col: s.rifling(T, col, -.0055 * size, .016 * size))
        s.groove = s.cel('BulletGroove', PAL['groove'])
        s.glint = s.flat('BulletGlint', PAL['glint'])
        s.flash = [s.flat('MuzzleFlash%d' % i, h) for i, h in enumerate(PAL['flash'])]
        # streak: crisp white core, soft edge, fades towards the tail; uv.x 0..1 = main streak, 2..3 = thin speed lines
        T = _Nodes('BulletStreak', True); u, v, _ = T.coords('UV')
        cx = T.m('ABSOLUTE', T.m('SUBTRACT', T.m('FRACT', u), .5)); a = T.m('MAXIMUM', T.m('LESS_THAN', cx, .27), T.m('MULTIPLY', T.m('SUBTRACT', .5, cx), .8))
        a = T.m('MULTIPLY', a, T.ramp(v, .42, 1., 1., 0.)); a = T.m('MULTIPLY', a, T.m('SUBTRACT', 1., T.m('MULTIPLY', T.m('GREATER_THAN', u, 1.5), .35)))
        s.streak = T.emit(c(PAL['streak']), s.alpha(T, T.m('MULTIPLY', a, T.obj_alpha())))
        # air rings: white, the back ring fainter
        T = _Nodes('BulletRipple', True); _, _, z = T.coords()
        s.ring = T.emit(c(PAL['ripple']), s.alpha(T, T.m('MULTIPLY', T.ramp(z, -.05 * size, -.012 * size, .85, 1.), T.obj_alpha())))
        # air cone: almost clear, two bright lines where it turns away from the camera
        T = _Nodes('BulletAirCone', True); _, _, z = T.coords(); g = T.N.new('ShaderNodeNewGeometry')
        e = T.m('SUBTRACT', 1., T.m('ABSOLUTE', T.v('DOT_PRODUCT', g.outputs['Normal'], g.outputs['Incoming'], out=1)))
        a = T.m('MAXIMUM', T.m('MULTIPLY', T.m('GREATER_THAN', e, .84), .92), .018)
        a = T.m('MULTIPLY', a, T.ramp(z, -.058 * size, -.03 * size, 0., 1.))
        s.cone = T.emit(c(PAL['ripple']), s.alpha(T, T.m('MULTIPLY', a, T.obj_alpha())))
    def c(s, h):
        if GREY: return lin('#c8c8d0')
        if s.view == 'agx' and h in AGX: return tuple(AGX[h]) + (1.,)
        return lin(h)
    def flat(s, name, h): T = _Nodes(name); return T.emit(s.c(h))
    def alpha(s, T, a):
        """opacity as seen on screen -> mix factor (AgX squeezes bright colors, so a soft edge needs much less of them)"""
        if s.view != 'agx' or GREY: return a
        fc = T.N.new('ShaderNodeFloatCurve'); T.put(fc.inputs['Value'], a); cv = fc.mapping.curves[0]
        while len(cv.points) < len(AGX_ALPHA): cv.points.new(.5, .5)
        for pt, (x, y) in zip(cv.points, AGX_ALPHA): pt.location = (x, y); pt.handle_type = 'VECTOR'
        fc.mapping.update(); return fc.outputs[0]
    def cel(s, name, pal, extra=None):
        """flat cartoon metal: three bands from a key light fixed to the camera, a crisp highlight stripe, a warm bounce on the shadow edge"""
        if GREY: return s.flat(name, '#b8b8c0')
        T = _Nodes(name); g = T.N.new('ShaderNodeNewGeometry')
        nc = T.v('NORMALIZE', T.n('ShaderNodeVectorTransform', g.outputs['Normal'], vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA').outputs[0])
        vc = T.v('NORMALIZE', T.n('ShaderNodeVectorTransform', g.outputs['Incoming'], vector_type='VECTOR', convert_from='WORLD', convert_to='CAMERA').outputs[0])
        d = T.v('DOT_PRODUCT', nc, KEY, out=1); f = T.v('DOT_PRODUCT', nc, vc, out=1)
        sp = T.v('DOT_PRODUCT', T.v('REFLECT', T.v('MULTIPLY', vc, (-1., -1., -1.)), nc), KEY, out=1)
        C = [s.c(h) for h in pal]
        col = T.mix(T.m('GREATER_THAN', d, -.18), C[0], C[1]); col = T.mix(T.m('GREATER_THAN', d, .52), col, C[2])
        col = T.mix(T.m('MULTIPLY', T.m('LESS_THAN', f, .28), T.m('LESS_THAN', d, -.18)), col, C[4])
        if extra: col = extra(T, col)
        col = T.mix(T.m('GREATER_THAN', sp, .9), col, C[3])
        return T.emit(col)
    def rifling(s, T, col, z0, z1):
        """six thin engraved lines on the copper near its base: they turn with the spin"""
        x, y, z = T.coords(); st = T.m('FRACT', T.m('MULTIPLY', T.m('ARCTAN2', y, x), 6 / math.tau))
        on = T.m('MULTIPLY', T.m('LESS_THAN', st, .13), T.m('MULTIPLY', T.m('GREATER_THAN', z, z0), T.m('LESS_THAN', z, z1)))
        return T.mix(on, col, s.c(PAL['rifling']))


# ---------------------------------------------------------------------------- meshes
def _lathe(name, prof, n, mats):
    """revolve a profile [(radius, z, material of the band above)] around z"""
    V, F, FM, rings = [], [], [], []
    for r, z, _ in prof:
        if r <= 0: rings.append([len(V)]); V.append((0., 0., z))
        else: rings.append(list(range(len(V), len(V) + n))); V += [(r * math.cos(math.tau * j / n), r * math.sin(math.tau * j / n), z) for j in range(n)]
    for i in range(len(prof) - 1):
        a, b = rings[i], rings[i + 1]
        if len(a) == 1 and len(b) == 1: continue
        for j in range(n):
            k = (j + 1) % n
            F.append((a[0], b[k], b[j]) if len(a) == 1 else (a[j], a[k], b[0]) if len(b) == 1 else (a[j], a[k], b[k], b[j])); FM.append(prof[i][2])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', FM); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); return me
def _bullet_mesh(size, mats):
    R, H, zb = .0175 * size, .06 * size, -.0055 * size                          # 12 cm long, 3.5 cm thick: about 3.5 x a rifle bullet
    p = [(0, -H, 0), (R * .72, -H, 0), (R * .93, -H + .0009 * size, 0), (R, -H + .0032 * size, 0),
         (R, zb - .0034 * size, 2), (R * .955, zb - .0024 * size, 2), (R * .955, zb - .0009 * size, 2), (R, zb, 1)]
    for u in (.06, .14, .24, .35, .46, .57, .67, .76, .84, .9, .95, .98): p.append((R * (1 - u ** 1.6) ** .75, zb + (H - zb) * u, 1))    # pointed, slightly curved tip
    return _lathe('Bullet', p + [(0, H, 1)], 28, mats)
def _case_mesh(size, mats):
    R, H = .0125 * size, .05 * size                                              # 10 cm empty case with a bottle neck, open mouth
    p = [(0, -H, 0), (R * .9, -H, 0), (R, -H + .0014 * size, 0), (R, -H + .0055 * size, 0), (R * .8, -H + .0066 * size, 0), (R * .8, -H + .0095 * size, 0),
         (R * .97, -H + .0115 * size, 0), (R * .94, .022 * size, 0), (R * .64, .032 * size, 0), (R * .6, H, 2), (R * .47, H, 2), (R * .47, H - .008 * size, 2), (0, H - .008 * size, 2)]
    return _lathe('Casing', p, 20, mats)
def _streak_mesh():
    """local frame: head at z=0, tail at z=-1, width along x (half width 1 at the head), flat in xz"""
    V, UV, F = [], [], []
    def strip(x0, z0, z1, hw, u0, n=12):
        b = len(V)
        for i in range(n + 1):
            v = i / n; z = z0 + (z1 - z0) * v; w = hw * min(1., .5 + v * 10) * (1 - v) ** 1.15
            V.extend([(x0 - w, 0., z), (x0 + w, 0., z)]); UV.extend([(u0, v), (u0 + 1., v)])
        F.extend((b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n))
    strip(0., 0., -1., 1., 0.); strip(-2.1, -.08, -.6, .26, 2.); strip(2.3, -.16, -.75, .22, 2.)
    me = bpy.data.meshes.new('Streak'); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv', [c for l in me.loops for c in UV[l.vertex_index]]); me.update(); return me
def _ripple_mesh(size, mats):
    """tip at the origin, flight along +z: a thin air cone (material 0) and two broken rings (material 1)"""
    V, F, FM = [], [], []
    rings = []                                                                   # cone: bulges out from just ahead of the tip, open at the back
    for i in range(7):
        u = i / 6; z = (.005 - .063 * u) * size; r = .036 * size * u ** .62
        rings.append(len(V)); V.extend((r * math.cos(math.tau * j / 24), r * math.sin(math.tau * j / 24), z) for j in range(24))
    for i in range(6):
        for j in range(24): k = (j + 1) % 24; F.append((rings[i] + j, rings[i] + k, rings[i + 1] + k, rings[i + 1] + j)); FM.append(0)
    for z, r, rot in ((-.016, .023, 0.), (-.04, .033, math.pi / 3)):           # rings: three arcs each, so the spin shows
        z, r, tr = z * size, r * size, .0013 * size
        for arc in range(3):
            a0 = rot + arc * math.tau / 3; b = len(V); n = 9
            for i in range(n + 1):
                th = a0 + math.radians(84) * i / n; er = Vector((math.cos(th), math.sin(th), 0)); c = er * r + Vector((0, 0, z))
                V.extend(tuple(c + (er * math.cos(ph) + UP * math.sin(ph)) * tr) for ph in (math.tau * q / 6 for q in range(6)))
            for i in range(n):
                for q in range(6): F.append((b + 6 * i + q, b + 6 * i + (q + 1) % 6, b + 6 * (i + 1) + (q + 1) % 6, b + 6 * (i + 1) + q)); FM.append(1)
    me = bpy.data.meshes.new('Ripple'); me.from_pydata(V, [], F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', FM); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); return me
def _glint_mesh(mat):
    """four long points and four short ones, flat in xy, 1 = length of a long point"""
    pts = []
    for i in range(8):
        a = math.tau * i / 8; r = 1. if i % 2 == 0 else .42; pts.append((r * math.cos(a), r * math.sin(a), 0.))
        a += math.tau / 16; pts.append((.1 * math.cos(a), .1 * math.sin(a), 0.))
    me = bpy.data.meshes.new('Glint'); me.from_pydata([(0., 0., 0.)] + pts, [], [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)]); me.materials.append(mat); return me
def _fan_mesh(name, n, mats):
    """three stacked fans (outer, middle, core) with n outer points each: the points are set every frame"""
    F, FM = [], []
    for L in range(3):
        b = L * (n + 1); F += [(b, b + 1 + i, b + 1 + (i + 1) % n) for i in range(n)]; FM += [L] * n
    me = bpy.data.meshes.new(name); me.from_pydata([(0., 0., 0.)] * (3 * (n + 1)), [], F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', FM); me.update(); return me


# ---------------------------------------------------------------------------- the effect
class BulletFX:
    """Cartoon bullets, speed streaks, air ripples, glints, 3D muzzle flashes and ejected casings. See the top of this file."""
    STAR_N, FLAME_T = 9, (-64, -36, -16, 0, 16, 36, 64)

    def __init__(s, max_bullets=90, max_casings=40, max_flashes=12, size=1., view='auto', near=1., min_px=12., ink_px=1.3,
                 ground=0., flash_time=.05, case_life=1.4, spin=220., flash_size=1.):
        """size: bullet scale (1 = 12 cm, about 3.5 x real). near: bullets closer to the camera are hidden (m). min_px: far bullets grow so they stay this many pixels long.
        ink_px: outline width in pixels. ground: floor height for casings. spin: rad per scene second (fast, so it still turns in a near freeze)."""
        s.view = _view() if view == 'auto' else view; s.size, s.near, s.min_px, s.ink_px = size, near, min_px, ink_px
        s.ground, s.flash_time, s.case_life, s.spin, s.flash_size = ground, flash_time, case_life, spin, flash_size
        s.L = K = _Look(s.view, size); s.len = .12 * size; s.rad = .0175 * size; s.case_r = .0125 * size
        inks = [INK] * 3
        bm = _bullet_mesh(size, [K.brass, K.copper, K.groove] + inks); cm = _case_mesh(size, [K.brass, K.copper, K.groove] + inks)
        sm = _streak_mesh(); sm.materials.append(K.streak); rm = _ripple_mesh(size, [K.cone, K.ring]); gm = _glint_mesh(K.glint)
        def obj(name, me):
            o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.hide_render = True; o.visible_shadow = False; return o
        s.B = []
        for i in range(max_bullets):
            body = obj('Bullet', bm); ink = s._ink(body)
            s.B.append((body, ink, obj('BulletStreak', sm), obj('BulletRipple', rm), obj('BulletGlint', gm)))
        s.C = [(lambda o: (o, s._ink(o)))(obj('Casing', cm)) for _ in range(max_casings)]
        s.F = [(obj('FlashStar', _fan_mesh('FlashStar', 2 * s.STAR_N, K.flash)), obj('FlashFlame', _fan_mesh('FlashFlame', 2 * len(s.FLAME_T) - 1, K.flash))) for _ in range(max_flashes)]
        s.cl = Vector(); s.cr, s.cu, s.cb = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)); s.px = .001

    def _ink(s, o):
        if GREY or s.ink_px <= 0: return None
        m = o.modifiers.new('Ink', 'SOLIDIFY'); m.thickness = -.002; m.offset = -1; m.use_flip_normals = True; m.use_rim = False; m.material_offset = 3; return m
    def _set_ink(s, mod, dist, scale):
        if mod: mod.thickness = -min(max(s.ink_px * s.px * dist / scale, .0007 * s.size), .006 * s.size)
    def objects(s):
        """every object of the effect (hidden ones included): put them all in the render pass"""
        return [o for b in s.B for o in (b[0], b[2], b[3], b[4])] + [c[0] for c in s.C] + [o for f in s.F for o in f]

    def camera(s, cam_location=None):
        cam = S.camera; mw = cam.matrix_world; r3 = mw.to_3x3().normalized()
        s.cl = Vector(cam_location) if cam_location is not None else mw.translation.copy(); s.cr, s.cu, s.cb = r3.col[0].copy(), r3.col[1].copy(), r3.col[2].copy()
        s.px = 2 * math.tan(cam.data.angle / 2) / (S.render.resolution_x * S.render.resolution_percentage / 100)   # metres per pixel, 1 m in front of the camera

    def place(s, shots, t, cam_location=None, scene_speed=1., muzzle_of=None, casings=True, flashes=True, near=None):
        """everything for this moment: bullets, streaks, ripples, glints, 3D muzzle flashes, casings. Returns objects().
        near: overrides the hide distance for this frame (e.g. .5 for a close-up of a bullet coming at the camera)."""
        muzzle_of = muzzle_of or (lambda sh: sh['from'])
        if near is not None: s.near = near
        s.camera(cam_location); s.bullets(shots, t, scene_speed, muzzle_of)
        if flashes: s.flashes(shots, t, muzzle_of)
        if casings: s.casings(shots, t, muzzle_of)
        return s.objects()

    # ------------------------------------------------------------------ bullets
    def streak_length(s, scene_speed):
        """speed streak in metres: short in slow motion (0.3 -> 0.45 m), long at normal speed (1 -> 1.65 m)"""
        return (.1 + 1.55 * max(scene_speed, 0.) ** 1.25) * max(s.size, .5)
    def bullets(s, shots, t, scene_speed, muzzle_of):
        sp = max(scene_speed, 0.); slow = min(max((.62 - sp) / .3, 0.), 1.); live = []
        for sh in shots:
            age = t - sh['t']
            if age < 0: continue
            a = Vector(muzzle_of(sh)); d = Vector(sh['to']) - a; D = d.length; trav = age * sh.get('v', 70.)
            if D < 1e-3 or trav > D: continue
            dn = d / D; tip = a + dn * trav; dist = (tip - s.cl).length
            if dist >= s.near: live.append((dist, sh, tip, dn, trav, age))
        live.sort(key=lambda x: x[0])                                            # the nearest bullets always get a slot
        for i, (body, ink, streak, ripple, glint) in enumerate(s.B):
            if i >= len(live): body.hide_render = streak.hide_render = ripple.hide_render = glint.hide_render = True; continue
            dist, sh, tip, dn, trav, age = live[i]; g = _rng(sh, 'bullet'); ph = [g.uniform(0, math.tau) for _ in range(3)]; roll = g.random()
            sc = max(1., s.min_px * s.px * dist / s.len)                         # far away: a little bigger, so it still reads as a bullet
            L, R = s.len * sc, s.rad * sc; c = tip - dn * L / 2
            q = dn.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(ph[0] + s.spin * age, 3, 'Z')
            body.matrix_world = _frame(q.col[0], q.col[1], q.col[2], c, sc, sc, sc); body.hide_render = False; s._set_ink(ink, dist, sc)
            # speed streak: starts under the back of the bullet, faces the camera, never longer than the way from the muzzle
            ls = min(s.streak_length(sp), trav - L * .35); head = tip - dn * L * .84
            to_cam = s.cl - head; w = dn.cross(to_cam)
            if ls > .02 and w.length > 1e-6 * to_cam.length:
                w.normalize(); hw = max(R * .46, s.px * (head - s.cl).length * .75)
                streak.matrix_world = _frame(w, dn.cross(w), dn, head, hw, 1., ls); streak.color = (1, 1, 1, 1.); streak.hide_render = False
            else: streak.hide_render = True
            # air ripple around the tip, only in slow motion and not too far away
            rpx = .033 * s.size * sc / (s.px * dist); rv = slow * min(max((rpx - 6) / 5, 0.), 1.)   # ring radius in pixels: only where it can be read
            ripple.hide_render = rv <= .02
            if not ripple.hide_render:
                pulse = 1 + .07 * math.sin(age * 300 + ph[1])
                ripple.matrix_world = _frame(q.col[0], q.col[1], q.col[2], tip, sc * pulse, sc * pulse, sc); ripple.color = (1, 1, 1, rv)
            # glint: a twinkling star where the highlight stripe is
            gl = slow > .05 and dist < 9 and (i == 0 or roll < .6)
            glint.hide_render = not gl
            if gl:
                tw = .55 + .45 * abs(math.sin(age * 140 + ph[2])); span = max(.026 * s.size * sc, s.px * dist * 6) * tw * slow
                side = (s.cu * .78 - s.cr * .62).normalized(); side = (side - dn * side.dot(dn)).normalized()   # towards the highlight stripe, across the bullet
                at = c - dn * L * .08 + side * R * .8 + (s.cl - c).normalized() * max(R * 2.6, L * .5)   # in front of the body, never inside it
                rot = Matrix.Rotation(math.radians(12), 3, s.cb)
                glint.matrix_world = _frame(rot @ s.cr, rot @ s.cu, s.cb, at, span, span, 1.)
        return live

    # ------------------------------------------------------------------ muzzle flashes
    def flashes(s, shots, t, muzzle_of):
        act = sorted(((t - sh['t'], sh) for sh in shots if 0 <= t - sh['t'] < s.flash_time and sh.get('flash', True)), key=lambda x: x[0])
        for i, (star, flame) in enumerate(s.F):
            if i >= len(act): star.hide_render = flame.hide_render = True; continue
            age, sh = act[i]; a = Vector(muzzle_of(sh)); dn = (Vector(sh['to']) - a).normalized()
            e = .55 + .45 * age / .006 if age < .006 else 1 - .5 * ((age - .006) / max(s.flash_time - .006, 1e-3)) ** 1.5; e *= s.flash_size   # pops up, shrinks
            g = random.Random(f"flash|{float(sh['t']):.4f}|{int(t * 300)}")      # a new shape every frame: it flickers
            dist = (a - s.cl).length; rs = max(.24 * e, s.px * dist * 18 * e)    # never smaller than ~18 px on screen
            # star: faces the camera, sits a little in front of the muzzle
            al = g.uniform(0, math.tau); x = s.cr * math.cos(al) + s.cu * math.sin(al); y = s.cb.cross(x)
            co = []; sp = [(1. if j % 2 == 0 else .58) * g.uniform(.75, 1.25) for j in range(s.STAR_N)]; jit = [g.uniform(-.12, .12) for _ in range(s.STAR_N)]
            for L_, k, val in ((1., 0., .36), (.7, .004, .44), (.44, .008, .64)):      # orange outside, yellow, a round white-hot core
                co.append((0., 0., k))
                for j in range(s.STAR_N):
                    a0 = math.tau * (j + jit[j]) / s.STAR_N; a1 = math.tau * (j + .5) / s.STAR_N; rv = val * min(sp[j], sp[(j + 1) % s.STAR_N])
                    co += [(L_ * sp[j] * math.cos(a0), L_ * sp[j] * math.sin(a0), k), (L_ * rv * math.cos(a1), L_ * rv * math.sin(a1), k)]
            star.data.vertices.foreach_set('co', [c for p in co for c in p]); star.data.update()
            star.matrix_world = _frame(x, y, s.cb, a + dn * rs * .25, rs, rs, 1.); star.hide_render = False
            # flame tongues: lie along the barrel, turned to the camera (seen end-on they vanish and the star does the work)
            nz = s.cb - dn * s.cb.dot(dn)
            if nz.length < .25: flame.hide_render = True; continue
            nz.normalize(); ny = nz.cross(dn); fl = rs * 2.3; co = []
            rr = [(1. if deg == 0 else .72 if abs(deg) < 25 else .48 if abs(deg) < 50 else .27) * g.uniform(.78, 1.2) for deg in s.FLAME_T]
            for L_, k, val in ((1., 0., .5), (.7, .003, .56), (.42, .006, .66)):     # fat forward tongues, same three colors
                co.append((.04, 0., k))
                for j, deg in enumerate(s.FLAME_T):
                    co.append((L_ * rr[j] * math.cos(math.radians(deg)), L_ * rr[j] * math.sin(math.radians(deg)), k))
                    if j < len(s.FLAME_T) - 1:
                        m_ = math.radians((deg + s.FLAME_T[j + 1]) / 2); rv = val * min(rr[j], rr[j + 1]); co.append((L_ * rv * math.cos(m_), L_ * rv * math.sin(m_), k))
            flame.data.vertices.foreach_set('co', [c for p in co for c in p]); flame.data.update()
            flame.matrix_world = _frame(dn, ny, nz, a, fl, fl, 1.); flame.hide_render = False

    # ------------------------------------------------------------------ casings
    def case_state(s, sh, age, a, dn, right):
        """where an empty case is `age` seconds after its shot: out of the ejection port to the right, tumbling, one bounce, then it lies still"""
        g = _rng(sh, 'case'); G = 9.81; zr = s.ground + s.case_r
        p0 = a - dn * .62 + UP * .05; v0 = right * g.uniform(2.0, 3.2) + UP * g.uniform(1.5, 2.5) - dn * g.uniform(.1, .8)
        ax = Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1, 1))).normalized(); w = g.uniform(20, 36); base = dn.to_track_quat('Z', 'Y').to_matrix()
        t1 = (v0.z + math.sqrt(max(v0.z ** 2 + 2 * G * (p0.z - zr), 0.))) / G
        if age <= t1: return p0 + v0 * age - UP * (G / 2 * age * age), Matrix.Rotation(w * age, 3, ax) @ base
        p1 = p0 + v0 * t1 - UP * (G / 2 * t1 * t1); r1 = Matrix.Rotation(w * t1, 3, ax) @ base
        v1 = Vector((v0.x * .4, v0.y * .4, -(v0.z - G * t1) * .3)); t2 = 2 * v1.z / G; b = age - t1
        if b <= t2: return p1 + v1 * b - UP * (G / 2 * b * b), Matrix.Rotation(w * .5 * b, 3, ax) @ r1
        p2 = p1 + v1 * t2; r2 = Matrix.Rotation(w * .5 * t2, 3, ax) @ r1; h = r2.col[2].copy(); h.z = 0
        h = h.normalized() if h.length > 1e-4 else right
        return Vector((p2.x, p2.y, zr)), h.to_track_quat('Z', 'Y').to_matrix()
    def casings(s, shots, t, muzzle_of, gun_right_dir=None):
        """gun_right_dir: None (right of the shot direction), a vector, or a function shot -> vector"""
        act = sorted(((t - sh['t'], sh) for sh in shots if 0 <= t - sh['t'] < s.case_life and sh.get('casing', 'who' in sh)), key=lambda x: x[0])
        for i, (o, ink) in enumerate(s.C):
            if i >= len(act): o.hide_render = True; continue
            age, sh = act[i]; a = Vector(muzzle_of(sh)); dn = (Vector(sh['to']) - a).normalized()
            rd = gun_right_dir(sh) if callable(gun_right_dir) else gun_right_dir
            right = Vector(rd).normalized() if rd is not None else (dn.cross(UP).normalized() if abs(dn.z) < .99 else Vector((1, 0, 0)))
            p, r = s.case_state(sh, age, a, dn, right); dist = (p - s.cl).length
            if dist < .3: o.hide_render = True; continue
            o.matrix_world = _frame(r.col[0], r.col[1], r.col[2], p); o.hide_render = False; s._set_ink(ink, dist, 1.)
