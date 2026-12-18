"""WILLFORGE L-sit choreography using the locked EP01 joint proportions."""

from math import acos, floor, hypot, pi, sin

from src.ep04 import add, build, lerp, v
from src.motion import CENTRES, FULL_CHAINS, HEAD_RADIUS, LINE_WIDTH, smooth

FPS = 60
DURATION = 22
N_FRAMES = FPS * DURATION
BAR_Y = 1365
ANKLE_FLOOR = 1517
FLOOR = ANKLE_FLOOR + LINE_WIDTH / 2
OFFSETS = {"l": -9, "r": 9}
# Each attempt has a start, controlled lift, hold, and controlled release.
ATTEMPTS = {
    1: (((0.0, .58, .3, .38),), ((.15, .65, .8, .5), (2.45, .55, .9, .5)),
        ((.05, .5, .48, .34), (1.5, .48, .65, .38), (3.05, .45, .7, .35))),
    30: ((), ((.15, .55, 2.7, .55),), ((0, .42, 1.5, .4), (2.55, .42, 1.63, .4))),
    100: ((), ((.15, .55, 2.75, .48),), ((.04, .44, 2.87, .44),)),
    365: ((), ((.1, .65, 5.0, .85),), ((.05, .5, 5.2, .87),)),
}
LABELS = {
    1: ("TUCK", "TUCK", "TUCK"),
    30: ("REST", "ONE LEG", "ONE LEG"),
    100: ("REST", "KNEES BENT", "L-SIT"),
    365: ("REST", "L-SIT", "V-SIT"),
}
# Angles are measured down from horizontal in screen coordinates.
ANGLES = {
    1: ((.20, 1.45), (.04, 1.43), (-.08, 1.38)),
    30: ((1.5, 1.5), (-.02, .04), (-.10, .06)),
    100: ((1.5, 1.5), (-.18, .64), (.00, .00)),
    365: ((1.5, 1.5), (.00, .00), (.00, .00)),
}


def ease(x):
    return smooth(max(0., min(1., x)))


def attempt_state(attempts, t):
    best = 0.
    for start, lift, hold, release in attempts:
        q = t - start
        reached = max(0., min(hold, q - lift))
        best = max(best, reached)
        if 0 <= q < lift + hold + release:
            up = ease(q / lift) * ease((lift + hold + release - q) / release)
            return up, best, max(0., q - lift)
    return 0., best, 0.


def actor(name, day, index, local):
    lift, best, active = attempt_state(ATTEMPTS[day][index], local)
    v_sit = ease((active - 2.6) / 1.4) if index == 2 and day == 365 else 0.
    base_x = CENTRES[name] - 38
    # The compression just before the lift is smaller than a stickman stroke.
    lean = (5 + 19 * v_sit) * lift
    sway = sin(2 * pi * local * 1.2) * lift
    theta = pi / 2 - .13 * lift - .30 * v_sit * lift + .012 * sway
    shoulder = (base_x - 7 - lean, lerp(BAR_Y - 104, BAR_Y - 145, lift))
    ankles = {}
    knees = {}
    wrists = {}
    hip = add(shoulder, v(theta, 92))
    thigh, shin = ANGLES[day][index]
    for side, offset in OFFSETS.items():
        hip_side = add(hip, (offset / 1.5, 0))
        extended = lift * (.44 if day == 30 and side == "l" else 1)
        final_thigh = thigh - .88 * v_sit + .014 * sway
        final_shin = shin - .88 * v_sit + .014 * sway
        stance = acos(min(1., (ANKLE_FLOOR - hip_side[1]) / 168))
        upper_angle = lerp(pi / 2 - stance, final_thigh, extended)
        lower_angle = lerp(pi / 2 + stance, final_shin, extended)
        knee = add(hip_side, v(upper_angle, 84))
        ankle = add(knee, v(lower_angle, 84))
        knees[side], ankles[side] = knee, ankle
        wrists[side] = (base_x + offset, BAR_Y)

    # Keep the idle stance and landing in contact with the ground. Rotate the
    # lower leg on its fixed-length arc to remove any floor penetration.
    for side, ankle in ankles.items():
        knee = knees[side]
        if lift < 1e-8 or ankle[1] > ANKLE_FLOOR:
            dy = ANKLE_FLOOR - knee[1]
            dx = max(0, 84 * 84 - dy * dy) ** .5
            ankles[side] = (knee[0] - dx, ANKLE_FLOOR)
    # EP04 build uses shoulder and hip offsets of six source pixels.
    p = build(shoulder, theta, ankles, wrists, knees=knees)
    return {
        "name": name, "points": p, "head_radius": HEAD_RADIUS,
        "line_width": LINE_WIDTH, "chains": FULL_CHAINS, "contacts": (),
        "grips": wrists, "best": best, "lift": lift,
    }


def evaluate_frame(n):
    t = n / FPS
    if t < 1.6:
        day, local = 365, .55 + t
    elif t < 6:
        day, local = 1, t - 1.6
    elif t < 11:
        day, local = 30, t - 6
    elif t < 15:
        day, local = 100, t - 11
    else:
        day, local = 365, t - 15

    actors = [actor(name, day, index, local) for index, name in enumerate(CENTRES)]
    count = {a["name"]: f'{floor(a["best"] * 10 + 1e-6) / 10:.1f}s' for a in actors}
    if day != 1:
        count["motivation"] = "0.3s"
    return {"day": day, "time": t, "actors": actors, "count": count,
            "labels": LABELS[day], "local": local}


def verify():
    for n in range(N_FRAMES):
        frame = evaluate_frame(n)
        for actor_data in frame["actors"]:
            points = actor_data["points"]
            for side, grip in actor_data["grips"].items():
                assert points[f"wrist_{side}"] == grip
                assert points[f"ankle_{side}"][1] <= ANKLE_FLOOR + 1e-7
                for a, b, length in (("hip", "knee", 84), ("knee", "ankle", 84),
                                     ("shoulder", "elbow", 77), ("elbow", "wrist", 78)):
                    p, q = points[f"{a}_{side}"], points[f"{b}_{side}"]
                    assert abs(hypot(p[0] - q[0], p[1] - q[1]) - length) < .01, (n, a, b, p, q)
            assert all(0 < p[0] < 1080 and 1100 < p[1] < 1580 for p in points.values()), n
    assert evaluate_frame(1280)["count"]["discipline"] == "5.0s"
    print(f"Verified {N_FRAMES} frames, fixed wrists, floor limits and limb lengths.")


if __name__ == "__main__":
    verify()
