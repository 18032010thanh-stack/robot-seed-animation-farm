"""Native geometry/rig/camera proof only. This script never renders images."""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
sys.path.insert(0, str(GRAVITY)); sys.path.insert(0, str(GRAVITY/'legacy_contours'))
sys.path.insert(0, str(HERE))
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink'] = native_canvas
from volumetric.character import build_actor, set_pose
from volumetric.materials import make_materials
from rise_hybrid import build_frame, _project, source_identity


def evaluated_points(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    result = [obj.matrix_world@v.co for v in mesh.vertices]
    evaluated.to_mesh_clear()
    return result


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--frames', default='8058,8087,8117'); parser.add_argument('--save-scene', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    frames = [int(q) for q in args.frames.split(',')]
    started = time.monotonic(); reports = []
    for frame in frames:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene; scene.render.resolution_x = 1920; scene.render.resolution_y = 1080
        scene.render.fps = 30; scene.frame_set(frame)
        actor = build_actor(make_materials()); set_pose(actor, frame, 'rise')
        state = build_frame(scene, actor, frame); camera = state['design_camera']; scene.camera = camera
        bpy.context.view_layer.update()
        receipt = state['receipt']; reprojection = 0.; tested = 0
        for obj, detail in zip(state['objects'], state['details']):
            points = evaluated_points(obj)
            for i in range(0, len(points), max(1, len(points)//24)):
                observed = _project(camera, points[i])[0]
                reprojection = max(reprojection, (observed-Vector(detail['source_xy'][i])).length)
                tested += 1
        assert reprojection < .01, reprojection
        assert receipt['support_depth_span_m'] > .2, receipt
        assert receipt['max_relative_art_area_error'] < 1.e-5, receipt
        assert receipt['minimum_inverse_skin_determinant'] >= .08, receipt
        assert receipt['maximum_absolute_bind_coordinate_m'] < 8., receipt
        assert all(any(mod.type == 'ARMATURE' and mod.object == actor['rig'] for mod in obj.modifiers) for obj in state['objects'])
        # Select real skin vertices owned by the near forearm, then edit
        # that bone without rebuilding any drawing or touching the camera.
        chosen = []
        for obj in state['objects']:
            group = obj.vertex_groups.get('forearm.L')
            if group is None:
                continue
            indices = []
            for vertex in obj.data.vertices:
                if any(g.group == group.index and g.weight > .18 for g in vertex.groups):
                    indices.append(vertex.index)
                    if len(indices) == 12:
                        break
            if indices:
                chosen.append((obj, indices, evaluated_points(obj)))
            if len(chosen) >= 3:
                break
        assert chosen, 'No native art controlled by forearm.L'
        all_before = {obj.name: evaluated_points(obj) for obj in state['objects']}
        pb = actor['rig'].pose.bones['forearm.L']; original_basis = pb.matrix_basis.copy()
        edited = pb.matrix.copy(); edited.translation += Vector((.08, 0., 0.)); pb.matrix = edited
        bpy.context.view_layer.update()
        movement = []
        for obj, indices, before in chosen:
            after = evaluated_points(obj)
            movement += [(_project(camera, after[i])[0]-_project(camera, before[i])[0]).length for i in indices]
        maximum_world_motion = max((p-q).length for obj in state['objects']
                                   for p, q in zip(evaluated_points(obj), all_before[obj.name]))
        assert maximum_world_motion < .5, maximum_world_motion
        pb.matrix_basis = original_basis; bpy.context.view_layer.update()
        assert max(movement) > 2., movement
        # A real camera translation produces different displacement at
        # different depths. A single actor billboard cannot pass this.
        probe = []
        for obj in state['objects'][::max(1, len(state['objects'])//20)]:
            points = evaluated_points(obj)
            probe += points[::max(1, len(points)//8)]
        before = [_project(camera, p)[0] for p in probe]
        location = camera.location.copy(); camera.location.x += .10
        after = [_project(camera, p)[0] for p in probe]
        camera.location = location
        displacements = [(a-b).x for a, b in zip(after, before)]
        parallax = max(displacements)-min(displacements)
        assert parallax > .05, parallax
        image_inputs = [im.name for im in bpy.data.images if im.source in ('FILE', 'MOVIE', 'SEQUENCE')]
        assert not image_inputs, image_inputs
        receipt.update(evaluated_reprojection_max_design_pixels=reprojection,
                       reprojection_vertex_samples=tested,
                       forearm_edit_max_motion_design_pixels=max(movement),
                       forearm_edit_mean_motion_design_pixels=sum(movement)/len(movement),
                       forearm_edit_max_world_vertex_motion_m=maximum_world_motion,
                       camera_10cm_translation_differential_parallax_design_pixels=parallax,
                       render_calls=0, source_identity=source_identity(),
                       status='NATIVE_GEOMETRY_RIG_CAMERA_PROOF_ONLY_NOT_VISUAL_PASS')
        reports.append(receipt)
        if args.save_scene:
            bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'rise_hybrid_F{frame:06d}_geometry.blend'), compress=True)
        print('HYBRID_NATIVE_PROOF', json.dumps(receipt), flush=True)
    final = {'blender_version': bpy.app.version_string, 'frames': frames, 'renders_performed': 0,
             'elapsed_seconds': time.monotonic()-started, 'checks': reports,
             'status': 'GEOMETRY_ONLY_WAITING_FOR_GITHUB_SOURCE_IMAGE_AND_MOTION_COMPARISON'}
    (args.out/'native_geometry_receipt.json').write_text(json.dumps(final, indent=2)+'\n')


if __name__ == '__main__':
    main()
