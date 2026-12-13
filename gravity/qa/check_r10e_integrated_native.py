"""Verify nine integrated R10E art states and sixty native poses; never render."""
import argparse
import array
import hashlib
import importlib.util
import json
import math
import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'legacy_contours')]
import bpy
from mathutils import Vector
import build_volume as driver
import character_native as art
import room_native
from volumetric import illustration
from volumetric.environment import configure_hybrid_contact

FRAMES = (8058, 8066, 8070, 8087, 8098, 8099, 8107, 8108, 8117)
INPUTS = ROOT/'qa/r10e_integration_inputs.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def serial(value):
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if isinstance(value, (Vector, tuple, list)):
        return [serial(v) for v in value]
    return value


def closure():
    paths = list((ROOT/'volumetric').glob('*.py'))
    paths += [ROOT/n for n in ('build_volume.py', 'prepare_garment.py', 'native_canvas.py',
        'room_native.py', 'head_native.py', 'character_native.py', 'rise_head_track.py',
        'contact_native.py', 'rise_fx.py', 'render_config.json')]
    paths += list((ROOT/'legacy_contours').glob('*.py'))
    digest = hashlib.sha256()
    rows = []
    for path in sorted(set(paths)):
        name = path.relative_to(ROOT).as_posix()
        digest.update(name.encode()); digest.update(b'\0'); digest.update(path.read_bytes())
        rows.append({'path': name, 'sha256': sha(path)})
    assert digest.hexdigest() == driver.source_id()
    return digest.hexdigest(), rows


def frozen_inputs():
    data = json.loads(INPUTS.read_text())
    for name, expected in data['runtime_before'].items():
        if name not in data['runtime_mutation_allowlist']:
            assert sha(ROOT/name) == expected, ('Protected runtime changed', name)
    for label, target in [('art', 'character_native.py'), ('combined_room_seam_floor', 'room_native.py')]:
        item = data['frozen_candidates'][label]
        assert sha(ROOT/item['path']) == item['sha256'] == sha(ROOT/target)
    assert sha(ROOT/'docs/approved/APPROVED_FOUNDATION_V2.0.md') == data['approved_spec_sha256']
    assert Path(art.__file__).resolve() == ROOT/'character_native.py'
    assert Path(room_native.__file__).resolve() == ROOT/'room_native.py'
    return data


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def mesh_state(objects):
    """Same actual geometry/UV/depth manifest used by the frozen room proof."""
    rows = []
    for obj in sorted(objects, key=lambda o: int(o['canvas_order'])):
        mesh = obj.data; digest = hashlib.sha256()
        for data, key, length, kind in ((mesh.vertices, 'co', 3, 'f'), (mesh.loops, 'vertex_index', 1, 'i')):
            values = array.array(kind, [0])*(len(data)*length); data.foreach_get(key, values)
            if kind == 'f': assert all(math.isfinite(v) for v in values)
            digest.update(values.tobytes())
        for layer in mesh.uv_layers:
            digest.update(layer.name.encode())
            values = array.array('f', [0])*(len(layer.data)*2); layer.data.foreach_get('uv', values)
            assert all(math.isfinite(v) for v in values); digest.update(values.tobytes())
        depth = mesh.attributes.get('ChamberDesignDepth'); assert depth
        values = array.array('f', [0])*len(depth.data); depth.data.foreach_get('value', values)
        assert all(math.isfinite(v) and v > 0 for v in values); digest.update(values.tobytes())
        rows.append({'canvas_order': int(obj['canvas_order']), 'vertices': len(mesh.vertices),
            'polygons': len(mesh.polygons), 'geometry_uv_depth_sha256': digest.hexdigest()})
    return rows


def pigment_attributes(objects):
    rows = []
    for obj in sorted(objects, key=lambda o: int(o['canvas_order'])):
        for attribute in obj.data.color_attributes:
            values = array.array('f', [0])*(len(attribute.data)*4)
            attribute.data.foreach_get('color', values)
            assert all(math.isfinite(v) for v in values)
            rows.append({'canvas_order': int(obj['canvas_order']), 'name': attribute.name,
                'kind': attribute.data_type, 'domain': attribute.domain,
                'sha256': hashlib.sha256(values.tobytes()).hexdigest()})
    return rows


def tree_hash(tree):
    nodes = []
    for node in sorted(tree.nodes, key=lambda n: n.name):
        assert node.bl_idname != 'ShaderNodeTexImage'
        row = {'name': node.name, 'type': node.bl_idname, 'inputs': []}
        for key in ('operation', 'blend_type', 'use_clamp', 'uv_map', 'attribute_name', 'interpolation'):
            if hasattr(node, key): row[key] = getattr(node, key)
        for socket in node.inputs:
            if not hasattr(socket, 'default_value'): continue
            value = socket.default_value
            if not isinstance(value, (str, int, float, bool)):
                try: value = list(value)
                except TypeError: value = str(value)
            row['inputs'].append([socket.identifier, value])
        if hasattr(node, 'color_ramp'):
            row['ramp'] = {'interpolation': node.color_ramp.interpolation,
                'elements': [[e.position, list(e.color)] for e in node.color_ramp.elements]}
        if node.bl_idname == 'ShaderNodeGroup': row['group'] = node.node_tree.name
        nodes.append(row)
    links = sorted([link.from_node.name, link.from_socket.identifier,
                    link.to_node.name, link.to_socket.identifier] for link in tree.links)
    return json_hash({'nodes': nodes, 'links': links})


def room_material_state(objects):
    group = bpy.data.node_groups['GravityFloorMarkPigmentR10E']
    assert len(group.nodes) == 1913 and group.get('gravity_projective_uv')
    marks = sorted((o for o in objects if o.get('gravity_floor_mark_pigment')), key=lambda o: int(o['canvas_order']))
    assert len(marks) == 20
    material_names = {o.data.materials[0].name for o in marks}; assert len(material_names) == 1
    material = bpy.data.materials[next(iter(material_names))]
    output = next(n for n in material.node_tree.nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
    assert len(output.inputs['Surface'].links) == 1
    assert output.inputs['Surface'].links[0].from_node.bl_idname == 'ShaderNodeEmission'
    assert material.get('volume_contact_ao')
    assert material['gravity_contact_policy'] == 'authored_floor_shadow_plus_local_geometry_contact'
    ao = material.node_tree.nodes['GravityGeometryContactAO']
    assert abs(ao.inputs['Distance'].default_value - .12) < 1.e-6
    all_materials = {m.name: m for obj in objects for m in obj.data.materials if m}
    for item in all_materials.values():
        if item.use_nodes: assert not any(n.bl_idname == 'ShaderNodeTexImage' for n in item.node_tree.nodes)
    return {'floor_mark_orders': [int(o['canvas_order']) for o in marks],
        'floor_mark_material': material.name, 'floor_mark_objects': len(marks),
        'floor_pigment_shader_nodes': len(group.nodes), 'projective_uv_depth_divide': True,
        'floor_mark_group_sha256': tree_hash(group), 'floor_mark_material_sha256': tree_hash(material.node_tree),
        'floor_mark_material_opaque': True, 'local_contact_AO_distance_m': float(ao.inputs['Distance'].default_value),
        'room_material_hashes': {name: tree_hash(m.node_tree) for name, m in sorted(all_materials.items()) if m.use_nodes}}


def pose_snapshot(scene, rig, camera, frame):
    scene.frame_set(frame); bpy.context.view_layer.update()
    return [float(v) for matrix in [rig.matrix_world, camera.matrix_world,
        *[b.matrix for b in rig.pose.bones]] for row in matrix for v in row] + [
        float(camera.data.lens), float(camera.data.shift_x), float(camera.data.shift_y)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--blend', type=Path, required=True)
    ap.add_argument('--receipt', type=Path, default=ROOT/'qa/r10e_integrated_native.json')
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    started = time.monotonic(); inputs = frozen_inputs(); sid, source_rows = closure()
    print('R10E_INTEGRATED_START', sid, flush=True)
    retained = load_module('retained_r10d_art', ROOT/'research/rise_art_r10e/baseline_character_native.py')
    for f in range(8058, 8118):
        assert art.wide_camera(f) == retained.wide_camera(f)
        assert art.wide_layout(f) == retained.wide_layout(f)
        assert art.late_load_offsets(f) == retained.late_load_offsets(f)
    room_proof_path = ROOT/'research/floor_pigment_r10e/native_preservation_receipt.json'
    room_proof = json.loads(room_proof_path.read_text())
    expected_room = room_proof['actual_baseline_and_candidate_geometry_manifest']
    guides = {}; sections = {}; bridges = {}; details = {}; active = [None]
    raw_guide = art._shared_garment_guides; raw_bridge = art._connected_neck_bridge
    raw_build = illustration.build_frame
    def record_guide(sleeve, front, section, upper_trouser):
        result = raw_guide(sleeve, front, section, upper_trouser)
        assert section['hem_intersection']['intersection_error'] < 1.e-6
        assert result['return_intersection']['intersection_error'] < 1.e-6
        guides[active[0]] = serial(result); sections[active[0]] = serial(section)
        return result
    def record_bridge(*a):
        result = raw_bridge(*a); head = a[1]
        overlap = head[2] - math.dist(result[-1][-2:], head[:2]); assert overlap > 1.
        bridges[active[0]] = {'overlap_design_px': overlap, 'path': serial(result)}
        return result
    def record_build(scene, actor, frame, design_camera=None):
        state = raw_build(scene, actor, frame, design_camera=design_camera)
        details[frame] = state['details']
        print('R10E_INTEGRATED_ART', frame, len(state['objects']), flush=True)
        return state
    art._shared_garment_guides = record_guide; art._connected_neck_bridge = record_bridge
    illustration.build_frame = record_build
    scene, camera, room, actor, face = driver.build_scene('rise', (8058, 8117), 'kinematic')
    assert mesh_state(room['objects']) == expected_room
    room_colors = pigment_attributes(room['objects'])
    scene.frame_start = 8058; scene.frame_end = 8117
    for f in range(8058, 8118): driver._frame_state(scene, camera, actor, face, f, 'rise', keyframe=True)
    def pose(f):
        active[0] = f; driver._frame_state(scene, camera, actor, face, f, 'rise')
    hybrid = illustration.bake_illustration(scene, camera, actor, FRAMES, pose_callback=pose)
    animation = illustration.verify_native_animation(hybrid, scene)
    contact = configure_hybrid_contact(room)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = 'CONSTANT' if curve.data_path in ('hide_render', 'hide_viewport') else 'LINEAR'
    assert not [im for im in bpy.data.images if im.source in ('FILE', 'MOVIE', 'SEQUENCE')]
    materials = room_material_state(room['objects'])
    room_names = [o.name for o in room['objects']]
    samples = {}; visible = {}; art_checks = []
    for f, state in hybrid['states'].items():
        scene.frame_set(f); bpy.context.view_layer.update(); count = 0; maximum = 0.; sample_rows = []
        for obj, detail in zip(state['objects'], details[f]):
            ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh = ev.to_mesh()
            points = [ev.matrix_world@v.co for v in mesh.vertices]
            assert all(all(math.isfinite(v) for v in point) for point in points)
            indices = list(range(0, len(points), max(1, len(points)//12)))
            for i in indices:
                maximum = max(maximum, (illustration._project(hybrid['design_camera'], points[i])[0] - Vector(detail['source_xy'][i])).length)
            sample_rows.append((obj.name, indices, [list(points[i]) for i in indices]))
            count += len(points); ev.to_mesh_clear()
        assert maximum < .01 and state['receipt']['max_relative_art_area_error'] < 1.e-5
        assert state['receipt']['minimum_inverse_skin_determinant'] >= .08
        samples[f] = sample_rows; visible[f] = sorted(o.name for o in state['objects'])
        art_checks.append({'frame': f, 'finite_evaluated_vertices': count, 'art_objects': len(state['objects']),
            'maximum_reprojection_design_px': maximum, 'maximum_relative_area_error': state['receipt']['max_relative_art_area_error']})
    rig_name = actor['rig'].name; camera_name = camera.name; scene_name = scene.name
    poses = {f: pose_snapshot(scene, actor['rig'], camera, f) for f in range(8058, 8118)}
    all_art_names = {name for names in visible.values() for name in names}
    scene['gravity_r10e_integrated_source_sha256'] = sid
    scene['gravity_r10e_art_scope'] = 'NINE_RISK_KEYS_NOT_FULL60_ART'
    scene['gravity_r10e_visual_approval'] = 'NOT_RENDERED_NOT_APPROVED'
    scene['pipeline'] = 'V1_authored_native_illustration_skinned_to_3D_rig_in_shared_room_depth'
    scene.frame_set(FRAMES[0]); args.blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend), compress=True)
    blend_sha = sha(args.blend); print('R10E_INTEGRATED_SAVED', blend_sha, flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(args.blend), use_scripts=False)
    scene = bpy.data.scenes[scene_name]; rig = bpy.data.objects[rig_name]; camera = bpy.data.objects[camera_name]
    restored_room = [bpy.data.objects[name] for name in room_names]
    assert mesh_state(restored_room) == expected_room
    assert pigment_attributes(restored_room) == room_colors
    assert room_material_state(restored_room) == materials
    pose_error = 0.; skin_error = 0.
    for f in reversed(range(8058, 8118)):
        actual = pose_snapshot(scene, rig, camera, f)
        pose_error = max(pose_error, max(abs(a-b) for a, b in zip(actual, poses[f])))
        assert sorted(name for name in all_art_names if not bpy.data.objects[name].hide_render) == visible.get(f, [])
        assert not any(o.visible_camera for o in scene.objects if o.get('gravity_face_version'))
    for f in reversed(FRAMES):
        scene.frame_set(f); bpy.context.view_layer.update()
        for name, indices, expected in samples[f]:
            obj = bpy.data.objects[name]; ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh = ev.to_mesh()
            for i, point in zip(indices, expected):
                skin_error = max(skin_error, (ev.matrix_world@mesh.vertices[i].co - Vector(point)).length)
            ev.to_mesh_clear()
    for f in (8057, 8118):
        scene.frame_set(f)
        assert not any(not bpy.data.objects[name].hide_render for name in all_art_names)
    assert pose_error < 1.e-6 and skin_error < 1.e-6
    assert frozen_inputs() == inputs and closure() == (sid, source_rows)
    report = {'schema': 'gravity.r10e.integrated-native.v1',
        'status': 'COMBINED_NATIVE_BUILD_RELOAD_VERIFIED_ACTUAL_GITHUB_CANARY_REQUIRED',
        'source_sha256': sid, 'source_closure': source_rows,
        'integration_inputs_sha256': sha(INPUTS), 'native_art_frames': list(FRAMES),
        'pose_frame_range': [8058, 8117], 'pose_frame_count': 60, 'native_art_checks': art_checks,
        'all60_camera_layout_load_inputs_equal_R10D': True,
        'camera_lens_shift_root_bone_replay_max': pose_error, 'art_replay_max_m': skin_error,
        'exact_art_state_visibility_all60': True, 'art_hidden_outside_shot': True,
        'construction_face_camera_hidden_all60': True, 'native_animation': animation,
        'neck_bridges': bridges, 'shared_sections': sections, 'garment_guides': guides,
        'room_geometry_uv_depth_and_order_equal_saved_actual_R10D': True,
        'room_geometry_manifest_sha256': json_hash(expected_room),
        'room_mesh_count': len(expected_room), 'room_finite_vertices': sum(r['vertices'] for r in expected_room),
        'room_native_polygons': sum(r['polygons'] for r in expected_room),
        'room_color_attribute_manifest_sha256': json_hash(room_colors),
        'room_source_proof_sha256': sha(room_proof_path), 'room_materials': materials,
        'room_geometry_uv_pigment_materials_preserved_after_reload': True,
        'retained_contact_policy': contact, 'native_room_stats': room['stats'],
        'blend_path': str(args.blend), 'blend_sha256': blend_sha, 'blend_bytes': args.blend.stat().st_size,
        'blender_version': bpy.app.version_string, 'checker_sha256': sha(Path(__file__)),
        'elapsed_seconds': time.monotonic()-started,
        'peak_memory_mib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.,
        'render_calls': 0, 'external_image_inputs': 0, 'G1': False, 'G2': False, 'G3': False,
        'limits': ['Nine integrated art states only. The isolated all60 art proof is retained separately; actual combined motion is not approved.',
            'Runtime camera/head track/body timing/feet/FX sources are unchanged. Front/return artwork and room seam/floor pigments intentionally change.',
            'Actual GitHub images must assess return bandwidth, glint clipping, both intersection-risk pairs, seam distribution and floor strip artifacts.',
            'The 1913-node pigment graph has not been timed by a render. No production expansion or final-quality claim follows from this proof.']}
    args.receipt.write_text(json.dumps(report, indent=2)+'\n')
    print('R10E_INTEGRATED_COMPLETE', json.dumps({k: report[k] for k in ('status', 'source_sha256',
        'camera_lens_shift_root_bone_replay_max', 'art_replay_max_m', 'elapsed_seconds')}), flush=True)


if __name__ == '__main__': main()
