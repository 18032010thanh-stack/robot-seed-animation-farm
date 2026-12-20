"""24-second WILLFORGE choreography in EP04 source coordinates."""

from bisect import bisect_right
from dataclasses import dataclass
from math import cos, hypot, pi, sin

from src.ep04 import add, build, lerp, sub, v
from src.motion import CENTRES, FULL_CHAINS, HEAD_RADIUS, LINE_WIDTH, smooth

FPS = 60
N_FRAMES = 24 * FPS
DAYS = (365, 1, 30, 100, 365)
CUTS = (0, 90, 360, 660, 960)
FLOOR = 1563
SOLE = LINE_WIDTH / 2
DECKS = {1: 1535, 30: 1518, 100: 1500, 365: 1486}
GAPS = {100: (-8, 16), 365: (-9, 24)}
SPAN = (-124, 115)
# Exact source frames sampled from the same continuous timeline as the video.
STILLS = (
    (24, "Mở đầu · dồn trọng tâm trước khe"),
    (67, "Mở đầu · chân vươn qua khe"),
    (98, "Day 1 · ba người trên dầm thấp"),
    (128, "Day 1 · sải chân đầu tiên"),
    (219, "Day 1 · Motivation bước xuống"),
    (285, "Day 1 · hai người tiếp tục"),
    (375, "Day 30 · đổi độ cao"),
    (411, "Day 30 · khác biệt về nhịp"),
    (478, "Day 30 · Obsession về trước"),
    (675, "Day 100 · khe hẹp xuất hiện"),
    (730, "Day 100 · chân trụ giữ trên mép dầm"),
    (790, "Day 100 · Discipline tiếp đất"),
    (985, "Day 365 · tiếp cận khe rộng"),
    (1106, "Day 365 · Discipline vươn chân qua khe"),
    (1140, "Day 365 · chân trước bám dầm bên kia"),
    (1300, "Day 365 · giữ thăng bằng trên một chân"),
)


@dataclass(frozen=True)
class Step:
    start: float
    end: float
    x: float
    lift: float
    score: bool = True


def crossing(times, lifts):
    return tuple(Step(start, end, target, lift)
                 for (start, end), target, lift in zip(times, (-52, -27, 47, 78), lifts))


TRACKS = {
    1: (
        crossing(((.27, .96), (1.12, 1.76), (2.01, 2.72), (2.88, 3.53)), (22, 20, 24, 21)),
        crossing(((.11, .48), (.59, 1.0), (1.18, 1.6), (1.72, 2.03)), (27, 21, 26, 24)),
    ),
    30: (
        crossing(((.22, .87), (1.04, 1.60), (1.78, 2.39), (2.57, 3.12)), (22, 26, 28, 22)),
        crossing(((.08, .4), (.49, .81), (.96, 1.31), (1.44, 1.75)), (30, 27, 31, 25)),
    ),
    100: (
        crossing(((.16, .73), (.96, 1.56), (1.82, 2.44), (2.68, 3.3)), (23, 23, 33, 26)),
        crossing(((.08, .43), (.52, .88), (1.04, 1.47), (1.56, 1.91)), (31, 27, 38, 28)),
    ),
    365: (
        crossing(((.22, .88), (1.03, 1.71), (2.12, 2.79), (3.08, 3.76)), (25, 26, 38, 26)),
        crossing(((.08, .45), (.58, .94), (1.16, 1.56), (1.75, 2.11)), (31, 32, 44, 34)),
    ),
}
EXIT = (
    Step(.30, .97, -106, 27), Step(1.18, 1.78, -145, 17, False),
    Step(1.85, 2.32, -189, 22, False), Step(2.38, 2.83, -240, 24, False),
    Step(2.89, 3.31, -295, 24, False), Step(3.36, 3.78, -343, 20, False),
)


def deck(day, x):
    if not SPAN[0] <= x <= SPAN[1]:
        return FLOOR
    if day in GAPS and GAPS[day][0] < x < GAPS[day][1]:
        return FLOOR
    return DECKS[day]


def gait(day, steps, local, leaving):
    feet = [-65, -83] if leaving else [-94, -73]
    ankles = [(x, deck(day, x) - SOLE) for x in feet]
    contacts = [True, True]
    stride, tension, count = 0., 0., 0
    for i, step in enumerate(steps):
        if local <= step.start:
            break
        side = i % 2
        x0, y0 = ankles[side]
        y1 = deck(day, step.x) - SOLE
        if local >= step.end:
            ankles[side] = (step.x, y1)
            count += step.score
            continue
        phase = (local - step.start) / (step.end - step.start)
        # Lift before translating and lower only when safely past an edge.
        x = lerp(x0, step.x, smooth(phase))
        y = lerp(y0, y1, smooth(phase ** 2)) - step.lift * sin(pi * phase)
        ankles[side] = (x, y)
        contacts[side] = False
        stride = sin(pi * phase) ** 2 * (-1 if side else 1)
        tension = abs(stride) * (1 if i == 2 else .55)
        break
    return ankles, contacts, stride, tension, count


def knee(hip, ankle, direction):
    dx, dy = sub(ankle, hip)
    length = hypot(dx, dy)
    bend = (84 ** 2 - (length / 2) ** 2) ** .5
    return (hip[0] + dx / 2 + direction * dy / length * bend,
            hip[1] + dy / 2 - direction * dx / length * bend)


def actor(name, day, local, steps):
    leaving = name == "motivation"
    direction = -1 if leaving else 1
    x = CENTRES[name]
    feet, contacts, stride, tension, count = gait(day, steps, local, leaving)
    finish = (smooth((local - 4.1) / .52) *
              (1 - smooth((local - (5.9 if name == "obsession" else 5.5)) / .75))
              if day == 365 else 0.)
    if finish:
        foot_x, foot_y = feet[0]
        feet[0] = (foot_x + (27 if name == "obsession" else 11) * finish,
                   foot_y - (69 if name == "obsession" else 36) * finish)
        contacts[0] = False
    active = smooth(local / .32) * (1 - smooth((local - steps[-1].end) / .65))
    wobble = sin(local * 16) * tension * (.10 if day == 1 else .045)
    angle = pi / 2 + direction * (.06 * active + .15 * tension + wobble)
    pelvis = (x + lerp(sum(p[0] for p in feet) / 2, feet[1][0] - 4, finish),
              lerp(sum(p[1] for p in feet) / 2, feet[1][1], finish) - 143 + 4 * tension)
    shoulder = sub(pelvis, v(angle, 92))

    ankles, knees, elbows, wrists = {}, {}, {}, {}
    for i, side in enumerate(("l", "r")):
        offset = -6 if i == 0 else 6
        ankles[side] = add(feet[i], (x, 0))
        knees[side] = knee(add(pelvis, (offset, 0)), ankles[side], direction)
        # Counter-swing follows the planted leg. It opens wider over the gap.
        sign = (-1 if i == 0 else 1) * direction
        spread = active * (.23 + .14 * abs(stride) + .26 * tension) + .46 * finish
        upper = pi / 2 + sign * (.15 + spread) + stride * .14
        fore = pi / 2 + sign * (.06 + 1.18 * spread) - .38 * direction * active
        elbows[side] = add(add(shoulder, (offset, 0)), v(upper, 77))
        wrists[side] = add(elbows[side], v(fore, 78))
    points = build(shoulder, angle, ankles, wrists, elbows, knees)
    return {"name": name, "points": points, "head_radius": HEAD_RADIUS,
            "line_width": LINE_WIDTH, "chains": FULL_CHAINS, "count": count,
            "contacts": tuple("ankle_" + side for side, planted in zip(("l", "r"), contacts) if planted)}


def evaluate_frame(n):
    assert 0 <= n < N_FRAMES
    phase = bisect_right(CUTS, n) - 1
    day = DAYS[phase]
    time = n / FPS
    local = (n - CUTS[phase]) / FPS
    if phase == 0:
        local = 1.92 + local * .7
    runners = list(CENTRES)[1:]
    actors = [actor(name, day, local, steps)
              for name, steps in zip(runners, TRACKS[day])]
    if day == 1 and local < EXIT[-1].end:
        actors.insert(0, actor("motivation", day, local, EXIT))
    counts = {a["name"]: a["count"] for a in actors}
    counts.setdefault("motivation", 1)
    return {"day": day, "phase": phase, "time": time, "local": local, "actors": actors, "counts": counts}


def verify():
    previous = {}
    previous_phase = -1
    max_motion = 0.
    for n in range(N_FRAMES):
        f = evaluate_frame(n)
        if f["phase"] != previous_phase:
            previous = {}
        previous_phase = f["phase"]
        for a in f["actors"]:
            p = a["points"]
            assert p["head"][1] - HEAD_RADIUS > 1100, (n, a["name"])
            for side in ("l", "r"):
                for start, end, length in (("hip", "knee", 84), ("knee", "ankle", 84),
                                           ("shoulder", "elbow", 77), ("elbow", "wrist", 78)):
                    diff = hypot(*sub(p[start + "_" + side], p[end + "_" + side]))
                    assert abs(diff - length) < 1e-6, (n, a["name"], side, start)
                x, y = p["ankle_" + side]
                top = deck(f["day"], x - CENTRES[a["name"]])
                assert y <= top - SOLE + 1e-7, (n, a["name"], side, x, y, top)
                if "ankle_" + side in a["contacts"]:
                    assert abs(y + SOLE - top) < 1e-7
            if a["name"] in previous:
                old = previous[a["name"]]
                assert a["count"] >= old["count"]
                for key, point in p.items():
                    max_motion = max(max_motion, hypot(*sub(point, old["points"][key])))
                for foot in set(a["contacts"]) & set(old["contacts"]):
                    assert p[foot] == old["points"][foot]
            previous[a["name"]] = a
    assert max_motion < 14, max_motion
    assert evaluate_frame(1300)["counts"] == {"motivation": 1, "discipline": 4, "obsession": 4}
    assert len(STILLS) == len(set(frame for frame, _ in STILLS)) == 16
    print(f"{N_FRAMES} frames checked. Maximum within-shot joint change {max_motion:.2f} source px/frame.")


if __name__ == "__main__":
    verify()
