"""Independent world-normal shadow-boundary candidate for the rise chamber shot.

No pixels, texture coordinates, camera projection, or frame-specific color
branches are used. The existing directional rim and silhouette remain intact.
Only the head material is copied; shared body skin and cup lighting stay put.
"""
import json, math
from volumetric.materials import _node, _smooth_gate

VERSION='gravity_rise_head_independent_boundary_2'
CONFIG={
    # Retained R09 broad form gradient. This is not the painted boundary.
    'world_key': [0.544253518464766,0.39550276328726613,0.7398416532413267],
    'threshold': -.4,
    'transition_width': .18,
    'lit_power': 1.0380531800846255,
    'colors_linear': [[.05623978169834979,.06139454536433488,.11411172225307381],
                     [.131075799931928,.1276848699573769,.17789797846439365],
                     [.85,.7714708547246015,.7565252489878902]],
    'training_frames': [8058,8087], 'held_out_frame': 8117,
    # Measured from 22 source boundary points on the retained native head.
    'boundary_world_key': [0.16750041019119358, -0.8904725518100302, 0.42308657158874097],
    'boundary_threshold': 0.37658651345804106,
    'boundary_transition_width': .028,
    'boundary_shadow_tint_linear': [.6734937402375833,.6632341321572035,.7421356283354272],
}

def install(head):
    if head.get('gravity_rise_head_style')==VERSION:
        return json.loads(head['gravity_rise_head_style_stats'])
    base=head.data.materials[0]
    material=base.copy();material.name='GRAVITY_RISE_head_independent_boundary_candidate'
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
    # A separate normal field controls only the left/bottom painted value
    # boundary. Multiplication preserves the broad gradient within both zones;
    # it cannot erase the retained central-face form gradient or warm rim.
    boundary_direction=CONFIG['boundary_world_key']
    boundary_threshold=CONFIG['boundary_threshold']
    boundary_width=CONFIG['boundary_transition_width']
    boundary_tint=CONFIG['boundary_shadow_tint_linear']
    if (abs(sum(v*v for v in boundary_direction)-1)>1e-7
            or not 0<boundary_width<.3 or not -1<boundary_threshold<1
            or len(boundary_tint)!=3 or not all(0<v<=1 for v in boundary_tint)):
        raise ValueError('Invalid independent boundary field configuration')
    boundary_dot=_node(nodes,'ShaderNodeVectorMath','Head independent boundary direction',(-1400,1150))
    boundary_dot.operation='DOT_PRODUCT';boundary_dot.inputs[1].default_value=boundary_direction
    links.new(normal.outputs['Vector'],boundary_dot.inputs[0])
    boundary_zone=_smooth_gate(nodes,links,boundary_dot.outputs['Value'],
        boundary_threshold-boundary_width/2,boundary_threshold+boundary_width/2,
        'Head independent shadow boundary',(-1200,1150))
    tint=_node(nodes,'ShaderNodeMixRGB','Head shadow pigment multiplier',(-250,1150))
    tint.blend_type='MIX';tint.inputs[1].default_value=(*boundary_tint,1.)
    tint.inputs[2].default_value=(1.,1.,1.,1.);links.new(boundary_zone,tint.inputs[0])
    pigment=_node(nodes,'ShaderNodeMixRGB','Head form with independent boundary',(0,1600))
    pigment.blend_type='MULTIPLY';pigment.inputs[0].default_value=1.
    links.new(mix.outputs[0],pigment.inputs[1]);links.new(tint.outputs[0],pigment.inputs[2])
    for link in list(rim.inputs[1].links):links.remove(link)
    links.new(pigment.outputs[0],rim.inputs[1])
    material.diffuse_color=low
    material['gravity_head_style_version']=VERSION
    material['gravity_head_style_config']=json.dumps(CONFIG,sort_keys=True)
    material['gravity_image_inputs']=0
    material['gravity_visual_status']='UNRENDERED_CANDIDATE'
    head.data.materials[0]=material
    stats={'version':VERSION,'config':CONFIG,'scope':'rise head only',
           'uses_world_normal':True,'camera_dependent_reprojection':False,'pixel_or_image_lookup':False,
           'retained':'R09 broad form gradient, original directional rim, outline geometry, head/face transforms, body skin and cup lighting',
           'validation':'NUMERIC_BOUNDARY_FIT_ONLY_NOT_VISUAL_PASS',
           'limitations':'Authored world-normal pigment field; no cast/self shadow or original-light recovery claim. Fit uses retained R09 native matrices and geometry. Holdout samples cover only the unobscured lower arc. Transition width is authored, not independently fitted. Actual GitHub three-state still and motion gate required.'}
    head['gravity_rise_head_style']=VERSION
    head['gravity_rise_head_style_stats']=json.dumps(stats,sort_keys=True)
    return stats
