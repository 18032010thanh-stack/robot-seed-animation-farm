"""Shared anatomical controls for Arrival R02; pure math, no image input.

The three camera views reuse R01 actor travel. Gait contacts derive from that
travel and one alternating phase; there are no per-frame limb coordinates.
"""
import math

REVISION = 'ARRIVAL_R04_REAR_FIXED_BONES_AND_ROLLING_CONTACTS'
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


def legacy_leg_pose(view, f, side):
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


# R04 is restricted to the rear camera cut. The authored camera/root path and
# all profile/front/face controls above are retained byte-for-byte from R03.
# One phase describes heel strike, support, toe-off and the passing foot. The
# phase keys follow the observed narrow pass, separation and double support;
# they are action timings, not a collection of per-frame joint coordinates.
REAR_ACTION_PHASE_KEYS = [(5459.0, .90), (5474.0, 1.21), (5489.0, 1.56),
                          (5504.0, 1.96), (5513.0, 2.16)]
REAR_GAIT = {
    'stance': .60,
    'lane': 7.0, 'lift': 28.0, 'hip_lane': 21.0,
    'upper_length': 188.0, 'lower_length': 178.0,
    'hip_sway': 5.0, 'hip_bob': 3.0, 'hip_roll': 2.5,
    'knee_forward_projection': .26,
    'heel_strike_angle': -.20, 'toe_off_angle': .34,
}


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def rear_phase(f, side):
    offset = 0.0 if side < 0 else .5
    value = rear_cycle_value(f) + offset
    cycle = math.floor(value)
    return cycle, value - cycle, cycle - offset


def extended_keyed(value, keys):
    if value < keys[0][0]:
        (a,x),(b,y)=keys[:2]
        return x+(y-x)*(value-a)/(b-a)
    if value > keys[-1][0]:
        (a,x),(b,y)=keys[-2:]
        return x+(y-x)*(value-a)/(b-a)
    return keyed(value,keys)


def rear_cycle_value(f):
    return extended_keyed(f, REAR_ACTION_PHASE_KEYS)


def rear_frame_at_cycle(value):
    return extended_keyed(value, [(phase,frame) for frame,phase in REAR_ACTION_PHASE_KEYS])


def rear_contact_root(f):
    """Extend endpoint velocity only to place off-cut foot contacts.

    Evaluation at every rendered frame remains the original root_pose. This
    avoids a stationary pre-cut contact caused by clamping the travel curve.
    """
    if 5459.0 <= f <= 5513.0:
        return root_pose('rear', f)
    edge, neighbor = (5459.0, 5460.0) if f < 5459 else (5513.0, 5512.0)
    a, b = root_pose('rear', edge), root_pose('rear', neighbor)
    return tuple(x + (y - x) * (f - edge) / (neighbor - edge) for x, y in zip(a, b))


def rear_arm_swing(f):
    """Keep the original arm shapes, with their swing tied to the same step."""
    return math.sin(math.tau * rear_cycle_value(f))


def two_bone_knee(hip, ankle, upper, lower, forward_projection):
    """Exact two-bone solution in 3D, then project its first two coordinates.

    The camera sees the knee bend mainly in depth. A small positive screen-X
    component follows the authored corridor travel, avoiding an outward bow.
    No bone scaling or target clamping is allowed: unreachable poses fail.
    """
    delta = tuple(b - a for a, b in zip(hip, ankle))
    distance = math.sqrt(sum(v * v for v in delta))
    if not abs(upper - lower) + 1e-5 < distance < upper + lower - 1e-5:
        raise ValueError(('unreachable fixed-length leg', distance, upper, lower))
    axis = tuple(v / distance for v in delta)
    raw = (forward_projection, 0.0, 1.0)
    dot = sum(a * b for a, b in zip(raw, axis))
    pole = tuple(a - dot * b for a, b in zip(raw, axis))
    pole_length = math.sqrt(sum(v * v for v in pole))
    pole = tuple(v / pole_length for v in pole)
    along = (upper * upper - lower * lower + distance * distance) / (2.0 * distance)
    height = math.sqrt(max(0.0, upper * upper - along * along))
    knee = tuple(h + along * a + height * p for h, a, p in zip(hip, axis, pole))
    return knee


def rear_boot_point(pose, point):
    """Project the unchanged boot asset around its current heel/toe pivot."""
    x, y = point
    pivot = pose['boot_pivot']
    angle = pose['boot_angle']
    c, s = math.cos(angle), math.sin(angle)
    dx = x - pivot
    xx = pivot + c * dx - s * y
    yy = s * dx + c * y
    origin = pose['boot_origin']
    scale = pose['boot_scale_ratio']
    return origin[0] + xx * scale, origin[1] + yy * scale


def rear_leg_pose(f, side):
    if side not in (-1, 1):
        raise ValueError(side)
    cfg = REAR_GAIT
    cycle, phase, start = rear_phase(f, side)

    def contact(cycle_start):
        frame = rear_frame_at_cycle(cycle_start + cfg['stance'] / 2.0)
        x, y, scale, _ = rear_contact_root(frame)
        return (x + side * cfg['lane'] * scale, y + 637.0 * scale), scale

    first, first_scale = contact(start)
    following, next_scale = contact(start + 1.0)
    lift = 0.0
    swing = 0.0
    stance = phase <= cfg['stance']
    if stance:
        world, boot_scale = first, first_scale
        if phase < .12:
            pivot = -10.0
            angle = cfg['heel_strike_angle'] * (1.0 - smooth(phase / .12))
            contact_kind = 'HEEL_STRIKE'
        elif phase > .43:
            pivot = 15.0
            angle = cfg['toe_off_angle'] * smooth((phase - .43) / (cfg['stance'] - .43))
            contact_kind = 'TOE_OFF'
        else:
            pivot, angle = 0.0, 0.0
            contact_kind = 'FLAT_SUPPORT'
    else:
        swing = (phase - cfg['stance']) / (1.0 - cfg['stance'])
        ease = smooth(swing)
        world = tuple(a + (b - a) * ease for a, b in zip(first, following))
        boot_scale = first_scale + (next_scale - first_scale) * ease
        lift = cfg['lift'] * math.sin(math.pi * swing) ** 2
        # Continuous toe-off to heel-strike orientation across the swing.
        angle = cfg['toe_off_angle'] + (cfg['heel_strike_angle'] - cfg['toe_off_angle']) * ease
        pivot = 15.0 + (-10.0 - 15.0) * ease
        contact_kind = 'SWING_PASSING'
    x, y, scale, _ = root_pose('rear', f)
    origin = ((world[0] - x) / scale, (world[1] - y) / scale - lift)
    theta = math.tau * rear_cycle_value(f)
    hip = (side * cfg['hip_lane'] + cfg['hip_sway'] * math.sin(theta),
           310.0 - cfg['hip_bob'] * (1.0 - math.cos(2.0 * theta))
           + side * cfg['hip_roll'] * math.sin(theta))
    pose = {'boot_origin': origin, 'boot_scale_ratio': boot_scale / scale,
            'boot_angle': angle, 'boot_pivot': pivot}
    ankle = rear_boot_point(pose, (0.0, -18.0))
    knee3 = two_bone_knee((*hip, 0.0), (*ankle, 0.0), cfg['upper_length'],
                          cfg['lower_length'], cfg['knee_forward_projection'])
    pose.update({'hip': hip, 'knee': knee3[:2], 'ankle': ankle, 'foot': origin,
                 'hip3': (*hip, 0.0), 'knee3': knee3, 'ankle3': (*ankle, 0.0),
                 'rest_bone_lengths': [cfg['upper_length'], cfg['lower_length']],
                 'stance': stance, 'cycle': cycle, 'phase': phase, 'swing': swing,
                 'contact_kind': contact_kind, 'contact_world': first,
                 'foot_world': (world[0], world[1] - lift * scale),
                 'contact_scale': boot_scale, 'lift': lift, 'view': 'rear', 'side': side,
                 'depth_order': world[1]})
    return pose


def leg_pose(view, f, side):
    if view == 'rear':
        return rear_leg_pose(f, side)
    return legacy_leg_pose(view, f, side)
