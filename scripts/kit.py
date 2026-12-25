"""fight-kit, shared parts (kit.py): world helpers, materials, the fighter, motion playback, camera, time. Used by port.py.

Run the scene with Blender (5.x), from inside the fight-kit folder:
  blender --background --python scripts/port.py -- PLAN.json OUT_DIR [options]
    --width 1920        image width, 16:9
    --part 0/4          render every 4th frame, starting at 0 (run 4 copies side by side)
    --frames 0:400      only these film frames
    --stills 1.0,3.5    render single moments (scene seconds) instead of the film: use this for the storyboard
    --grey              clay check: grey world, light grey people with outlines, no textures, no lamps (about 5 times faster: check camera, moves and timing)
    --save scene.blend  render nothing: save the first moment asked for (use --stills 12.4) as a Blender file, world and people together, to finish by hand

For every frame it writes two images and one data file:
  OUT_DIR/w0000.png   the world
  OUT_DIR/f0000.png   the fighters (flat toon colors, transparent background)
  OUT_DIR/d0000.json  where joints and hits are on screen, so post.py can draw the effects
Then run post.py to put it together.
"""
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix, Quaternion

# ---------------------------------------------------------------------------- settings from the command line
A = sys.argv[sys.argv.index('--') + 1:]
PLAN, OUT = A[0], A[1]
def opt(name, default=None):
    return A[A.index(name) + 1] if name in A else default
WIDTH = int(opt('--width', 1920)); GREY = '--grey' in A
P = json.load(open(PLAN)); FPS = P.get('fps', 30)
if opt('--sky'): P.setdefault('world', {})['sky'] = opt('--sky')
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------------------- small helpers
def lin(h):
    """hex color -> linear RGBA"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def Rx(d): return Matrix.Rotation(math.radians(d), 3, 'X')
def Ry(d): return Matrix.Rotation(math.radians(d), 3, 'Y')
def Rz(d): return Matrix.Rotation(math.radians(d), 3, 'Z')
def ease(u, kind):
    u = min(max(u, 0.), 1.)
    if kind == 'snap':                      # fast start, soft landing: strikes
        return 1 - (1 - u) ** 3
    if kind == 'hold':                      # stays, then jumps late: anticipation
        return u ** 3
    if kind == 'fall':                      # free fall: speeds up all the way down
        return u * u
    if kind == 'linear':
        return u
    return u * u * (3 - 2 * u)              # smooth
def perp(v, axis):
    v, a = Vector(v), Vector(axis).normalized(); w = v - a * v.dot(a)
    return w.normalized() if w.length > 1e-6 else a.orthogonal().normalized()


# ---------------------------------------------------------------------------- scene
S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version[0] == 4 else 'BLENDER_EEVEE'; S.render.resolution_x = WIDTH; S.render.resolution_y = WIDTH * 9 // 16; S.render.resolution_percentage = 100
S.render.fps = FPS; S.render.image_settings.file_format = 'PNG'
try: S.eevee.use_raytracing = not GREY; S.eevee.taa_render_samples = 16 if not GREY else 4
except Exception: pass
try: S.eevee.shadow_pool_size = '1024'                                         # room for every shadow at full HD and 4K (the default pool runs full in wide shots and Blender then prints "Shadow buffer full")
except Exception: pass


# ---------------------------------------------------------------------------- materials
def toon(name, light, shade, rim, sun=(-.66, -.52, .46), back=(.74, .50, .42), edge=.02):
    """Flat cartoon color: one light tone, one hard shadow, a thin bright rim on the far side. Ignores scene lights."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0]); g = N.new('ShaderNodeNewGeometry'); col = None
    for d, edge, c in ((sun, edge, None), (back, .80, rim)):
        dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L.new(g.outputs['Normal'], dot.inputs[0]); dot.inputs[1].default_value = Vector(d).normalized()
        cut = N.new('ShaderNodeMath'); cut.operation = 'GREATER_THAN'; cut.inputs[1].default_value = edge; L.new(dot.outputs['Value'], cut.inputs[0])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(cut.outputs[0], mix.inputs[0])
        if c is None: mix.inputs[6].default_value = lin(shade); mix.inputs[7].default_value = lin(light)
        else: L.new(col, mix.inputs[6]); mix.inputs[7].default_value = lin(c)
        col = mix.outputs[2]
    L.new(col, em.inputs[0]); return m
def darker(h, f=.45):
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(v * f) for v in c)
def clay(h, lo=.14, hi=.50):
    """grey clay tone for the --grey check: a dark color stays dark, a light one stays light, and the world never gets as bright as the people"""
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); v = int(255 * (lo + (hi - lo) * (.2126 * r + .7152 * g + .0722 * b) ** .6)); return '#%02x%02x%02x' % (v, v, v)
CEL = dict(deep=.012, light=.10, hot=1.6, hatch=95., rim=.78)                  # light bands, hatch lines per screen width, rim edge
def cel(name, light, shade, rim=None, deep=None, hot=None, hatch=True, windows=None, tint=.35, light_at=None, hatch_at=None):
    """Cartoon shading lit by the scene lamps (EEVEE): the light that arrives is cut into flat bands
    (deep shadow, shadow, light, hot spot), the bands take our colors, a little of the lamp color is mixed in,
    comic hatching lines sit in the shadows, and a bright rim runs along the lit edge. windows = (color, share) for buildings."""
    if GREY: return toon(name, clay(light), clay(shade), clay(shade))        # grey clay check: two flat grey tones with a fixed light, so shapes still read
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0])
    df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (1, 1, 1, 1); s2r = N.new('ShaderNodeShaderToRGB'); L.new(df.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; el = rp.color_ramp.elements
    la = light_at or CEL['light']; ha = hatch_at or la                       # where light starts, below which hatching starts
    stops = [(0, deep or darker(shade, .55)), (CEL['deep'], shade), (la, light), (CEL['hot'], hot or light)]
    mx = N.new('ShaderNodeMath'); mx.operation = 'DIVIDE'; L.new(bw.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 2.0   # ramp works on 0..1: luminance 0..2
    while len(el) < len(stops): el.new(.5)
    for e, (p_, c_) in zip(el, stops): e.position = min(p_ / 2.0, 1); e.color = lin(c_)
    L.new(mx.outputs[0], rp.inputs[0]); col = rp.outputs[0]
    if tint:                                                                  # a bit of the lamp color, so orange lamps feel orange
        cb = N.new('ShaderNodeCombineXYZ'); mxb = N.new('ShaderNodeMath'); mxb.operation = 'MAXIMUM'; mxb.inputs[1].default_value = .02; L.new(bw.outputs[0], mxb.inputs[0])
        for i in range(3): L.new(mxb.outputs[0], cb.inputs[i])
        dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; L.new(s2r.outputs['Color'], dv.inputs[0]); L.new(cb.outputs[0], dv.inputs[1])
        mn = N.new('ShaderNodeVectorMath'); mn.operation = 'MINIMUM'; L.new(dv.outputs[0], mn.inputs[0]); mn.inputs[1].default_value = (1.6, 1.6, 1.6)
        mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = tint; L.new(col, mu.inputs[6]); L.new(mn.outputs[0], mu.inputs[7]); col = mu.outputs[2]
    if hatch:                                                                 # diagonal comic lines in screen space, only where it is dark
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.7778, 1, 1); mp.inputs['Rotation'].default_value = (0, 0, math.radians(35)); L.new(tc.outputs['Window'], mp.inputs[0])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = CEL['hatch'] / 6.28; wv.inputs['Distortion'].default_value = 0; L.new(mp.outputs[0], wv.inputs['Vector'])
        ln = N.new('ShaderNodeMapRange'); ln.inputs['From Min'].default_value = .78; ln.inputs['From Max'].default_value = .86; L.new(wv.outputs['Fac'], ln.inputs[0])
        dk = N.new('ShaderNodeMapRange'); dk.inputs['From Min'].default_value = ha / 2.0; dk.inputs['From Max'].default_value = ha / 2.0 * .6; L.new(mx.outputs[0], dk.inputs[0])
        hm = N.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; L.new(ln.outputs[0], hm.inputs[0]); L.new(dk.outputs[0], hm.inputs[1])
        hx = N.new('ShaderNodeMix'); hx.data_type = 'RGBA'; L.new(hm.outputs[0], hx.inputs[0]); L.new(col, hx.inputs[6]); hx.inputs[7].default_value = lin(darker(shade, .35)); col = hx.outputs[2]
    if rim:                                                                   # bright rim on the lit silhouette
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; rc = N.new('ShaderNodeMath'); rc.operation = 'GREATER_THAN'; rc.inputs[1].default_value = CEL['rim']; L.new(lw.outputs['Facing'], rc.inputs[0])
        lt = N.new('ShaderNodeMath'); lt.operation = 'GREATER_THAN'; lt.inputs[1].default_value = la / 2.0; L.new(mx.outputs[0], lt.inputs[0])
        rm = N.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; L.new(rc.outputs[0], rm.inputs[0]); L.new(lt.outputs[0], rm.inputs[1])
        rx = N.new('ShaderNodeMix'); rx.data_type = 'RGBA'; L.new(rm.outputs[0], rx.inputs[0]); L.new(col, rx.inputs[6]); rx.inputs[7].default_value = lin(rim); col = rx.outputs[2]
    if windows:                                                               # lit windows on buildings: emission rectangles
        co = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 3.0; br.inputs['Row Height'].default_value = 3.2; br.inputs['Mortar Size'].default_value = .85; br.offset = 0; br.squash = 1; L.new(co.outputs['Object'], br.inputs['Vector'])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(br.outputs['Fac'], inv.inputs[1])
        sn = N.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = (3.0, 3.0, 3.2); L.new(co.outputs['Object'], sn.inputs[0]); wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(sn.outputs[0], wn.inputs['Vector'])
        on = N.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; on.inputs[1].default_value = 1 - windows[1]; L.new(wn.outputs['Value'], on.inputs[0]); mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(inv.outputs[0], mk.inputs[0]); L.new(on.outputs[0], mk.inputs[1])
        wx = N.new('ShaderNodeMix'); wx.data_type = 'RGBA'; L.new(mk.outputs[0], wx.inputs[0]); L.new(col, wx.inputs[6]); wx.inputs[7].default_value = lin(windows[0]); col = wx.outputs[2]
    L.new(col, em.inputs[0]); return m
def ink(o, thick=.03):
    """black outline around any mesh object (inverted hull)"""
    if GREY or INK.name in [m.name for m in o.data.materials if m]: return o
    o.data.materials.append(INK); md = o.modifiers.new('Ink', 'SOLIDIFY'); md.thickness = -thick; md.offset = -1; md.use_flip_normals = True; md.use_rim = False; md.material_offset = len(o.data.materials) - 1; return o
def flat(name, color):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = lin(color); L.new(em.outputs[0], out.inputs[0]); return m
INK = flat('Ink', '#14101f'); INK.use_backface_culling = True
try: INK.use_backface_culling_shadow = True
except Exception: pass

def pbr(name, base, rough=.6, noise=None, puddles=None, emit=None, haze='#c87090'):
    """Real-looking surface. noise = (scale, dark color): dirt and variation. puddles = (scale, cover 0..1): shiny wet spots."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(base); b.inputs['Roughness'].default_value = rough
    if GREY: b.inputs['Base Color'].default_value = lin('#9a9aa2'); return m
    co = N.new('ShaderNodeTexCoord')
    if noise:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = noise[0]; t.inputs['Detail'].default_value = 8; L.new(co.outputs['Object'], t.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin(noise[1]); r.color_ramp.elements[1].color = lin(base); L.new(t.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .25; L.new(t.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])
    if puddles:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = puddles[0]; t.inputs['Detail'].default_value = 3; L.new(co.outputs['Object'], t.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .5 - puddles[1] * .12; r.inputs['From Max'].default_value = .5 - puddles[1] * .12 + .03; r.inputs['To Min'].default_value = .03; r.inputs['To Max'].default_value = rough
        L.new(t.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Roughness'])
    if emit:   # windows: (scale, -, color, how many lit). A real emission shader mixed in, plus haze towards the sky with distance
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 3.0; br.inputs['Row Height'].default_value = 3.2; br.inputs['Mortar Size'].default_value = .85; br.offset = 0; br.squash = 1; L.new(co.outputs['Object'], br.inputs['Vector'])   # one window = 2.2 m wide, one floor = 3.2 m
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(br.outputs['Fac'], inv.inputs[1])
        sn = N.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = (3.0, 3.0, 3.2); L.new(co.outputs['Object'], sn.inputs[0]); wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(sn.outputs[0], wn.inputs['Vector'])
        on = N.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; on.inputs[1].default_value = 1 - emit[3]; L.new(wn.outputs['Value'], on.inputs[0]); mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(inv.outputs[0], mk.inputs[0]); L.new(on.outputs[0], mk.inputs[1])
        em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = lin(emit[2]); em.inputs[1].default_value = 1.8
        out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); ms = N.new('ShaderNodeMixShader'); L.new(mk.outputs[0], ms.inputs[0]); L.new(b.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
        cd_ = N.new('ShaderNodeCameraData'); hz = N.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 40; hz.inputs['From Max'].default_value = 260; hz.inputs['To Max'].default_value = .78; L.new(cd_.outputs['View Z Depth'], hz.inputs[0])
        hc = N.new('ShaderNodeEmission'); hc.inputs[0].default_value = lin(haze); hc.inputs[1].default_value = 1.0; m2 = N.new('ShaderNodeMixShader'); L.new(hz.outputs[0], m2.inputs[0]); L.new(ms.outputs[0], m2.inputs[1]); L.new(hc.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], out.inputs[0])
    return m


# ---------------------------------------------------------------------------- the world: rooftop at sunset
def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def box(name, center, size, mat, bevel=.03):
    x, y, z = [s / 2 for s in size]
    o = mesh(name, [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    o.location = center
    if bevel: m = o.modifiers.new('B', 'BEVEL'); m.width = bevel; m.segments = 2
    return o
WORLD = []
def build_world():
    w = P.get('world', {}); rnd = random.Random(w.get('seed', 4))
    concrete = pbr('Concrete', '#6e6a7a', .55, noise=(3.5, '#4b4652'), puddles=(.35, w.get('wet', .6)))
    wall = pbr('Wall', '#8a8590', .7, noise=(5, '#5a5560')); metal = pbr('Metal', '#9aa0a8', .35, noise=(9, '#6b707a')); dark = pbr('Dark', '#2a2830', .5)
    rs = w.get('roof_size', 40); WORLD.append(mesh('Roof', [(-rs, -rs, 0), (rs, -rs, 0), (rs, rs, 0), (-rs, rs, 0)], [(0, 1, 2, 3)], concrete))
    city = pbr('City', '#221d36', .45, noise=(1.2, '#141020'), emit=(1.2, .0, '#ffa850', .18))
    if rs < 30:                                       # a real building: walls with windows down to the street, so high shots show the height
        WORLD.append(box('Building', (0, 0, -20.03), (2 * rs, 2 * rs, 40), city, 0))
        WORLD.append(mesh('Street', [(-400, -400, -40), (400, -400, -40), (400, 400, -40), (-400, 400, -40)], [(0, 1, 2, 3)], pbr('Street', '#17151e', .6, noise=(2, '#0e0c14'))))
    for c, s in (((0, 7.6, .45), (15.5, .35, .9)), ((0, -7.6, .45), (15.5, .35, .9)), ((7.6, 0, .45), (.35, 15.5, .9)), ((-7.6, 0, .45), (.35, 15.5, .9))): WORLD.append(box('Parapet', c, s, wall))
    WORLD.append(box('Stairs', (4.6, 5.4, 1.3), (2.6, 2.2, 2.6), wall)); WORLD.append(box('Door', (4.0, 4.28, 1.0), (.9, .06, 2.0), dark, 0))
    for i, (x, y) in enumerate(((-4.4, 4.8), (-2.6, 5.0))): WORLD.append(box('AC', (x, y, .55), (1.4, 1.1, 1.1), metal))
    tank = bpy.ops.mesh.primitive_cylinder_add(radius=.9, depth=1.8, location=(-5.2, -4.2, 2.1)); o = bpy.context.object; o.data.materials.append(metal); WORLD.append(o)
    for dx, dy in ((-.6, -.6), (.6, -.6), (-.6, .6), (.6, .6)): WORLD.append(box('Leg', (-5.2 + dx, -4.2 + dy, .6), (.12, .12, 1.2), metal, 0))
    WORLD.append(box('Mast', (5.6, 6.8, 3.2), (.08, .08, 6.4), metal, 0))
    for i in range(230):                              # city: near blocks stay below the roof, far towers rise into the sunset
        a = rnd.uniform(0, math.tau); d = rnd.uniform(16, 190); x, y = d * math.cos(a), d * math.sin(a)
        h = rnd.uniform(-30, -3) if d < 55 else rnd.uniform(4, 10 + d * .22); b_ = rnd.uniform(6, 16)
        WORLD.append(box('Block', (x, y, (h - 40) / 2), (b_, b_ * rnd.uniform(.7, 1.3), h + 40), city, 0))
    wo = bpy.data.worlds.new('Sky'); S.world = wo; wo.use_nodes = True; N, L = wo.node_tree.nodes, wo.node_tree.links; bg = N['Background']
    sky = w.get('sky', '')
    if sky and os.path.exists(sky) and not GREY:
        tc = N.new('ShaderNodeTexCoord'); env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(sky); L.new(tc.outputs['Generated'], env.inputs['Vector'])
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])          # sunset: the photo gives the clouds, the colors come from a gradient
        def ramp(stops):
            r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
            while len(el) < len(stops): el.new(.5)
            for e, (p_, c_) in zip(el, stops): e.position = p_; e.color = lin(c_)
            L.new(sep.outputs[2], r.inputs[0]); return r.outputs[0]
        low = ramp([(.0, '#ff9446'), (.07, '#ff6a6a'), (.18, '#c0489a'), (.34, '#5a328e'), (.65, '#1c1450')]); high = ramp([(.0, '#ffd9a6'), (.07, '#ffb6a8'), (.18, '#ea94d4'), (.34, '#9e7cda'), (.65, '#4a3c96')])   # z of the view direction: 0 = horizon, 1 = straight up
        bw = N.new('ShaderNodeRGBToBW'); L.new(env.outputs[0], bw.inputs[0]); cl = N.new('ShaderNodeMapRange'); cl.inputs['From Min'].default_value = .35; cl.inputs['From Max'].default_value = .95; L.new(bw.outputs[0], cl.inputs[0])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(cl.outputs[0], mix.inputs[0]); L.new(low, mix.inputs[6]); L.new(high, mix.inputs[7]); L.new(mix.outputs[2], bg.inputs[0])
        bg.inputs[1].default_value = w.get('sky_strength', 1.35)
    else:
        bg.inputs[0].default_value = lin('#b8a6c8') if GREY else lin('#ff9d6b'); bg.inputs[1].default_value = .9
    sd = Vector(w.get('sun_dir', (-.2, 1., .1))).normalized()
    if not GREY: disk = bpy.ops.mesh.primitive_uv_sphere_add(radius=14, location=tuple(sd * 400)); o = bpy.context.object; o.data.materials.append(flat('SunDisk', '#fff4dc')); o.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = 6; o.visible_shadow = False; WORLD.append(o)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 2.4 if not GREY else 2.0; sun.color = lin('#ffa88a')[:3]; sun.angle = math.radians(2)
    so = bpy.data.objects.new('Sun', sun); S.collection.objects.link(so); so.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    try: S.view_settings.view_transform = 'AgX' if not GREY else 'Standard'; S.view_settings.look = 'AgX - Punchy' if not GREY else 'None'
    except Exception: pass


# ---------------------------------------------------------------------------- fighters
BONE = dict(spine=.50, neck=.13, head=.235, sh=.20, upper=.31, fore=.28, hipw=.10, thigh=.46, shin=.46)
BASE = dict(x=0., y=0., z=1.0, yaw=0., lean=0., side=0., twist=0., nod=0., air=0,
            l_fwd=10., l_out=12., l_roll=0., l_bend=15., r_fwd=10., r_out=12., r_roll=0., r_bend=15.,
            lh_fwd=0., lh_out=4., l_knee=6., l_foot=0., rh_fwd=0., rh_out=4., r_knee=6., r_foot=0.)
POSES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.json')))
HERE = os.path.dirname(os.path.abspath(__file__))

def joints(p):
    """Angles -> joint positions (world). The fighter looks along +x when yaw = 0."""
    R0 = Rz(p['yaw']); Rc = R0 @ Rz(p['twist']) @ Ry(p['lean']) @ Rx(p['side']); Rh = R0 @ Rz(p['twist'] * .3)
    hips = Vector((p['x'], p['y'], p['z'])); chest = hips + Rc @ Vector((0, 0, BONE['spine'])); head = chest + Rc @ Ry(p['nod']) @ Vector((0, 0, BONE['neck'] + BONE['head']))
    J = dict(hips=hips, chest=chest, head=head, fwd=Rc @ Vector((1, 0, 0)), up=Rc @ Vector((0, 0, 1)))
    for s, sg in (('l', 1), ('r', -1)):
        Ra = Rc @ Ry(-p[s + '_fwd']) @ Rx(sg * p[s + '_out']) @ Rz(p[s + '_roll'])
        sh = chest + Rc @ Vector((0, sg * BONE['sh'], -.04)); el = sh + Ra @ Vector((0, 0, -BONE['upper'])); Rf = Ra @ Ry(-p[s + '_bend']); ha = el + Rf @ Vector((0, 0, -BONE['fore']))
        Rl = Rh @ Ry(-p[s + 'h_fwd']) @ Rx(sg * p[s + 'h_out']); hip = hips + Rh @ Vector((0, sg * BONE['hipw'], -.02)); kn = hip + Rl @ Vector((0, 0, -BONE['thigh'])); Rs = Rl @ Ry(p[s + '_knee'])
        an = kn + Rs @ Vector((0, 0, -BONE['shin'])); toe = Rs @ Ry(-90 + p[s + '_foot']) @ Vector((0, 0, -1))
        J.update({'shoulder_' + s: sh, 'elbow_' + s: el, 'hand_' + s: ha, 'handup_' + s: Rf @ Vector((1, 0, 0)), 'hip_' + s: hip, 'knee_' + s: kn, 'ankle_' + s: an, 'toe_' + s: toe})
    if not p.get('air'):                                    # stand on the roof: lowest ankle 7 cm above the floor
        dz = .07 - min(J['ankle_l'].z, J['ankle_r'].z)
        for k, v in J.items():
            if k not in ('fwd', 'up') and not k.startswith(('handup', 'toe')): J[k] = v + Vector((0, 0, dz))
    return J


class Capsule:
    """One body part: a capsule between two points. Same mesh every frame, only the points move."""
    N_, K_ = 22, 7
    def __init__(s, mat, ink=.014):
        s.o = mesh('Part', [(0, 0, 0)] * ((2 * s.K_ + 2) * s.N_), s.faces(), mat); s.o.data.polygons.foreach_set('use_smooth', [True] * len(s.o.data.polygons))
        if ink: s.o.data.materials.append(INK); m = s.o.modifiers.new('Ink', 'SOLIDIFY'); m.thickness = -ink; m.offset = -1; m.use_flip_normals = True; m.use_rim = False; m.material_offset = 1
    def faces(s): return [(i * s.N_ + j, i * s.N_ + (j + 1) % s.N_, (i + 1) * s.N_ + (j + 1) % s.N_, (i + 1) * s.N_ + j) for i in range(2 * s.K_ + 1) for j in range(s.N_)]
    def set(s, a, ra, b, rb):
        a, b = Vector(a), Vector(b); d = b - a; L = max(d.length, 1e-5); q = d.to_track_quat('Z', 'Y').to_matrix(); co = []
        for i in range(s.K_ + 1): w = -math.pi / 2 + math.pi / 2 * i / s.K_; co += [a + q @ Vector((ra * math.cos(w) * math.cos(t), ra * math.cos(w) * math.sin(t), ra * math.sin(w))) for t in (math.tau * j / s.N_ for j in range(s.N_))]
        for i in range(s.K_ + 1): w = math.pi / 2 * i / s.K_; co += [a + q @ Vector((rb * math.cos(w) * math.cos(t), rb * math.cos(w) * math.sin(t), L + rb * math.sin(w))) for t in (math.tau * j / s.N_ for j in range(s.N_))]
        s.o.data.vertices.foreach_set('co', [c for v in co for c in v]); s.o.data.update()


class Flat:
    """A flat shape drawn on the head (eye, brow, mouth): fixed number of points."""
    def __init__(s, n, mat): s.n = n; s.o = mesh('Face', [(0, 0, 0)] * n, [tuple(range(n))], mat); s.o.visible_shadow = False
    def set(s, pts): s.o.data.vertices.foreach_set('co', [c for v in pts for c in v]); s.o.data.update()


class Crystal:
    """A pointed ice crystal: tip, a ring of four points, back tip."""
    def __init__(s, mat):
        s.o = mesh('Crystal', [(0, 0, 0)] * 6, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], mat)
        if not GREY: s.o.data.materials.append(INK); m = s.o.modifiers.new('Ink', 'SOLIDIFY'); m.thickness = -.006; m.offset = -1; m.use_flip_normals = True; m.use_rim = False; m.material_offset = 1
    def set(s, base, d, length, width):
        d = Vector(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); m_ = base + d * length * .35
        pts = [base + d * length, m_ + u * width, m_ + v * width, m_ - u * width, m_ - v * width, base - d * length * .08]
        s.o.data.vertices.foreach_set('co', [c for p in pts for c in p]); s.o.data.update()


# Short spiky hair in the head's own frame: each row is one capsule, from (forward, to his right, up, radius) to (forward, right, up, radius), in metres
# from the head joint. Two hidden masses fill the skull, slim pointed locks make every visible edge. Forehead, brows, eyes and ears stay free.
HAIR = ((-.02, 0, .08, .21, -.02, 0, .082, .21), (-.07, 0, .05, .18, -.07, 0, .052, .18),                                 # top of the skull, back of the head
        (.1, -.115, .19, .055, .185, -.125, .115, .012), (.13, -.06, .21, .06, .215, -.075, .135, .012), (.14, 0, .215, .06, .228, -.01, .12, .012),
        (.13, .06, .21, .06, .218, .055, .14, .012), (.1, .115, .19, .055, .19, .12, .118, .012),                         # fringe: five points, they end above the brows
        (.088, -.121, .166, .055, .069, -.226, .037, .012), (.088, .121, .166, .055, .069, .226, .037, .012),             # temples: a point in front of each ear
        (.063, -.141, .16, .06, -.093, -.21, .112, .03), (.063, .141, .16, .06, -.093, .21, .112, .03),                   # combed back over the ears
        (-.135, -.15, .05, .065, -.133, -.176, -.089, .012), (-.135, .15, .05, .065, -.134, .171, -.097, .012),           # behind the ears
        (-.167, -.113, -.007, .055, -.165, -.133, -.108, .012), (-.167, .113, -.007, .055, -.177, .102, -.123, .012),     # nape: five points of different length
        (-.193, -.059, -.007, .055, -.184, -.071, -.133, .012), (-.193, .059, -.007, .055, -.205, .047, -.112, .012), (-.202, 0, -.007, .055, -.192, .01, -.14, .012),
        (.023, 0, .216, .075, .175, -.025, .243, .014), (.033, -.019, .213, .075, .151, -.102, .232, .014), (.033, .018, .213, .075, .147, .085, .242, .014),   # top, swept forward
        (0, -.074, .202, .075, -.038, -.215, .183, .014), (0, .074, .202, .075, -.03, .21, .191, .014),                   # sides
        (-.106, 0, .184, .075, -.266, 0, .107, .014), (-.078, .045, .194, .075, -.203, .142, .143, .014), (-.078, -.045, .194, .075, -.197, -.143, .152, .014))   # back of the crown
class Fighter:
    def __init__(s, look):
        g = lambda k, d: look.get(k, d)
        if GREY: skin = cloth = pants = ('#f0edf5', '#aba5b8', '#ffffff')              # grey clay check: the hero is the lightest thing in the picture
        else: skin, cloth, pants = g('skin', ['#f2c7a3', '#b97c6a', '#ffe3c0']), g('top', ['#e8473f', '#9c2350', '#ffb39a']), g('pants', ['#2b2d42', '#15162a', '#6c6f9a'])
        tl = dict(sun=tuple(look.get('light', (-.66, -.52, .46))), edge=look.get('shade_edge', .02))          # where the cartoon light comes from, how much stays in shadow
        if look.get('shading') == 'cel' and not GREY: T = lambda n_, a, b, c: cel(n_, a, b, c, hatch=look.get('hatch', True), light_at=(look.get('skin_light_at') if n_ == 'Skin' else None), hatch_at=(look.get('skin_hatch_at') if n_ == 'Skin' else None))        # lit by the scene lamps, comic hatching in the shadows
        else: T = lambda n_, a, b, c: toon(n_, a, b, c, **tl)
        s.M = dict(skin=T('Skin', *skin), top=T('Top', *cloth), pants=T('Pants', *pants), wrap=T('Wrap', '#f4efe6', '#b8aec8', '#ffffff'), belt=T('Belt', *look.get('belt', ['#3a3448', '#1e1a2a', '#8a84a8'])), face=flat('FaceInk', '#14101f'))
        s.parts = {}; s.geo = {}; s.face = {}; s.brows = look.get('brows', .12); s.look = look; s.crystals = []; s.ice = 0.
        if look.get('top_style') == 'gi': s.M['under'] = toon('Under', *look.get('under', ['#2a2f4a', '#161a2c', '#6c7aa8'])); s.M['lapel'] = toon('Lapel', *look.get('lapel', ['#2b62d8', '#1b2c86', '#9cc4ff']))
        if look.get('power') == 'ice': s.M['ice'] = toon('Ice', '#cdf6ff', '#5fb4ff', '#ffffff')
        if look.get('face') == 'visor': s.M['visor'] = flat('Visor', look.get('visor', '#ff3b30')); s.M['visor'].node_tree.nodes['Emission'].inputs[1].default_value = 4
        if look.get('eyes') == 'anime': s.M['eyew'] = flat('EyeWhite', '#fbf8f2'); s.M['iris'] = flat('Iris', look.get('iris', '#3f8f86')); s.M['shine'] = flat('Shine', '#ffffff')
        if look.get('hair'): s.M['hair'] = T('Hair', *(skin if GREY else look['hair']))
    def part(s, key, a, ra, b, rb, m, ink=.014):
        if key not in s.parts: s.parts[key] = Capsule(s.M[m], ink)
        s.parts[key].set(a, ra, b, rb); s.geo[key] = (Vector(a), ra, Vector(b), rb)
    def fist(s, k, F, d, up, side):
        d = Vector(d).normalized(); n = perp(up, d); q = d.cross(n).normalized() * side; F = Vector(F)
        s.part(k + 'palm', F - d * .05, .060, F + d * .028, .068, 'skin'); s.part(k + 'wrap', F - d * .085, .052, F - d * .045, .056, 'wrap', .010)
        for i in range(4):
            o = q * (-.050 + .034 * i); kn = F + d * .052 + o + n * .012; r = .024 - .002 * abs(i - 1.5)
            s.part(k + f'f{i}a', kn, r, kn + d * .026 - n * .030, r * .95, 'skin', .010); s.part(k + f'f{i}b', kn + d * .026 - n * .030, r * .95, kn - d * .004 - n * .058, r * .9, 'skin', .010)
        t = F + q * .060 - n * .010; s.part(k + 'thumb', t - d * .02, .026, t + d * .040 - n * .034 - q * .030, .022, 'skin', .010)
    def foot(s, k, U, z, up):
        z = Vector(z).normalized(); h = perp(up, z); q = z.cross(h).normalized(); U = Vector(U)
        s.part(k + 'foot', U - z * .035 - h * .035, .050, U + z * .105 - h * .050, .045, 'skin')
        s.part(k + 'toes', U + z * .128 - h * .056 - q * .036, .025, U + z * .128 - h * .056 + q * .030, .023, 'skin', .010); s.part(k + 'bigtoe', U + z * .118 - h * .052 + q * .040, .027, U + z * .155 - h * .055 + q * .042, .026, 'skin', .010)
    def straps(s, ch, up, fw, quer):
        """Tank top straps: traced onto the body surface so they lie flat on chest, shoulder and back, and run into the shirt."""
        keys = [k for k in ('torso', 'shoulders', 'traps', 'neck', 'ldelt', 'rdelt') if k in s.geo]
        def sdf(p):
            best, kb = 9., None
            for k in keys:
                a, ra, b, rb = s.geo[k]; d = b - a; t_ = max(0., min(1., (p - a).dot(d) / max(d.length_squared, 1e-9)))
                v = (p - (a + d * t_)).length - (ra + (rb - ra) * t_)
                if v < best: best, kb = v, k
            return best, kb
        W, R = s.look.get('strap_at', .13), s.look.get('strap_r', .026)
        for q in (-1, 1):
            c0 = ch + up * .02 + quer * q * W; P_, R_ = [], []
            for i in range(15):
                a_ = -80 + 295 * i / 14; th = math.radians(a_); dr = fw * math.cos(th) + up * math.sin(th); p = c0 + dr * .5; k = None
                for _ in range(200):
                    v, k = sdf(p)
                    if v < .0008: break
                    p = p - dr * max(v, .0015)
                r_ = R * (1 + .9 * max(min(1, max(0, (20 - a_) / 100)), min(1, max(0, (a_ - 160) / 55))))   # the strap widens where it runs into the shirt
                P_.append(p - dr * r_ * (.8 if k == 'torso' else .45)); R_.append(r_)   # on skin a flat band, on the shirt it sinks in and becomes the shirt
            for i in range(14): s.part(f'strap{q}{i}', P_[i], R_[i], P_[i + 1], R_[i + 1], 'top', .006)
    def pose(s, J):
        hp, ch, hd, up, fw = J['hips'], J['chest'], J['head'], J['up'], J['fwd']; quer = (J['shoulder_l'] - J['shoulder_r']).normalized()
        s.part('pelvis', hp - quer * .06, .138, hp + quer * .06, .138, 'pants'); tk_ = s.look.get('top_style') == 'tank'; s.part('torso', hp + up * .06, .150, ch - up * (.12 if tk_ else .02), .20 if tk_ else .215, 'top')          # tank top: lower edge, so the neckline is a clean U
        for q in (-1, 1):
            if s.look.get('top_style') == 'tank': continue                     # tank top: a smooth front, the neckline stays a clean U
            c = ch - up * .03 + fw * .085 + quer * q * .085; s.part(f'pec{q}', c, .105, c + quer * q * .02 - up * .03, .098, 'top', .012)
        tank = s.look.get('top_style') == 'tank'
        s.part('shoulders', J['shoulder_l'] * .78 + ch * .22, .165 if tank else .150, J['shoulder_r'] * .78 + ch * .22, .165 if tank else .150, 'skin' if tank else 'top'); b = hp + up * .075
        if not s.look.get('no_belt'): s.part('belt', b - quer * .07, .150, b + quer * .07, .150, 'belt', .010)
        neck = ch + (hd - ch) * .5; s.part('neck', ch + up * .02, .105, neck, .098, 'skin'); s.part('traps', ch + up * .07 - quer * .10, .07, ch + up * .07 + quer * .10, .07, 'skin')
        for sd, sg in (('l', -1), ('r', 1)):
            S_, E, F = J['shoulder_' + sd], J['elbow_' + sd], J['hand_' + sd]; o, u = E - S_, F - E
            am = 'top' if s.look.get('sleeves') == 'long' else 'skin'                 # long sleeves for soldiers
            s.part(sd + 'delt', S_, .118, S_ + o * .10, .110, am); s.part(sd + 'upper', S_ + o * .14, .092, S_ + o * .90, .074, am)
            m_ = S_ + o * .42 + perp(u, o) * .045; s.part(sd + 'bicep', m_, .098, m_ + o * .24, .086, am); t_ = S_ + o * .40 - perp(u, o) * .040; s.part(sd + 'tricep', t_, .084, t_ + o * .30, .074, am, .010)
            s.part(sd + 'fore1', E + u * .02, .094, E + u * .50, .082, am); s.part(sd + 'fore2', E + u * .50, .074, E + u * .80, .058, am); s.fist(sd + 'h', F, u, J['handup_' + sd], sg)
            H, K, An = J['hip_' + sd], J['knee_' + sd], J['ankle_' + sd]
            wd = 1.13 if s.look.get('pants_style') == 'loose' else 1.
            s.part(sd + 'thigh', H, .134 * wd, H.lerp(K, .88), .118 * wd, 'pants'); s.part(sd + 'shin', K, .118 * wd, K.lerp(An, .74), .124 * wd, 'pants')
            if not s.look.get('no_belt'): s.part(sd + 'cuff', K.lerp(An, .72), .086, K.lerp(An, .80), .084, 'belt', .012)
            s.part(sd + 'ankle', K.lerp(An, .82), .060, An, .056, 'skin'); s.foot(sd + 'f', An, J['toe_' + sd], K - An)
        if tank: s.straps(ch, up, fw, quer)                                     # tank top: two flat straps that lie on the skin
        if s.look.get('top_style') == 'gi':                               # martial arts top: wide body, short wide sleeves, dark undershirt in the V, belt with tails
            s.part('gi_body', hp + up * .10, .175, ch - up * .01, .245, 'top')
            vb = ch - up * .07 + fw * .236; s.part('gi_v', ch + up * .10 + fw * .175, .080, vb, .020, 'under', .006)                  # dark undershirt in the V
            for q in (-1, 1):
                cp = ch + up * .11 + fw * .16 + quer * q * .075; s.part(f'vside{q}', cp, .040, vb, .018, 'under', .006)
                s.part(f'lapel{q}', cp + quer * q * .03 + fw * .01, .030, vb + fw * .01 - up * .03, .026, 'lapel', .008)
            for sd in ('l', 'r'):
                S_, E, F = J['shoulder_' + sd], J['elbow_' + sd], J['hand_' + sd]; s.part(sd + 'sleeve', S_, .140, S_ + (E - S_) * .60, .158, 'top')   # short sleeves, flared
                s.part(sd + 'band', E + (F - E) * .66, .074, E + (F - E) * .84, .068, 'belt', .010)                                       # wristbands
            b0 = hp + up * .085; ring = [b0 + quer * math.cos(a) * .200 + fw * math.sin(a) * .185 for a in (i / 12 * math.tau for i in range(12))]
            for i in range(12): s.part(f'beltring{i}', ring[i], .036, ring[(i + 1) % 12], .036, 'belt', .008)                         # the belt is a band, not a ball
            kn = b0 + fw * .19; s.part('knot', kn - quer * .03, .040, kn + quer * .03, .040, 'belt', .008)
            for q in (-1, 1): s.part(f'tail{q}', kn + quer * q * .02, .030, kn - up * .24 + fw * .04 + quer * q * .06, .026, 'belt', .008)
        if s.look.get('power') == 'ice' and s.ice > .02:                    # ice crystals grow on the ice arm
            sd = s.look.get('ice_arm', 'r'); E, F = J['elbow_' + sd], J['hand_' + sd]; d = (F - E).normalized(); rng = random.Random(9)
            for i in range(14):
                u_ = rng.uniform(.15, 1.15); a_ = rng.uniform(0, math.tau); base = E + (F - E) * min(u_, 1.) + d * max(0, u_ - 1) * .3; o = perp(Vector((math.cos(a_), math.sin(a_), rng.uniform(-.5, .5))), d)
                L_ = s.ice * rng.uniform(.10, .26) * (1.3 if u_ > .95 else 1); dirc = (o * .8 + d * rng.uniform(.2, .9)).normalized()
                if len(s.crystals) <= i: s.crystals.append(Crystal(s.M['ice']))
                s.crystals[i].set(base + o * .06, dirc, L_, L_ * .28)
        s.part('head', hd, .232, hd + Vector((0, 0, .03)), .232, 'skin', .018)
        b = Vector((fw.x, fw.y, 0)).normalized() if abs(fw.z) < .95 else fw; re = b.cross(Vector((0, 0, 1))).normalized(); ho = re.cross(b).normalized()
        for q in (-1, 1): e = hd + re * q * .228 + ho * .005 - b * .02; s.part(f'ear{q}', e + ho * .035, .036, e - ho * .040, .030, 'skin', .010)
        def on(u, v, r=.250): return hd + Vector((0, 0, .012)) + (b * math.cos(u) * math.cos(v) + re * math.sin(u) * math.cos(v) + ho * math.sin(v)) * r
        if s.look.get('hat') == 'helmet': s.part('helmet', hd + ho * .075 - b * .045, .248, hd + ho * .095 - b * .06, .246, 'belt', .016)
        if 'hair' in s.M:
            for i, (x0, y0, z0, r0, x1, y1, z1, r1) in enumerate(HAIR): s.part(f'hair{i}', hd + b * x0 + re * y0 + ho * z0, r0, hd + b * x1 + re * y1 + ho * z1, r1, 'hair', .016 if r1 > .1 else .010)
        if s.look.get('face') == 'visor':                                    # robot: one glowing band instead of a face
            s.flat('visor', [on(u, v, .2505) for u, v in [(-.62 + 1.24 * i / 10, .02 + .07 * math.sin(math.pi * i / 10) * .3) for i in range(11)] + [(.62 - 1.24 * i / 10, .13 - .02 * math.sin(math.pi * i / 10)) for i in range(11)]], 'visor'); return
        for q in (-1, 1):
            if s.look.get('eyes') == 'anime':                                 # drawn eyes: white almond, colored iris, pupil, shine, heavy upper lid
                cx, cy = q * .34, .025; lk = s.look.get('eye_look', (0., 0.)); ix, iy = cx + lk[0] * .04, cy - .008 + lk[1] * .025
                alm = [(cx + .150 * math.cos(t), cy + (.092 if t < math.pi else .064) * math.sin(t)) for t in (math.tau * i / 24 for i in range(24))]
                s.flat(f'eyew{q}', [on(u, v, .2505) for u, v in alm], 'eyew')
                s.flat(f'iris{q}', [on(ix + .072 * math.cos(t), iy + .078 * math.sin(t), .2515) for t in (math.tau * i / 20 for i in range(20))], 'iris')
                s.flat(f'pupil{q}', [on(ix + .033 * math.cos(t), iy + .038 * math.sin(t), .2525) for t in (math.tau * i / 14 for i in range(14))])
                s.flat(f'shine{q}', [on(ix + .027 * q + .018 * math.cos(t), iy + .036 + .020 * math.sin(t), .2535) for t in (math.tau * i / 10 for i in range(10))], 'shine')
                top = [(cx + .154 * math.cos(t), cy + .092 * math.sin(t)) for t in (math.pi * i / 11 for i in range(12))]      # lid follows the top edge, a bit thicker outside
                lid = [(u, v + .004) for u, v in top] + [(u, v + .032 + .018 * max(0, (u - cx) * q / .154)) for u, v in reversed(top)]
                s.flat(f'lid{q}', [on(u, v, .2545) for u, v in lid])
                s.flat(f'brow{q}', [on(q * .34 + x, .20 + y - s.brows * 3.2 * x * -q) for x, y in ((-.15, -.020), (-.04, -.028), (.15, -.014), (.15, .012), (-.04, .032), (-.15, .022))]); continue
            s.flat(f'eye{q}', [on(q * .33 + .080 * math.cos(t), .03 + .110 * math.sin(t)) for t in (math.tau * i / 16 for i in range(16))])
            if s.look.get('eyes') != 'anime': s.flat(f'brow{q}', [on(q * .33 + x, .22 + y - s.brows * 4.5 * x * -q) for x, y in ((-.16, -.034), (.16, -.034), (.16, .034), (-.16, .034))])   # brows > 0: angry, inner ends low
        s.flat('mouth', [on(x, -.31 + y) for x, y in ((-.15, -.016), (.15, -.024), (.15, .014), (-.15, .022))])
    def flat(s, k, pts, m='face'):
        if k not in s.face: s.face[k] = Flat(len(pts), s.M[m])
        s.face[k].set(pts)
    def objects(s): return [p.o for p in s.parts.values()] + [f.o for f in s.face.values()] + [c.o for c in s.crystals]


# ---------------------------------------------------------------------------- the plan over time
def remap(film_t):
    """film seconds -> scene seconds (slow motion and freezes come from P['time'])"""
    T = P.get('time') or [[0, 0], [1, 1]]
    for (f0, s0), (f1, s1) in zip(T, T[1:]):
        if film_t <= f1: return s0 + (s1 - s0) * (film_t - f0) / max(f1 - f0, 1e-6)
    (f0, s0), (f1, s1) = T[-2], T[-1]; return s1 + (film_t - f1) * (s1 - s0) / max(f1 - f0, 1e-6)
def pose_at(keys, t):
    """keys: [{t, pose, ease, ...overrides}] -> angles at time t"""
    def full(k):
        d = dict(BASE); d.update(POSES.get(k.get('pose', 'guard'), {})); d.update({a: v for a, v in k.items() if a in BASE}); return d
    ks = sorted(keys, key=lambda k: k['t'])
    if t <= ks[0]['t']: return full(ks[0]), ks[0].get('power', 0)
    for k0, k1 in zip(ks, ks[1:]):
        if t <= k1['t']:
            u = ease((t - k0['t']) / max(k1['t'] - k0['t'], 1e-6), k1.get('ease', 'smooth')); a, b = full(k0), full(k1)
            p = {n: (a[n] + (b[n] - a[n]) * u) if n != 'air' else (a[n] or b[n]) for n in BASE}
            if 'jump' in k1: p['z'] += 4 * k1['jump'] * u * (1 - u)          # arc between two keys
            if k0.get('run'): p = run_cycle(p, t * k0['run'])
            return p, k0.get('power', 0) + (k1.get('power', 0) - k0.get('power', 0)) * u
    return full(ks[-1]), ks[-1].get('power', 0)
def run_cycle(p, ph):
    """running legs and arms on top of a pose, ph = strides"""
    w = ph * math.tau; s_ = math.sin(w); c_ = math.cos(w); p = dict(p)
    p['lh_fwd'] += 42 * s_; p['rh_fwd'] -= 42 * s_; p['l_knee'] += 20 + 55 * max(0., -c_); p['r_knee'] += 20 + 55 * max(0., c_)
    p['l_fwd'] -= 40 * s_; p['r_fwd'] += 40 * s_; p['l_bend'] = max(p['l_bend'], 80); p['r_bend'] = max(p['r_bend'], 80); p['z'] += .06 * abs(c_)
    return p
# ---------------------------------------------------------------------------- motion clips (real recorded moves, see clip2json.py)
CLIPS = {}
def clip(name):
    if name not in CLIPS: CLIPS[name] = json.load(open(os.path.join(HERE, '..', 'motions', name + '.json')))
    return CLIPS[name]
def ground_speed(c):
    """how fast the clip's feet push the floor back (m/s): travel at this speed and nothing slides"""
    if 'gs' not in c:
        fr = c['frames']; lo = min(min(f['foot_l'][2], f['foot_r'][2]) for f in fr) + .02; v = [(a['foot_' + s_][0] - b['foot_' + s_][0]) * c['fps'] for s_ in 'lr' for a, b in zip(fr, fr[1:]) if a['foot_' + s_][2] < lo and b['foot_' + s_][2] < lo]
        c['gs'] = max(sum(v) / len(v), .1) if v else 1.
    return c['gs']
def clip_frame(c, ct, loop=False, mirror=False):
    n = len(c['frames']); x = ct * c['fps']; x = x % (n - 1) if loop else min(max(x, 0.), n - 1.); i = int(x); u = x - i; j = min(i + 1, n - 1)
    A, B = c['frames'][i], c['frames'][j]; F = {b: Vector(A[b]).lerp(Vector(B[b]), u) for b in A}
    if mirror: F = {(b[:-2] + ('_r' if b.endswith('_l') else '_l') if b[-2:] in ('_l', '_r') else b): Vector((v.x, -v.y, v.z)) for b, v in F.items()}
    return F
def clip_joints(F):
    """clip bone positions -> fighter joints, with the fighter's own bone lengths (directions come from the clip)"""
    hips = F['pelvis']; up = (F['neck_01'] - hips).normalized(); side = F['upperarm_l'] - F['upperarm_r']; side = (side - up * side.dot(up)).normalized(); fwd = side.cross(up).normalized()
    chest = hips + up * BONE['spine']; hdir = (F['head_leaf'] - F['neck_01']).normalized() if 'head_leaf' in F else up; head = chest + hdir * (BONE['neck'] + BONE['head'])
    J = dict(hips=hips, chest=chest, head=head, fwd=fwd, up=up)
    for s, sg in (('l', 1), ('r', -1)):
        sh = chest + side * sg * BONE['sh'] - up * .04; el = sh + (F['lowerarm_' + s] - F['upperarm_' + s]).normalized() * BONE['upper']
        fa = (F['hand_' + s] - F['lowerarm_' + s]).normalized(); ha = el + fa * BONE['fore']; hu = perp(fwd, fa)
        if all(b + s in F for b in ('index_01_', 'pinky_01_', 'middle_01_')):
            pn = (F['index_01_' + s] - F['pinky_01_' + s]).cross(F['middle_01_' + s] - F['hand_' + s]) * sg
            if pn.length > 1e-6: hu = perp(pn, fa)
        hp = hips + side * sg * BONE['hipw'] - up * .02; kn = hp + (F['calf_' + s] - F['thigh_' + s]).normalized() * BONE['thigh']; an = kn + (F['foot_' + s] - F['calf_' + s]).normalized() * BONE['shin']
        J.update({'shoulder_' + s: sh, 'elbow_' + s: el, 'hand_' + s: ha, 'handup_' + s: hu, 'hip_' + s: hp, 'knee_' + s: kn, 'ankle_' + s: an, 'toe_' + s: (F['ball_' + s] - F['foot_' + s]).normalized()})
    dz = min(F['foot_l'].z, F['foot_r'].z) - min(J['ankle_l'].z, J['ankle_r'].z)          # keep the feet where the clip has them
    return {k_: (v + Vector((0, 0, dz)) if k_ not in ('fwd', 'up') and not k_.startswith(('handup', 'toe')) else v) for k_, v in J.items()}
VEC = lambda k_: k_ in ('fwd', 'up') or k_.startswith(('handup', 'toe'))
def joints_at(keys, t):
    """joints at time t: pose keys are blended as before, a key with "clip" plays a recorded move until the next key.
    clip keys: clip (name in motions/), x, y, yaw, ground (floor height), speed, from (seconds into the clip), loop, mirror, travel (move from this key's x/y/yaw to the next key's), blend (seconds to blend into the next key)"""
    ks = sorted(keys, key=lambda k_: k_['t']); i = max([j for j, k_ in enumerate(ks) if k_['t'] <= t] or [0])
    def seg(i, t):
        k0 = ks[i]; k1 = ks[i + 1] if i + 1 < len(ks) else None
        if 'clip' not in k0:
            sub = ks[:i + 1] + ([dict(k0, t=k1['t'], ease=k1.get('ease', 'smooth'), **{a: k1[a] for a in ('x', 'y', 'yaw') if a in k1})] if k1 and 'clip' in k1 else ([k1] if k1 else []))
            p, pw = pose_at(sub, t); return joints(p), pw
        c = clip(k0['clip']); sp = k0.get('speed', 1.)
        if sp == 'match' and k1: sp = math.hypot(k1.get('x', 0) - k0.get('x', 0), k1.get('y', 0) - k0.get('y', 0)) / max(k1['t'] - k0['t'], 1e-6) / ground_speed(c)   # feet never slide
        elif sp == 'match': sp = 1.
        J = clip_joints(clip_frame(c, (t - k0['t']) * sp + k0.get('from', 0.), k0.get('loop', False), k0.get('mirror', False)))
        x, y, yaw, gz = k0.get('x', 0.), k0.get('y', 0.), k0.get('yaw', 0.), k0.get('ground', 0.)
        if k1 and k0.get('travel'):
            u = ease((t - k0['t']) / max(k1['t'] - k0['t'], 1e-6), k1.get('ease', 'linear')); x, y, yaw, gz = (a + (k1.get(n_, a) - a) * u for a, n_ in ((x, 'x'), (y, 'y'), (yaw, 'yaw'), (gz, 'ground')))   # ground moves too: jumps down, falls
        R = Rz(yaw); base = Vector((x, y, gz))
        J = {k_: (R @ v if VEC(k_) else R @ v + base) for k_, v in J.items()}
        pw = k0.get('power', 0) + ((k1.get('power', k0.get('power', 0)) - k0.get('power', 0)) * (t - k0['t']) / max(k1['t'] - k0['t'], 1e-6) if k1 else 0)
        return J, pw
    J, pw = seg(i, t)
    if i + 1 < len(ks) and ('clip' in ks[i] or 'clip' in ks[i + 1]):                    # soft change between a clip and the next key
        bl = ks[i].get('blend', .12); w = (t - (ks[i + 1]['t'] - bl)) / bl
        if w > 0:
            w = w * w * (3 - 2 * w); J1, _ = seg(i + 1, ks[i + 1]['t'])
            J = {k_: (v.lerp(J1[k_], w).normalized() if VEC(k_) else v.lerp(J1[k_], w)) for k_, v in J.items()}
    return J, pw
def cam_at(t):
    ks = sorted(P['camera'], key=lambda k: k['t'])
    def cr(p0, p1, p2, p3, u): return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    if t <= ks[0]['t']: k = ks[0]; return Vector(k['pos']), Vector(k['look']), k.get('lens', 28), k.get('roll', 0)
    for i in range(len(ks) - 1):
        if t <= ks[i + 1]['t']:
            g = lambda j: ks[min(max(j, 0), len(ks) - 1)]; u = ease((t - ks[i]['t']) / max(ks[i + 1]['t'] - ks[i]['t'], 1e-6), ks[i + 1].get('ease', 'smooth'))
            pos = cr(*[Vector(g(j)['pos']) for j in (i - 1, i, i + 1, i + 2)], u); look = cr(*[Vector(g(j)['look']) for j in (i - 1, i, i + 1, i + 2)], u)
            return pos, look, g(i)['lens'] + (g(i + 1)['lens'] - g(i)['lens']) * u, g(i).get('roll', 0) + (g(i + 1).get('roll', 0) - g(i).get('roll', 0)) * u
    k = ks[-1]; return Vector(k['pos']), Vector(k['look']), k.get('lens', 28), k.get('roll', 0)


