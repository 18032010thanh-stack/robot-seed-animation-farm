"""Read saved actual/candidate scenes; compare protected data, never render."""
import argparse
import hashlib
import json
import math
import sys
from array import array
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry


def digest(values):
    return hashlib.sha256(array('f', values).tobytes()).hexdigest()


def mesh_state(obj):
    mesh = obj.data
    return {
        'vertices': len(mesh.vertices),
        'polygons': len(mesh.polygons),
        'coordinates': digest(c for v in mesh.vertices for c in v.co),
        'topology': hashlib.sha256(array('I', (l.vertex_index for l in mesh.loops)).tobytes()).hexdigest(),
        'canonical_faces': hashlib.sha256(json.dumps(sorted(tuple(sorted(p.vertices)) for p in mesh.polygons)).encode()).hexdigest(),
        'uv': {uv.name: digest(c for loop in uv.data for c in loop.uv) for uv in mesh.uv_layers},
        'depth': digest(v.value for v in mesh.attributes['ChamberDesignDepth'].data)
                 if 'ChamberDesignDepth' in mesh.attributes else None,
        'matrix': digest(c for row in obj.matrix_world for c in row),
        '_coordinates': array('f', (c for v in mesh.vertices for c in v.co)),
        '_matrix': array('f', (c for row in obj.matrix_world for c in row)),
        'hidden_render': obj.hide_render,
        'camera_visible': obj.visible_camera,
    }


def node_state(tree):
    def value(v):
        if hasattr(v, '__iter__') and not isinstance(v, str):
            return list(v)
        return v
    nodes = []
    for n in tree.nodes:
        row = {'name': n.name, 'type': n.bl_idname,
               'inputs': {str(i): value(s.default_value) for i, s in enumerate(n.inputs)
                          if hasattr(s, 'default_value') and not s.is_linked}}
        for k in ('operation', 'blend_type', 'uv_map', 'attribute_name'):
            if hasattr(n, k):
                row[k] = getattr(n, k)
        if n.bl_idname == 'ShaderNodeValToRGB':
            row['ramp'] = [(e.position, list(e.color)) for e in n.color_ramp.elements]
            row['interpolation'] = n.color_ramp.interpolation
        if n.bl_idname == 'ShaderNodeGroup' and n.node_tree:
            row['group'] = n.node_tree.name
        nodes.append(row)
    links = [(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
             for l in tree.links]
    return hashlib.sha256(json.dumps({'nodes': nodes, 'links': sorted(links)}, sort_keys=True).encode()).hexdigest()


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    images = [i.name for i in bpy.data.images if i.source in {'FILE', 'MOVIE', 'SEQUENCE'}]
    if images:
        raise RuntimeError('Image inputs found: '+str(images))
    scene.frame_set(8098)
    meshes = {o.name: mesh_state(o) for o in scene.objects if o.type == 'MESH'}
    changed = []
    for o in scene.objects:
        if not o.get('rise_floor_r13_family'):
            continue
        zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
        if not all(math.isfinite(v) for v in zs) or max(zs)-min(zs) > 1.e-6:
            raise RuntimeError('Changed mark left the native plane: '+o.name)
        changed.append({'name': o.name, 'family': o['rise_floor_r13_family'],
                        'world_z_range': [min(zs), max(zs)],
                        'canvas_order': int(o['canvas_order']),
                        'vertices': len(o.data.vertices), 'polygons': len(o.data.polygons)})
    animation = {}
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    for frame in (8058, 8098, 8117):
        scene.frame_set(frame)
        camera = scene.camera
        animation[str(frame)] = {
            'camera_matrix': [c for row in camera.matrix_world for c in row],
            'lens': camera.data.lens, 'shift_x': camera.data.shift_x, 'shift_y': camera.data.shift_y,
            'rigs': {o.name: {b.name: [c for row in b.matrix for c in row] for b in o.pose.bones}
                     for o in rigs}}
    protected_shaders = {m.name: node_state(m.node_tree) for m in bpy.data.materials
                         if m.use_nodes and m.get('analytic_floor_field')
                         and not m.get('gravity_floor_mark_pigment')}
    basin = bpy.data.node_groups.get('GravityBasinFloorShadowR08E')
    marks = bpy.data.node_groups.get('GravityFloorMarkPigmentR10E')
    return {'mesh': meshes, 'changed': changed, 'animation': animation,
            'protected_floor_materials': protected_shaders,
            'basin': node_state(basin), 'mark_shader_nodes': len(marks.nodes),
            'image_inputs': len(images), 'rig_bones': [len(o.data.bones) for o in rigs]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actual', type=Path, required=True)
    ap.add_argument('--candidate', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    old = read(args.actual)
    new = read(args.candidate)
    names = {row['name'] for row in new['changed']}
    if len(names) != 10 or set(old['mesh']) != set(new['mesh']):
        raise RuntimeError('Unexpected changed geometry/object set')
    outside = [n for n in old['mesh'] if n not in names and old['mesh'][n] != new['mesh'][n]]
    detail = []
    if outside:
        for name in outside:
            a, b = old['mesh'][name], new['mesh'][name]
            fields = [k for k in a if a[k] != b[k] and not k.startswith('_')]
            delta = {k: max(abs(x-y) for x, y in zip(a[k], b[k]))
                     for k in ('_coordinates', '_matrix') if len(a[k]) == len(b[k])}
            row = {'name': name, 'fields': fields, 'max_absolute_delta': delta,
                   'hidden_render': bool(a['hidden_render']),
                   'camera_visible': bool(a['camera_visible']),
                   'canonical_faces_equal': a['canonical_faces'] == b['canonical_faces']}
            detail.append(row)
            if a['hidden_render'] != b['hidden_render'] or a['camera_visible'] != b['camera_visible']:
                raise RuntimeError('Protected object visibility changed: '+name)
            if any(a[k] != b[k] for k in ('vertices', 'polygons', 'uv', 'depth')):
                raise RuntimeError('Protected mesh structure/UV changed: '+name)
            if not row['canonical_faces_equal']:
                raise RuntimeError('Protected face sets changed: '+name)
            if delta['_matrix'] > 2.e-7:
                raise RuntimeError('Protected matrix changed beyond rounding: '+name)
            # The native hybrid hides the original volume body. Two nails
            # show platform-dependent generator differences despite frozen
            # source. They are recorded, not labelled exact preservation.
            tolerance = .0005 if name in ('GravityNail3.R', 'GravityNail4.R') and not a['camera_visible'] else 3.e-6
            if delta['_coordinates'] > tolerance:
                raise RuntimeError('Protected vertex drift beyond declared tolerance: '+name)
        args.out.with_name('preservation_difference_diagnostic.json').write_text(json.dumps(detail, indent=2)+'\n')
    animation_max = 0.
    for frame in ('8058', '8098', '8117'):
        a, b = old['animation'][frame], new['animation'][frame]
        for k in ('lens', 'shift_x', 'shift_y'):
            if a[k] != b[k]:
                raise RuntimeError('Camera scalar changed: '+k)
        animation_max = max(animation_max, max(abs(x-y) for x, y in zip(a['camera_matrix'], b['camera_matrix'])))
        if set(a['rigs']) != set(b['rigs']):
            raise RuntimeError('Armature inventory changed')
        for rig in a['rigs']:
            if set(a['rigs'][rig]) != set(b['rigs'][rig]):
                raise RuntimeError('Bone inventory changed')
            for bone in a['rigs'][rig]:
                animation_max = max(animation_max, max(abs(x-y) for x, y in zip(a['rigs'][rig][bone], b['rigs'][rig][bone])))
    if animation_max > 3.e-6:
        raise RuntimeError('Saved camera/rig pose changed beyond rounding: '+str(animation_max))
    for field in ('protected_floor_materials', 'basin', 'rig_bones'):
        if old[field] != new[field]:
            raise RuntimeError('Protected native state changed: '+field)
    result = {'version': entry.VERSION, 'source_sha256': entry.source_id(),
              'source_closure': entry.source_closure(), 'runtime': bpy.app.version_string,
              'status': 'SAVED_NATIVE_PRESERVATION_ONLY_NOT_VISUAL_APPROVAL',
              'actual_r11_scene_sha256': hashlib.sha256(args.actual.read_bytes()).hexdigest(),
              'candidate_saved_scene_sha256': hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              'candidate_scene': args.candidate.name,
              'protected_mesh_objects_exact': len(new['mesh'])-10-len(outside),
              'protected_mesh_objects_with_declared_float_or_order_variation': len(outside),
              'saved_native_variations': detail,
              'total_mesh_objects': len(new['mesh']), 'changed_world_floor_meshes': new['changed'],
              'protected_camera_and_rig_frames': [8058, 8098, 8117],
              'protected_camera_and_rig_max_absolute_matrix_delta': animation_max,
              'protected_floor_materials_exact': list(new['protected_floor_materials']),
              'basin_contact_group_exact': True, 'bone_counts': new['rig_bones'],
              'mark_shader_nodes_baseline': old['mark_shader_nodes'],
              'mark_shader_nodes_candidate': new['mark_shader_nodes'],
              'external_reference_images': 0, 'local_render_calls': 0,
              'G1': False, 'G2': False, 'G3': False, 'approved_final_frames_added': 0,
              'limitations': [
                  'Frozen R11 neck/contact art remains unpromoted and unchanged.',
                  'Retained camera leaves about 6–8 design-pixel late floor-mark residual.',
                  'Basin, warm/cool fields, all other marks and room wear remain inherited.',
                  'Actual three-key GitHub images are required to assess paint profile and crossings.']}
    args.out.write_text(json.dumps(result, indent=2)+'\n')
    print('FLOOR_R13_PRESERVED', json.dumps({k: result[k] for k in
          ('source_sha256', 'protected_mesh_objects_exact', 'total_mesh_objects',
           'mark_shader_nodes_candidate', 'external_reference_images', 'local_render_calls')}))


if __name__ == '__main__':
    main()
