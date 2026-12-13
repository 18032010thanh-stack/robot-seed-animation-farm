"""Native construction/contact/save replay gates. Builds only, never renders."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.path.insert(0,str(GRAVITY))

from volumetric.character import build_actor
from volumetric.props import build_bowl
from volumetric.materials import make_materials,add_outline
from volumetric.face import build_face,set_expression
from volumetric.camera import make_camera,set_camera,projected_pixel
from volumetric.cup_stage import cup_state
from research.cup_bowl_r10.check_candidate import _geometry
from research.cup_grasp_r10c.native_proof import (capture,compare_capture,volume,
    make_inspection_cameras,alternate_geometry,_selected)
from research.cup_contact_reassessment_r10d.inspect_native import enrich,check_pairs
from research.cup_contact_reassessment_r10d.inspect_construction_stages import raw_geometry
from research.cup_construction_r10d import family


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bbox(scene,camera,points):
    pixels=[projected_pixel(scene,camera,p)[:2] for p in points]
    return [min(p[0] for p in pixels),min(p[1] for p in pixels),
            max(p[0] for p in pixels),max(p[1] for p in pixels)]


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    p.add_argument('--frames',default='7962,7969,7975')
    p.add_argument('--full',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=list(range(7954,7995)) if args.full else sorted({int(f) for f in args.frames.split(',')})
    out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100;scene.render.fps=30
    materials=make_materials();actor=build_actor(materials);bowl=build_bowl(materials)
    add_outline(actor['head'],.027);face=build_face(actor['head'],materials)
    camera=make_camera(scene);raw_rows=[];subdiv_rows=[]
    original_cage,original_contact=family.build_connected_hand,family._contact_layers

    def inspect_cage(*positional,**kwargs):
        obj=original_cage(*positional,**kwargs)
        names={g.index:g.name for g in obj.vertex_groups}
        weights=[{names[g.group]:g.weight for g in v.groups} for v in obj.data.vertices]
        geo=raw_geometry([v.co.copy() for v in obj.data.vertices],
            [tuple(p.vertices) for p in obj.data.polygons],weights,actor['rig'].matrix_world)
        row={'frame':scene.frame_current,'side':positional[4],
             'stage':'raw_cage_after_coherent_control_contact',
             'topology':geo['topology'],'self':check_pairs(geo,geo,same=True,scene=scene)}
        raw_rows.append(row)
        print('RAW_CONSTRUCTION_GATE',row['frame'],row['side'],row['self']['proper_crossing_pairs'],flush=True)
        return obj

    def inspect_subdivision(geometry,hand):
        geometry=original_contact(geometry,hand)
        side='L' if any(k.endswith('.L') for w in geometry['weights'] for k in w) else 'R'
        geo=raw_geometry(geometry['points'],geometry['faces'],geometry['all_weights'],actor['rig'].matrix_world)
        row={'frame':scene.frame_current,'side':side,'stage':'subdivision_after_control_contact',
             'topology':geo['topology'],'self':check_pairs(geo,geo,same=True,scene=scene),
             'post_subdivision_vertices_moved':0}
        subdiv_rows.append(row)
        print('SUBDIV_CONSTRUCTION_GATE',row['frame'],side,row['self']['proper_crossing_pairs'],flush=True)
        return geometry

    family.build_connected_hand=inspect_cage;family._contact_layers=inspect_subdivision
    def callback(frame):set_camera(camera,frame,'cup');set_expression(face,frame,'cup')
    state=family.bake_grasp_family(scene,camera,actor,bowl,frames=frames,frame_callback=callback)
    measured=[];expected={};previous_bones=None
    maximum_step={'degrees':0.,'frame':None,'bone':None}
    native_names=[actor['rig'].name,bowl['root'].name,actor['head'].name,camera.name,
                  'GravityArmHand.L','GravityArmHand.R']
    exact_faces={};previous_vertices=None;maximum_step_geometry={'m':0.,'frame':None,'side':None}
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update()
        hands={side:enrich(bpy.data.objects['GravityArmHand.'+side],_geometry(bpy.data.objects['GravityArmHand.'+side])) for side in ('L','R')}
        prop=enrich(bowl['body'],_geometry(bowl['body']));head=enrich(actor['head'],_geometry(actor['head']))
        stage=cup_state(frame)
        root=Matrix.Translation(Vector(stage['actor_offset']))@Matrix.Rotation(stage['actor_yaw'],4,'Z')
        row={'frame':frame,'inter_hand':check_pairs(hands['L'],hands['R'],scene=scene),
             'hand_head':{s:check_pairs(g,head,scene=scene) for s,g in hands.items()},
             'hand_bowl':{s:check_pairs(g,prop,scene=scene) for s,g in hands.items()},
             'bowl_head':check_pairs(prop,head,scene=scene),
             'native_replayed_self':{s:check_pairs(g,g,same=True,scene=scene) for s,g in hands.items()},
             'root_matrix_error':max(abs(actor['rig'].matrix_world[r][c]-root[r][c]) for r in range(4) for c in range(4)),
             'camera_position_error_m':(camera.location-Vector(stage['camera']['position'])).length,
             'bowl_center_error_px':(Vector(projected_pixel(scene,camera,bowl['root'].matrix_world.translation)[:2])-Vector(stage['source_targets']['bowl_center_estimate_px'])).length,
             'head_volume_m3':volume(head),'hand_bounds_px':{},'finger_bounds_px':{},
             'topology_hashes':{s:hashlib.sha256(json.dumps(g['triangles']).encode()).hexdigest() for s,g in hands.items()}}
        forward=camera.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
        depths=[(p-camera.location).dot(forward) for p in head['vertices']]
        row['head_depth_span_m']=max(depths)-min(depths)
        for side,g in hands.items():
            obj=bpy.data.objects['GravityArmHand.'+side]
            ids=_selected(obj,g,('hand.','finger','thumb.'))
            row['hand_bounds_px'][side]=bbox(scene,camera,[g['vertices'][i] for i in ids])
            ids=_selected(obj,g,('finger',))
            row['finger_bounds_px'][side]=bbox(scene,camera,[g['vertices'][i] for i in ids])
        measured.append(row)
        expected[frame]=capture(scene,native_names)
        bones={b.name:b.matrix.to_quaternion() for b in actor['rig'].pose.bones}
        if previous_bones is not None:
            for name,rotation in bones.items():
                angle=math.degrees(previous_bones[name].rotation_difference(rotation).angle);angle=min(angle,360.-angle)
                if angle>maximum_step['degrees']:maximum_step={'degrees':angle,'frame':frame,'bone':name}
        if previous_vertices is not None:
            for side,g in hands.items():
                distance=max((a-b).length for a,b in zip(previous_vertices[side],g['vertices']))
                if distance>maximum_step_geometry['m']:maximum_step_geometry={'m':distance,'frame':frame,'side':side}
        previous_bones=bones;previous_vertices={s:g['vertices'] for s,g in hands.items()}
        print('NATIVE_CONTACT_GATE',frame,json.dumps({
            'inter_hand':row['inter_hand']['proper_crossing_pairs'],
            'head':{s:g['proper_crossing_pairs'] for s,g in row['hand_head'].items()},
            'bowl':{s:g['proper_crossing_pairs'] for s,g in row['hand_bowl'].items()}}),flush=True)
    inspection=make_inspection_cameras(scene,camera,actor['head'])
    scene.frame_start,scene.frame_end=7954,7994
    path=out/'cup_construction_r10d_native.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    family_receipt=state['receipt'];camera_name=camera.name;head_name=actor['head'].name
    bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene
    replay=[]
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update()
        replay.append({'frame':frame,**compare_capture(expected[frame],capture(scene,native_names))})
    alternate=alternate_geometry(scene,bpy.data.objects[camera_name],inspection,bpy.data.objects[head_name])
    replay_pass=all(max(r['world_matrix_max_error'],r['bone_matrix_max_error'],r['evaluated_skin_sample_max_error_m'])<5.e-5 and r['face_visibility_equal'] for r in replay)
    construction_pass=all(r['self']['proper_crossing_pairs']==0 for r in raw_rows+subdiv_rows)
    contact_pass=all(r['inter_hand']['proper_crossing_pairs']==0 and r['bowl_head']['proper_crossing_pairs']==0 and
        all(g['proper_crossing_pairs']==0 for key in ('hand_head','hand_bowl','native_replayed_self') for g in r[key].values()) for r in measured)
    result={'status':'NATIVE_PROOF_ONLY_NO_VISUAL_APPROVAL','source_frames':frames,
        'construction_gate':construction_pass,'surface_contact_gate':contact_pass,
        'raw_stages':raw_rows,'subdivision_stages':subdiv_rows,'saved_native_measurements':measured,
        'family':family_receipt,'saved_replay':{'pass':replay_pass,'frames':replay},
        'maximum_sampled_bone_step':maximum_step,'maximum_sampled_vertex_step':maximum_step_geometry,
        'consecutive_motion_scope':args.full,'alternate_camera_geometry':alternate,
        'exact_face_topology_stable':all(len({r['topology_hashes'][s] for r in measured})==1 for s in ('L','R')),
        'source_modules':{name:digest(HERE/name) for name in ('family.py','profile.py','sweep.py','check_native.py')},
        'saved_scene_sha256':digest(path),'scene_scope':'ACTOR_PROP_FACE_ONLY',
        'source_image_inputs':0,'local_render_calls':0,'G1':False,'G2':False,'G3':False,
        'limitations':['Proper crossing gates exclude shared-vertex adjacency and separate coplanar contact candidates.',
            'Source similarity, seam style, grip occlusion and motion quality require actual GitHub renders.',
            'The head remains the explicit 63 mm illustrative relief candidate, not generic 3D head approval.']}
    (out/'native_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print('NATIVE_RESULT',construction_pass,contact_pass,replay_pass,flush=True)


if __name__=='__main__':main()
