"""R18: source-constrained corridor light direction over frozen R17 geometry.

Preserves the camera, furniture, apertures, actors and C1 construction.
Native receiving meshes carry two real-world shadow fields. The source
event changes their directional contribution, not an arbitrary brightness
gain. Foreground lamp and ceiling-fixture response have separate ownership.
"""
from __future__ import annotations

import array
import hashlib
import json
import math
import struct
from pathlib import Path

import bpy
from mathutils import Vector

from research.office_r17 import illustrated_office as r17

base = r17.base
FRAME_SCOPE = r17.FRAME_SCOPE
REFERENCE_SHA256 = r17.REFERENCE_SHA256
VERSION = 'office_native_r18_source_direction_owned_desk_fill_1'
CONTRACT = Path(__file__).with_name('light_contract.json')


def source_id():
    h = hashlib.sha256()
    for p in (Path(__file__), CONTRACT, Path(r17.__file__), Path(r17.r16.__file__),
              Path(base.__file__), base.CONTRACT_PATH):
        h.update(p.relative_to(base.ROOT).as_posix().encode()+b'\0')
        h.update(p.read_bytes())
    return h.hexdigest()


def _emitter_samples(origin, y_radius, z_radius):
    o = Vector(origin)
    return [(o, .50), (o+Vector((0,y_radius,0)), .125),
            (o-Vector((0,y_radius,0)), .125),
            (o+Vector((0,0,z_radius)), .125),
            (o-Vector((0,0,z_radius)), .125)]


def _visibility(point, normal, origin, tree, apertures):
    """Same finite apertures/occlusion as R17; only incoming direction differs."""
    p = point + normal*.003
    if p.x <= .165:
        return 0.
    line = p-origin
    q = origin + line*((.16-origin.x)/line.x)
    edge = max((min(q.y-a,b-q.y,q.z-c,d-q.z) for a,b,c,d in apertures), default=-1.)
    if edge <= 0:
        return 0.
    direction = origin-p
    distance = direction.length
    direction.normalize()
    if normal.dot(direction) <= 0:
        return 0.
    hit = tree.ray_cast(p+direction*.006, direction, distance-.018)
    return min(1.,edge/.065) if hit[0] is None else 0.


def _field_weight(point, normal, emitters, tree, apertures):
    return sum(weight*_visibility(point,normal,origin,tree,apertures)
               for origin,weight in emitters)


def _phase_material(name, color):
    mat = base._soft_alpha_paint('R18 '+name, color, .90)
    t = mat.node_tree
    mix = t.nodes['Native pigment alpha']
    for link in list(mix.inputs[0].links):
        t.links.remove(link)
    before = base._node(t,'ShaderNodeAttribute','R18 pre-peak native shadow field')
    before.attribute_name = 'OfficeR18PreLight'
    peak = base._node(t,'ShaderNodeAttribute','R18 peak native shadow field')
    peak.attribute_name = 'OfficeR18PeakLight'
    phase = base._node(t,'ShaderNodeValue','R18 source event angular phase')
    phase.outputs[0].default_value = 0.
    inv = base._node(t,'ShaderNodeMath','R18 complementary angular phase')
    inv.operation='SUBTRACT';inv.inputs[0].default_value=1.
    t.links.new(phase.outputs[0],inv.inputs[1])
    weighted = []
    for label,field,amount in (('pre',before.outputs['Fac'],inv.outputs[0]),
                              ('peak',peak.outputs['Fac'],phase.outputs[0])):
        n=base._node(t,'ShaderNodeMath','R18 '+label+' contribution')
        n.operation='MULTIPLY';t.links.new(field,n.inputs[0]);t.links.new(amount,n.inputs[1])
        weighted.append(n.outputs[0])
    union=base._node(t,'ShaderNodeMath','R18 source directional blend');union.operation='ADD'
    t.links.new(weighted[0],union.inputs[0]);t.links.new(weighted[1],union.inputs[1])
    opacity=base._node(t,'ShaderNodeMath','R18 inherited event amount');opacity.operation='MULTIPLY'
    t.links.new(union.outputs[0],opacity.inputs[0])
    t.links.new(t.nodes['Native pigment opacity'].outputs[0],opacity.inputs[1])
    t.links.new(opacity.outputs[0],mix.inputs[0])
    return mat,phase


def _make_field(state, receiver, weights_a, weights_b, vertices, faces):
    mat,phase=_phase_material(receiver['name'],receiver['color'])
    mesh=bpy.data.meshes.new('OFFICE R18 light support '+receiver['name'])
    mesh.from_pydata(vertices,[],faces);mesh.materials.append(mat);mesh.update()
    for name,values in (('OfficeR18PreLight',weights_a),('OfficeR18PeakLight',weights_b)):
        attrib=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
        for datum,value in zip(attrib.data,values):datum.color=(value,value,value,1.)
    obj=bpy.data.objects.new('OFFICE R18 received aperture light '+receiver['name'],mesh)
    state['collection'].objects.link(obj)
    obj['gravity_native_geometry']=True;obj['gravity_no_outline']=True
    obj['gravity_reference_pixels']=0;obj['receiver_owner']=receiver['name']
    obj['transport']='unchanged finite apertures; native room occlusion; two source-event angular fields'
    state['objects'].append(obj)
    state['r17_light_controls'].append(mat.node_tree.nodes['Native pigment opacity'])
    state['r18_phase_controls'].append(phase)
    return obj


def _overhead_fill(state, tree):
    """Cool top receives its actual near ceiling fixture, independently."""
    contract=state['contract'];layout=contract['r14_layout']['corridor']
    fixtures=contract['r14_fixtures']['1']
    center=Vector((fixtures['x_rows'][0],fixtures['first_y'],-4.5+3.7-.044))
    angle=fixtures['angle'];ca,sa=math.cos(angle),math.sin(angle)
    u=Vector((ca,sa,0))*fixtures['size'][0]*.30
    v=Vector((-sa,ca,0))*fixtures['size'][1]*.30
    emitters=[(center,.50),(center+u,.125),(center-u,.125),(center+v,.125),(center-v,.125)]
    receiver=next(r for r in state['r17_receivers']
        if r['name'].startswith('station -5.609') and r['name'].endswith('worktop -1'))
    o,u,v,n=(receiver[k] for k in ('origin','u','v','normal'))
    nu=max(1,math.ceil(u.length/.10));nv=max(1,math.ceil(v.length/.10))
    vertices=[];weights=[];faces=[]
    for j in range(nv+1):
        for i in range(nu+1):
            p=o+u*(i/nu)+v*(j/nv);origin=p+n*.003;value=0.
            for e,w in emitters:
                ray=e-origin;distance=ray.length;ray.normalize()
                hit=tree.ray_cast(origin+ray*.006,ray,distance-.015)
                if hit[0] is None:
                    value+=w*min(1.,9./(distance*distance))*max(0.,n.dot(ray))**2
            vertices.append(tuple(p+n*.0018));weights.append(value)
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i;face=(a,a+1,a+nu+2,a+nu+1)
            if max(weights[k] for k in face)>0:faces.append(face)
    mat=base._soft_alpha_paint('R18 owned cool ceiling fixture fill','d7dfe9',.42,attribute=True)
    mesh=bpy.data.meshes.new('OFFICE R18 foreground fixture fill Geometry')
    mesh.from_pydata(vertices,[],faces);mesh.materials.append(mat);mesh.update()
    attr=mesh.color_attributes.new(name='OfficeLightWeight',type='FLOAT_COLOR',domain='POINT')
    for datum,value in zip(attr.data,weights):datum.color=(value,value,value,1.)
    obj=bpy.data.objects.new('OFFICE R18 foreground cool ceiling fixture fill',mesh)
    state['collection'].objects.link(obj);state['objects'].append(obj)
    obj['gravity_native_geometry']=True;obj['gravity_no_outline']=True
    obj['gravity_reference_pixels']=0;obj['receiver_owner']=receiver['name']
    obj['light_owner']='existing Floor1 near ceiling fixture; separate from window and desk lamp'
    state['r18_overhead_receipt']={'fixture_center_world':list(center),
        'fixture_source_contract':'r14_fixtures.1 first x row,first_y,size,angle',
        'receiving_surface':receiver['name'],'vertices':len(vertices),'quads':len(faces),
        'nonzero_weights':sum(w>0 for w in weights),'warm_lamp_pool_changed':False}


def _source_observation_checks(state,tree,emitters):
    evidence=[]
    for item in state['r18_contract']['apron_observations']:
        frame=item['frame'];values=base._camera_values(state['contract'],frame)
        p=base._native_point(values,*item['pixel'],x=7.019)
        phase='pre' if frame==330 else 'peak'
        weight=_field_weight(p,Vector((-1,0,0)),emitters[phase],tree,r17.APERTURES)
        evidence.append(dict(item,point_world=list(p),constructed_visibility_weight=weight,
                             classification_agrees=(weight>=.5)==bool(item['lit'])))
    # These independently observed lit/shaded points expose the previous zero
    # transport defect. Agreement is a construction check, never image PASS.
    state['r18_observation_checks']=evidence
    if not all(e['classification_agrees'] for e in evidence):
        raise RuntimeError('Native source-highlight direction lost its bounded geometric classification')


def _project_light(state):
    state['r18_contract']=json.loads(CONTRACT.read_text())
    c=state['r18_contract'];extent=c['finite_emitter_extent']
    emitters={key:_emitter_samples(c['directional_states'][key]['origin'],extent['y_radius'],extent['z_radius'])
              for key in ('pre','peak')}
    upward=[(r17.LIGHT_ORIGIN.copy(),1.)]
    bpy.context.view_layer.update()
    tree=r17._occlusion_tree(state['r17_occluding_objects'])
    state['r17_light_controls']=[];state['r18_phase_controls']=[]
    totals={'receivers':0,'vertices':0,'quads':0,'illuminated_vertices':0}
    coverage=[]
    for receiver in state['r17_receivers']:
        o,u,v,n=(receiver[k] for k in ('origin','u','v','normal'))
        nu=max(1,math.ceil(u.length/receiver['step']));nv=max(1,math.ceil(v.length/receiver['step']))
        vertices=[];wa=[];wb=[];faces=[]
        # The source has both upward ceiling and downward room light. Keep
        # the existing upward lobe; the new upper-window direction must not
        # falsely erase the ceiling event by using one point for every face.
        a,b=(upward,upward) if receiver['name']=='room ceiling' else (emitters['pre'],emitters['peak'])
        for j in range(nv+1):
            for i in range(nu+1):
                p=o+u*(i/nu)+v*(j/nv)
                wa.append(_field_weight(p,n,a,tree,r17.APERTURES)*receiver['strength'])
                wb.append(_field_weight(p,n,b,tree,r17.APERTURES)*receiver['strength'])
                vertices.append(tuple(p+n*.0015))
        for j in range(nv):
            for i in range(nu):
                k=j*(nu+1)+i;face=(k,k+1,k+nu+2,k+nu+1)
                if max(max(wa[q],wb[q]) for q in face)>0:faces.append(face)
        if not faces:continue
        _make_field(state,receiver,wa,wb,vertices,faces)
        counts={'owner':receiver['name'],'quads':len(faces),'vertices':len(vertices),
                'pre_lit_vertices':sum(w>0 for w in wa),'peak_lit_vertices':sum(w>0 for w in wb)}
        coverage.append(counts);totals['receivers']+=1;totals['vertices']+=len(vertices)
        totals['quads']+=len(faces);totals['illuminated_vertices']+=sum(max(a,b)>0 for a,b in zip(wa,wb))
    state['r17_light_geometry']=totals;state['r18_receiver_coverage']=coverage
    _overhead_fill(state,tree)
    _source_observation_checks(state,tree,emitters)


def _remove_known_cup(state):
    """Only remove the source-unsupported F316 near cup, not whole prop sets."""
    obj=bpy.data.objects.get('OFFICE R16 Floor0 sparse source desk details')
    if obj is None:raise RuntimeError('Expected inherited R16 floor0 detail object missing')
    layout=state['contract']['r14_layout']['floor0']
    cx=layout['table_x']-layout['table_width']*.28-.16
    center=Vector((cx,layout['table_y']+1.14,layout['table_top']+.095))
    half=Vector((.038,.038,.053))
    keep=base._Mesh(list(obj.data.materials));removed=0
    for poly in obj.data.polygons:
        vertices=[obj.data.vertices[i].co.copy() for i in poly.vertices]
        inside=all(all(abs(p[axis]-center[axis])<=half[axis] for axis in range(3)) for p in vertices)
        if inside:removed+=1
        else:keep.face(vertices,poly.material_index)
    if removed!=66:raise RuntimeError('Unexpected known-cup topology selection: '+str(removed))
    replacement=keep.object(state['collection'],'OFFICE R18 retained verified floor0 details')
    old=obj.data;obj.data=replacement.data;bpy.data.objects.remove(replacement,do_unlink=True)
    if old.users==0:bpy.data.meshes.remove(old)
    values=base._camera_values(state['contract'],316);right,up,forward=base._camera_basis(values)
    delta=center-Vector(values['position']);focal=1920*values['lens_mm']/36
    px=[960+focal*delta.dot(right)/delta.dot(forward),540-focal*delta.dot(up)/delta.dot(forward)]
    state['r18_removed_cup']={'world_center':list(center),'native_projection_frame':316,
        'native_projection_px':px,'removed_polygons':removed,
        'reason':'Actual R16 cup at this projected point is absent from exact source; source cyan prop is elsewhere',
        'other_sparse_detail_polygons_preserved':True}


def static_field_identity(scene):
    """Bind saved attribute-weight geometry, not only material controls."""
    h=hashlib.sha256();count=0
    for obj in sorted(scene.objects,key=lambda o:o.name):
        if obj.type!='MESH' or not obj.name.startswith('OFFICE R18 '):continue
        h.update(obj.name.encode()+b'\0');mesh=obj.data
        data=array.array('f',[0.])*(3*len(mesh.vertices));mesh.vertices.foreach_get('co',data);h.update(data.tobytes())
        for p in mesh.polygons:
            h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
        for attr in sorted(mesh.color_attributes,key=lambda a:a.name):
            h.update(attr.name.encode()+b'\0')
            data=array.array('f',[0.])*(4*len(attr.data));attr.data.foreach_get('color',data);h.update(data.tobytes())
        count+=1
    return {'sha256':h.hexdigest(),'mesh_count':count}


def build(scene,frame=309):
    prior=r17._project_light
    try:
        r17._project_light=_project_light
        state=r17.build(scene,frame)
    finally:
        r17._project_light=prior
    _remove_known_cup(state)
    state['version']=VERSION;state['source_sha256']=source_id()
    state['stats']['version']=VERSION
    state['stats']['r18_changes']=['source-constrained pre/peak incoming directions',
        'unchanged finite apertures and native furniture occlusion',
        'separate existing upward ceiling lobe',
        'owned near-ceiling-fixture cool worktop fill; unchanged warm lamp pool',
        'only the actual F316 unsupported cup removed']
    set_frame(state,frame)
    return state


def set_frame(state,frame,*,keyframe=False):
    receipt=r17.set_frame(state,frame,keyframe=keyframe)
    phase=base._source_signal([(309,0.),(330,0.),(331,1.),(333,1.),(334,0.),(354,0.)],frame)
    for node in state['r18_phase_controls']:
        node.outputs[0].default_value=phase
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    receipt['version']=VERSION;receipt['r18_source_angular_phase']=phase
    return receipt


def validate(state):
    receipt=r17.validate(state)
    receipt['version']=VERSION
    receipt.pop('r17_window_light_origin_world',None)
    receipt['r18_directional_states']=state['r18_contract']['directional_states']
    receipt['r18_finite_emitter_extent']=state['r18_contract']['finite_emitter_extent']
    receipt['r18_upward_ceiling_lobe_retained']=list(r17.LIGHT_ORIGIN)
    receipt['r18_receiver_coverage']=state['r18_receiver_coverage']
    receipt['r18_source_observation_geometry_checks']=state['r18_observation_checks']
    receipt['r18_cool_fixture_fill']=state['r18_overhead_receipt']
    receipt['r18_removed_unsupported_cup']=state['r18_removed_cup']
    receipt['r18_static_native_fields']=static_field_identity(state['scene'])
    receipt['visual_status']='NO_ACTUAL_R18_IMAGES_YET'
    return receipt
