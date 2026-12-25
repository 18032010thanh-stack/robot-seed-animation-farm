"""fight-kit post: puts world and fighters together and adds weather, aura, impacts, sparks, the fireball and film light.
Needs Python 3 with numpy and Pillow.
  python3 post.py PLAN.json IN_DIR OUT_DIR [--part 0/6]
IN_DIR is what port.py wrote (w*.png, f*.png, d*.json). OUT_DIR gets one finished image per frame.
Faces are kept free: effects never cover a head.
"""
import sys, os, json, glob, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter

plan, src, dst = sys.argv[1:4]; P = json.load(open(plan)); os.makedirs(dst, exist_ok=True)
part = sys.argv[sys.argv.index('--part') + 1] if '--part' in sys.argv else '0/1'; K, N = (int(x) for x in part.split('/')); FPS = P.get('fps', 30)
T = P.get('time') or [[0, 0], [1, 1]]

def film_of(scene_t):
    """first film second at which the scene reaches scene_t (so a freeze shows its flash only once)"""
    for (f0, s0), (f1, s1) in zip(T, T[1:]):
        if s0 <= scene_t <= s1 and s1 > s0: return f0 + (f1 - f0) * (scene_t - s0) / (s1 - s0)
        if s0 == s1 == scene_t: return f0
    return scene_t
HIT_FILM = {h['t']: film_of(h['t']) for h in P.get('hits', [])}

def aura_grow(st):
    """the aura swells while the ground sinks, the shock wave lets the energy out and it shrinks back"""
    a = P.get('props', {}).get('aura')
    if not a: return 1.
    u = min(1., max(0., (st - a['t_sink']) / max(.1, a['t_shock'] - a['t_sink'])))
    return 1 + .6 * u * u if st < a['t_shock'] else 1 + .6 * math.exp(-(st - a['t_shock']) / .35)

def blur(a, r): return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def layer(W, H): return Image.new('L', (W, H), 0)
def over(x, m, color): m = m[..., None] if m.ndim == 2 else m; return x * (1 - m) + m * np.array(color, np.float32)
def screen_add(x, glow): return 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(glow, 0, .95))

def flame(d, x, y, length, width, angle, wobble):
    t = np.linspace(0, 1, 30); r = width * np.sin(np.pi * t) ** .8 * (1 - t) ** .35; a = math.radians(angle); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    pts = [(x + ux * length * ti + px * ri * (1 + .25 * math.sin(ti * 9 + wobble)), y + uy * length * ti + py * ri) for ti, ri in zip(t, r)]
    pts += [(x + ux * length * ti - px * ri, y + uy * length * ti - py * ri) for ti, ri in zip(t[::-1], r[::-1])]; d.polygon(pts, fill=255)

def bolt(dw, dc, g, x, y, length, angle, k, depth=0):
    pts = [(x, y)]; n = int(5 + length / (20 * k))
    for _ in range(n): angle += g.normal(0, 28); x += math.cos(math.radians(angle)) * length / n; y += math.sin(math.radians(angle)) * length / n; pts.append((x, y))
    dw.line(pts, fill=255, width=max(2, int((6 - 2 * depth) * k))); dc.line(pts, fill=255, width=max(1, int((2.5 - depth) * k)))
    if depth < 2:
        for p in pts[2::3]:
            if g.random() < .45: bolt(dw, dc, g, p[0], p[1], length * .45, angle + g.choice([-55, 55]), k, depth + 1)

def snowfall(D, W, H):
    """Project a repeatable field of flakes. Scene time also controls drift in slow motion."""
    lane = P['aisle']
    half = lane['y'] - 1.22  # inside faces of the container stacks
    rng = np.random.default_rng(P['world'].get('seed', 7) + 71)
    n = int(D['snow'] * (lane['x1'] - lane['x0']) * 2 * half * 18)
    # Each flake falls 12 m, rests on the pavement for six seconds, then recycles.
    u, v, start, rate, turn, size, light = rng.random((7, n))
    speed = .32 + .38 * rate
    cycle = 12 / speed + 6
    t = D['scene']
    landing = (start * cycle - t + 6) % cycle - 6
    moving = t + np.minimum(landing, 0)
    phase = turn * math.tau + moving * (1.2 + rate)
    x = lane['x0'] + u * (lane['x1'] - lane['x0']) + .22 * np.sin(phase)
    y = (v * 2 - 1) * (half - .45) + .27 * np.sin(.72 * moving) + .16 * np.cos(phase)
    z = .006 + np.maximum(landing, 0) * speed
    cam = np.asarray(D['snow_camera'])
    offset = np.column_stack((x, y, z)) - cam[:3, 3]
    right, up, back = np.einsum('ij,jk->ki', offset, cam[:3, :3])
    depth = -back
    scale = W * D['snow_focal'] / np.maximum(.3, depth)
    sx, sy = W / 2 + right * scale, H / 2 - up * scale
    visible = ((depth > .35) & (depth < 14) & (sx > -16) & (sx < W+16) & (sy > -16) & (sy < H+16))
    crater = P.get('props', {}).get('aura')
    if crater and t >= crater['t_sink']:
        # Flakes are painted on top of the picture. A flake in the air in front of a plate is fine, but a flake that RESTS on the ground
        # must not show through: none inside the crater, none behind the plates that stand up around its rim.
        R = crater['radius']; rise = min(1., (t - crater['t_sink']) / max(.05, crater.get('sink', .8)))
        ox, oy = cam[0, 3] - crater['at'][0], cam[1, 3] - crater['at'][1]; dx, dy = x - cam[0, 3], y - cam[1, 3]
        qa = dx * dx + dy * dy + 1e-9; qb = 2 * (ox * dx + oy * dy); qc = ox * ox + oy * oy - (1.25 * R) ** 2
        disc = qb * qb - 4 * qa * qc; root = np.sqrt(np.maximum(disc, 0))
        hidden = np.hypot(x - crater['at'][0], y - crater['at'][1]) < 1.5 * R
        for s_ in ((-qb - root) / (2 * qa), (-qb + root) / (2 * qa)):          # where the line from the camera to the flake crosses the ring of plates, and how high it is there
            hidden |= (disc > 0) & (s_ > 0) & (s_ < 1) & (cam[2, 3] + (z - cam[2, 3]) * s_ < 1.3 * rise)
        visible &= (z > .3) | ~hidden

    # Supersample for subpixel motion. Nearby flakes are softer and larger.
    masks = [layer(W * 2, H * 2) for _ in range(2)]
    pens = [ImageDraw.Draw(m) for m in masks]
    for i in np.flatnonzero(visible):
        a = (.62 + .38 * light[i]) * min(1., (14-depth[i])/7, (depth[i]-.35)/.8, (landing[i]+6)/2)
        r = min(.009 * W, (.008 + .015 * size[i]) * scale[i])
        h = r * (.76 + .24 * turn[i])
        if landing[i] <= 0:
            h = r * min(.8, max(.13, cam[2, 3]/depth[i]))
            a *= .68
        pens[int(r > .0035 * W)].ellipse((2*(sx[i]-r), 2*(sy[i]-h), 2*(sx[i]+r), 2*(sy[i]+h)), fill=int(255*a))
    fine, soft = [np.asarray(m.resize((W,H), Image.Resampling.LANCZOS), np.float32)/255 for m in masks]
    return np.maximum(fine, blur(soft, .00165 * W))

def finish(name):
    w = Image.open(os.path.join(src, 'w' + name + '.png')).convert('RGB'); f = Image.open(os.path.join(src, 'f' + name + '.png')).convert('RGBA'); D = json.load(open(os.path.join(src, 'd' + name + '.json')))
    W, H = w.size; k = W / 1920; g = np.random.default_rng(int(D['film'] * 1000) + 7); x = np.asarray(w, np.float32) / 255; fa = np.asarray(f, np.float32) / 255
    px = lambda p: (p[0] * W, p[1] * H)
    heads = [px(F['joints']['head']) for F in D['fighters'].values() if F['joints']['head'][2] > 0]
    yy, xx = np.mgrid[0:H, 0:W]; free = np.ones((H, W), np.float32)
    for hx, hy in heads: free = np.minimum(free, np.clip((np.hypot(xx - hx, yy - hy) / W - .05 * (1 if True else 0)) / .015, 0, 1))
    fire_back = [layer(W, H) for _ in range(3)]; fire_front = [layer(W, H) for _ in range(3)]; bw_, bc_ = layer(W, H), layer(W, H); dw, dc = ImageDraw.Draw(bw_), ImageDraw.Draw(bc_)
    AUR = np.zeros((H, W), np.float32); FEET = []
    for n, F in D['fighters'].items():
        J = {a: px(b) for a, b in F['joints'].items()}; p = F['power']
        if F['kind'] == 'aura':                                                  # aura: a flickering flame outline around the whole body, rising
            if p < .02 or F['joints']['head'][2] <= 0: continue
            S_ = max(20., math.dist(J['head'], J['hips'])); m = layer(W, H); d = ImageDraw.Draw(m); gr = aura_grow(D['scene'])
            for a_, b_ in (('hips', 'chest'), ('chest', 'head'), ('shoulder_l', 'elbow_l'), ('elbow_l', 'hand_l'), ('shoulder_r', 'elbow_r'), ('elbow_r', 'hand_r'), ('hip_l', 'knee_l'), ('knee_l', 'ankle_l'), ('hip_r', 'knee_r'), ('knee_r', 'ankle_r'), ('shoulder_l', 'shoulder_r')):
                d.line([J[a_], J[b_]], fill=255, width=int(S_ * .62 * gr))
            hx, hy = J['head']; d.ellipse((hx - S_ * .5 * gr, hy - S_ * .5 * gr, hx + S_ * .5 * gr, hy + S_ * .5 * gr), fill=255)
            for i in range(int(70 * p * gr)):                                         # flames licking upwards
                a_, b_ = [('hips', 'chest'), ('chest', 'head'), ('elbow_l', 'hand_l'), ('elbow_r', 'hand_r'), ('knee_l', 'ankle_l'), ('knee_r', 'ankle_r')][i % 6]; u = g.uniform(0, 1)
                X = J[a_][0] + (J[b_][0] - J[a_][0]) * u + g.normal(0, S_ * .18); Y = J[a_][1] + (J[b_][1] - J[a_][1]) * u; L_ = S_ * g.uniform(.5, 1.6) * p * gr; w_ = S_ * g.uniform(.12, .26) * gr
                d.polygon([(X - w_, Y), (X + w_, Y), (X + g.normal(0, w_), Y - L_)], fill=255)
            AUR = np.maximum(AUR, blur(np.asarray(m, np.float32) / 255, S_ * .08) * p)
            FEET.append((((J['ankle_l'][0] + J['ankle_r'][0]) / 2, (J['ankle_l'][1] + J['ankle_r'][1]) / 2), S_ * gr, p))
            continue
        if p < .25: continue
        hands = [J['hand_l'], J['hand_r']]; arms = [(J['elbow_l'], J['hand_l']), (J['elbow_r'], J['hand_r'])]
        body = arms + [(J['shoulder_l'], J['elbow_l']), (J['shoulder_r'], J['elbow_r']), (J['hips'], J['chest'])] if p > .85 else []
        if F['kind'] == 'ice':                                                 # frost: cold glow and sparkles around the ice hand
            hx, hy = J['hand_r']; ex, ey = J['elbow_r']
            for i in range(int(12 * p)):
                u = g.uniform(0, 1.2); X, Y = ex + (hx - ex) * u + g.normal(0, 14 * k), ey + (hy - ey) * u + g.normal(0, 14 * k); r_ = g.uniform(2, 6) * k * p
                dw.line([(X - r_ * 2, Y), (X + r_ * 2, Y)], fill=255, width=max(1, int(2 * k))); dw.line([(X, Y - r_ * 2), (X, Y + r_ * 2)], fill=255, width=max(1, int(2 * k)))
            continue
        if F['kind'] == 'fire':
            for (hx, hy) in hands:
                for i in range(int(10 + 14 * p)):
                    a = g.uniform(235, 305); L = g.uniform(30, 90) * k * (.6 + p); wd = g.uniform(9, 18) * k * (.6 + p); X, Y = hx + g.normal(0, 7 * k), hy + g.normal(0, 6 * k)
                    for j, s in enumerate((1, .62, .32)): flame(ImageDraw.Draw(fire_front[j]), X, Y, L * s, wd * s, a, g.uniform(0, 6))
            for (a0, a1) in body:
                for i in range(int(16 * p)):
                    t = g.uniform(0, 1); X, Y = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t; L = g.uniform(50, 150) * k * p; wd = g.uniform(14, 28) * k * p
                    for j, s in enumerate((1, .62, .32)): flame(ImageDraw.Draw(fire_back[j]), X + g.normal(0, 10 * k), Y + g.normal(0, 8 * k), L * s, wd * s, g.uniform(240, 300), g.uniform(0, 6))
        else:
            for (hx, hy) in hands:
                for i in range(int(4 + 8 * p)): bolt(dw, dc, g, hx, hy, g.uniform(60, 170) * k * (.5 + p), g.uniform(0, 360), k)
            for (a0, a1) in arms + body:
                for i in range(int(2 + 4 * p)): t = g.uniform(.1, .9); bolt(dw, dc, g, a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t, g.uniform(40, 100) * k * p, g.uniform(0, 360), k, 1)
    B = [blur(np.asarray(q, np.float32) / 255, 1.6 * k) * free for q in fire_back]; Fr = [blur(np.asarray(q, np.float32) / 255, 1.6 * k) * free for q in fire_front]
    LB = np.asarray(bw_, np.float32) / 255 * free; LC = np.asarray(bc_, np.float32) / 255 * free; FIRE = ([.95, .25, .08], [1., .58, .12], [1., .93, .55])
    for m, c in zip(B, FIRE): x = over(x, m, c)                              # body fire behind the fighters
    if AUR.max() > 0:                                                            # aura behind the fighters: soft glow plus a hard bright core
        ac = np.array([int(D.get('aura_color', '#9ff0ff')[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
        x = screen_add(x, blur(AUR, 70 * k)[..., None] * ac * .55); x = screen_add(x, blur(AUR, 25 * k)[..., None] * ac * 1.2); x = over(x, np.clip((AUR - .45) * 2.5, 0, 1) * .85, ac * .6 + .4)
        for (fx, fy), R_, p_ in FEET:                                            # light pool on the ground and sparks of energy rising around him
            R_ = min(R_, .13 * W); x = screen_add(x, np.exp(-(((xx - fx) / (R_ * 2.4)) ** 2 + ((yy - fy) / (R_ * .55)) ** 2) * 2)[..., None] * ac * .4 * p_)
            rg = np.random.default_rng(5); n_ = int(70 * p_); x0 = fx + rg.normal(0, R_ * .8, n_); ph = rg.uniform(0, 1, n_); sp_ = rg.uniform(.6, 1.4, n_); m = layer(W, H); d = ImageDraw.Draw(m)
            for i in range(n_):
                u = (ph[i] + D['scene'] * .8 * sp_[i]) % 1; Y = fy - u * R_ * 3.4; L_ = R_ * .1 * (1 - u)
                d.line([(x0[i], Y), (x0[i], Y + L_)], fill=int(255 * (1 - u)), width=max(2, int(3 * k)))
            x = screen_add(x, (blur(np.asarray(m, np.float32) / 255, 1.2 * k) * free)[..., None] * (ac * .5 + .5) * 1.3 * p_)
    al = fa[..., 3:4]; x = x * (1 - al) + fa[..., :3] * al                     # fighters
    for m, c in zip(Fr, FIRE): x = over(x, m, c)                             # hand fire in front
    glow = blur(B[0] + Fr[0], 16 * k)[..., None] * np.array([1., .45, .12]) * 1.3 + blur(LB, 12 * k)[..., None] * np.array([.35, .75, 1.]) * 1.6; x = screen_add(x, glow)
    x = over(x, LB, [.45, .82, 1.]); x = over(x, LC, [.95, 1., 1.])
    for mz in D.get('muzzles', []):                                              # muzzle flash: a hot star at the gun
        if mz['at'][2] <= 0: continue
        mx, my = px(mz['at']); m = layer(W, H); d = ImageDraw.Draw(m); R = (.018 + g.uniform(0, .01)) * W * (1 - mz['age'] / .07)
        for i in range(7): a_ = g.uniform(0, math.tau); d.line([(mx, my), (mx + math.cos(a_) * R * g.uniform(.6, 1.4), my + math.sin(a_) * R * g.uniform(.6, 1.4))], fill=255, width=max(2, int(4 * k)))
        d.ellipse((mx - R * .35, my - R * .35, mx + R * .35, my + R * .35), fill=255); mm = np.asarray(m, np.float32) / 255
        x = screen_add(x, blur(mm, 6 * k)[..., None] * np.array([1., .7, .3]) * 1.5); x = over(x, blur(mm, 1 * k), [1., .95, .75])
    if D.get('snow'):
        x = over(x, snowfall(D, W, H) * free * (1 - fa[..., 3]), [.96, .985, 1.])
    elif D.get('rain'):                                                           # rain: drops fall with scene time, streak length follows the speed (slow motion = hanging drops)
        sp = min(D.get('speed', 1.), 1.5); rg = np.random.default_rng(11); n = int(1100 * D['rain'] * W * H / (1920 * 1080)); m = layer(W, H); d = ImageDraw.Draw(m)
        x0 = rg.uniform(-.1, 1.1, n); y0 = rg.uniform(0, 1.2, n); z = rg.uniform(0, 1, n); st = D['scene']
        for i in range(n):
            yy_ = ((y0[i] + st * (1.6 + 2.2 * z[i])) % 1.2 - .1) * H; xx_ = (x0[i] + (yy_ / H) * .08) * W; L_ = (.003 + .07 * sp * (.4 + z[i])) * H
            d.line([(xx_, yy_), (xx_ - L_ * .08, yy_ - L_)], fill=int(90 + 120 * z[i]), width=max(1, int((1 + 1.5 * z[i]) * k)))
        x = screen_add(x, blur(np.asarray(m, np.float32) / 255, .6 * k)[..., None] * np.array([.55, .62, .75]) * .55)
    bwframe = 0
    for h in D['hits']:
        hx, hy = px(h['at']); age_film = D['film'] - (h['t'] if name.startswith('still') else HIT_FILM[h['t']]); s = h['strength']
        if age_film < -.001: continue
        r = np.hypot(xx - hx, yy - hy) / W; fade = max(0., 1 - age_film / (.25 + .2 * s))
        if fade > 0: x = screen_add(x, ((np.exp(-(r / (.018 + .014 * s)) ** 2) + .35 * np.exp(-r / (.04 + .03 * s))) * (free if s < 3 else 1))[..., None] * fade * np.array([1., .92, .85]))
        if age_film < .12 * s:                                                  # sparks
            m = layer(W, H); d = ImageDraw.Draw(m)
            for i in range(10 * s):
                a = g.uniform(0, math.tau); l0, l1 = (g.uniform(.02, .05) + age_film * .4) * W, (g.uniform(.08, .16) * s ** .5 + age_film * .6) * W
                d.line([(hx + math.cos(a) * l0, hy + math.sin(a) * l0), (hx + math.cos(a) * l1, hy + math.sin(a) * l1)], fill=255, width=max(1, int(3 * k)))
            col = [1., .8, .45] if h['kind'] == 'fire' else [.7, .92, 1.] if h['kind'] == 'lightning' else [1., 1., .9]
            x = over(x, np.asarray(m, np.float32) / 255 * np.minimum(free, 1) * min(1, 2 - age_film / (.06 * s)), col)
        if h['kind'] == 'fire' and s >= 4 and age_film < 1.6:                    # explosion: a fireball that swells and burns out
            m = layer(W, H); d = ImageDraw.Draw(m); R0 = (.09 + .21 * min(age_film, .6) ** .55) * W; gb = np.random.default_rng(int(h['t'] * 100))
            for i in range(26): a_ = gb.uniform(0, math.tau); rr = R0 * gb.uniform(.3, .75); ox, oy = math.cos(a_) * R0 * gb.uniform(0, .7), math.sin(a_) * R0 * gb.uniform(0, .55) - R0 * .25 * min(age_film, 1); d.ellipse((hx + ox - rr, hy + oy - rr, hx + ox + rr, hy + oy + rr), fill=255)
            mm = blur(np.asarray(m, np.float32) / 255, 1.2 * k); fade_ = max(0., 1 - age_film / 1.6); hard = lambda q: np.clip((q - .5) * 8, 0, 1)        # cartoon fire: hard-edged layers
            for sc_, col_ in ((1., [.86, .22, .08]), (.72, [1., .55, .1]), (.42, [1., .93, .55])):
                mi = layer(W, H); di = ImageDraw.Draw(mi)
                for i in range(18): a_ = gb.uniform(0, math.tau); rr = R0 * sc_ * gb.uniform(.35, .7); ox, oy = math.cos(a_) * R0 * sc_ * gb.uniform(0, .55), math.sin(a_) * R0 * sc_ * gb.uniform(0, .45) - R0 * .25 * min(age_film, 1); di.ellipse((hx + ox - rr, hy + oy - rr, hx + ox + rr, hy + oy + rr), fill=255)
                ql = hard(blur(np.asarray(mi, np.float32) / 255, 2 * k)) * fade_ * (1 - (sc_ < .5) * min(1, age_film * 1.4))
                if sc_ == 1.: x = over(x, np.clip(blur(ql, 1.5 * k) * 1.6 - ql, 0, 1), [.08, .05, .07])               # ink edge around the fire
                x = over(x, ql, col_)
            x = screen_add(x, blur(mm, 40 * k)[..., None] * fade_ * np.array([1., .5, .15]) * .8)
        if s >= 2 and age_film < .6:                                            # shock ring
            m = layer(W, H); d = ImageDraw.Draw(m); R = (.04 + age_film * .9 * s ** .5) * W; ry = R * (.35 if h['kind'] in ('floor', 'aura') else .8)
            d.ellipse((hx - R, hy - ry, hx + R, hy + ry), outline=255, width=max(2, int(5 * k * (1 - age_film / .6)))); x = screen_add(x, blur(np.asarray(m, np.float32) / 255, 2 * k)[..., None] * (1 - age_film / .6) * np.array([1., .95, .9]))
        if h['kind'] == 'aura' and age_film < 1.1:
            ac_ = np.array([int(P.get('aura_color', '#9ff0ff')[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
            if 2 / FPS <= age_film < 5 / FPS: x = screen_add(x, np.ones((H, W, 1), np.float32) * .55 * (1 - (age_film - 2 / FPS) / (3 / FPS)) * (ac_ * .3 + .7))
            Rd = (.06 + 1.1 * age_film ** .55) * W; dome = np.exp(-(((xx - hx) / Rd) ** 2 + ((yy - hy) / (Rd * .45)) ** 2) * 2.2) * max(0., 1 - age_film / .55) ** 1.5
            x = screen_add(x, (dome * (.2 + .8 * free))[..., None] * (ac_ * .5 + .5) * .95)
            for j, d0 in enumerate((0., .07, .15)):
                v = age_film - d0
                if not 0 <= v < .9: continue
                R = (.05 + 1.5 * v ** .6) * W; ry = R * .34; m = layer(W, H); d = ImageDraw.Draw(m); d.ellipse((hx - R, hy - ry, hx + R, hy + ry), outline=255, width=max(2, int((22 - 6 * j) * k * (1 - v / .9))))
                x = screen_add(x, blur(np.asarray(m, np.float32) / 255, (3 + 6 * v) * k)[..., None] * (1 - v / .9) * (ac_ * .4 + .6) * 1.1)
        if s >= 3 and 0 <= age_film < 1.9 / FPS: bwframe = 1 + int(age_film * FPS >= 1)
    clash = [h for h in P.get('hits', []) if h['kind'] == 'both' and h['strength'] == 3] if 'hand' not in P else []
    for h in clash:                                                              # energy ball while they push
        t = D['scene']; nxt = min([q['t'] for q in P['hits'] if q['t'] > h['t']] or [h['t'] + 2])
        if h['t'] < t < nxt:
            Fs = list(D['fighters'].values()); hx, hy = px([(Fs[0]['joints']['hand_r'][0] + Fs[1]['joints']['hand_r'][0]) / 2, (Fs[0]['joints']['hand_r'][1] + Fs[1]['joints']['hand_r'][1]) / 2]); u = (t - h['t']) / (nxt - h['t'])   # between the two fists
            r = np.hypot(xx - hx, yy - hy) / W; R = .03 + .05 * u + .006 * math.sin(t * 40)
            ball = np.exp(-(r / R) ** 2)[..., None]; side = np.clip((xx - hx) / (W * R * 2) + .5, 0, 1)[..., None]
            x = screen_add(x, ball * (side * np.array([.45, .8, 1.]) + (1 - side) * np.array([1., .55, .2])) * 1.4 + ball ** 3 * .8)
    for pf in D.get('puffs', []):                                                # steam and dust: soft white clouds
        if pf['at'][2] <= 0: continue
        cx, cy = px(pf['at']); R = pf['r'] * W; m = layer(W, H); d = ImageDraw.Draw(m)
        for i in range(7): a = g.uniform(0, math.tau); rr = R * g.uniform(.35, .75); ox, oy = math.cos(a) * R * .55, math.sin(a) * R * .4; d.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), fill=255)
        q_ = np.clip((blur(np.asarray(m, np.float32) / 255, R * .06) - .5) * 6, 0, 1); c_ = np.array(pf.get('c', [.93, .94, .97]), np.float32)      # cartoon cloud: hard edge, darker rim
        x = over(x, np.clip(blur(q_, 1.5 * k) * 1.5 - q_, 0, 1) * pf['a'] * .8, c_ * .45); x = over(x, q_ * pf['a'] * (.45 + .55 * blur(free, 18 * k)), c_)
    hi = blur(np.clip(x.mean(2) - .72, 0, 1), 30 * k); x = screen_add(x, hi[..., None] * np.array([1., .8, .6]) * 1.6)   # film glow
    v = 1 - .5 * ((xx - W / 2) ** 2 / W ** 2 + (yy - H / 2) ** 2 / H ** 2)[..., None]; x = np.clip(x * v, 0, 1)
    x = np.clip(x + g.normal(0, .012, (H, W, 1)), 0, 1)
    if bwframe:                                                                  # impact frame: fighters as black shapes on white, the second one inverted
        sil = blur(np.clip(fa[..., 3] * 2 - .5, 0, 1), 1 * k); world = blur(np.asarray(w.convert('L'), np.float32) / 255, 10 * k) > .5
        b = np.where(sil > .5, 0., np.where(world, .0, 1.)); hx, hy = px(next(h['at'] for h in D['hits'] if h['strength'] >= 3)); r = np.hypot(xx - hx, yy - hy) / W
        b = np.maximum(b * (sil <= .5), (r < .06).astype(np.float32) * (sil <= .5)); x = np.repeat((b if bwframe == 1 else 1 - b)[..., None], 3, 2)
    Image.fromarray((x * 255).astype(np.uint8)).save(os.path.join(dst, name + '.png'))

names = sorted(os.path.basename(p)[1:-5] for p in glob.glob(os.path.join(src, 'd*.json')))
for i, n in enumerate(names):
    if i % N == K and not os.path.exists(os.path.join(dst, n + '.png')): finish(n)
