"""One native illustrative depth model for the complete CUP interaction.

The V1 head's projected art is kept, but its unseen spherical volume is not
treated as recovered physical truth. A positive, invertible projective map
compresses that volume into a closed relief. Face, curl, ink and neck join
receive the same native Geometry Nodes field. All parameters are ordinary
keyframes; alternate cameras inspect the same authored geometry.

The vessel has one fixed shallow elliptical cross-section. Its projected
centre uses retained source staging. One head-relative depth rule follows
the grasp control; no independent per-frame depth corrections are used.
"""
from __future__ import annotations

import math
import bpy
from mathutils import Matrix, Quaternion, Vector

from volumetric.cup_stage import cup_state
from research.cup_bowl_r10.candidate import _fixed_tilt_world

VERSION = 'gravity_v1_cup_closed_relief_elliptic_vessel_1'
HEAD_RADIUS = .57
HEAD_FRONT_OFFSET = .36
HEAD_DEPTH_COMPRESSION = .055
VESSEL_SCALE = (1.0, .22, 1.08)
YAW_FOLLOW = .0
MAX_TILT_DEGREES = 18.
WALL_DEPTH_BEHIND_HEAD = .12
HELD_DEPTH_BEFORE_HEAD = .20
JOIN_ATTRIBUTE = 'GravityCupHeadReliefJoin'
NORMAL_ATTRIBUTE = 'gravity_pre_relief_normal'


def vessel_state(frame):
    """Fixed shape + control-driven turn; preserve the source pixel centre."""
    source = cup_state(frame)
    first, last = cup_state(7954), cup_state(7994)
    initial_right = Vector(first['camera']['right'])
    initial_right.z = 0.
    initial_right.normalize()
    base_yaw = math.atan2(initial_right.y, initial_right.x)
    body_turn = source['actor_yaw']-first['actor_yaw']
    span = last['actor_yaw']-first['actor_yaw']
    progress = max(0., min(1., body_turn/span))
    smooth = progress*progress*(3.-2.*progress)
    tilt_degrees = MAX_TILT_DEGREES*smooth
    tilt = _fixed_tilt_world(tilt_degrees)
    rotation = tilt @ Quaternion((0., 0., 1.), base_yaw+YAW_FOLLOW*body_turn)
    grasp = source['bowl']['grasp_weight']
    grasp = grasp*grasp*(3.-2.*grasp)
    head_depth = source['camera']['head_camera_coordinates'][2]
    depth = head_depth+WALL_DEPTH_BEHIND_HEAD-(WALL_DEPTH_BEHIND_HEAD+HELD_DEPTH_BEFORE_HEAD)*grasp
    origin = Vector(source['camera']['position'])
    ray = Vector(source['bowl_position'])-origin
    position = origin+ray*(depth/source['bowl']['camera_depth'])
    return {'source': source, 'position': tuple(position),
            'rotation': rotation, 'scale': VESSEL_SCALE,
            'tilt_degrees': tilt_degrees, 'body_turn_radians': body_turn,
            'depth_offset_m': depth-source['bowl']['camera_depth'],
            'camera_depth': depth,
            'depth_rule': 'fixed head-relative hold distance blended only by the retained grasp control'}


def _field_group(join):
    name = 'Gravity CUP native projective head relief'+(' join' if join else '')
    existing = bpy.data.node_groups.get(name)
    if existing:
        if existing.get('gravity_depth_owner') != VERSION:
            raise RuntimeError('Refusing unrelated Geometry Nodes group '+name)
        return existing
    group = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    group['gravity_depth_owner'] = VERSION
    group.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Camera origin local', in_out='INPUT', socket_type='NodeSocketVector')
    group.interface.new_socket(name='Camera forward covector', in_out='INPUT', socket_type='NodeSocketVector')
    group.interface.new_socket(name='Head camera depth', in_out='INPUT', socket_type='NodeSocketFloat')
    group.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n, l = group.nodes, group.links
    inputs = n.new('NodeGroupInput')
    output = n.new('NodeGroupOutput')
    position = n.new('GeometryNodeInputPosition')
    normal = n.new('GeometryNodeInputNormal')
    preserve_normal = n.new('GeometryNodeStoreNamedAttribute')
    preserve_normal.data_type = 'FLOAT_VECTOR'
    preserve_normal.domain = 'CORNER'
    preserve_normal.inputs['Name'].default_value = NORMAL_ATTRIBUTE
    l.new(inputs.outputs['Geometry'], preserve_normal.inputs['Geometry'])
    l.new(normal.outputs['Normal'], preserve_normal.inputs['Value'])
    def vec(operation, a=None, b=None):
        node = n.new('ShaderNodeVectorMath'); node.operation = operation
        if a is not None: l.new(a, node.inputs[0])
        if b is not None: l.new(b, node.inputs[1])
        return node
    def scalar(operation, a=None, b=None, constant=None):
        node = n.new('ShaderNodeMath'); node.operation = operation
        if a is not None: l.new(a, node.inputs[0])
        if b is not None: l.new(b, node.inputs[1])
        if constant is not None: node.inputs[1].default_value = constant
        return node
    ray = vec('SUBTRACT', position.outputs['Position'], inputs.outputs['Camera origin local'])
    depth = vec('DOT_PRODUCT', ray.outputs['Vector'], inputs.outputs['Camera forward covector'])
    relative = scalar('SUBTRACT', depth.outputs['Value'], inputs.outputs['Head camera depth'])
    near_relative = scalar('ADD', relative.outputs[0], constant=HEAD_RADIUS)
    compressed = scalar('MULTIPLY', near_relative.outputs[0], constant=HEAD_DEPTH_COMPRESSION)
    front_depth = scalar('SUBTRACT', inputs.outputs['Head camera depth'], constant=HEAD_FRONT_OFFSET)
    new_depth = scalar('ADD', front_depth.outputs[0], compressed.outputs[0])
    ratio = scalar('DIVIDE', new_depth.outputs[0], depth.outputs['Value'])
    scaled = vec('SCALE', ray.outputs['Vector'])
    l.new(ratio.outputs[0], scaled.inputs['Scale'])
    mapped = vec('ADD', inputs.outputs['Camera origin local'], scaled.outputs['Vector'])
    target = mapped.outputs['Vector']
    if join:
        weight = n.new('GeometryNodeInputNamedAttribute'); weight.data_type = 'FLOAT'
        weight.inputs['Name'].default_value = JOIN_ATTRIBUTE
        delta = vec('SUBTRACT', target, position.outputs['Position'])
        weighted = vec('SCALE', delta.outputs['Vector'])
        l.new(weight.outputs['Attribute'], weighted.inputs['Scale'])
        mixed = vec('ADD', position.outputs['Position'], weighted.outputs['Vector'])
        target = mixed.outputs['Vector']
    set_position = n.new('GeometryNodeSetPosition')
    l.new(preserve_normal.outputs['Geometry'], set_position.inputs['Geometry'])
    l.new(target, set_position.inputs['Position'])
    # Curve pens retain their screen width under the same perspective map.
    # Mesh components pass through this node unchanged.
    radius = n.new('GeometryNodeInputRadius')
    scaled_radius = scalar('MULTIPLY', radius.outputs['Radius'], ratio.outputs[0])
    curve_radius = n.new('GeometryNodeSetCurveRadius')
    l.new(set_position.outputs['Geometry'], curve_radius.inputs['Curve'])
    l.new(scaled_radius.outputs[0], curve_radius.inputs['Radius'])
    l.new(curve_radius.outputs['Curve'], output.inputs['Geometry'])
    return group


def _descends_from(obj, parent):
    current = obj.parent
    while current is not None:
        if current == parent: return True
        current = current.parent
    return False


def attach_head_relief(scene, actor):
    """Attach once after face and outline creation; no source mesh edits."""
    if actor.get('cup_head_relief'):
        raise ValueError('CUP head relief already attached')
    head = actor['head']
    objects = []
    for obj in list(scene.objects):
        if obj.type not in ('MESH', 'CURVE'): continue
        full = (obj == head or _descends_from(obj, head)
                or obj.get('gravity_outline_source') == head.name)
        join = False
        if not full and obj.type == 'MESH':
            bone_names = {g.index for g in obj.vertex_groups if g.name in ('neck', 'head')}
            if bone_names:
                weights = {v.index: min(1., sum(g.weight for g in v.groups if g.group in bone_names))
                           for v in obj.data.vertices}
                if max(weights.values(), default=0.) > .5:
                    vg = obj.vertex_groups.get(JOIN_ATTRIBUTE) or obj.vertex_groups.new(name=JOIN_ATTRIBUTE)
                    for index, weight in weights.items():
                        if weight > 1.e-7: vg.add([index], weight, 'REPLACE')
                    join = True
        if not (full or join): continue
        group = _field_group(join)
        modifier = obj.modifiers.new('Gravity closed illustrative head depth', 'NODES')
        modifier.node_group = group
        identifiers = {item.name: item.identifier for item in group.interface.items_tree
                       if item.item_type == 'SOCKET' and item.in_out == 'INPUT'}
        obj['gravity_head_depth_model'] = VERSION
        obj['gravity_projection_preserved_by_ray_map'] = True
        obj['gravity_image_inputs'] = 0
        objects.append({'object': obj, 'modifier': modifier, 'inputs': identifiers, 'neck_join': join})
    state = {'objects': objects, 'head': head, 'samples': [], 'version': VERSION}
    preserve_art_normals(actor['materials'])
    actor['cup_head_relief'] = state
    return state


def preserve_art_normals(materials):
    """Retain V1 painted form shading on relief, with a safe shared fallback.

    The existing animated material is not copied. Thus the caller's native
    light timeline still edits the same nodes. Other actor meshes without
    the stored normal attribute continue using their real geometry normal.
    Only the camera-color form normal changes; physical secondary rays keep
    the actual relief surface.
    """
    for material in set(materials.values()):
        if not isinstance(material, bpy.types.Material) or not material.use_nodes:
            continue
        if material.get('gravity_relief_form_normal') == VERSION:
            continue
        nodes, links = material.node_tree.nodes, material.node_tree.links
        normal = nodes.get('Unit world normal')
        if normal is None or not normal.inputs[0].is_linked:
            continue
        original = normal.inputs[0].links[0].from_socket
        attr = nodes.new('ShaderNodeAttribute'); attr.attribute_name = NORMAL_ATTRIBUTE
        attr.name = 'Retained V1 pre-relief form normal'
        world = nodes.new('ShaderNodeVectorTransform')
        world.vector_type = 'NORMAL'; world.convert_from = 'OBJECT'; world.convert_to = 'WORLD'
        links.new(attr.outputs['Vector'], world.inputs['Vector'])
        magnitude = nodes.new('ShaderNodeVectorMath'); magnitude.operation = 'DOT_PRODUCT'
        links.new(attr.outputs['Vector'], magnitude.inputs[0]); links.new(attr.outputs['Vector'], magnitude.inputs[1])
        present = nodes.new('ShaderNodeMath'); present.operation = 'GREATER_THAN'; present.inputs[1].default_value = .25
        links.new(magnitude.outputs['Value'], present.inputs[0])
        mix = nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MIX'; mix.name = 'Relief normal or unchanged native normal'
        links.new(present.outputs[0], mix.inputs[0]); links.new(original, mix.inputs[1]); links.new(world.outputs['Vector'], mix.inputs[2])
        links.new(mix.outputs['Color'], normal.inputs[0])
        material['gravity_relief_form_normal'] = VERSION


def set_head_relief(state, camera, frame, keyframe=True):
    """Bake the exact local covectors for native replay, including scale."""
    bpy.context.view_layer.update()
    camera_origin = camera.matrix_world.translation.copy()
    forward = camera.matrix_world.to_quaternion() @ Vector((0., 0., -1.))
    centre = state['head'].matrix_world.translation.copy()
    head_depth = (centre-camera_origin).dot(forward)
    for item in state['objects']:
        obj, modifier, ids = item['object'], item['modifier'], item['inputs']
        matrix = obj.matrix_world
        origin = matrix.inverted() @ camera_origin
        # Covector gives world camera depth even for a scaled face object.
        covector = matrix.to_3x3().transposed() @ forward
        values = {'Camera origin local': tuple(origin),
                  'Camera forward covector': tuple(covector),
                  'Head camera depth': float(head_depth)}
        for name, value in values.items():
            identifier = ids[name]
            modifier[identifier] = value
            if keyframe:
                modifier.keyframe_insert(data_path=f'["{identifier}"]', frame=int(frame))
        # Geometry Nodes modifier inputs are ID properties. Python writes
        # do not reliably invalidate an already evaluated face/curve; tag
        # the owning object after the complete parameter set is coherent.
        obj.update_tag(refresh={'OBJECT', 'DATA'})
    bpy.context.view_layer.update()
    state['samples'].append({'frame': int(frame), 'head_camera_depth': head_depth,
        'relief_axial_depth_m': 2*HEAD_RADIUS*HEAD_DEPTH_COMPRESSION,
        'head_front_camera_depth': head_depth-HEAD_FRONT_OFFSET})
    return state['samples'][-1]


def actor_local_geometry(obj, rig):
    deps = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(deps)
    mesh = evaluated.to_mesh()
    matrix = rig.matrix_world.inverted() @ evaluated.matrix_world
    points = [matrix @ vertex.co for vertex in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    evaluated.to_mesh_clear()
    return {'points': points, 'faces': faces}
