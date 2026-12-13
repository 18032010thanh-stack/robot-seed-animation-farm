"""C1 centreline and transported section construction for retained V1 cages.

This changes skin construction, not rig bone lengths, scene staging, camera
or dimensions. No collision validity is implied by smoothness alone.
"""
from __future__ import annotations

import math
from mathutils import Matrix, Vector

from volumetric import character as native


VERSION = 'R10D_ORDERED_PORT_CONTINUOUS_SWEEP_1'


def frame(axis, preferred):
    y = Vector(axis).normalized()
    x = Vector(preferred)-y*Vector(preferred).dot(y)
    if x.length < 1.e-8:
        alternate = Vector((0., 0., 1.)) if abs(y.z) < .8 else Vector((1., 0., 0.))
        x = alternate-y*alternate.dot(y)
    x.normalize()
    z = x.cross(y).normalized()
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))


def tangents(points, first=None, last=None):
    """Shared unit tangent at every knot, bounded Hermite handles per span."""
    points = [Vector(p) for p in points]
    axes = [(b-a).normalized() for a, b in zip(points, points[1:])]
    result = [Vector(first).normalized() if first is not None else axes[0]]
    for a, b in zip(axes, axes[1:]):
        direction = a+b
        if direction.length < 1.e-7:
            raise RuntimeError('A 180-degree skeleton reversal has no valid tubular sweep')
        result.append(direction.normalized())
    result.append(Vector(last).normalized() if last is not None else axes[-1])
    return result


def sample(points, knot_axes, segment, t, tension=.72):
    """Cubic Hermite span with a shared tangent direction at each joint."""
    a, b = Vector(points[segment]), Vector(points[segment+1])
    distance = (b-a).length
    before = (a-Vector(points[segment-1])).length if segment else distance
    after = (Vector(points[segment+2])-b).length if segment+2 < len(points) else distance
    ma = Vector(knot_axes[segment])*min(before, distance)*tension
    mb = Vector(knot_axes[segment+1])*min(after, distance)*tension
    t2, t3 = t*t, t*t*t
    point = (2*t3-3*t2+1)*a+(t3-2*t2+t)*ma+(-2*t3+3*t2)*b+(t3-t2)*mb
    derivative = (6*t2-6*t)*a+(3*t2-4*t+1)*ma+(-6*t2+6*t)*b+(3*t2-2*t)*mb
    if derivative.length < 1.e-9:
        raise RuntimeError('Collapsed C1 sweep tangent')
    return point, derivative.normalized()


def transport(axes, initial):
    """Rotation-minimising frames, with an exact authored boundary frame."""
    result = [frame(axes[0], initial.col[0])]
    for axis in axes[1:]:
        previous = result[-1]
        rotation = previous.col[1].rotation_difference(Vector(axis).normalized())
        result.append(frame(axis, rotation @ previous.col[0]))
    return result


def arm_loft(name, points, bone_names, radius_keys, material, rig, collection,
             wrist_basis, sides=20):
    """Retain V1 arm knots/radii; transport backwards from the palm frame."""
    points = [Vector(p) for p in points]
    axes = tangents(points, last=wrist_basis.col[1])
    centers, sampled_axes, radii, weights = [], [], [], []
    for segment, (a, b) in enumerate(zip(points, points[1:])):
        for t in (0., .10, .28, .50, .74, .90, 1.):
            if segment and t == 0.:
                continue
            center, axis = sample(points, axes, segment, t)
            centers.append(center); sampled_axes.append(axis)
            r0, r1 = radius_keys[segment], radius_keys[segment+1]
            fullness = 1.+(.08 if segment == 0 else .14)*math.sin(math.pi*t)
            radial = [(x+(y-x)*t)*fullness for x, y in zip(r0, r1)]
            # Same retained wrist flattening, applied coherently by section.
            taper = native._ease((t-.55)/.45) if segment == 1 else 0.
            radial[0] *= 1.-.0625*taper
            radial[1] *= 1.-.442857142857*taper
            radii.append(tuple(radial))
            own = bone_names[segment]
            blend = {own: 1.}
            if segment > 0 and t < .24:
                w = .5*(1.-t/.24)
                blend = {own: 1.-w, bone_names[segment-1]: w}
            if segment < len(bone_names)-1 and t > .76:
                w = .5*(t-.76)/.24
                blend = {own: 1.-w, bone_names[segment+1]: w}
            weights.append(blend)
    # Backward transport controls roll; axes still point toward the hand.
    section_frames = list(reversed(transport(list(reversed(sampled_axes)), wrist_basis)))
    section_frames[-1] = wrist_basis.copy()
    obj = native._loft(name, centers, radii, weights, material, rig, collection,
                       sides=sides, caps=True, kind='ordered_continuous_arm_sweep',
                       section_frames=section_frames)
    obj['gravity_wrist_profile_already_flattened'] = True
    obj['gravity_sweep_construction'] = VERSION
    return obj
