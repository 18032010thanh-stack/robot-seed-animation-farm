"""World-normal two-zone head pigment candidate for the rise chamber shot.

No pixels, texture coordinates, camera projection, or frame-specific color
branches are used. The existing directional rim and silhouette remain intact.
Only the head material is copied; shared body skin and cup lighting stay put.
"""
import json, math
from volumetric.materials import _node, _smooth_gate

VERSION='gravity_rise_head_two_zone_world_normal_1'
CONFIG={
    'world_key': [0.544253518464766,0.39550276328726613,0.7398416532413267],
    'threshold': -.4,
    'transition_width': .18,
    'lit_power': 1.0380531800846255,
    'colors_linear': [[.05623978169834979,.06139454536433488,.11411172225307381],
                     [.131075799931928,.1276848699573769,.17789797846439365],
                     [.85,.7714708547246015,.7565252489878902]],
    'training_frames': [8058,8087], 'held_out_frame': 8117,
}

def install(head):
    if head.get('gravity_rise_head_style')==VERSION:
        return json.loads(head['gravity_rise_head_style_stats'])
    base=head.data.materials[0]
    material=base.copy();material.name='GRAVITY_RISE_head_two_zone_candidate'
    nodes,links=material.node_tree.nodes,material.node_tree.links
    normal=nodes.get('Unit world normal');rim=nodes.get('Bounded rim color')
    if normal is None or rim is None:
        raise ValueError('Head candidate requires the retained native normal and directional rim nodes')
    direction=CONFIG['world_key'];width=CONFIG['transition_width'];threshold=CONFIG['threshold']
    if abs(sum(v*v for v in direction)-1)>1e-7 or not 0<width<.3 or threshold>=1:
        raise ValueError('Invalid fixed normal-field configuration')
    dot=_node(nodes,'ShaderNodeVectorMath','Head world form direction',(-1400,1600))
    dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=direction
    links.new(normal.outputs['Vector'],dot.inputs[0])
    zone=_smooth_gate(nodes,links,dot.outputs['Value'],threshold-width/2,threshold+width/2,
                      'Head painted shadow boundary',(-1200,1600))
    offset=_node(nodes,'ShaderNodeMath','Head lit coordinate origin',(-1200,1930));offset.operation='SUBTRACT'
    offset.inputs[1].default_value=threshold;links.new(dot.outputs['Value'],offset.inputs[0])
    scale=_node(nodes,'ShaderNodeMath','Head bounded lit coordinate',(-980,1930));scale.operation='DIVIDE'
    scale.inputs[1].default_value=1-threshold;scale.use_clamp=True;links.new(offset.outputs[0],scale.inputs[0])
    power=_node(nodes,'ShaderNodeMath','Head lit gradient exponent',(-760,1930));power.operation='POWER'
    power.inputs[1].default_value=CONFIG['lit_power'];links.new(scale.outputs[0],power.inputs[0])
    shadow,low,high=[(*c,1.) for c in CONFIG['colors_linear']]
    lit=_node(nodes,'ShaderNodeMixRGB','Head lit pigment gradient',(-510,1930));lit.blend_type='MIX'
    lit.inputs[1].default_value=low;lit.inputs[2].default_value=high;links.new(power.outputs[0],lit.inputs[0])
    mix=_node(nodes,'ShaderNodeMixRGB','Head two-zone pigment',(-250,1600));mix.blend_type='MIX'
    mix.inputs[1].default_value=shadow;links.new(lit.outputs[0],mix.inputs[2]);links.new(zone,mix.inputs[0])
    for link in list(rim.inputs[1].links):links.remove(link)
    links.new(mix.outputs[0],rim.inputs[1])
    material.diffuse_color=low
    material['gravity_head_style_version']=VERSION
    material['gravity_head_style_config']=json.dumps(CONFIG,sort_keys=True)
    material['gravity_image_inputs']=0
    material['gravity_visual_status']='UNRENDERED_CANDIDATE'
    head.data.materials[0]=material
    stats={'version':VERSION,'config':CONFIG,'scope':'rise head only',
           'uses_world_normal':True,'camera_dependent_reprojection':False,'pixel_or_image_lookup':False,
           'retained':'original directional rim, outline geometry, head/face transforms, body skin and cup lighting',
           'limitations':'A measured authored form-shading approximation; no cast/self shadow or original-light recovery claim. Fit reached bounds; actual three-state GitHub gate still required.'}
    head['gravity_rise_head_style']=VERSION
    head['gravity_rise_head_style_stats']=json.dumps(stats,sort_keys=True)
    return stats
