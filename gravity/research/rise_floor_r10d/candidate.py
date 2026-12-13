"""Isolated native scalar contact-pigment candidate; no image inputs."""
import json
from pathlib import Path


def apply_candidate():
    import bpy
    data=json.loads(Path(__file__).with_name('contact_field_candidate.json').read_text())
    group=bpy.data.node_groups.get('GravityBasinFloorShadowR08E')
    if group is None:
        raise RuntimeError('Expected preserved V1 floor pigment group')
    subtract=[n for n in group.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='SUBTRACT']
    multiply=[n for n in group.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='MULTIPLY']
    ramps=[n for n in group.nodes if n.bl_idname=='ShaderNodeValToRGB']
    if len(subtract)!=1 or len(multiply)!=1 or len(ramps)!=1:
        raise RuntimeError('Floor pigment graph changed; review before applying')
    cx,cy,sx,sy,minimum=data['candidate']
    subtract[0].inputs[1].default_value=(cx,cy,0)
    multiply[0].inputs[1].default_value=(1/sx,1/sy,0)
    ramp=ramps[0].color_ramp
    if len(ramp.elements)!=len(data['profile_knots']):
        raise RuntimeError('Unexpected floor pigment profile')
    for element,position,brightness in zip(ramp.elements,data['profile_knots'],data['profile_brightness']):
        element.position=position
        element.color=(brightness,brightness,brightness,1)
    group['gravity_contact_candidate']='R10D_SHARED_FOOTPRINT_NOT_VISUALLY_APPROVED'
    return {'version':'r10d_shared_contact_footprint_candidate','parameters':data['candidate'],
            'source_pixels':0,'camera_or_actor_moved':False,
            'floor_light_field_changed':False,'geometry_AO_changed':False,
            'status':'GITHUB_RENDER_REQUIRED'}
