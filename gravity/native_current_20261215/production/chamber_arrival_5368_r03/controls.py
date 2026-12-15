"""Shared anatomical controls for Arrival R02; pure math, no image input.

The three camera views reuse R01 actor travel. Gait contacts derive from that
travel and one alternating phase; there are no per-frame limb coordinates.
"""
import math

REVISION = 'ARRIVAL_R02_SHARED_JOINTS_GAIT_EXPRESSION'
HEAD_DROP = {'front': 10.0, 'profile': 8.0, 'rear': 6.0}
NECK_TOP = {'front': 30.0, 'profile': 22.0, 'rear': 23.0}
NECK_BASE = {'front': 81.0, 'profile': 80.0, 'rear': 74.0}
COLLAR_BASE = 74.0
STANCE_FRACTION = 0.60
GAIT = {
    'rear': {'origin': 5459.0, 'rate': 0.26, 'lane': 30.0,
             'lift': 12.0, 'hip_lane': 21.0, 'knee_bow': 1.8},
    'profile': {'origin': 5425.0, 'rate': 0.24, 'lane': 3.0,
                'lift': 23.0, 'hip_lane': 12.0, 'knee_bow': 3.0},
}


def keyed(f, keys):
    """Same piecewise-linear evaluation as the frozen R01 support helper."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b:
            return x + (y - x) * (f - a) / (b - a)
    return keys[-1][1]


def root_pose(view, f):
    """R01 actor transform and existing side-wall tracking, unchanged."""
    if view == 'rear':
        return (
            keyed(f, [(5459, 710), (5478, 726), (5494, 741), (5513, 758)]),
            keyed(f, [(5459, 220), (5513, 222)]),
            keyed(f, [(5459, .34), (5513, .275)]),
            0.0,
        )
    if view == 'profile':
        return (
            keyed(f, [(5425, 580), (5434, 600), (5458, 642)]),
            keyed(f, [(5425, 145), (5430, 137), (5435, 150),
                      (5440, 142), (5445, 145), (5450, 142), (5458, 129)]),
            1.12,
            keyed(f, [(5425, 180), (5458, 0)]),
        )
    raise ValueError(view)


def neck_affine(view):
    """Move the head toward the collar while keeping the neck base attached."""
    drop, top, base = HEAD_DROP[view], NECK_TOP[view], NECK_BASE[view]
    scale_y = (COLLAR_BASE - drop - top) / (base - top)
    return drop, top * (1.0 - scale_y), 1.08, scale_y


def rounded_limb(start, end, start_radius, end_radius, steps=12):
    """Tapered contour with smooth semicircular shoulder and elbow ends."""
    sx, sy = start
    ex, ey = end
    if math.hypot(ex - sx, ey - sy) < 1e-6:
        raise ValueError('A limb needs distinct joints')
    theta = math.atan2(ey - sy, ex - sx)
    points = []
    for center, radius, angle in [((ex, ey), end_radius, theta + math.pi / 2),
                                  ((sx, sy), start_radius, theta - math.pi / 2)]:
        for i in range(steps + 1):
            a = angle - math.pi * i / steps
            points.append((center[0] + radius * math.cos(a),
                           center[1] + radius * math.sin(a)))
    return points


def leg_pose(view, f, side):
    """Two contact lanes; constant world foot contact during each stance.

    A side-wall camera translation is removed before anchoring the profile
    foot. During swing, smoothstep travels between successive contacts and a
    sine lift clears the floor. Rear foot lanes do not swap sides.
    """
    if side not in (-1, 1):
        raise ValueError(side)
    cfg = GAIT[view]
    period = math.tau / cfg['rate']
    offset = 0.0 if side < 0 else .5
    cycle_phase = (f - cfg['origin']) / period + offset
    cycle = math.floor(cycle_phase)
    phase = cycle_phase - cycle
    start = cfg['origin'] + (cycle - offset) * period

    def contact(cycle_start):
        x, y, scale, track = root_pose(view, cycle_start + STANCE_FRACTION * period / 2)
        return (x - track + side * cfg['lane'] * scale, y + 637.0 * scale)

    first, following = contact(start), contact(start + period)
    lift = 0.0
    swing = 0.0
    if phase <= STANCE_FRACTION:
        world = first
        stance = True
    else:
        swing = (phase - STANCE_FRACTION) / (1.0 - STANCE_FRACTION)
        ease = swing * swing * (3.0 - 2.0 * swing)
        world = tuple(a + (b - a) * ease for a, b in zip(first, following))
        lift = cfg['lift'] * math.sin(math.pi * swing) ** 2
        stance = False
    x, y, scale, track = root_pose(view, f)
    foot = ((world[0] + track - x) / scale, (world[1] - y) / scale - lift)
    hip = (side * cfg['hip_lane'], 310.0)
    ankle = (foot[0], foot[1] - 18.0)
    knee = (hip[0] + .52 * (ankle[0] - hip[0]) + side * cfg['knee_bow'],
            hip[1] + .53 * (ankle[1] - hip[1]) - (6.0 * math.sin(math.pi * swing) ** 2 if not stance else 0.0))
    return {'hip': hip, 'knee': knee, 'ankle': ankle, 'foot': foot,
            'stance': stance, 'cycle': cycle, 'phase': phase,
            'contact_world': first, 'foot_world': (world[0], world[1] - lift * scale),
            'lift': lift, 'view': view, 'side': side}


def worried_eye(opening):
    """The other woman's raised-lid reaction, preserving her authored blink."""
    opening = max(0.0, min(1.0, opening))
    return {'upper': 14.5 * opening, 'lower': 15.0 * opening,
            'iris_rx': 8.1, 'iris_ry': 10.4 * opening,
            'pupil_rx': 4.4, 'pupil_ry': 6.1 * opening,
            'iris_y': 1.5 * opening, 'opening': opening}
