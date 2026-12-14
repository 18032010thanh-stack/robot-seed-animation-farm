"""Read-only classification of retained CUP construction failures.

No fitting, pose edits, geometry construction, save, or render is performed.
Proper triangle crossings remain failures even when their meshes are hidden
from camera rays. Limited opaque-art ray tests establish geometric occlusion
only; they cannot certify source-image matching, shadows or final rendering.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(GRAVITY), str(GRAVITY/'legacy_contours')]

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from research.cup_r11_sequence.entry import scene_frame
from research.cup_contact_reassessment_r10d.inspect_native import triangle_crossings

FRAMES = (7962, 7969)
PAIRS = (('l', 'r'), ('l', 'head'), ('r', 'head'), ('l', 'bowl'), ('r', 'bowl'), ('head', 'bowl'))
OBJECTS = {'l': 'GravityArmHand.L', 'r': 'GravityArmHand.R',
           'head': 'GravityHeadVolume', 'bowl': 'GravityGoldBowlClosedShell'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def label(name):
    if name.startswith('finger'):
        return name.split('.')[0]
    if name.startswith('thumb'):
        return 'thumb'
    if name.startswith('hand'):
        return 'palm'
    if name.startswith('forearm'):
        return 'forearm'
    if name.startswith('upper_arm'):
        return 'upper_arm'
    return name


def geometry(obj, rig=None, semantic=False):
    deps = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(deps)
    mesh = evaluated.to_mesh()
    matrix = evaluated.matrix_world if rig is None else rig.matrix_world.inverted() @ evaluated.matrix_world
    points = [matrix @ v.co for v in mesh.vertices]
    triangles, labels = [], []
    names = {g.index: g.name for g in obj.vertex_groups}
    bones = set(rig.data.bones.keys()) if rig else set()
    for face in mesh.polygons:
        weights = Counter()
        if semantic:
            for index in face.vertices:
                for group in mesh.vertices[index].groups:
                    name = names.get(group.group)
                    if name in bones:
                        weights[label(name)] += group.weight
        region = weights.most_common(1)[0][0] if weights else obj.name
        vertices = tuple(face.vertices)
        for index in range(1, len(vertices)-1):
            triangles.append((vertices[0], vertices[index], vertices[index+1]))
            labels.append(region)
    evaluated.to_mesh_clear()
    return {'points': points, 'triangles': triangles, 'labels': labels,
            'tree': BVHTree.FromPolygons(points, triangles, all_triangles=True)}


def flags(obj):
    return {'object': obj.name, 'hide_render': bool(obj.hide_render),
        'visible_camera': bool(obj.visible_camera), 'visible_shadow': bool(obj.visible_shadow),
        'visible_diffuse': bool(obj.visible_diffuse), 'visible_glossy': bool(obj.visible_glossy),
        'construction_role': obj.get('gravity_r11_construction_role'),
        'materials': [m.name for m in obj.data.materials if m]}


def pixel(scene, world):
    q = world_to_camera_view(scene, scene.camera, world)
    return [float(q.x*1920.), float((1.-q.y)*1080.)]


def check_pair(a, b, scene, rig):
    semantics = Counter()
    witnesses = []
    coplanar = 0
    for i, j in a['tree'].overlap(b['tree']):
        pa = [a['points'][v] for v in a['triangles'][i]]
        pb = [b['points'][v] for v in b['triangles'][j]]
        hits, coincident = triangle_crossings(pa, pb)
        coplanar += int(coincident)
        if not hits:
            continue
        semantics[a['labels'][i]+'/'+b['labels'][j]] += 1
        centre = Vector(tuple(sum(p[k] for p in hits)/len(hits) for k in range(3)))
        world = rig.matrix_world @ centre
        witnesses.append({'triangle_pair': [i, j], 'regions': [a['labels'][i], b['labels'][j]],
                          'world': list(world), 'pixel': pixel(scene, world),
                          'proper_edge_plane_hits': len(hits)})
    bounds = None
    if witnesses:
        points = np.array([w['pixel'] for w in witnesses])
        bounds = [*points.min(axis=0).tolist(), *points.max(axis=0).tolist()]
    return {'proper_crossing_pairs': sum(semantics.values()), 'semantic_pairs': dict(semantics),
            'coplanar_candidates_not_counted': coplanar, 'projected_witness_bounds_px': bounds,
            'witnesses': witnesses}


def opaque_native_art(obj):
    if not (obj.get('gravity_r12_owner') or obj.get('gravity_r13_owner')):
        return False
    # Native Canvas uses Transparent/Emission mixing. Check the actual
    # alpha source, including gradient endpoints, before treating a surface
    # as opaque. Omit semitransparent contour/glow elements from this test.
    for material in obj.data.materials:
        if material is None or not material.use_nodes:
            return False
        mixers = [n for n in material.node_tree.nodes if n.bl_idname == 'ShaderNodeMixShader']
        if len(mixers) != 1:
            return False
        factor = mixers[0].inputs[0]
        if factor.is_linked:
            source = factor.links[0].from_node
            if source.bl_idname != 'ShaderNodeValToRGB' or any(e.color[3] < .99999 for e in source.color_ramp.elements):
                return False
        elif float(factor.default_value) < .99999:
            return False
    return True


def camera_supports(scene):
    supports = []
    for obj in scene.objects:
        if obj.hide_render or not obj.visible_camera or obj.type != 'MESH':
            continue
        if obj.name not in (OBJECTS['head'], OBJECTS['bowl']) and not opaque_native_art(obj):
            continue
        supports.append({'object': obj.name, 'domain': obj.get('gravity_art_domain', obj.name),
                         'tree': geometry(obj)['tree']})
    return supports


def camera_classification(scene, supports, witnesses):
    camera = scene.camera.matrix_world.translation.copy()
    first = Counter()
    in_front, at_surface, behind, missing, outside = 0, 0, 0, 0, 0
    examples = []
    gaps = []
    for witness in witnesses:
        x, y = witness['pixel']
        if not (0. <= x < 1920. and 0. <= y < 1080.):
            outside += 1
            continue
        target = Vector(witness['world'])
        ray = target-camera
        distance = ray.length
        ray.normalize()
        candidates = []
        for support in supports:
            location, normal, index, hit_distance = support['tree'].ray_cast(camera, ray, 20.)
            if location is not None:
                candidates.append((hit_distance, support['object'], support['domain']))
        if not candidates:
            missing += 1
            continue
        hit_distance, name, domain = min(candidates)
        first[domain] += 1
        gap = distance-hit_distance
        gaps.append(gap)
        if gap > .001:
            in_front += 1
            classification = 'opaque_camera_support_in_front_of_hidden_crossing'
        elif gap < -.001:
            behind += 1
            classification = 'crossing_ahead_of_sampled_camera_support_but_construction_camera_hidden'
        else:
            at_surface += 1
            classification = 'crossing_within_1mm_of_sampled_camera_support'
        if len(examples) < 8:
            examples.append({'pixel': witness['pixel'], 'regions': witness['regions'],
                'nearest_opaque_object': name, 'nearest_opaque_domain': domain,
                'ray_distance_gap_m': gap, 'classification': classification})
    return {'queried_proper_crossing_witnesses': len(witnesses), 'outside_image': outside,
        'opaque_support_in_front': in_front, 'within_1mm_of_opaque_support': at_surface,
        'crossing_ahead_of_sampled_support': behind, 'no_sampled_support': missing,
        'first_opaque_domains': dict(first),
        'distance_gap_range_m': [min(gaps), max(gaps)] if gaps else None,
        'examples': examples,
        'scope': 'Geometric first hit among opaque native art, head and bowl; excludes transparent steam, full shader evaluation, secondary rays and source-image appearance.'}


def art_contact(scene, geos):
    rows = []
    # This separately tests actual camera-visible hand artwork; it does not
    # substitute an art-only result for the failed physical construction gate.
    for obj in scene.objects:
        if (obj.hide_render or not obj.visible_camera
            or obj.get('gravity_art_domain') not in {'hand_l', 'hand_r', 'hook_l'}):
            continue
        art = geometry(obj)
        for other in ('head', 'bowl'):
            count, coplanar = 0, 0
            for i, j in art['tree'].overlap(geos[other]['tree']):
                hits, coincidence = triangle_crossings(
                    [art['points'][v] for v in art['triangles'][i]],
                    [geos[other]['points'][v] for v in geos[other]['triangles'][j]])
                coplanar += int(coincidence)
                count += bool(hits)
            rows.append({'art_object': obj.name, 'domain': obj['gravity_art_domain'],
                         'other': other, 'proper_crossing_pairs': count,
                         'coplanar_candidates_not_counted': coplanar})
    return {'proper_crossing_pairs': sum(r['proper_crossing_pairs'] for r in rows),
            'rows': rows, 'scope': 'Visible hand/hook art against actual head and bowl only; not physical contact certification.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--r12', required=True, type=Path)
    parser.add_argument('--r13', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    report = {'status': 'READ_ONLY_CONSTRUCTION_VISIBILITY_CLASSIFICATION_NO_GATE_CHANGE',
        'inputs': {'r12': {'sha256': sha(args.r12)}, 'r13': {'sha256': sha(args.r13)}},
        'frames': [], 'local_render_calls': 0, 'mesh_pose_or_material_mutations': 0,
        'G1': False, 'G2': False, 'G3': False}
    cached_witnesses = {}
    for version, path in (('r12', args.r12), ('r13', args.r13)):
        bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), use_scripts=False)
        scene = next(s for s in bpy.data.scenes if s.get('pipeline', '').startswith('GRAVITY_V1_CUP_R1'))
        bpy.context.window.scene = scene
        rig = bpy.data.objects['GravityV1Rig']
        for frame in FRAMES:
            scene_frame(frame)
            objects = {key: bpy.data.objects[name] for key, name in OBJECTS.items()}
            row = {'version': version, 'frame': frame,
                   'object_flags': {key: flags(obj) for key, obj in objects.items()}}
            if version == 'r12':
                local = {key: geometry(obj, rig, semantic=key in ('l', 'r')) for key, obj in objects.items()}
                pairs = {}
                for a, b in PAIRS:
                    result = check_pair(local[a], local[b], scene, rig)
                    cached_witnesses[(frame, a+'/'+b)] = result.pop('witnesses')
                    pairs[a+'/'+b] = result
                row['construction_pairs'] = pairs
            supports = camera_supports(scene)
            row['camera_ray_opaque_support_inventory'] = [{k: v for k, v in s.items() if k != 'tree'} for s in supports]
            row['construction_witness_camera_classification'] = {
                a+'/'+b: camera_classification(scene, supports, cached_witnesses[(frame, a+'/'+b)]) for a, b in PAIRS}
            world_obstacles = {key: geometry(objects[key]) for key in ('head', 'bowl')}
            row['visible_art_head_bowl_crossings'] = art_contact(scene, world_obstacles)
            report['frames'].append(row)
            print('CUP_CONSTRUCTION_VISIBILITY', json.dumps({'version': version, 'frame': frame,
                'construction': {k: v['proper_crossing_pairs'] for k, v in row.get('construction_pairs', {}).items()},
                'hand_camera_visible': {k: row['object_flags'][k]['visible_camera'] for k in ('l', 'r')},
                'visible_art_crossings': row['visible_art_head_bowl_crossings']['proper_crossing_pairs']}), flush=True)
    report['limitations'] = [
        'Proper physical surface crossings remain failed construction; camera invisibility does not turn them into projection overlap or passing contact.',
        'Head relief and shallow vessel depth are authored illustrative models; the source does not determine their hidden thickness.',
        'Opaque camera first-hit results cannot prove lighting, shadow or transparent-layer correctness.',
        'R13 construction equality to R12 was already checked at all evaluated head/bowl/hand vertices and bones in its build receipt.',
        'No staging correction is authorized by counts alone; actual source/native image review is still required.']
    args.out.write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
