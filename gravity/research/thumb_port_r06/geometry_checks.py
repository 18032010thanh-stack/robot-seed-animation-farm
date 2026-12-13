"""Native evaluated-surface checks, shared with the private grasp diagnosis."""
import collections
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
rig=None
def geometry(ob):
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    me.calc_loop_triangles()
    M = ev.matrix_world
    v = [M @ x.co for x in me.vertices]
    t = [tuple(x.vertices) for x in me.loop_triangles]
    groups = [{ob.vertex_groups[g.group].name: g.weight for g in x.groups} for x in me.vertices]
    ev.to_mesh_clear()
    return {'v': v, 't': t, 'g': groups, 'tree': BVHTree.FromPolygons(v, t, all_triangles=True), 'matrix_world': list(map(list, M))}

def inside(tree, point):
    answers = []
    for xyz in [(0.813172, 0.271913, 0.514931), (-0.361827, 0.921763, 0.140229), (0.22391, -0.41878, 0.88092)]:
        origin = point.copy()
        direction = Vector(xyz).normalized()
        count = 0
        for _ in range(40):
            hit, _, _, _ = tree.ray_cast(origin, direction, 10)
            if hit is None:
                break
            count += 1
            origin = hit + direction * 1e-05
        answers.append(bool(count % 2))
    return answers

def region(g):
    boneweights = {n: w for n, w in g.items() if n in rig.data.bones}
    n = max(boneweights, key=boneweights.get)
    if n.startswith('finger'):
        return n.split('.')[0]
    if n.startswith('thumb.'):
        return 'thumb'
    if n.startswith('hand.'):
        return 'palm'
    if n.startswith('forearm'):
        return 'forearm'
    if n.startswith('upper_arm'):
        return 'upper_arm'
    return n

def crossings(g, limit=1000):
    counts = collections.Counter()
    n = 0
    examples = []
    for ia, ib in g['tree'].overlap(g['tree']):
        a, b = (g['t'][ia], g['t'][ib])
        if ia >= ib or set(a).intersection(b):
            continue
        A = [g['v'][i] for i in a]
        B = [g['v'][i] for i in b]
        hit = None
        for points, tri in [(A, B), (B, A)]:
            for p, q in zip(points, points[1:] + points[:1]):
                d = q - p
                length = d.length
                if length < 1e-09:
                    continue
                h = intersect_ray_tri(*tri, d.normalized(), p, True)
                if h is not None and 2e-05 < (h - p).length < length - 2e-05:
                    hit = h
                    break
            if hit is not None:
                break
        if hit is not None:
            ra = collections.Counter((region(g['g'][i]) for i in a)).most_common(1)[0][0]
            rb = collections.Counter((region(g['g'][i]) for i in b)).most_common(1)[0][0]
            key = ' / '.join(sorted([ra, rb]))
            counts[key] += 1
            n += 1
            if len(examples) < 12:
                examples.append({'regions': key, 'triangle_a': ia, 'triangle_b': ib, 'position': list(hit)})
            if n >= limit:
                break
    return {'proper_crossings_up_to_limit': n, 'limit': limit, 'truncated': n >= limit, 'region_pairs': dict(counts), 'examples': examples}
