"""Literal V1 transport/tangent functions; runtime math only."""
import math
from mathutils import Matrix,Vector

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


def transport(axes, initial):
    """Rotation-minimising frames, with an exact authored boundary frame."""
    result = [frame(axes[0], initial.col[0])]
    for axis in axes[1:]:
        previous = result[-1]
        rotation = previous.col[1].rotation_difference(Vector(axis).normalized())
        result.append(frame(axis, rotation @ previous.col[0]))
    return result
