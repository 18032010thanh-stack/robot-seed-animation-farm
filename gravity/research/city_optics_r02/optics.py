"""Native optical-light repair driven by the actual ending-frame failure.

The aircraft has a round lamp, a small bright glint and broad faint scatter.
Halo and thin-ray responses receive the raw render independently. Feeding an
already blurred halo into the streak filter produced the observed white petals.
No image input, silhouette change or screen-space source sampling is used.
"""
from __future__ import annotations


def install(scene):
    import bpy
    lamp = next(o for o in scene.objects if o.name.endswith('white spotlight'))
    mat = lamp.data.materials[0]
    tree = mat.node_tree
    emit = tree.nodes['Illustrated camera pigment']
    tex = tree.nodes.new('ShaderNodeTexCoord')
    tex.name = 'Lamp local coordinates'
    center = tree.nodes.new('ShaderNodeVectorMath')
    center.operation = 'SUBTRACT'
    center.inputs[1].default_value = (.5, .5, .5)
    tree.links.new(tex.outputs['Generated'], center.inputs[0])
    plane = tree.nodes.new('ShaderNodeVectorMath')
    plane.operation = 'MULTIPLY'
    plane.inputs[1].default_value = (1., 0., 1.)
    tree.links.new(center.outputs['Vector'], plane.inputs[0])
    square = tree.nodes.new('ShaderNodeVectorMath')
    square.operation = 'DOT_PRODUCT'
    tree.links.new(plane.outputs['Vector'], square.inputs[0])
    tree.links.new(plane.outputs['Vector'], square.inputs[1])
    exponent = tree.nodes.new('ShaderNodeMath')
    exponent.operation = 'MULTIPLY'
    exponent.inputs[1].default_value = -1. / (.015 ** 2)
    tree.links.new(square.outputs['Value'], exponent.inputs[0])
    falloff = tree.nodes.new('ShaderNodeMath')
    falloff.operation = 'EXPONENT'
    tree.links.new(exponent.outputs[0], falloff.inputs[0])
    strength = tree.nodes.new('ShaderNodeMath')
    strength.operation = 'MULTIPLY_ADD'
    strength.inputs[1].default_value = 48.
    strength.inputs[2].default_value = 2.
    tree.links.new(falloff.outputs[0], strength.inputs[0])
    tree.links.new(strength.outputs[0], emit.inputs['Strength'])

    scene.use_nodes = True
    nodes = scene.node_tree.nodes
    nodes.clear()
    link = scene.node_tree.links.new
    raw = nodes.new('CompositorNodeRLayers')
    raw.name = 'Actual native rendered scene'
    halo = nodes.new('CompositorNodeGlare')
    halo.name = 'Faint aircraft scatter from raw radiance'
    halo.glare_type = 'FOG_GLOW'
    halo.quality = 'HIGH'
    halo.threshold = 1.05
    halo.size = 9
    halo.mix = 1.
    rays = nodes.new('CompositorNodeGlare')
    rays.name = 'Thin glint rays from raw radiance'
    rays.glare_type = 'STREAKS'
    rays.quality = 'HIGH'
    rays.threshold = 3.
    rays.streaks = 6
    rays.angle_offset = .27
    rays.fade = .96
    rays.color_modulation = .10
    rays.mix = 1.
    link(raw.outputs['Image'], halo.inputs['Image'])
    link(raw.outputs['Image'], rays.inputs['Image'])
    add_halo = nodes.new('CompositorNodeMixRGB')
    add_halo.name = 'Own faint halo contribution'
    add_halo.blend_type = 'ADD'
    add_halo.inputs[0].default_value = .75
    link(raw.outputs['Image'], add_halo.inputs[1])
    link(halo.outputs['Image'], add_halo.inputs[2])
    add_rays = nodes.new('CompositorNodeMixRGB')
    add_rays.name = 'Own thin ray contribution'
    add_rays.blend_type = 'ADD'
    add_rays.inputs[0].default_value = .25
    link(add_halo.outputs['Image'], add_rays.inputs[1])
    link(rays.outputs['Image'], add_rays.inputs[2])
    out = nodes.new('CompositorNodeComposite')
    link(add_rays.outputs['Image'], out.inputs['Image'])
    return {
        'version': 'CITY_NATIVE_OPTICS_R02_1',
        'actual_failure_frame': 34014,
        'actual_failure': 'large opaque six-petal light instead of round core/faint halo/thin rays',
        'lamp_geometry_changed': False,
        'environment_actor_camera_geometry_changed': False,
        'raw_render_independent_scatter_and_streak_inputs': True,
        'base_emission': 2., 'glint_emission_peak': 50.,
        'glint_sigma_generated_units': .015,
        'glare_energy_and_shape': 'AUTHOR_PARAMETERS_REQUIRE_ACTUAL_REVIEW',
        'image_inputs': 0,
    }


def identity(scene):
    import bpy
    def graph(tree):
        result = {'nodes': {}, 'links': []}
        for node in tree.nodes:
            row = {'type': node.bl_idname}
            for key in ('operation', 'blend_type', 'glare_type', 'quality',
                        'threshold', 'size', 'mix', 'streaks', 'angle_offset',
                        'fade', 'color_modulation'):
                if hasattr(node, key): row[key] = getattr(node, key)
            row['inputs'] = {}
            for i, socket in enumerate(node.inputs):
                if not hasattr(socket, 'default_value'): continue
                v = socket.default_value
                row['inputs'][str(i)] = list(v) if hasattr(v, '__iter__') else v
            result['nodes'][node.name] = row
        result['links'] = sorted([l.from_node.name, l.from_socket.identifier,
                                  l.to_node.name, l.to_socket.identifier]
                                 for l in tree.links)
        return result
    lamp = next(o for o in scene.objects if o.name.endswith('white spotlight'))
    return {'compositor': graph(scene.node_tree),
            'lamp_material': graph(lamp.data.materials[0].node_tree)}
