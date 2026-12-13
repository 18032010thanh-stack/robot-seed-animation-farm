"""Build-only CUP grasp family and actual-surface/source projection proof."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.path.insert(0, str(GRAVITY))

from volumetric.character import build_actor, set_pose
from volumetric.camera import make_camera, set_camera, projected_pixel
from volumetric.cup_stage import cup_state
from volumetric.materials import make_materials, add_outline
from volumetric.face import build_face, set_expression
from volumetric.props import build_bowl, set_bowl_pose
from volumetric.contours import configure as configure_contours
from research.cup_bowl_r10.check_candidate import _visible_source_metrics, _mesh_stats, _geometry, _signed_distance
from research.cup_grasp_r10c.grasp_family import bake_grasp_family
from research.cup_grasp_r10c.native_proof import (measure_frame, volume, capture, compare_capture,
                                               make_inspection_cameras, alternate_geometry)


def _head_clearance(actor):
    head = _geometry(actor['head'])
    result = {}
    for side in ('l', 'r'):
        obj = bpy.data.objects['GravityArmHand.'+side.upper()]
        geo = _geometry(obj)
        groups = {group.index for group in obj.vertex_groups if group.name in actor['rig'].data.bones
                  and group.name.startswith(('hand.', 'finger', 'thumb.'))}
        ids = [i for i, weights in enumerate(geo['groups'])
               if sum(w for group, w in weights.items() if group in groups) > .6]
        distances = [_signed_distance(head['tree'], geo['vertices'][i]) for i in ids]
        result[side] = {'minimum_signed_head_gap_m': min(distances),
                        'vertices_inside_head_over_1mm': sum(d < -.001 for d in distances),
                        'checked_hand_vertices': len(ids)}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--full-native', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    camera = make_camera(scene)
    materials = make_materials()
    actor = build_actor(materials)
    bowl = build_bowl(materials)
    add_outline(actor['head'], .027)
    face = build_face(actor['head'], materials)
    actor['native_contours'] = configure_contours(scene, actor)
    original_head_volume = volume(_geometry(actor['head']))
    baseline = {}
    for frame in (7954, 7969, 7994):
        scene.frame_set(frame)
        stage = cup_state(frame)
        actor['rig'].location = stage['actor_offset']
        actor['rig'].rotation_euler = (0., 0., stage['actor_yaw'])
        set_pose(actor, frame, 'cup')
        set_bowl_pose(bowl['root'], stage['bowl_position'], stage['bowl_euler'])
        set_camera(camera, frame, 'cup')
        set_expression(face, frame, 'cup')
        bpy.context.view_layer.update()
        baseline[frame] = _visible_source_metrics(scene, camera, actor, bowl, frame)
    frames = list(range(7954, 7995)) if args.full_native else [7954, 7969, 7994]
    def callback(frame):
        set_camera(camera, frame, 'cup')
        set_expression(face, frame, 'cup')
    state = bake_grasp_family(scene, camera, actor, bowl, frames=frames, frame_callback=callback)
    measurements = []
    expected = {}
    all_frame_geometry = []
    replay_objects = [actor['rig'].name, bowl['root'].name, actor['head'].name,
                      camera.name, 'GravityArmHand.L', 'GravityArmHand.R']
    previous_bones = None
    maximum_bone_step = {'angle_degrees': 0., 'bone': None, 'frame': None}
    for frame in frames:
        scene.frame_set(frame); bpy.context.view_layer.update()
        all_frame_geometry.append(measure_frame(scene, camera, actor, bowl, frame,
                                                detailed=frame in (7954, 7969, 7994)))
        expected[frame] = capture(scene, replay_objects)
        bones = {p.name: p.matrix.to_quaternion() for p in actor['rig'].pose.bones}
        if previous_bones is not None:
            for name, rotation in bones.items():
                angle = math.degrees(previous_bones[name].rotation_difference(rotation).angle)
                angle = min(angle, 360.-angle)
                if angle > maximum_bone_step['angle_degrees']:
                    maximum_bone_step = {'angle_degrees': angle, 'bone': name, 'frame': frame}
        previous_bones = bones
        print('GRASP_NATIVE_FRAME', frame, flush=True)
    for frame in (7954, 7969, 7994):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        stage = cup_state(frame)
        native = _visible_source_metrics(scene, camera, actor, bowl, frame)
        matrix = Matrix.Translation(Vector(stage['actor_offset'])) @ Matrix.Rotation(stage['actor_yaw'], 4, 'Z')
        root_error = max(abs(actor['rig'].matrix_world[r][c]-matrix[r][c]) for r in range(4) for c in range(4))
        measurements.append({'frame': frame, 'baseline': baseline[frame], 'candidate': native,
            'head_clearance': _head_clearance(actor),
            'root_matrix_error': root_error,
            'bowl_projection_center_error_px': (Vector(projected_pixel(scene, camera, bowl['root'].matrix_world.translation)[:2])-Vector(stage['source_targets']['bowl_center_estimate_px'])).length})
    scene.frame_start, scene.frame_end = 7954, 7994
    scene.frame_set(7969); bpy.context.view_layer.update()
    inspection_names = make_inspection_cameras(scene, camera, actor['head'])
    scene.frame_set(7994)
    path = out/'cup_grasp_r10c_native.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    family_receipt = state['receipt']
    camera_name = camera.name
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene; camera = bpy.data.objects[camera_name]
    replay = []
    for frame in frames:
        scene.frame_set(frame); bpy.context.view_layer.update()
        replay.append({'frame': frame, **compare_capture(expected[frame], capture(scene, replay_objects))})
    scene.frame_set(7969); bpy.context.view_layer.update()
    alternate = alternate_geometry(scene, camera, inspection_names, bpy.data.objects['GravityHeadVolume'])
    replay_pass = all(max(row['world_matrix_max_error'], row['bone_matrix_max_error'],
                          row['evaluated_skin_sample_max_error_m']) < 5.e-5 and row['face_visibility_equal'] for row in replay)
    receipt = {'status': 'NATIVE_CANDIDATE_NOT_RENDERED', 'family': family_receipt,
               'measurements': measurements, 'local_render_calls': 0,
               'scene_scope': 'ACTOR_PROP_FACE_ONLY_NO_ENVIRONMENT_FX_OR_FINAL_SCENE_CLAIM',
               'all_frame_native_geometry': all_frame_geometry,
               'saved_native_replay': {'pass': replay_pass, 'frames': replay},
               'construction_chart_binding': 'baked production-camera chart; alternate scene.camera does not update it',
               'alternate_geometry': alternate,
               'head_volume': {'original_v1_sphere_world_m3': original_head_volume,
                   'relief_min_m3': min(row['head_volume_m3'] for row in all_frame_geometry),
                   'relief_max_m3': max(row['head_volume_m3'] for row in all_frame_geometry),
                   'minimum_ratio_to_v1_sphere': min(row['head_volume_m3'] for row in all_frame_geometry)/original_head_volume,
                   'maximum_ratio_to_v1_sphere': max(row['head_volume_m3'] for row in all_frame_geometry)/original_head_volume,
                   'thickness_min_m': min(row['head_camera_depth_span_m'] for row in all_frame_geometry),
                   'thickness_max_m': max(row['head_camera_depth_span_m'] for row in all_frame_geometry),
                   'scope': 'CUP_ILLUSTRATIVE_RELIEF_CANDIDATE_NOT_GENERIC_3D_HEAD_APPROVAL'},
               'maximum_consecutive_bone_rotation_step': maximum_bone_step,
               'G1_visual': False, 'G2_motion': False,
               'saved_scene_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
               'source_modules': {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                                  for name in ('grasp_family.py', 'profile_cage.py', 'depth_model.py',
                                               'underface.py', 'native_proof.py', 'check_native.py')},
               'shared_v1_modules': {name: hashlib.sha256((GRAVITY/'volumetric'/name).read_bytes()).hexdigest()
                                    for name in ('character.py', 'props.py', 'camera.py', 'cup_stage.py',
                                                 'face.py', 'materials.py', 'garment_kinematic.py', 'contours.py')}}
    (out/'native_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    for row in measurements:
        print('GRASP_SOURCE_METRIC', row['frame'], json.dumps({
            'hands': {s: {'bbox': h['visible_finger_bbox_px'], 'source_error': h['source_cluster_proxy_error_px'],
                          'penetration_min': h['actual_surface_contact']['minimum_signed_gap_m'],
                          'penetrating_vertices': h['actual_surface_contact']['vertices_penetrating_more_than_1mm']}
                      for s, h in row['candidate']['hands'].items()},
            'bowl': row['candidate']['bowl']['visible_bbox_px'], 'head_clearance': row['head_clearance']}), flush=True)
    print('GRASP_NATIVE_RECEIPT', str(out/'native_receipt.json'), flush=True)


if __name__ == '__main__':
    main()
