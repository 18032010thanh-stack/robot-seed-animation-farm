"""Position-aware NPR lighting for the source cup shot.

This is an authored lighting candidate, not recovered original renderer data.
World surface positions/normals respond to a broad, fixed-world upper key and
the moving bowl. The upper key fades as the bowl withdraws from the hatch;
this is an explicit NPR lighting transition supported by source7954/7969
versus7974/7994, not a physically recovered switch or self-shadow solver.
Source pixels are used only as private numeric QA observations.
No bitmap, image texture or camera-space color mask enters the scene.
"""
from __future__ import annotations
import json
import math

VERSION='gravity_cup_position_lighting_candidate_2'
# One bounded fit establishes this candidate; shared rise materials are never
# changed. Direction is expressed in the fixed hatch frame, never image axes.
CONFIG={
    'ambient':.12,'window_power':1.059204679888528,'bowl_power':.732911274861629,
    'wrap':.7833081813564895,'exponent':1.4534841776894574,'range':.5,
    'window_azimuth':-1.2,'window_elevation':.2708431715994952,
    'window_early_drop':.10160613734676403,'bowl_initial_gain':0.,
    'transfer_start':.40,'transfer_end':.62,
    'window_normal_offset':.10,'window_up_offset':.45,'window_right_offset':.4,
    'bowl_up_offset':.14,
    'skin_cool_palette':['4f4f68','77748a','a1a0af','c7c2cc','e1dadc'],
    'skin_warm_palette':['4f4b60','756778','a18c92','c4afa5','e4ccae'],
    'rim_facing':[.14,.37],
    'status':'SPARSE_FIELD_REVISION2_CANDIDATE_NOT_VISUALLY_APPROVED',
}

def _add(a,b):return tuple(x+y for x,y in zip(a,b))
def _mul(a,s):return tuple(x*s for x in a)
def _sub(a,b):return tuple(x-y for x,y in zip(a,b))
def _dot(a,b):return sum(x*y for x,y in zip(a,b))
def _length(a):return math.sqrt(_dot(a,a))
def _unit(a):
    d=_length(a)
    return _mul(a,1/max(d,1.e-10))
def _smooth(low,high,value):
    t=max(0.,min(1.,(value-low)/(high-low)))
    return t*t*(3.-2.*t)

def emitter_positions(stage,config=None):
    """World emitters and action-driven controls, all serializable values.

    The broad upper key is an authored directional field in the hatch frame.
    The actual hatch-point direction is retained separately for the early rim.
    The bowl mouth follows its real object tilt. Transfer uses physical bowl
    withdrawal distance, not a screen coordinate, head mask or fitted pixel.
    """
    c=CONFIG if config is None else config
    h=stage['required_hatch']
    window=_add(h['center'],_add(_mul(h['normal'],c['window_normal_offset']),
               _add(_mul(h['up'],c['window_up_offset']),
                    _mul(h['right'],c['window_right_offset']))))
    # The actual bowl mouth follows the bowl's local +Z, including its tilt.
    rx,ry,rz=stage['bowl_euler'];sx,cx=math.sin(rx),math.cos(rx)
    sy,cy=math.sin(ry),math.cos(ry);sz,cz=math.sin(rz),math.cos(rz)
    up=(cz*sy*cx+sz*sx,sz*sy*cx-cz*sx,cy*cx)
    bowl=_add(stage['bowl_position'],_mul(up,c['bowl_up_offset']))
    azimuth,elevation=c['window_azimuth'],c['window_elevation']
    key=_unit(_add(_add(_mul(h['right'],math.cos(elevation)*math.cos(azimuth)),
                       _mul(h['normal'],math.cos(elevation)*math.sin(azimuth))),
                  _mul(h['up'],math.sin(elevation))))
    withdrawal=_dot(_sub(stage['bowl_position'],h['center']),h['normal'])
    transfer=_smooth(c['transfer_start'],c['transfer_end'],withdrawal)
    early=_smooth(.05,c['transfer_start'],withdrawal)
    bowl_mix=_smooth(.05,c['transfer_end'],withdrawal)
    window_strength=c['window_power']*(1-c['window_early_drop']*early)*(1-transfer)
    bowl_strength=c['bowl_power']*(c['bowl_initial_gain']+(1-c['bowl_initial_gain'])*bowl_mix)
    return {'window':window,'bowl':bowl,'key_direction':key,
            'window_strength':window_strength,'bowl_strength':bowl_strength,
            'withdrawal_distance':withdrawal,'transfer_weight':transfer}

def numeric_field(normal,position,emitters,config=None):
    """Same bounded light field used by the parameter fitter; not a QA PASS."""
    c=CONFIG if config is None else config;terms={}
    for name in ('window','bowl'):
        delta=_sub(emitters[name],position);distance=_length(delta)
        direction=emitters['key_direction'] if name=='window' else _unit(delta)
        facing=max(0.,min(1.,(_dot(normal,direction)+c['wrap'])/(1+c['wrap'])))
        attenuation=1. if name=='window' else 1./(1+(distance/c['range'])**2)
        terms[name]=emitters[name+'_strength']*facing**c['exponent']*attenuation
    intensity=max(0.,min(1.,c['ambient']+sum(terms.values())))
    warm=terms['bowl']/max(1.e-8,sum(terms.values()))
    return intensity,warm,terms

def configure(scene,materials,config=None):
    """Clone only cup skin/clothing and attach an animatable world light field."""
    import bpy
    from .materials import _node,_palette_ramp,linear_rgba
    c=dict(CONFIG if config is None else config)
    lighting={'version':VERSION,'config':c,'coordinate_nodes':[],
              'value_nodes':[],'materials':[]}
    for family in ('skin','shirt'):
        original=materials[family];mat=original.copy();mat.name=original.name+'_cup_position'
        materials[family]=mat;lighting['materials'].append(mat)
        mat['gravity_material_version']=VERSION
        mat['gravity_material_signature']=json.dumps({'base':original.get('gravity_material_signature'),
                                                       'cup_light_field':c},sort_keys=True)
        mat['gravity_shading_limit']='authored_position_aware_NPR_no_occlusion_or_recovered_photometry'
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        geometry=nodes['World surface geometry'];normal=nodes['Unit world normal']
        def node(kind,name):return _node(nodes,kind,name,(-2200,-1500))
        def math_node(name,operation,first=None,second=None):
            n=node('ShaderNodeMath',name);n.operation=operation
            for i,value in enumerate((first,second)):
                if value is None:continue
                if isinstance(value,(int,float)):n.inputs[i].default_value=value
                else:links.new(value,n.inputs[i])
            return n
        key=node('ShaderNodeCombineXYZ','Cup broad upper key world direction')
        lighting['coordinate_nodes'].append(('key_direction',key))
        contributions={};directions={};rim_weights={}
        for name in ('window','bowl'):
            xyz=node('ShaderNodeCombineXYZ','Cup '+name+' world position')
            lighting['coordinate_nodes'].append((name,xyz))
            delta=node('ShaderNodeVectorMath','Cup '+name+' direction vector');delta.operation='SUBTRACT'
            links.new(xyz.outputs['Vector'],delta.inputs[0]);links.new(geometry.outputs['Position'],delta.inputs[1])
            unit=node('ShaderNodeVectorMath','Cup '+name+' unit direction');unit.operation='NORMALIZE'
            links.new(delta.outputs['Vector'],unit.inputs[0]);directions[name]=unit.outputs['Vector']
            dot=node('ShaderNodeVectorMath','Cup '+name+' normal cosine');dot.operation='DOT_PRODUCT'
            links.new(normal.outputs['Vector'],dot.inputs[0])
            links.new(key.outputs['Vector'] if name=='window' else unit.outputs['Vector'],dot.inputs[1])
            add=math_node('Cup '+name+' wrapped cosine','ADD',dot.outputs['Value'],c['wrap'])
            divide=math_node('Cup '+name+' wrapped hemisphere','DIVIDE',add.outputs[0],1+c['wrap']);divide.use_clamp=True
            power=math_node('Cup '+name+' angular response','POWER',divide.outputs[0],c['exponent'])
            strength=node('ShaderNodeValue','Cup '+name+' animated strength')
            strength.outputs[0].default_value=0.
            lighting['value_nodes'].append((name+'_strength',strength))
            energy=math_node('Cup '+name+' incident strength','MULTIPLY',power.outputs[0],strength.outputs[0])
            if name=='bowl':
                length=node('ShaderNodeVectorMath','Cup '+name+' distance');length.operation='LENGTH'
                links.new(delta.outputs['Vector'],length.inputs[0])
                r=math_node('Cup '+name+' normalized distance','DIVIDE',length.outputs['Value'],c['range'])
                sq=math_node('Cup '+name+' distance squared','MULTIPLY',r.outputs[0],r.outputs[0])
                denom=math_node('Cup '+name+' soft attenuation','ADD',sq.outputs[0],1.)
                term=math_node('Cup '+name+' field contribution','DIVIDE',energy.outputs[0],denom.outputs[0])
                rim_weight=math_node('Cup '+name+' local rim energy','DIVIDE',strength.outputs[0],denom.outputs[0]).outputs[0]
            else:
                term=energy;rim_weight=strength.outputs[0]
            contributions[name]=term.outputs[0]
            rim_weights[name]=rim_weight
        total=math_node('Cup total incident field','ADD',contributions['window'],contributions['bowl'])
        level=math_node('Cup ambient and form','ADD',total.outputs[0],c['ambient']);level.use_clamp=True
        links.new(level.outputs[0],nodes['Continuous palette'].inputs['Fac'])
        nodes['Toon shadow amount'].inputs[1].default_value=0.
        # The physical point directions still control the warm edge. Their
        # energy blend follows the same action transfer, so the late rim is
        # underneath the head instead of remaining on the crown.
        weighted=[]
        for name in ('window','bowl'):
            w=node('ShaderNodeVectorMath','Cup '+name+' weighted rim direction');w.operation='SCALE'
            links.new(directions[name],w.inputs[0]);links.new(rim_weights[name],w.inputs['Scale']);weighted.append(w.outputs['Vector'])
        vector=node('ShaderNodeVectorMath','Cup resultant light direction');vector.operation='ADD'
        links.new(weighted[0],vector.inputs[0]);links.new(weighted[1],vector.inputs[1])
        unit=node('ShaderNodeVectorMath','Cup unit resultant light');unit.operation='NORMALIZE';links.new(vector.outputs['Vector'],unit.inputs[0])
        links.new(unit.outputs['Vector'],nodes['World rim direction'].inputs[1])
        if family=='skin':
            colors=[linear_rgba(x) for x in c['skin_cool_palette']]
            for element,color in zip(sorted(nodes['Continuous palette'].color_ramp.elements,key=lambda e:e.position),colors):element.color=color
            warm_palette=_palette_ramp(nodes,[linear_rgba(x) for x in c['skin_warm_palette']],
                                       'Cup warm source palette',(-120,800),'LINEAR')
            links.new(level.outputs[0],warm_palette.inputs['Fac'])
            denominator=math_node('Cup color contribution denominator','MAXIMUM',total.outputs[0],1.e-8)
            warm=math_node('Cup bowl color fraction','DIVIDE',contributions['bowl'],denominator.outputs[0]);warm.use_clamp=True
            mix=node('ShaderNodeMixRGB','Cup cool and warm response');mix.blend_type='MIX'
            links.new(warm.outputs[0],mix.inputs[0]);links.new(nodes['Continuous palette'].outputs['Color'],mix.inputs[1]);links.new(warm_palette.outputs['Color'],mix.inputs[2])
            links.new(mix.outputs['Color'],nodes['Bounded rim color'].inputs[1])
            low,high=c['rim_facing'];nodes['Rim facing falloff offset'].inputs[1].default_value=low
            nodes['Rim facing falloff range'].inputs[1].default_value=high-low
        mat['gravity_visual_status']='CANDIDATE_REQUIRES_GITHUB_SOURCE_COMPARISON'
    return lighting

def set_frame(lighting,stage,frame,keyframe=False):
    positions=emitter_positions(stage,lighting['config'])
    def assign(socket,value):
        socket.default_value=value
        if keyframe:
            socket.keyframe_insert(data_path='default_value',frame=frame)
            action=socket.id_data.animation_data.action
            curve=action.fcurves.find(socket.path_from_id('default_value'))
            if curve:
                for point in curve.keyframe_points:
                    if abs(point.co.x-frame)<1.e-5:point.interpolation='LINEAR'
    for name,node in lighting['coordinate_nodes']:
        for axis,value in zip(('X','Y','Z'),positions[name]):
            assign(node.inputs[axis],value)
    for name,node in lighting['value_nodes']:
        assign(node.outputs[0],positions[name])
    return positions
