"""Write the same rainy night fight in the port or the forest.
  python3 scripts/port_plan.py examples/port_night.json
  python3 scripts/port_plan.py examples/forest_night.json --place forest
Change the story here (who moves when and where, shots, hits, camera, slow motion), run it, then render with port.py.
All times are scene seconds. The `time` list at the end turns them into film seconds (slow motion, hit stops).
Contact times come from the recorded clips: a punch lands 0.333 s after the clip starts, a kick 0.458 s, a throw 0.333 s."""
import argparse, json, math, random
R = lambda v: [round(x, 3) for x in v]
def ang(dx, dy): return round(math.degrees(math.atan2(dy, dx)), 1)
NIGHT_SKIN = ['#c08566', '#6a4048', '#ff9a72']
LIGHT = dict(light=[.35, -.55, .75], shade_edge=-.72)                          # soft cartoon light from above: faces stay lit
hero_look = dict(**LIGHT, shading='cel', skin_light_at=.02, skin_hatch_at=.005,          # face: soft, little shadow
                  top_style='tank', no_belt=True, pants_style='loose', eyes='anime', brows=.06, skin=['#e0a07c', '#94584c', '#ffd6aa'], top=['#f4f2f8', '#9c96bc', '#ffffff'], pants=['#30303c', '#15151c', '#7a7a92'])
soldier = dict(kind='soldier', shading='cel', gun=True)
robot = dict(kind='robot', shading='cel', face='visor')
def c(t, clip, x, y, yaw, **o): d = dict(t=t, clip=clip, x=round(x, 3), y=round(y, 3), yaw=yaw); d.update(o); return d

# ---------------------------------------------------------------- the hero
HX, HY = -1.6, .9                                                                       # where he stands for the second wave, the boss and the aura
H = [c(0, 'walk-relaxed', -14.0, 0, 0, loop=True, travel=True, speed='match'),
     c(1.2, 'dodge-back', -12.5, 0, 0, speed=1.15),                                   # head under the crane hook at 1.45
     c(2.05, 'walk-relaxed', -12.5, 0, 0, loop=True, travel=True, speed='match'),
     c(3.0, 'punch-cross', -11.2, 0, 0),                                                # fist out at 3.333
     c(3.85, 'kick-roundhouse', -11.2, 0, -62),                                         # foot out at 4.308
     c(5.1, 'walk-relaxed', -11.2, 0, -10, loop=True, travel=True, speed='match'),
     c(5.8, 'dodge-right', -10.1, .05, 0),                                              # leans away from a bullet in slow motion
     c(6.6, 'walk-relaxed', -10.0, .05, 0, loop=True, travel=True, speed='match'),
     c(7.55, 'melee-hook', -5.1, 2.95, 72),                                             # hits the door at 7.84
     c(8.05, 'sword-block', -5.0, 2.9, 0, speed=.8),                                    # holds the door as a shield
     c(9.0, 'knife-throw', -5.0, 2.9, -8),                                              # lets go at 9.333
     c(10.1, 'walk', -5.0, 2.9, -25, loop=True, travel=True, speed='match'),
     c(11.5, 'punch-jab', HX, HY, -24),                                                 # left jab out at 11.792 (second wave)
     c(12.1, 'kick-front', HX, HY, -67),                                                # left foot out at 12.558
     c(12.75, 'kick-spin', HX, HY, 177),                                                # spinning kick, left foot out at 13.375
     c(14.0, 'fighting-idle', HX, HY, 0, loop=True),                                    # the boss lands in front of him
     c(16.05, 'dodge-back', HX, HY, 0, speed=1.0),                                      # leans back, the boss's fists hit the ground at 16.44
     c(16.9, 'power-burst', HX, HY, -10, **{'from': 1.55}), c(21.0, 'power-burst', HX, HY, -10, **{'from': 4.1})]          # power stance: aura, crater, shock wave
# ---------------------------------------------------------------- two robots run in and get hit
RA = [c(0, 'fighting-idle', 6, 1.4, 180, loop=True), c(2.0, 'run-anime', 6, 1.4, 180, loop=True, travel=True, speed='match'),
      c(3.25, 'fighting-idle', -10.05, .1, 180), c(3.333, 'hit-knockback', -10.05, .1, 180, travel=True), c(3.85, 'death-b', -6.3, -3.55, 150, ground=0, **{'from': 1.1}), c(13.5, 'death-b', -6.3, -3.55, 150, **{'from': 1.1})]
RB = [c(0, 'fighting-idle', 6, -1.6, 180, loop=True), c(2.6, 'run-anime', 6, -1.6, 180, loop=True, travel=True, speed='match'),
      c(4.1, 'fighting-idle', -10.65, -1.05, 118), c(4.308, 'hit-knockback', -10.65, -1.05, 118, travel=True), c(4.7, 'death-b', -9.9, -3.6, 100, **{'from': 1.1}), c(13.5, 'death-b', -9.9, -3.6, 100, **{'from': 1.1})]
for k in RB:
    if 'from_' in k: k.pop('from_'); k['from'] = 1.0
# ---------------------------------------------------------------- second wave: three soldiers rush out of a side alley, he takes them down while walking
W2 = {}
def wave(n, start, t0, t_arr, pos, yaw_run, yaw_hit, t_hit, fly_to):
    return [c(0, 'rifle-idle', *start, yaw_run, loop=True), c(t0, 'rifle-run', *start, yaw_run, loop=True, travel=True, speed='match'),
            c(t_arr, 'rifle-idle', *pos, yaw_hit, loop=True), c(t_hit, 'hit-knockback', *pos, yaw_hit, travel=True),
            c(t_hit + .42, 'death-b', *fly_to, yaw_hit, **{'from': 1.1}), c(21.0, 'death-b', *fly_to, yaw_hit, **{'from': 1.1})]
W2['s1'] = wave('s1', (3.2, -9.5), 10.2, 11.62, (HX + 1.05, HY), 112, 180, 11.792, (3.4, .5))
W2['s2'] = wave('s2', (5.0, -10.5), 10.7, 12.4, (HX, HY - 1.13), 105, 90, 12.558, (-1.9, -3.7))
W2['s3'] = wave('s3', (6.2, -11.0), 11.45, 13.2, (HX - 1.0, HY + 1.0), 125, -45, 13.375, (-5.3, 3.9))
# ---------------------------------------------------------------- the boss: a huge robot drops from the sky, smashes the ground, the shock wave throws him away
BOSS = [c(0, 'fighting-idle', 60, 40, 180, loop=True, ground=-40, blend=.01), c(13.55, 'jump-air', 2.4, 1.0, 180, ground=18, travel=True),
        c(14.3, 'ninjajump-land', 2.4, 1.0, 180, ease='fall', ground=0),          # ground=0 and ease='fall' on the landing key: he visibly falls, faster and faster
         c(15.4, 'two-handed-overhead-slam', 2.4, 1.0, 180, travel=True),
        c(16.6, 'fighting-idle', .9, 1.0, 180, loop=True), c(18.1, 'hit-knockback', .9, 1.0, 180, travel=True),
        c(18.65, 'death-b', 8.6, .6, 160, **{'from': 1.1}), c(21.0, 'death-b', 8.6, .6, 160, **{'from': 1.1})]
# ---------------------------------------------------------------- three gunmen at the truck
GUN = {'g1': (11.2, -2.2), 'g2': (11.8, .6), 'g3': (12.6, 2.6)}; EXP_T = 9.88
G = {}
for n, (x, y) in GUN.items():
    yaw = ang(-12 - x, 0 - y)
    off_ = .37 * list(GUN).index(n)
    G[n] = [c(0, 'rifle-idle', x, y, yaw, loop=True, **{'from': off_}), c(5.0, 'rifle-fire', x, y, yaw, loop=True, **{'from': off_}), c(EXP_T, 'hit-knockback', x, y, yaw, travel=True),
            c(EXP_T + .4, 'death-b', x + 1.6, y * 1.25, yaw + 15, **{'from': 1.1}), c(13.5, 'death-b', x + 1.6, y * 1.25, yaw + 15, **{'from': 1.1})]
# ---------------------------------------------------------------- shots: miss him while he walks, hit the door while he blocks
rng = random.Random(4); shots = []; hits = []
def hero_at(t):
    if t < 6.6: return (-10.05, .05)
    if t < 7.55: u = (t - 6.6) / .95; return (-10.0 + 4.9 * u, .05 + 2.9 * u)
    return (-5.0, 2.9)
for n in GUN:
    t = 5.0 + rng.uniform(0, .1)
    while t < 9.75:
        hx, hy = hero_at(t + .3)
        if 8.05 <= t < 8.95:                                                    # into the door: sparks
            to = [hx + .75, hy + rng.uniform(-.6, .6), rng.uniform(.9, 2.0)]; shots.append(dict(who=n, t=round(t, 3), to=R(to)))
            if rng.random() < .45: hits.append(dict(t=round(t + 22 / 70, 3), at=R(to), strength=1, kind='spark'))
        elif 5.85 <= t < 7.3 and rng.random() < .5:                             # slow motion close-up: bullets cross right in front of his face
            gx, gy = GUN[n]; side_ = rng.choice((-1, 1)); aim = (hx, hy + side_ * rng.uniform(.28, .6), rng.uniform(1.45, 1.95)); fr_ = (gx - .6, gy, 1.4)
            to = [fr_[i] + (aim[i] - fr_[i]) * 1.45 for i in range(3)]; shots.append(dict(who=n, t=round(t, 3), to=R(to)))
        else:                                                                   # past him: never closer than 40 cm
            off = rng.choice((-1, 1)) * (rng.uniform(.35, .9) if 5.25 <= t < 7.4 else rng.uniform(.45, 1.3)); to = [hx - 9, hy + off * 4, rng.uniform(.8, 2.1)]; shots.append(dict(who=n, t=round(t, 3), to=R(to)))
        t += rng.uniform(.03, .05) if 5.25 <= t < 7.4 else rng.uniform(.09, .14)          # a hail of bullets during the slow motion
# ---------------------------------------------------------------- the bullet-time moment: one bullet crawls past his head while he ducks (camera right beside it)
AIM = (-9.53, -.09, 1.32); FROM = (11.0, .55, 1.42); TB = 6.13 - math.dist(FROM, AIM) / 70
shots.append(dict(t=round(TB, 4), **{'from': list(FROM)}, to=R([FROM[i] + (AIM[i] - FROM[i]) * 1.6 for i in range(3)]), near=.25))
# ---------------------------------------------------------------- hits, props, camera
hits += [dict(t=1.75, at=[-12.5, 4.45, 3.0], strength=2, kind='floor'), dict(t=3.333, at=[-10.4, .02, 1.55], strength=3, kind='punch'),
         dict(t=4.308, at=[-10.75, -.85, 1.25], strength=3, kind='punch'), dict(t=4.72, at=[-9.9, -4.2, 1.3], strength=2, kind='floor'), dict(t=3.85, at=[-6.3, -4.3, 1.4], strength=2, kind='floor'),
         dict(t=7.84, at=[-4.8, 4.3, 1.4], strength=2, kind='punch'), dict(t=EXP_T, at=[13.4, 0, 1.6], strength=4, kind='fire'), dict(t=11.792, at=[HX + .8, HY, 1.54], strength=3, kind='punch'), dict(t=12.558, at=[HX, HY - .88, 1.31], strength=3, kind='punch'),
         dict(t=13.375, at=[HX - .74, HY + .74, 1.26], strength=3, kind='punch'), dict(t=12.95, at=[-1.9, -4.3, 1.2], strength=2, kind='floor'), dict(t=13.8, at=[-5.3, 4.3, 1.2], strength=2, kind='floor'),
         dict(t=14.508, at=[2.4, 1.0, .1], strength=4, kind='floor'), dict(t=16.442, at=[-.3, 1.0, .1], strength=3, kind='floor'), dict(t=18.1, at=[HX, HY, .3], strength=4, kind='aura')]
props = dict(hook=dict(pivot=[-12.5, 0, 17], length=13.85, a0=60, a1=-22, t0=.85, t1=1.75),
             door=dict(rest=[-4.8, 4.37, 1.295], color='#e0702a', rip=7.84, throw=9.333, throw_from=[-4.4, 2.8, 1.7], target=[12.4, 0, 1.5], fly=.5, who='hero'),
             truck=dict(at=[15.5, 0, 0], blast_from=[10.5, 0, 1.0]), explosion=dict(t=EXP_T, at=[13.4, 0, 1.6]), aura=dict(at=[HX, HY], radius=2.6, depth=.85, t_glow=16.95, t_sink=17.2, sink=.8, t_shock=18.1))
def fk(t, pos, look, lens=28, **o): d = dict(t=t, follow=1, pos=pos, look=look, lens=lens); d.update(o); return d
cam = [fk(0, [3.2, .6, -.1], [0, 0, .45]), fk(1.2, [2.6, 1.6, .1], [0, .2, .55]), fk(1.9, [2.8, -1.2, .4], [0, 0, .5]),
       fk(2.6, [-2.6, -1.8, 1.2], [4, .3, .4], 24), fk(3.25, [-.6, -2.9, .35], [1.0, .1, .4]), fk(3.6, [-3.2, -.4, .7], [1, -.4, .3]), fk(3.9, [-1.4, 2.6, .5], [.6, -1.4, .2]),
       fk(4.6, [-1.2, 2.3, .6], [.6, -2.4, .1]), fk(5.1, [-2.6, -.8, .8], [14, 0, .6], 32), fk(5.5, [2.2, -1.4, .5], [0, 0, .55], 30),
       fk(5.95, [.8, -3.0, .4], [.25, 0, .45], 28), dict(t=6.115, pos=[-8.2, -.5, .82], look=[-9.5, -.04, 1.08], lens=26), dict(t=6.14, pos=[-8.3, -.45, .82], look=[-9.5, -.04, 1.08], lens=28), fk(6.3, [-.3, -2.9, .35], [.25, 0, .4], 28), fk(6.55, [1.9, -2.0, .4], [0, 0, .5], 30), fk(6.85, [2.6, .8, .3], [0, 0, .55], 30), fk(7.1, [2.4, -.9, .35], [0, 0, .55], 30),
       fk(7.35, [1.6, -2.2, .5], [1.0, 1.4, .4]), fk(7.84, [-2.2, -2.0, .6], [.3, 1.4, .5], 26), fk(8.3, [-2.6, -.9, .5], [6, -.5, .6]),
       fk(9.1, [-2.2, -1.6, .6], [4, 0, .6]), dict(t=9.5, pos=[2.0, -1.5, 1.9], look=[7, .5, 1.9], lens=26), dict(t=9.7, pos=[7.5, -3.5, 2.0], look=[12.5, .5, 1.8], lens=26),
       dict(t=EXP_T, pos=[8.0, -3.0, 2.2], look=[15, 0, 1.9], lens=26), dict(t=10.5, pos=[7.6, -2.2, 2.2], look=[15.5, 0, 1.6], lens=26), dict(t=10.85, pos=[2.2, -2.2, 2.2], look=[-3.0, 1.6, 1.0], lens=26),
       fk(11.25, [3.4, -1.6, .7], [1.5, -1.0, .45], 26), fk(11.8, [.4, -2.9, .45], [.6, 0, .45], 28), fk(12.15, [2.6, .4, .6], [0, -.4, .45], 28), fk(12.5, [-1.3, 2.5, .55], [.3, -1.0, .35], 28),
       fk(13.35, [2.7, 1.5, .7], [-.4, .2, .4], 28), fk(13.7, [1.4, -2.7, .9], [1.5, 0, 1.2], 26), fk(14.0, [-2.8, -.9, .9], [3, 0, 5.0], 24), fk(14.3, [-3.1, -1.1, .5], [3, 0, 2.0], 23), fk(14.5, [-3.3, -1.3, .35], [3, 0, 2.3], 22),   # look up at the falling giant, then follow him down
       fk(15.4, [-.7, -3.5, .6], [1.6, 0, 1.6], 24), fk(16.5, [-.5, -3.7, .5], [1.2, 0, 1.2], 24), fk(17.3, [3.4, -2.6, 1.5], [0, 0, -.2], 24),
       fk(18.1, [4.8, -3.6, 2.6], [0, 0, -.35], 22), fk(19.0, [3.0, -1.6, .5], [0, 0, .4], 26), fk(20.1, [2.6, -1.5, .9], [0, 0, .75], 30), fk(21.0, [2.1, -1.2, .6], [0, 0, .8], 34)]
SEG = [(.55, 5.4, 1), (5.4, 6.125, .35), (6.125, 6.135, .009), (6.135, 7.3, .3), (7.3, 9.8, 1), (9.8, 10.3, .42), (10.3, 11.75, 1), (11.75, 11.85, .3), (11.85, 12.5, 1), (12.5, 12.6, .3),
       (12.6, 13.3, 1), (13.3, 13.45, .33), (13.45, 14.05, 1), (14.05, 14.3, .4), (14.3, 14.4, 1), (14.4, 14.6, .33), (14.6, 16.35, 1), (16.35, 16.6, .3), (16.6, 17.95, 1), (17.95, 18.3, .3), (18.3, 21.0, 1)]
TIME = [[0, .55]]
for a, b, sp in SEG: TIME.append([round(TIME[-1][0] + (b - a) / sp, 3), b])          # (scene from, scene to, speed): slow motion and hit stops
FILM = TIME[-1][0]
plan = dict(_prompt="night, rain, a container port. A calm fighter in a white tank top walks through: he ducks a crane hook without looking, punches one robot away, kicks the other into the containers, walks through bullets in slow motion, rips a container door off, blocks the bullets with it and throws it into the gunmen's truck. Then a second wave rushes out of an alley, a giant robot drops from the sky, and his aura crushes the ground into a crater. One camera, no cuts.",
            fps=30, film_seconds=FILM, world=dict(style='cartoon', seed=7, wet=.9, rain=1, moon=1.1, haze='#1e1a34'), aisle=dict(x0=-40, x1=64, y=5.62, door_x=-4.8, gaps=[[-1, 3.55]]),
            fighters=dict(hero=hero_look, ra=robot, rb=robot, boss=dict(robot, scale=2.2), **{n: dict(soldier, variant=i, aim_until=EXP_T) for i, n in enumerate(GUN)}, **{n: dict(soldier, variant=(i + 1) % 3, aim_until=11.6 + .76 * i) for i, n in enumerate(W2)}),
            keys=dict(hero=H, ra=RA, rb=RB, boss=BOSS, **G, **W2),
            shots=shots, max_bullets=90, cam_min=1.35, hits=sorted(hits, key=lambda h: h['t']), props=props, camera=cam,
            shake=[dict(t=1.75, amp=1.2), dict(t=3.333, amp=1.5), dict(t=4.308, amp=1.5), dict(t=7.84, amp=1.0), dict(t=EXP_T, amp=3), dict(t=11.792, amp=1.2), dict(t=12.558, amp=1.2), dict(t=13.375, amp=1.5), dict(t=14.508, amp=4), dict(t=16.442, amp=2.5), dict(t=18.1, amp=4)],
            time=TIME)
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output')
    parser.add_argument('--place', choices=('port', 'forest'), default='port')
    args = parser.parse_args()
    if args.place == 'forest':
        plan['world'].update(place='forest', haze='#587798')
        plan['_prompt'] = (
            "A rainy night in a moonlit fir forest. A fighter in a white tank top ducks a swinging log, "
            "fights two robots and dodges bullets in slow motion. He tears a wooden door from a hunter's "
            "shed, blocks the shots and throws it into the gunmen's truck. Soldiers race out of the trees, "
            "a giant robot drops from the sky and his aura caves in the dirt path. One camera, no cuts."
        )
    with open(args.output, 'w') as out:
        json.dump(plan, out, indent=1)
    print(len(shots), 'shots', len(hits), 'hits')
