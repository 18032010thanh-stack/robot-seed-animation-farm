"""Instrument an unchanged native build to locate first self-intersections.

Creates a diagnostic scene, never changes source parameters, never renders,
and never opens or modifies the frozen native scene artifact.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace
from collections import Counter

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from volumetric.character import build_actor
from volumetric.props import build_bowl
from volumetric.camera import make_camera, set_camera
from volumetric.materials import make_materials, add_outline
from volumetric.face import build_face, set_expression
from research.cup_construction_r10d import family
from research.cup_contact_reassessment_r10d.inspect_native import enrich, check_pairs, triangle_crossings


def raw_geometry(points, faces, weights, matrix):
    mesh = bpy.data.meshes.new('Read-only diagnostic triangulation')
    mesh.from_pydata([tuple(p) for p in points], [], faces)
    mesh.calc_loop_triangles()
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    bpy.data.meshes.remove(mesh)
    names = sorted({k for w in weights for k in w})
    indices = {name: i for i, name in enumerate(names)}
    groups = [{indices[name]: value for name, value in w.items()} for w in weights]
    vertices = [matrix @ Vector(p) for p in points]
    obj = SimpleNamespace(vertex_groups=[SimpleNamespace(index=i, name=name) for i, name in enumerate(names)])
    geo = {'vertices': vertices, 'triangles': triangles, 'groups': groups,
           'tree': BVHTree.FromPolygons(vertices, triangles, all_triangles=True)}
    return enrich(obj, geo)


def main():
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--frame', type=int, default=7969)
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene; scene.render.resolution_x=1920; scene.render.resolution_y=1080
    materials = make_materials(); actor = build_actor(materials); bowl = build_bowl(materials)
    add_outline(actor['head'], .027); face = build_face(actor['head'], materials); camera = make_camera(scene)
    rows, context = [], {}
    original_cage, original_contact = family.build_connected_hand, family._contact_layers
    counts = {'L': 0, 'R': 0}

    def cage_wrapper(arm, rig, collection, material, suffix, wrist, elbow, basis, specs, **kwargs):
        counts[suffix] += 1
        batch = suffix+'_'+str(counts[suffix])
        inv = basis.transposed(); wrist = Vector(wrist)
        arm_loop = [inv @ (v.co-wrist) for v in arm.data.vertices[-20:]]
        roots = [inv @ (Vector(spec[1][0])-wrist) for spec in specs[:4]]
        context[suffix] = {'batch': batch, 'root_x_m': [p.x for p in roots],
            'root_y_m': [p.y for p in roots], 'root_z_m': [p.z for p in roots],
            'palm_column_fraction': [0., .24, .49, .73, 1.],
            'root_minus_previous_row_m': [p.y*(1.-.73) for p in roots],
            'dorsal_wrist_port_x_m': [arm_loop[i].x for i in range(11,20)],
            'volar_wrist_port_x_m': [arm_loop[i].x for i in range(9,0,-1)],
            'dorsal_wrist_port_z_m': [arm_loop[i].z for i in range(11,20)],
            'first_arm_ring_palm_roll_degrees': math.degrees(math.atan2(arm_loop[0].z,arm_loop[0].x)),
            'dorsal_wrist_x_decreases': sum(arm_loop[b].x<arm_loop[a].x for a,b in zip(range(11,19),range(12,20))),
            'thumb_segment_angles_degrees': []}
        points = [Vector(p) for p in specs[4][1]]
        directions = [(b-a).normalized() for a,b in zip(points,points[1:])]
        context[suffix]['thumb_segment_angles_degrees']=[math.degrees(a.angle(b)) for a,b in zip(directions,directions[1:])]
        obj = original_cage(arm,rig,collection,material,suffix,wrist,elbow,basis,specs,**kwargs)
        names = {g.index:g.name for g in obj.vertex_groups}
        weights = [{names[g.group]:g.weight for g in v.groups} for v in obj.data.vertices]
        geo = raw_geometry([v.co.copy() for v in obj.data.vertices], [tuple(p.vertices) for p in obj.data.polygons], weights, rig.matrix_world)
        obj.data.calc_loop_triangles()
        region_names=list(obj['gravity_surface_region_names'])
        attr=obj.data.attributes['gravity_surface_region']
        regions=[region_names[attr.data[t.polygon_index].value] for t in obj.data.loop_triangles]
        region_pairs=Counter(); local_examples=[]
        for i,j in geo['tree'].overlap(geo['tree']):
            if i>=j or set(geo['triangles'][i])&set(geo['triangles'][j]):continue
            aa=[geo['points64'][k] for k in geo['triangles'][i]]
            bb=[geo['points64'][k] for k in geo['triangles'][j]]
            hits,_=triangle_crossings(aa,bb)
            if hits:
                key=regions[i]+'/'+regions[j];region_pairs[key]+=1
                if len(local_examples)<12:
                    local_examples.append({'regions':key,'triangle_ids':[i,j],
                        'local_points_m':[[tuple(inv@(Vector(p)-wrist)) for p in [obj.data.vertices[k].co for k in geo['triangles'][q]]] for q in (i,j)]})
        rows.append({'batch':batch,'stage':'raw_connected_cage_before_subdivision_or_vertex_contact',
                     'context':dict(context[suffix]),'topology':geo['topology'],
                     'construction_region_pairs':dict(region_pairs),'construction_examples':local_examples,
                     'self':check_pairs(geo,geo,same=True,scene=scene)})
        print('RAW_GATE',batch,dict(region_pairs),flush=True)
        return obj

    def contact_wrapper(geometry,hand):
        suffix = 'L' if any(k.endswith('.L') for w in geometry['weights'] for k in w) else 'R'
        batch = context[suffix]['batch']
        for stage in ('subdivided_before_vertex_contact','after_vertex_contact'):
            if stage=='after_vertex_contact': original_contact(geometry,hand)
            geo=raw_geometry(geometry['points'],geometry['faces'],geometry['all_weights'],actor['rig'].matrix_world)
            rows.append({'batch':batch,'stage':stage,'topology':geo['topology'],
                         'self':check_pairs(geo,geo,same=True,scene=scene)})
        return geometry

    family.build_connected_hand = cage_wrapper
    family._contact_layers = contact_wrapper
    def callback(frame):
        set_camera(camera,frame,'cup'); set_expression(face,frame,'cup')
    family.bake_grasp_family(scene,camera,actor,bowl,frames=[args.frame],frame_callback=callback)
    result = {'status':'ISOLATED_ORDERED_CONSTRUCTION_STAGE_GATE_NOT_VISUAL_PASS',
              'source_frame':args.frame,'rows':rows,'local_render_calls':0,
              'anatomy_dimension_parameters_changed':0,'frozen_artifact_mutations':0,
              'family_sha256':hashlib.sha256(Path(family.__file__).read_bytes()).hexdigest(),
              'note':'L is built for near-hand support and again for final skin. The new continuous construction retains frozen dimension constants. No dense contact displacement follows subdivision.'}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    for row in rows:
        print('CONSTRUCTION_STAGE',row['batch'],row['stage'],row['self']['proper_crossing_pairs'],row['self']['semantic_pairs'],flush=True)
    for side,value in context.items():print('CAGE_CONTEXT',side,json.dumps(value),flush=True)


if __name__=='__main__':main()
