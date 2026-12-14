"""Bowl-only curved gold form normals on the unchanged native contact shell.

The inherited vessel's depth is compressed to22% for the native illustrative
construction. Its visible color need not inherit that compression's flattened
normal field. This is an explicit NPR material hypothesis, not recovered
photometry or a physical/contact approval. No geometry position is changed.
"""
from __future__ import annotations
import hashlib,json,math
import bpy
from mathutils import Vector

VERSION='GRAVITY_V1_CUP_R15_NATIVE_BOWL_FORM_NORMALS_1'
ATTRIBUTE='gravity_cup_r15_compensated_form_normal'
SOURCE_BOWL_SCALE=(1.,.22,1.08)


def install(scene):
    obj=bpy.data.objects['GravityGoldBowlClosedShell']
    if obj.get('gravity_cup_r15_owner'):raise RuntimeError('R15 bowl candidate already installed')
    mesh=obj.data
    if len(mesh.vertices)!=546 or len(mesh.polygons)!=576:
        raise RuntimeError('Unexpected inherited closed-shell bowl topology')
    scale=obj.matrix_world.to_scale()
    if max(abs(a-b) for a,b in zip(scale,SOURCE_BOWL_SCALE))>2e-6:
        raise RuntimeError('CUP source vessel scale no longer matches the frozen construction')
    original=mesh.materials[0]
    if original.name!='GRAVITY_VOL_cup':raise RuntimeError('Unexpected inherited outer gold material')
    material=original.copy();material.name='GRAVITY_CUP_R15_BowlCurvedGoldForm'
    nodes,links=material.node_tree.nodes,material.node_tree.links
    before_smoothing=[bool(p.use_smooth) for p in mesh.polygons]
    # Continue the native lower-wall curvature through the upper outer wall.
    # The horizontal lip and interior keep their original material boundaries.
    for polygon in mesh.polygons:
        if polygon.index//32 in (8,9):polygon.use_smooth=True
    mesh.update()
    normals=[n.vector.copy() for n in mesh.corner_normals]
    attribute=mesh.attributes.new(ATTRIBUTE,'FLOAT_VECTOR','CORNER')
    encoded=[]
    for data,normal in zip(attribute.data,normals):
        # NORMAL object->world applies inverse transpose of the real object
        # matrix. Multiplying by the constant construction scale beforehand
        # cancels only that scale for camera form shading, retaining rotation.
        value=Vector((normal.x*scale.x,normal.y*scale.y,normal.z*scale.z))
        data.vector=value;encoded.extend(value)
    attr=nodes.new('ShaderNodeAttribute');attr.name='R15 native compensated bowl form normals';attr.attribute_type='GEOMETRY';attr.attribute_name=ATTRIBUTE
    world=nodes.new('ShaderNodeVectorTransform');world.name='R15 rotation-preserving bowl form normal'
    world.vector_type='NORMAL';world.convert_from='OBJECT';world.convert_to='WORLD'
    links.new(attr.outputs['Vector'],world.inputs['Vector'])
    links.new(world.outputs['Vector'],nodes['Unit world normal'].inputs[0])
    # The gold has a warm environment reflection at grazing angles. The
    # inherited upper-key gate belonged to the actor's directional lighting;
    # it rejected the curved lower vessel. Existing warm color/strength and
    # facing falloff remain exactly unchanged. No world light/exposure lift.
    rim=nodes['Key-side rim only']
    for link in list(rim.inputs[1].links):links.remove(link)
    rim.inputs[1].default_value=1.
    material['gravity_material_version']=VERSION
    material['gravity_material_signature']=json.dumps({'base':original.get('gravity_material_signature'),
        'form_normals':'native_round_profile_rotated_without_depth_compression',
        'smooth_outer_bands':[8,9],'rim':'bounded_warm_environment_reflection_existing_strength_color_facing'},sort_keys=True)
    material['gravity_shading_limit']='authored_native_NPR_form_and_reflection_no_recovered_photometry_or_contact_shadow_pass'
    material['gravity_image_inputs']=0
    material['gravity_visual_status']='ISOLATED_BOWL_HYPOTHESIS_REQUIRES_ACTUAL_GITHUB_REVIEW'
    mesh.materials[0]=material;obj['gravity_cup_r15_owner']=VERSION
    obj['gravity_cup_r15_geometry_positions_changed']=False
    return {'object':obj.name,'original_material':original.name,'candidate_material':material.name,
        'native_corner_attribute':ATTRIBUTE,'corner_attribute_count':len(attribute.data),
        'constant_construction_scale':list(scale),'changed_smooth_outer_bands':[8,9],
        'changed_smooth_faces':sum(a!=b.use_smooth for a,b in zip(before_smoothing,mesh.polygons)),
        'body_vertex_positions_changed':0,'body_polygon_indices_changed':0,'prop_or_contact_transform_changed':0,
        'actual_hull_and_contact_geometry_preserved':True,'existing_palette_colors_preserved':True,
        'existing_rim_color_strength_facing_preserved':True,'global_lighting_exposure_changes':0,
        'source_image_inputs':0,'contact_shadow_approved':False,'visual_pass':False}


def verify_normals(scene,frames):
    from research.cup_r11_sequence import entry as base
    obj=bpy.data.objects['GravityGoldBowlClosedShell'];rows=[]
    for frame in frames:
        base.scene_frame(frame)
        transform=obj.matrix_world.to_3x3();inverse=transform.inverted().transposed();rotation=transform.normalized()
        normals=[n.vector.copy() for n in obj.data.corner_normals]
        values=obj.data.attributes[ATTRIBUTE].data
        errors=[]
        for n,d in zip(normals,values):
            actual=(inverse @ d.vector).normalized();expected=(rotation @ n).normalized()
            errors.append((actual-expected).length)
        maximum=max(errors)
        if maximum>2e-6:raise RuntimeError('Encoded native bowl form normals no longer reproduce rotation-only normals')
        rows.append({'frame':frame,'maximum_world_normal_vector_error':maximum,
            'native_corner_normals':len(errors),'pass':True})
    return rows


def material_signature():
    material=bpy.data.materials['GRAVITY_CUP_R15_BowlCurvedGoldForm']
    nodes=[]
    def value(socket):
        if not hasattr(socket,'default_value'):return None
        v=socket.default_value
        if isinstance(v,(str,float,int,bool)):return v
        try:return list(v)
        except TypeError:return str(v)
    for n in sorted(material.node_tree.nodes,key=lambda n:n.name):
        row={'name':n.name,'type':n.bl_idname,'inputs':[(s.name,value(s)) for s in n.inputs],
            'outputs':[(s.name,value(s)) for s in n.outputs]}
        for key in ('operation','blend_type','attribute_name','attribute_type','vector_type','convert_from','convert_to','use_clamp'):
            if hasattr(n,key):row[key]=getattr(n,key)
        if n.type=='VALTORGB':row['ramp']={'interpolation':n.color_ramp.interpolation,
            'elements':[(e.position,list(e.color)) for e in n.color_ramp.elements]}
        nodes.append(row)
    links=sorted((l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in material.node_tree.links)
    return hashlib.sha256(json.dumps({'nodes':nodes,'links':links},sort_keys=True).encode()).hexdigest()
