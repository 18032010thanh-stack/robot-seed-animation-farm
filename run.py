"""WILLFORGE. The single steady right-facing run cycle, in side view.

Coordinates are complex (right + down*j). Distance is travelled along a flat
surface. The caller owns placement. One step = 80 units, one cycle = 160.
"""
from math import cos, sin, pi, radians, sqrt, tau

STEP = 80
SPEED = 240


def _down(deg, length):
    a = radians(deg)
    return complex(length * sin(a), length * cos(a))


def _curve(a, b, c, d, t):
    u = 1 - t
    return u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d


def _hinge(a, b, length, sign):
    v = b - a
    height = sqrt(max(0, length**2 - abs(v)**2 / 4))
    return (a+b)/2 + v*1j*sign*height / max(.00001, abs(v))


def pose(distance, ground=0, origin=0):
    """Return world joints. At native speed use pose(frame * SPEED / 60)."""
    phase = (distance / STEP) % 2
    x = origin + distance
    load = (cos(tau * (phase % 1 - .205)) + 1) * .5
    hip = complex(x, ground - 60.65 - 5.45 * (1 - load))
    shoulder = hip + _down(163 + 2*sin(phase*tau), 37)
    joints = dict(hip=hip, shoulder=shoulder, head=shoulder+3-19j)
    support = 52 / STEP
    lead = 52 * .49
    for i, side in enumerate(('front_', 'back_')):
        u = (phase + i) % 2
        if u < support:
            f = max(0, (u/support - .7)/.3)
            angle = .58 * f*f*(3-2*f)
            offset = complex(lead-u*STEP, -3-10*sin(angle))
        else:
            v = (u-support)/(2-support)
            a = complex(lead-52, -3-10*sin(.58))
            b = complex(lead, -3)
            if v < .66:
                offset = _curve(a, a-26-20j, -7-36j, 18-21j, v/.66)
            else:
                offset = _curve(18-21j, 30.88-13.27j, b+14, b, (v-.66)/.34)
            f = min(1, max(0, (v-.26)/.64))
            angle = .58*(1-f*f*(3-2*f)) + .53*sin(pi*v)**2
        ankle = complex(x, ground) + offset
        arm = -14 - 46*cos(pi*(u-.08))
        wrist = shoulder + (_down(arm, 27) + _down(arm+74+12*sin(pi*(u-.08)-.55), 27))
        joints[side+'knee'] = _hinge(hip, ankle, 34, -1)
        joints[side+'ankle'] = ankle
        joints[side+'toe'] = ankle + 10*complex(cos(angle), sin(angle))
        joints[side+'elbow'] = _hinge(shoulder, wrist, 27, 1)
        joints[side+'wrist'] = wrist
    return joints
