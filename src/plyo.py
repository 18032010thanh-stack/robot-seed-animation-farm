"""WILLFORGE plyometric push-ups. Coordinates are EP04 scene pixels."""

from bisect import bisect_right
from dataclasses import dataclass
from math import asin, cos, hypot, pi, sin

from src.ep04 import add, build, lerp, sub, v
from src.motion import CENTRES, FULL_CHAINS, HEAD_RADIUS, LINE_WIDTH, smooth

FPS = 60
N_FRAMES = 1800
CUTS = (0, 120, 420, 780, 1260)
DAYS = (365, 1, 30, 100, 365)
GROUND = 1551.
SOLE = GROUND - LINE_WIDTH / 2
SX = .77
RACK_X = 163.
PAD_HALF = 25.
HEIGHTS = {"low": 26, "mid": 48, "high": 75}
NAMES = tuple(CENTRES)


@dataclass(frozen=True)
class Rep:
    start: float
    duration: float
    mode: str
    level: str = "floor"
    clap: bool = False


# Each counter advances after the immediate landing compression.
PROGRAM = {
    1: {
        "motivation": (Rep(1.38, 1.10, "hop"),),
        "discipline": (Rep(.50, 1.12, "hop"), Rep(1.94, 1.08, "hop"), Rep(3.11, 1.11, "hop")),
        "obsession": (Rep(.37, .81, "hop"), Rep(1.29, .73, "hop"), Rep(2.13, 1.20, "miss", "floor", True),
                      Rep(3.68, .79, "hop")),
    },
    30: {
        "motivation": (Rep(.86, .99, "hop"), Rep(2.05, 1.06, "plain")),
        "discipline": (Rep(.28, 1.01, "hop"), Rep(1.57, 1.37, "catch", "low"),
                       Rep(3.43, 1.40, "catch", "low")),
        "obsession": (Rep(.26, .76, "hop"), Rep(1.28, 1.20, "miss", "high", True),
                      Rep(2.75, 1.09, "hop", "floor", True), Rep(4.12, 1.31, "miss", "high", True)),
    },
    100: {
        "motivation": (),
        "discipline": (Rep(.34, 1.44, "catch", "mid"), Rep(2.17, 1.33, "catch", "mid"),
                       Rep(3.96, 1.32, "catch", "mid"), Rep(5.74, 1.35, "catch", "mid")),
        "obsession": (Rep(.19, .99, "hop", "floor", True), Rep(1.56, 1.25, "miss", "high", True),
                      Rep(3.06, 1.04, "hop", "floor", True), Rep(4.42, 1.43, "miss", "high", True),
                      Rep(6.10, 1.12, "hop", "floor", True)),
    },
    365: {
        "motivation": (Rep(.26, 1.00, "hop"), Rep(1.43, .94, "hop"), Rep(2.50, .98, "plain"),
                       Rep(3.64, 1.23, "miss", "low")),
        "discipline": (Rep(.55, 1.49, "catch", "mid"), Rep(2.72, 1.45, "catch", "mid"),
                       Rep(5.05, 1.53, "finish", "mid")),
        "obsession": (Rep(.45, 1.04, "hop", "floor", True), Rep(2.07, 1.14, "hop", "floor", True),
                      Rep(3.79, 1.53, "miss", "high", True), Rep(6.65, 1.65, "finish", "high", True)),
    },
}
BASE = {1: (0, 0, 0), 30: (1, 148, 279), 100: (3, 1291, 2687), 365: (3, 8663, 15354)}
STILLS = (
    (72, "Mở đầu · nén lực trước cú bật"),
    (106, "Mở đầu · hai tay chụm giữa không trung"),
    (156, "Day 1 · Motivation vào vị trí"),
    (236, "Day 1 · cùng bắt đầu, khác nhịp"),
    (325, "Day 1 · Motivation dừng lại, nghĩ để mai"),
    (478, "Day 30 · Motivation quay lại"),
    (583, "Day 30 · Discipline bắt bệ thấp"),
    (645, "Day 30 · Motivation đứng dậy bỏ buổi tập"),
    (875, "Day 100 · Discipline bắt bệ giữa"),
    (940, "Day 100 · Obsession hụt bệ cao"),
    (1318, "Day 365 · Motivation cố tập lại"),
    (1518, "Day 365 · Motivation đuối sức"),
    (1606, "Day 365 · Discipline vào lần bắt bệ cuối"),
    (1711, "Day 365 · Obsession vỗ tay trên không"),
    (1747, "Day 365 · Obsession bắt trúng bệ cao"),
    (1773, "Kết · Motivation ôm đầu khi hai người còn lại chạm đích"),
)


def interpolate(keys, t):
    """Smooth, frame-continuous interpolation of a short pose channel."""
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return lerp(va, vb, smooth((t - a) / (b - a)))
    return keys[-1][1]


def joint(origin, target, l1, l2, sign):
    dx, dy = sub(target, origin)
    distance = hypot(dx, dy)
    capped = min(l1 + l2 - .05, max(abs(l1 - l2) + .05, distance))
    ux, uy = dx / distance, dy / distance
    depth = (l1*l1 - l2*l2 + capped*capped) / (2*capped)
    outward = (l1*l1 - depth*depth) ** .5
    end = add(origin, (ux*capped, uy*capped))
    middle = add(origin, (ux*depth - sign*uy*outward, uy*depth + sign*ux*outward))
    return middle, end


def floor_pose():
    return {"sy": 1422., "hx": 107., "hy": SOLE, "spread": 10., "surface": "floor",
            "leg": 164., "bend": 0.}


def exercise(rep, q):
    pose = floor_pose()
    target_y = SOLE - HEIGHTS.get(rep.level, 0)
    hits_rack = rep.mode in ("catch", "finish")
    if rep.mode == "plain":
        pose["sy"] = interpolate(((0, 1422), (.41, 1479), (1, 1422)), q)
        return pose
    peak = (1368 if rep.clap else 1392) if rep.level == "floor" else 1349 if rep.level == "low" else 1333 if rep.level == "mid" else 1311
    settle = 1385 if rep.level == "high" else 1398
    land_y = target_y if hits_rack else SOLE
    land_x = RACK_X if hits_rack else 108.
    on_ledge = .79 if hits_rack else .76
    departure = .965 if hits_rack and rep.mode != "finish" else .94
    closing_x = 125 if hits_rack and rep.mode != "finish" else land_x
    closing_y = land_y - 16 if hits_rack and rep.mode != "finish" else land_y
    air_x = 130 if rep.level != "floor" else 86
    pose["sy"] = interpolate((
        (0, 1422), (.24, 1468), (.39, 1421), (.54, peak), (.68, peak+11),
        (.81, 1405 if hits_rack else 1466), (.9, settle if hits_rack else 1440),
        (1, settle if rep.mode == "finish" else 1422)), q)
    pose["hx"] = interpolate(((0, 107), (.33, 107), (.52, air_x), (.65, air_x + 4),
                              (on_ledge, land_x), (.89, land_x), (departure, closing_x),
                              (1, land_x if rep.mode == "finish" else 107)), q)
    miss_y = peak + (65 if rep.level == "high" else 82)
    pose["hy"] = interpolate((
        (0, SOLE), (.33, SOLE), (.52, peak + 77), (.64, miss_y),
        (on_ledge, land_y), (.89, land_y), (departure, closing_y),
        (1, land_y if rep.mode == "finish" else SOLE)), q)
    spread = 0.5 if rep.clap else 17.
    pose["spread"] = interpolate(((0, 10), (.34, 10), (.53, spread), (.57, spread), (.76, 13), (1, 10)), q)
    if q <= .33:
        pose["surface"] = "floor"
    elif on_ledge <= q <= .89 or rep.mode == "finish" and q >= on_ledge:
        pose["surface"] = rep.level if hits_rack else "floor"
    else:
        pose["surface"] = ""
    if rep.mode == "miss":
        # Late hand opens after the other hand and takes the weight first.
        pose["stagger"] = interpolate(((0, 0), (.50, 0), (.65, 0), (.73, 24), (.85, 2), (1, 0)), q)
        pose["leg"] -= interpolate(((0, 0), (.68, 0), (.84, 23), (1, 0)), q)
    return pose


def actor_frame(name, day, local):
    schedule = PROGRAM[day][name]
    count = BASE[day][NAMES.index(name)]
    successful_surface = ""
    value = floor_pose()
    events = ()
    for rep in schedule:
        q = (local - rep.start) / rep.duration
        if q < 0:
            break
        if q >= .86 and rep.mode != "miss":
            count += 1
            if rep.mode in ("catch", "finish"):
                successful_surface = rep.level
        if rep.mode == "finish" and q >= 1:
            value = exercise(rep, 1)
        if 0 <= q < 1:
            value = exercise(rep, q)
            events = (rep, q)
            break

    state = "READY"
    if name == "motivation":
        if day == 100:
            return None, count
        if day == 1:
            # Standing resolve, a short effort, then sit back and put a hand under the chin.
            upright = interpolate(((0, 1), (.47, 1), (1.29, 0), (2.55, 0),
                                   (3.15, .69), (4.52, .69), (5, .94)), local)
            thought = interpolate(((0, 0), (2.67, 0), (3.34, 1), (4.58, 1), (5, .35)), local)
            slump, exit_x = 0., 0.
            state = "TOMORROW" if thought > .65 else "START"
        elif day == 30:
            upright = interpolate(((0, 1), (.2, 1), (.83, 0), (3.12, 0), (3.88, 1), (7, 1)), local)
            thought = 0.
            slump = .2 * smooth((local - 3.) / .7)
            exit_x = -246 * smooth((local - 4.2) / 2.2)
            state = "QUIT AGAIN" if local > 3.32 else "BACK AGAIN"
        else:
            upright = interpolate(((0, 0), (4.83, 0), (5.62, .66), (9, .66)), local)
            thought = 0.
            slump = smooth((local - 5.63) / 1.03)
            exit_x = 0.
            state = "TOO LATE" if slump > .62 else "TRY AGAIN"
    else:
        upright = thought = slump = exit_x = 0.

    sy = value["sy"]
    axis = pi - asin((SOLE - sy) / 255)
    ankle_x = -143 + exit_x
    sx = ankle_x - cos(axis) * (92 + value["leg"])
    hip = add((sx, sy), v(axis, 92))
    if upright > 0:
        # A human-like standing stance or sitting back on bent knees.
        sit = max(thought, smooth((local - 4.8) / .78) if day == 365 else 0.)
        spine = pi / 2 + .14 * sit + .33 * slump
        acting_hip = (ankle_x + 12 + 24 * sit, SOLE - 158 + 72 * sit)
        weight = max(upright, sit)
        hip = (lerp(hip[0], acting_hip[0], weight), lerp(hip[1], acting_hip[1], weight))
        axis = lerp(axis, spine, weight)
    shoulder = sub(hip, v(axis, 92))
    sx, sy = shoulder
    head = add(shoulder, v(axis, -50))
    ankles, wrists, elbows, knees = {}, {}, {}, {}
    for i, side in enumerate(("l", "r")):
        offset = (-6, 6)[i]
        # Lift the stepping foot only while walking toward the exit.
        walking = day == 30 and name == "motivation" and 4.2 < local < 6.4
        stride_phase = (local - 4.2) / .55 + i / 2
        walk_fade = sin(pi * smooth((local - 4.2) / 2.2)) if walking else 0.
        toe = (ankle_x + offset + 15 * walk_fade * cos(2*pi*stride_phase),
               SOLE - 21 * walk_fade * max(0., sin(2*pi*stride_phase)))
        knees[side], ankles[side] = joint(add(hip, (offset, 0)), toe, 84, 84, -1)
        normal = (value["hx"] + (-1 if i == 0 else 1) * value["spread"],
                  value["hy"] - (value.get("stagger", 0) if i == 0 else 0))
        hand_x, hand_y = sx + 11 + 16*i, sy + (117 if i else 140)
        if thought and i == 1:
            hand_x = lerp(hand_x, head[0] + 24, thought)
            hand_y = lerp(hand_y, head[1] + 28, thought)
        if slump:
            hand_x = lerp(hand_x, head[0] + (-21 if i == 0 else 22), slump)
            hand_y = lerp(hand_y, head[1] + 4 + 5*i, slump)
        expression = max(upright, thought, slump)
        hand = (lerp(normal[0], hand_x, expression), lerp(normal[1], hand_y, expression))
        elbows[side], wrists[side] = joint(add(shoulder, (offset, 0)), hand, 77, 78, 1 if i else -1)
    points = build(shoulder, axis, ankles, wrists, elbows, knees)
    center = CENTRES[name]
    points = {key: (center + x * SX, y) for key, (x, y) in points.items()}
    if max(x for x, _ in points.values()) + HEAD_RADIUS < 0:
        return None, count
    surface = value["surface"] if upright < 1e-6 else ""
    contacts = tuple("wrist_" + side for side in ("l", "r")
                     if surface and abs(wrists[side][1] - (SOLE - HEIGHTS.get(surface, 0))) < .03)
    return {"name": name, "points": points, "contacts": contacts, "chains": FULL_CHAINS,
            "head_radius": HEAD_RADIUS, "line_width": LINE_WIDTH, "surface": surface,
            "success": successful_surface, "state": state, "events": events}, count


def evaluate_frame(n):
    assert 0 <= n < N_FRAMES
    phase = bisect_right(CUTS, n) - 1
    day = DAYS[phase]
    local = (n - CUTS[phase]) / FPS
    if phase == 0:
        local = 6.43 + n / FPS * .54
    result = {name: actor_frame(name, day, 3.9 if phase == 0 and name == "motivation" else local)
              for name in NAMES}
    return {"phase": phase, "day": day, "local": local,
            "counts": {name: count for name, (_, count) in result.items()},
            "actors": [a for a, _ in result.values() if a]}


def sound_cues():
    phases = [(365, 0, 120, 6.43, .54)] + [(day, CUTS[i], CUTS[i+1] if i < 4 else N_FRAMES, 0, 1)
                                                    for i, day in enumerate(DAYS) if i]
    for day, start, stop, origin, rate in phases:
        for name in NAMES:
            for rep in PROGRAM[day][name]:
                events = [(.76, "palm")]
                if rep.mode in ("catch", "finish"):
                    events = [(.79, "pad")]
                    if rep.mode == "catch":
                        events.append((1., "palm"))
                if rep.mode == "plain":
                    events = []
                if rep.clap:
                    events.append((.55, "clap"))
                for phase, kind in events:
                    frame = start + round((rep.start + phase * rep.duration - origin) * FPS / rate)
                    if start <= frame < stop:
                        yield {"frame": frame, "actor": name, "sound": kind}


def verify():
    previous = {}
    maximum = 0.
    for n in range(N_FRAMES):
        f = evaluate_frame(n)
        for a in f["actors"]:
            p = a["points"]
            assert p["head"][1] - HEAD_RADIUS > 1100, (n, a["name"], p["head"])
            for side in ("l", "r"):
                for start, end, length in (("hip", "knee", 84), ("knee", "ankle", 84),
                                           ("shoulder", "elbow", 77), ("elbow", "wrist", 78)):
                    delta = sub(p[start+"_"+side], p[end+"_"+side])
                    assert abs(hypot(delta[0]/SX, delta[1]) - length) < 1e-6
                assert p["ankle_"+side][1] <= SOLE + .01
            identity = (f["phase"], a["name"])
            if identity in previous:
                old = previous[identity]
                for name, point in p.items():
                    maximum = max(maximum, hypot(*sub(point, old[name])))
            previous[identity] = p
    assert maximum < 39, maximum
    end = evaluate_frame(N_FRAMES - 1)
    assert end["actors"][0]["state"] == "TOO LATE"
    assert end["actors"][1]["success"] == "mid"
    assert end["actors"][2]["success"] == "high"
    assert len({n for n, _ in STILLS}) == 16
    print(f"{N_FRAMES} frames checked, max within-cut joint movement {maximum:.2f}px per frame.")


if __name__ == "__main__":
    verify()
