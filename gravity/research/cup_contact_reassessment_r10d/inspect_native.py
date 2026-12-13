"""Read-only independent topology/contact diagnosis of frozen CUP geometry.

No posing, fitting, mutation, mesh generation, or rendering is performed.
The double-precision plane/segment test is independent of Blender's
intersect_ray_tri used in the earlier native receipt.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from research.cup_bowl_r10.check_candidate import _geometry, _signed_distance
from research.cup_grasp_r10c.native_proof import _selected, _part
from research.cup_grasp_r10c.grasp_family import _ray_intervals
from volumetric.camera import projected_pixel

EPS = 2.e-6


def sub(a, b): return tuple(x-y for x, y in zip(a, b))
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def length(v): return math.sqrt(dot(v, v))
def unit(v):
    norm = length(v)
    return tuple(x/norm for x in v) if norm > 1.e-18 else (0., 0., 0.)
def mix(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))


def barycentric(point, triangle):
    a, b, c = triangle
    e, f, q = sub(b, a), sub(c, a), sub(point, a)
    ee, ef, ff, qe, qf = dot(e, e), dot(e, f), dot(f, f), dot(q, e), dot(q, f)
    denominator = ee*ff-ef*ef
    if abs(denominator) < 1.e-24: return None
    v, w = (ff*qe-ef*qf)/denominator, (ee*qf-ef*qe)/denominator
    return (1.-v-w, v, w)


def triangle_crossings(a, b):
    """Return proper interior edge/plane crossings; contacts are separate."""
    na, nb = unit(cross(sub(a[1], a[0]), sub(a[2], a[0]))), unit(cross(sub(b[1], b[0]), sub(b[2], b[0])))
    da = [dot(sub(p, b[0]), nb) for p in a]
    db = [dot(sub(p, a[0]), na) for p in b]
    if ((min(da) > EPS or max(da) < -EPS) or
        (min(db) > EPS or max(db) < -EPS)):
        return [], False
    if max(abs(x) for x in da+db) < EPS:
        return [], True
    result = []
    for polygon, plane_triangle, distances in ((a, b, da), (b, a, db)):
        for i in range(3):
            j = (i+1)%3
            if not ((distances[i] > EPS and distances[j] < -EPS) or
                    (distances[i] < -EPS and distances[j] > EPS)):
                continue
            t = distances[i]/(distances[i]-distances[j])
            point = mix(polygon[i], polygon[j], t)
            bary = barycentric(point, plane_triangle)
            if bary is not None and min(bary) > 1.e-7:
                result.append(point)
    return result, False


def label(obj, geo, triangle):
    values = Counter()
    names = {g.index: g.name for g in obj.vertex_groups}
    for index in triangle:
        for k, w in geo['groups'][index].items():
            name = names[k]
            if name not in bpy.data.objects['GravityV1Rig'].data.bones: continue
            if name.startswith('finger'): key = name.split('.')[0]
            elif name.startswith('thumb'): key = 'thumb'
            elif name.startswith('hand'): key = 'palm'
            elif name.startswith('forearm'): key = 'forearm'
            elif name.startswith('upper_arm'): key = 'upper_arm'
            else: key = name
            values[key] += w
    return values.most_common(1)[0][0] if values else 'prop'


def enrich(obj, geo):
    geo['points64'] = [tuple(float(x) for x in p) for p in geo['vertices']]
    geo['labels'] = [label(obj, geo, t) for t in geo['triangles']]
    edges, vertices = defaultdict(list), defaultdict(list)
    normals = []
    for index, tri in enumerate(geo['triangles']):
        a, b, c = (geo['points64'][i] for i in tri)
        normals.append(unit(cross(sub(b, a), sub(c, a))))
        for v in tri: vertices[v].append(index)
        for v, w in zip(tri, tri[1:]+tri[:1]):
            edges[tuple(sorted((v, w)))].append((index, 1 if v < w else -1))
    geo['edge_triangles'], geo['vertex_triangles'], geo['normals'] = edges, vertices, normals
    geo['topology'] = {
        'vertices': len(geo['vertices']), 'triangles': len(geo['triangles']),
        'boundary_edges': sum(len(x)==1 for x in edges.values()),
        'nonmanifold_edges': sum(len(x)!=2 for x in edges.values()),
        'same_direction_shared_edges': sum(len(x)==2 and x[0][1]==x[1][1] for x in edges.values()),
        'degenerate_triangles': sum(length(n)<.5 for n in normals),
    }
    return geo


def check_pairs(a, b, *, same=False, scene=None):
    overlaps = a['tree'].overlap(b['tree'])
    seen, rows, semantics, all_points, face_ids = set(), [], Counter(), [], [set(), set()]
    skipped_adjacent = coplanar = checked = 0
    for i, j in overlaps:
        if same:
            if i >= j: continue
            if set(a['triangles'][i]) & set(b['triangles'][j]):
                skipped_adjacent += 1; continue
        key = (i, j)
        if key in seen: continue
        seen.add(key)
        aa = [a['points64'][k] for k in a['triangles'][i]]
        bb = [b['points64'][k] for k in b['triangles'][j]]
        hits, coincident = triangle_crossings(aa, bb)
        checked += 1; coplanar += int(coincident)
        if hits:
            semantics[a['labels'][i]+'/'+b['labels'][j]] += 1
            all_points.extend(hits); face_ids[0].add(i); face_ids[1].add(j)
            if len(rows) < 12:
                rows.append({'triangle_a': i, 'triangle_b': j, 'label_a': a['labels'][i],
                             'label_b': b['labels'][j], 'interior_hits': len(hits)})
    pixels = [projected_pixel(scene, scene.camera, Vector(p))[:2] for p in all_points] if scene else []
    bounds = ([min(p[0] for p in pixels), min(p[1] for p in pixels),
               max(p[0] for p in pixels), max(p[1] for p in pixels)] if pixels else None)
    return {'proper_crossing_pairs': sum(semantics.values()), 'semantic_pairs': dict(semantics),
            'tested_bvh_overlapping_pairs': checked, 'shared_vertex_pairs_excluded': skipped_adjacent,
            'coplanar_candidates_not_counted_as_penetration': coplanar,
            'affected_triangles': [len(q) for q in face_ids], 'production_bounds_px': bounds,
            'examples': rows}


def winding(point, geo):
    total = 0.
    for tri in geo['triangles']:
        a, b, c = (sub(geo['points64'][i], point) for i in tri)
        la, lb, lc = length(a), length(b), length(c)
        numerator = dot(a, cross(b, c))
        denominator = la*lb*lc+dot(a, b)*lc+dot(b, c)*la+dot(c, a)*lb
        total += 2.*math.atan2(numerator, denominator)
    return total/(4.*math.pi)


def nearest_feature(point, geo):
    nearest, normal, index, distance = geo['tree'].find_nearest(Vector(point))
    tri = geo['triangles'][index]
    bary = barycentric(tuple(nearest), [geo['points64'][v] for v in tri])
    active = [tri[i] for i, w in enumerate(bary) if w > 1.e-4]
    if len(active) == 1:
        kind = 'vertex'; v = active[0]
        incident = geo['vertex_triangles'][v]
        weighted = []
        for face in incident:
            ids = geo['triangles'][face]; other = [i for i in ids if i != v]
            u, w = (sub(geo['points64'][i], geo['points64'][v]) for i in other)
            angle = math.atan2(length(cross(u, w)), dot(u, w))
            weighted.append(tuple(x*angle for x in geo['normals'][face]))
        pseudo = unit(tuple(sum(v[k] for v in weighted) for k in range(3)))
    elif len(active) == 2:
        kind = 'edge'; incident = [q[0] for q in geo['edge_triangles'][tuple(sorted(active))]]
        pseudo = unit(tuple(sum(geo['normals'][q][k] for q in incident) for k in range(3)))
    else:
        kind = 'face'; incident = [index]; pseudo = geo['normals'][index]
    delta = sub(point, tuple(nearest))
    return {'nearest_feature': kind, 'nearest_triangle': index, 'barycentric': bary,
            'unsigned_distance_m': distance, 'returned_face_normal_dot': dot(delta, tuple(normal)),
            'angle_weighted_feature_normal_dot': dot(delta, pseudo),
            'incident_face_count': len(incident),
            'incident_normal_dot_range': [min(dot(delta, geo['normals'][q]) for q in incident),
                                         max(dot(delta, geo['normals'][q]) for q in incident)],
            'winding_number': winding(point, geo)}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene = bpy.context.scene
    rows = []
    for frame in (7962, 7969, 7975):
        scene.frame_set(frame); bpy.context.view_layer.update()
        objects = {s: bpy.data.objects['GravityArmHand.'+s.upper()] for s in ('l', 'r')}
        geos = {s: enrich(o, _geometry(o)) for s, o in objects.items()}
        prop_obj = bpy.data.objects['GravityGoldBowlClosedShell']
        prop = enrich(prop_obj, _geometry(prop_obj))
        row = {'frame': frame, 'topology': {s: g['topology'] for s, g in geos.items()},
               'bowl_topology': prop['topology'],
               'inter_hand': check_pairs(geos['l'], geos['r'], scene=scene),
               'self_intersections': {s: check_pairs(g, g, same=True, scene=scene) for s, g in geos.items()},
               'hand_bowl': {s: check_pairs(g, prop, scene=scene) for s, g in geos.items()},
               'flagged_point_features': []}
        probes = (('l', 6513, 'r'), ('l', 5231, 'r')) if frame == 7962 else ((('l', 2462, 'r'),) if frame == 7969 else (('r', 14270, 'bowl'),))
        for side, vertex, other in probes:
            obstacle = prop if other == 'bowl' else geos[other]
            row['flagged_point_features'].append({'hand': side, 'vertex': vertex, 'other': other,
                **nearest_feature(geos[side]['points64'][vertex], obstacle)})
        rows.append(row)
        print('CONTACT_REASSESSMENT_FRAME', frame, json.dumps({
            'inter_hand': row['inter_hand']['proper_crossing_pairs'],
            'self': {s: v['proper_crossing_pairs'] for s, v in row['self_intersections'].items()},
            'bowl': {s: v['proper_crossing_pairs'] for s, v in row['hand_bowl'].items()},
            'features': row['flagged_point_features']}), flush=True)
    receipt = {'status': 'INDEPENDENT_READ_ONLY_REASSESSMENT_NOT_GEOMETRY_REPAIR',
        'frozen_scene': bpy.data.filepath,
        'frozen_scene_sha256': hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'rows': rows, 'plane_distance_epsilon_m': EPS,
        'method': 'double precision plane signs, proper segment-plane intersection and barycentric containment; shared-vertex adjacency excluded in self tests; angle-weighted nearest-feature normal and solid-angle winding',
        'local_render_calls': 0, 'mesh_or_pose_mutations': 0,
        'limitations': ['Coplanar contact candidates are recorded separately and are not classified as penetration.',
                       'This is a diagnosis on3riskframes, not full41contact certification or an image/motion gate.'],
        'primary_sources': [
            'https://github.com/blender/blender/blob/main/source/blender/python/mathutils/mathutils_geometry.cc',
            'https://docs.blender.org/api/main/mathutils.geometry.html',
            'https://doc.cgal.org/latest/Polygon_mesh_processing/classCGAL_1_1Side__of__triangle__mesh.html',
            'https://www2.imm.dtu.dk/pubdb/pubs/3578-full.html',
            'https://libigl.github.io/tutorial/#signed-distance'],
        'G1': False, 'G2': False}
    Path(args.output).write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__': main()
