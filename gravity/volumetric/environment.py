"""Transfer authored V1 chamber geometry onto inferred room surfaces.

This keeps original authored pigment, outlines and UVs, not source pixels.
The perspective calibration is a reconstruction candidate. The optional cup
corner adds a static, thick hatch wall, perpendicular return and floor behind
that pigment. Its return position and hidden thickness remain inferred; it
does not establish the rest of the room or change the default rise transfer.
No cached image is accepted here.
"""
import math
import bpy
from mathutils import Vector, Matrix
from .camera import ray_plane, ray, basis

# Scale each paint plane uniformly about the design camera. Offsetting each
# vertex by a constant length along its normalized ray bends broad triangles;
# that put later thin strokes behind the floor. Homothety preserves a plane
# and its source projection, while making draw order strictly monotone.
# 3e-6 corresponds to V1's .003 layer /1000 camera-depth ratio.
PAINT_LAYER_FRACTION=.000003
ARCHITECTURE_VERSION='gravity_cup_corner_surface_art_2'


def _projective_uv(tree, visited):
    """Restore the design projection after moving triangles into 3D.

    Ordinary UV interpolation is perspective correct in the NEW geometry and
    therefore is not affine in the authored screen plane. Store (u*w,v*w,w)
    and divide in the shader. This is a projective material coordinate system,
    not a reference image or camera-dependent replacement for room geometry.
    It remains attached to the same surface when the camera subsequently moves.
    """
    if tree.as_pointer() in visited or tree.get('gravity_projective_uv'):
        return
    visited.add(tree.as_pointer())
    tree['gravity_projective_uv']=True
    nodes,links=tree.nodes,tree.links
    for node in list(nodes):
        if node.bl_idname=='ShaderNodeGroup' and node.node_tree:
            _projective_uv(node.node_tree,visited)
        if node.bl_idname!='ShaderNodeUVMap':
            continue
        destinations=[link.to_socket for link in list(node.outputs['UV'].links)]
        if not destinations:
            continue
        for link in list(node.outputs['UV'].links):links.remove(link)
        depth=nodes.new('ShaderNodeAttribute');depth.attribute_name='ChamberDesignDepth'
        divide=nodes.new('ShaderNodeVectorMath');divide.operation='DIVIDE'
        divide.label='Authored UV / homogeneous design depth'
        links.new(node.outputs['UV'],divide.inputs[0])
        links.new(depth.outputs['Fac'],divide.inputs[1])
        for socket in destinations:links.new(divide.outputs['Vector'],socket)


def _contact_occlusion(material):
    """Contact darkening from the current actor geometry, evaluated in Cycles.

    This is ambient occlusion, not a claim of a directionally correct cast
    shadow. It is evaluated once on the opaque floor, not on every paint layer.
    """
    if not material.get('analytic_floor_field') or material.get('volume_contact_ao'):
        return False
    nodes,links=material.node_tree.nodes,material.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    ao=nodes.new('ShaderNodeAmbientOcclusion');ao.samples=8
    ao.name='GravityGeometryContactAO'
    ao.only_local=False;ao.inside=False
    ao.inputs['Distance'].default_value=.65
    normal=nodes.new('ShaderNodeCombineXYZ');normal.inputs['Z'].default_value=1
    links.new(normal.outputs['Vector'],ao.inputs['Normal'])
    factor=nodes.new('ShaderNodeMapRange')
    factor.name='GravityGeometryContactFactor'
    factor.inputs['From Min'].default_value=0;factor.inputs['From Max'].default_value=1
    factor.inputs['To Min'].default_value=.42;factor.inputs['To Max'].default_value=1
    links.new(ao.outputs['AO'],factor.inputs['Value'])
    multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY'
    multiply.inputs[0].default_value=1
    if emission.inputs['Color'].is_linked:
        old=emission.inputs['Color'].links[0];source=old.from_socket;links.remove(old)
        links.new(source,multiply.inputs[1])
    else:multiply.inputs[1].default_value=emission.inputs['Color'].default_value
    links.new(factor.outputs['Result'],multiply.inputs[2])
    links.new(multiply.outputs[0],emission.inputs['Color'])
    material['volume_contact_ao']=True
    return True


def _configure_hybrid_floor_pigment():
    """Apply the reviewed R10D shared footprint on the retained native floor.

    These scalar coefficients were fitted to the actual R10C render and
    checked on an unused key. They do not contain or sample a source image.
    The inner/back region remains a visual canary, and the floor's separate
    illumination field, cracks, relief and geometry AO are not changed here.
    """
    group=bpy.data.node_groups.get('GravityBasinFloorShadowR08E')
    if group is None:
        raise RuntimeError('Expected preserved V1 floor pigment group')
    subtract=[n for n in group.nodes if n.bl_idname=='ShaderNodeVectorMath'
              and n.operation=='SUBTRACT']
    multiply=[n for n in group.nodes if n.bl_idname=='ShaderNodeVectorMath'
              and n.operation=='MULTIPLY']
    ramps=[n for n in group.nodes if n.bl_idname=='ShaderNodeValToRGB']
    if len(subtract)!=1 or len(multiply)!=1 or len(ramps)!=1:
        raise RuntimeError('Floor pigment graph changed; recheck its contract')
    parameters=(437.2012604467661,358.61229425573293,
                92.83666511230078,17.205873564769462,.27460430851698087)
    positions=(0.,.40,.58,.73,.85,1.)
    brightness=(parameters[4],parameters[4],.35197984894183626,
                .6131222978757231,.9322964021282516,1.)
    if (not all(math.isfinite(v) for v in parameters+positions+brightness)
            or min(parameters[2:4])<=0
            or not all(0<=v<=1 for v in brightness)):
        raise ValueError('Invalid shared floor pigment coefficients')
    ramp=ramps[0].color_ramp
    if ramp.interpolation!='EASE' or len(ramp.elements)!=len(positions):
        raise RuntimeError('Unexpected retained V1 floor pigment profile')
    if any(abs(e.position-p)>1e-6 for e,p in zip(ramp.elements,positions)):
        raise RuntimeError('Retained floor pigment knots changed')
    existing=tuple(subtract[0].inputs[1].default_value)
    expected=(parameters[0],parameters[1],0.) if group.get('gravity_contact_candidate') else (449.,365.,0.)
    if any(abs(a-b)>1e-4 for a,b in zip(existing,expected)):
        raise RuntimeError('Unexpected floor pigment baseline or double application')
    cx,cy,sx,sy,_=parameters
    subtract[0].inputs[1].default_value=(cx,cy,0)
    multiply[0].inputs[1].default_value=(1/sx,1/sy,0)
    for element,value in zip(ramp.elements,brightness):
        element.color=(value,value,value,1)
    group['gravity_contact_candidate']='R10D_SHARED_FOOTPRINT_NOT_VISUALLY_APPROVED'
    return {'version':'r10d_shared_contact_footprint_candidate',
            'parameters':parameters,'profile_knots':positions,
            'profile_brightness':brightness,'source_pixels':0,
            'camera_or_actor_moved':False,'floor_light_field_changed':False,
            'geometry_AO_changed':False,
            'peer_review':'qa/r10d_floor_independent_peer_review.json',
            'limits':['Unsampled inner/back footprint needs actual visual review.',
                      'Floor marks, room wear and directional shadow remain open.'],
            'status':'ACTUAL_GITHUB_COMPARISON_REQUIRED'}


def configure_hybrid_contact(room):
    """Keep geometric foot contact below the authored floor-shadow drawing.

    The retained V1 floor already includes the illustrated basin/contact
    field. R10's .65 m body-wide AO multiplied another broad shadow over
    that drawing. For the hybrid representation only, constrain additional
    geometric darkening to a short foot-scale neighbourhood. R10D adjusts
    the shared illustrated contact footprint; its independent low-order
    illumination field is retained.
    """
    materials={material for obj in room['objects'] if obj.type=='MESH'
               for material in obj.data.materials if material}
    changed=[]
    for material in materials:
        if not material.get('volume_contact_ao'):
            continue
        ao=material.node_tree.nodes.get('GravityGeometryContactAO')
        factor=material.node_tree.nodes.get('GravityGeometryContactFactor')
        if ao is None or factor is None:
            raise RuntimeError('Missing explicit native contact shader controls')
        ao.inputs['Distance'].default_value=.12
        factor.inputs['To Min'].default_value=.84
        material['gravity_contact_policy']='authored_floor_shadow_plus_local_geometry_contact'
        changed.append({'material':material.name,'ao_distance_m':.12,
                        'minimum_linear_multiplier':.84,'maximum_extra_darkening':.16})
    if not changed:
        raise RuntimeError('Hybrid contact policy did not reach the native floor')
    pigment=_configure_hybrid_floor_pigment()
    return {'version':'V1_hybrid_local_contact_candidate_2','materials':changed,
            'authored_contact_footprint':pigment,
            'authored_floor_light_field_changed':False,'image_inputs':0,
            'status':'ACTUAL_GITHUB_CONTACT_COMPARISON_REQUIRED'}


def _floor_y(x):
    if x <= 527.0:
        return 306.0+(527.0-x)*24.0/927.0
    return 306.0+(x-527.0)*13.0/833.0


def _planes(camera, architecture=None):
    up=Vector((0,0,1))
    corner=ray_plane(camera,527,306,(0,0,0),up)
    left=ray_plane(camera,-400,330,(0,0,0),up)
    right=ray_plane(camera,1360,319,(0,0,0),up)
    result={'left':(corner,(left-corner).cross(up).normalized()),
            'right':(corner,(right-corner).cross(up).normalized()),
            'floor':(Vector((0,0,0)),up)}
    if architecture is not None:
        # The hatch plane is the shared coordinate contract. Re-project the
        # existing left-wall pigment if that candidate plane changes later;
        # never maintain an independent hard-coded wall normal here.
        contract=_cup_contract(architecture)
        result['left']=(contract['center'],contract['normal'])
        result['cup_return']=(contract['return_point'],contract['right'])
    return result


def _cup_contract(architecture):
    if architecture.get('kind')!='cup_corner':
        raise ValueError('Only the explicitly scoped cup_corner architecture is implemented')
    hatch=architecture['hatch']
    center=Vector(hatch['center'])
    right,normal,up=(Vector(hatch[k]) for k in ('right','normal','up'))
    values=tuple(center)+tuple(right)+tuple(normal)+tuple(up)
    if not all(math.isfinite(v) for v in values):
        raise ValueError('Cup architecture coordinates must be finite')
    if min(right.length,normal.length,up.length)<1e-8:
        raise ValueError('Cup architecture basis vectors must be nonzero')
    right.normalize();normal.normalize();up.normalize()
    if right.cross(up).dot(normal)<.9999 or up.dot(Vector((0,0,1)))<.9999:
        raise ValueError('Cup corner requires an upright right x up = inward-normal frame')
    if max(abs(right.dot(up)),abs(right.dot(normal)),abs(up.dot(normal)))>1e-4:
        raise ValueError('Cup corner basis must be orthogonal')
    returned=hatch['return_wall_candidate']
    return_point=Vector(returned['point'])
    return_normal=Vector(returned['normal']).normalized()
    if return_normal.dot(right)<.9999:
        raise ValueError('Cup return normal must be the hatch right direction')
    if abs((return_point-center).dot(normal))>1e-4:
        raise ValueError('Cup return must meet the contracted hatch-wall plane')
    return_x=(return_point-center).dot(right)
    if return_x>=-float(hatch['width'])/2:
        raise ValueError('Cup return would intersect the hatch footprint')
    cameras=list(architecture['cameras'])
    frames=list(architecture.get('source_frames',[]))
    if not cameras or (frames and len(frames)!=len(cameras)):
        raise ValueError('Supply fixed camera scope and matching source_frames for cup coverage')
    return dict(center=center,right=right,normal=normal,up=up,
                return_point=return_point,return_x=return_x,hatch=hatch,
                return_status=returned.get('status','inferred_not_verified'),
                cameras=cameras,source_frames=frames)


def _coverage_bounds(contract):
    """Bound one static corner using all declared source-camera frusta.

    Rays only measure how much of the already-declared planes is required.
    They do not move a plane, create a camera-facing patch, or infer another
    room. The 4% image overscan and .30 m surface margin are build allowances.
    """
    center,right,normal=(contract[k] for k in ('center','right','normal'))
    return_x=contract['return_x']
    points=[];counts={'hatch_wall':0,'return_wall':0,'floor':0}
    greatest_distance=0.
    for camera in contract['cameras']:
        origin=Vector(camera['position'])
        camera_right,camera_up,forward=(Vector(camera[k]) for k in ('right','up','forward'))
        focal=1920.*float(camera.get('lens_mm',camera.get('lens')))/float(camera.get('sensor_width_mm',36.))
        if not math.isfinite(focal) or focal<=0:
            raise ValueError('Cup coverage requires a positive perspective focal length')
        # Shift-free source staging is an explicit contract, not an ignored
        # option. A future shifted camera must update this ray construction.
        if abs(camera.get('shift_x',0.))>1e-9 or abs(camera.get('shift_y',0.))>1e-9:
            raise ValueError('Cup coverage has not been calibrated for camera shift')
        delta=origin-center
        local_x,local_n=delta.dot(right),delta.dot(normal)
        if local_x<=return_x or local_n<=0 or origin.z<=0:
            raise ValueError('Cup source camera lies outside the declared corner interior')
        points.append((local_x,local_n,origin.z))
        for ix in range(7):
            for iy in range(5):
                x=-.04*1920.+ix*(1.08*1920.)/6
                y=-.04*1080.+iy*(1.08*1080.)/4
                direction=(forward+camera_right*((x-960.)/focal)+camera_up*((540.-y)/focal)).normalized()
                dx,dn=direction.dot(right),direction.dot(normal)
                hits=[]
                if dn < -1e-9:
                    distance=-local_n/dn
                    p=origin+direction*distance
                    u=(p-center).dot(right)
                    if u>=return_x-1e-7 and p.z>=-1e-7:
                        hits.append((distance,'hatch_wall',(u,0.,p.z)))
                if dx < -1e-9:
                    distance=(return_x-local_x)/dx
                    p=origin+direction*distance
                    v=(p-center).dot(normal)
                    if v>=-1e-7 and p.z>=-1e-7:
                        hits.append((distance,'return_wall',(return_x,v,p.z)))
                if direction.z < -1e-9:
                    distance=-origin.z/direction.z
                    p=origin+direction*distance
                    u,v=(p-center).dot(right),(p-center).dot(normal)
                    if u>=return_x-1e-7 and v>=-1e-7:
                        hits.append((distance,'floor',(u,v,0.)))
                if not hits:
                    raise ValueError('Cup frustum leaves the declared walls/floor; add evidence before expanding architecture')
                distance,side,local=min(hits,key=lambda hit:hit[0])
                if distance>30.:
                    raise ValueError('Cup coverage exceeds30 m; reject the candidate geometry instead of hiding the gap')
                greatest_distance=max(greatest_distance,distance)
                counts[side]+=1;points.append(local)
    xmax=max(max(p[0] for p in points),float(contract['hatch']['width'])/2)+.30
    nmax=max(p[1] for p in points)+.30
    zmax=max(max(p[2] for p in points),center.z+float(contract['hatch']['height'])/2)+.30
    if max(xmax-return_x,nmax,zmax)>20.:
        raise ValueError('Cup slab dimensions exceed20 m; room calibration requires review')
    return dict(xmin=return_x,xmax=xmax,nmax=nmax,zmax=zmax,
                sampled_rays=sum(counts.values()),ray_surface_counts=counts,
                maximum_sampled_ray_distance=greatest_distance,
                overscan_fraction=.04,surface_margin=.30)


def _architecture_material(source,name):
    """Reuse native pigment for the camera, opaque diffuse for other rays.

    The copied procedural graph is independent at the material level; shared
    read-only groups retain the original authored field. No texture is loaded
    and the new walls do not act as large emission lights in Cycles.
    """
    material=source.copy();material.name=name
    nodes,links=material.node_tree.nodes,material.node_tree.links
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output)
    old=output.inputs['Surface'].links[0]
    camera_shader=old.from_socket;links.remove(old)
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    diffuse=nodes.new('ShaderNodeBsdfDiffuse');diffuse.inputs['Roughness'].default_value=1.
    if emission.inputs['Color'].is_linked:
        links.new(emission.inputs['Color'].links[0].from_socket,diffuse.inputs['Color'])
    else:
        diffuse.inputs['Color'].default_value=emission.inputs['Color'].default_value
    path=nodes.new('ShaderNodeLightPath')
    mix=nodes.new('ShaderNodeMixShader')
    links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    links.new(diffuse.outputs[0],mix.inputs[1]);links.new(camera_shader,mix.inputs[2])
    links.new(mix.outputs[0],output.inputs['Surface'])
    material['gravity_architecture_version']=ARCHITECTURE_VERSION
    material['gravity_source_material']=source.name
    material['gravity_reference_images']=0
    material['gravity_non_camera_surface']='opaque_diffuse_not_emission'
    return material


def _solid_slab(collection,name,origin,u,v,normal,umin,umax,vmin,vmax,front,thickness,material,design_camera):
    if u.cross(v).dot(normal)<.9999:
        raise ValueError('Architecture slab coordinates must be right-handed')
    vertices=[]
    for w in (front,front-thickness):
        for a,b in ((umin,vmin),(umax,vmin),(umax,vmax),(umin,vmax)):
            vertices.append(origin+u*a+v*b+normal*w)
    faces=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    mesh=bpy.data.meshes.new(name+'Mesh')
    mesh.from_pydata(vertices,[],faces);mesh.materials.append(material);mesh.update()
    forward=basis(design_camera)[2]
    camera_right,camera_up,_=basis(design_camera)
    focal=960.*design_camera.data.lens/design_camera.data.sensor_width
    depths=[];uvs=[]
    for p in vertices:
        delta=p-design_camera.location;depth=delta.dot(forward)
        if depth<=1e-6:
            raise ValueError('Architecture lies behind its fixed pigment design projection')
        x=480.+focal*delta.dot(camera_right)/depth
        y=270.-focal*delta.dot(camera_up)/depth
        depths.append(depth);uvs.append((x*depth,y*depth))
    attribute=mesh.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT')
    attribute.data.foreach_set('value',depths)
    # Both are named in the retained base materials and nested illumination
    # graph. Weighted UV values are linearly clipped by the hatch cutter.
    for name in ('CanvasUV','RoomDesignUV'):
        layer=mesh.uv_layers.new(name=name)
        for loop in mesh.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
    obj=bpy.data.objects.new(mesh.name[:-4],mesh);collection.objects.link(obj)
    obj['gravity_architecture_version']=ARCHITECTURE_VERSION
    obj['gravity_reference_image_inputs']=0
    obj['gravity_no_outline']=True
    obj['gravity_geometry_role']='static_closed_coverage_slab_before_hatch_cut'
    obj['gravity_wall_thickness']=thickness
    obj['gravity_visual_status']='CANDIDATE_NOT_APPROVED'
    return obj


def _return_surface_art(scene,design_camera,contract,bounds,collection):
    """Own the cup return's paint in metric plane coordinates, not view UVs.

    R04 cloned only the old base gradient: its separate seams/peels stayed on
    the other wall, correctly hidden by this opaque return. Reuse V1 native
    pigment/scuff primitives on this actual surface instead. Layout anchors
    are one static compromise of source7954/7994, not recovered room truth.
    """
    import native_canvas
    from room_native import (_poly,_batch_lines,_material_wear,_painted_surface,
                             _observed_wall_wear_w2,_seam_paint_loss)
    units=200.;width=bounds['nmax']*units;height=bounds['zmax']*units
    canvas=native_canvas.Canvas((0,0,width,height),1,name='CupReturnSurfacePaint',scene=scene)
    base=canvas.grad((0,0,width,height),['292838','3d394f','302d43'])
    canvas.box(0,0,width,height,base)
    _material_wear(canvas,base,.13,.72)
    _painted_surface(canvas,base,.20,(.035,.035))
    # Source left field contains broad plates and one narrow vertical pier.
    # The current camera/return calibration leaves .2m cross-frame seam
    # residuals. These fixed values deliberately do not follow the camera.
    seam_z=(1.90,3.40)
    seam_n=(.75,1.95,3.50,4.80)
    paths=[]
    for z in seam_z:
        y=(bounds['zmax']-z)*units
        paths.append([(0.,y),(width,y)])
    for n in seam_n:
        if n<bounds['nmax']:paths.append([(n*units,0.),(n*units,height)])
    _batch_lines(canvas,paths,'17182d',1.35)
    _batch_lines(canvas,[[(x+.65,y+.65) for x,y in path] for path in paths],'a59baa24',.55)
    _seam_paint_loss(canvas,paths,seed=486)
    # The retained authored V1 peel/scuff vocabulary is remapped as surface
    # pigment. Reuse does not imply these old8098 shape positions are exact
    # sourcecup positions. Do not carry the old camera-fitted light field.
    for row,(low,high) in enumerate(((1.90,3.40),(3.40,bounds['zmax']))):
        canvas.c.save()
        canvas.c.rectangle(0.,(bounds['zmax']-high)*units,width,(high-low)*units);canvas.c.clip()
        canvas.c.translate(-35.*row,(bounds['zmax']-high)*units)
        canvas.c.scale(width/960.,(high-low)*units/300.)
        _observed_wall_wear_w2(canvas)
        canvas.c.restore()
    stats=canvas.finalize();objects=[]
    center,right,normal,up=(contract[k] for k in ('center','right','normal','up'))
    origin=Vector((center.x,center.y,0.))+right*contract['return_x']
    for obj in list(canvas.collection.all_objects):
        if obj.type!='MESH':continue
        order=int(obj.get('canvas_order',0));offset=.0005+order*.000002
        for vertex in obj.data.vertices:
            n=vertex.co.x/units;z=bounds['zmax']+vertex.co.y/units
            vertex.co=origin+normal*n+up*z+right*offset
        # Canvas +Z becomes the opposite plane normal under this metric
        # mapping. Reverse winding so its visible side faces the room.
        obj.data.flip_normals();obj.data.update();obj.matrix_world=Matrix.Identity(4)
        obj['source_role']='V1 native pigment vocabulary owned by cup return plane'
        obj['gravity_surface_coordinates']='metric_return_N_Z_not_camera_projected'
        obj['gravity_reference_images']=0
        for attr in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,attr):setattr(obj,attr,False)
        objects.append(obj)
    pier_material=_architecture_material(canvas._material('363448'),'GRAVITY_CUP_ReturnPier')
    plinth_material=_architecture_material(canvas._material('242437'),'GRAVITY_CUP_ReturnLowBand')
    common=dict(collection=collection,design_camera=design_camera,origin=origin,
                u=up,v=normal,normal=right)
    pier=_solid_slab(**common,name='GravityCupReturnPier',umin=1.62,umax=bounds['zmax'],
                    vmin=1.85,vmax=2.05,front=.030,thickness=.035,material=pier_material)
    plinth=_solid_slab(**common,name='GravityCupReturnLowBand',umin=1.62,umax=1.90,
                      vmin=-.02,vmax=bounds['nmax'],front=.022,thickness=.030,material=plinth_material)
    objects.extend((pier,plinth))
    stats.update({'mapping':'fixed_metric_return_plane_N_Z','units_per_meter':units,
        'reference_images':0,'camera_fitted_illumination_reused':False,
        'seam_z':list(seam_z),'seam_n':list(seam_n),'pier_n_interval':[1.85,2.05],
        'source_anchor_status':'inferred_static_compromise; cross-frame_seam_residual_about_.2m',
        'paint_pattern_source':'retained_room_native_w2_peels_scuffs_and_seam_loss_primitives',
        'visual_status':'CANDIDATE_NOT_APPROVED'})
    return objects,stats


def _build_cup_architecture(scene,design_camera,architecture,base_materials,paint_anchor):
    contract=_cup_contract(architecture);bounds=_coverage_bounds(contract)
    center,right,normal,up=(contract[k] for k in ('center','right','normal','up'))
    # Lower authored orders are behind the physical plane. Keep the backing
    # just behind the entire retained stack, within hatch.py's explicit cut
    # tolerance. Failure is reported instead of moving the hatch toward camera.
    wall_stack=abs((design_camera.location-center).dot(normal))*(paint_anchor-2)*PAINT_LAYER_FRACTION
    wall_offset=wall_stack+.0008
    if wall_offset>=float(contract['hatch'].get('aperture_plane_tolerance',.05))-.0002:
        raise ValueError('Cup paint stack exceeds aperture cut tolerance; coordinate geometry before rendering')
    floor_offset=abs(design_camera.location.z)*paint_anchor*PAINT_LAYER_FRACTION+.0008
    thickness=.20
    collection=bpy.data.collections.new('GravityCupArchitecture')
    scene.collection.children.link(collection)
    wall_material=_architecture_material(base_materials['left'],'GRAVITY_CUP_CoverageWallNativePigment')
    floor_material=_architecture_material(base_materials['floor'],'GRAVITY_CUP_CoverageFloorNativePigment')
    floor_origin=Vector((center.x,center.y,0.))
    common=dict(collection=collection,design_camera=design_camera)
    hatch_wall=_solid_slab(**common,name='GravityCupHatchWall',origin=floor_origin,
        u=right,v=up,normal=normal,umin=bounds['xmin']-thickness,umax=bounds['xmax'],
        vmin=-floor_offset-thickness,vmax=bounds['zmax'],front=-wall_offset,
        thickness=thickness,material=wall_material)
    # Return front is a real perpendicular plane, not a projection attached to
    # the camera. Its location comes only from the explicit inferred contract.
    return_origin=floor_origin+right*contract['return_x']
    return_wall=_solid_slab(**common,name='GravityCupReturnWall',origin=return_origin,
        u=up,v=normal,normal=right,umin=-floor_offset-thickness,umax=bounds['zmax'],
        vmin=-wall_offset-thickness,vmax=bounds['nmax'],front=0.,
        thickness=thickness,material=wall_material)
    floor=_solid_slab(**common,name='GravityCupFloor',origin=floor_origin,
        u=normal,v=right,normal=up,umin=-wall_offset-thickness,umax=bounds['nmax'],
        vmin=bounds['xmin']-thickness,vmax=bounds['xmax'],front=-floor_offset,
        thickness=thickness,material=floor_material)
    surface_objects,surface_stats=_return_surface_art(
        scene,design_camera,contract,bounds,collection)
    hatch_wall['gravity_geometry_role']='thick_hatch_wall_front_requires_explicit_aperture_cut'
    return_wall['gravity_plane_status']=contract['return_status']
    stats=dict(version=ARCHITECTURE_VERSION,status='CANDIDATE_NOT_APPROVED',
        kind='fixed_hatch_wall_perpendicular_return_floor',
        frame_scope=contract['source_frames'],static_geometry=True,
        source_evidence='cup7954/7994 left gray panel field and strongly receding hatch wall',
        plane_basis_source='required_hatch_shared_contract_not_recovered_room_angle',
        return_plane_status=contract['return_status'],
        return_local_x=contract['return_x'],slab_thickness=thickness,
        inferred_properties=['return_position','hidden_thickness','coverage_extents'],
        bounds=bounds,wall_front_behind_paint=wall_offset,floor_front_behind_paint=floor_offset,
        structural_slabs=3,return_surface=surface_stats,reference_image_inputs=0,
        material_source='copied_V1_native_base_procedural_materials_fixed_design_UV',
        hatch_aperture='driver_must_call_carve_aperture_before_build_hatch',
        visible_panel_pier_layout='static_source_anchored_candidate_not_source_matched',
        unobserved_rooms='not_built')
    return [hatch_wall,return_wall,floor]+surface_objects,stats


def _clip(poly, signed_distance, keep_positive):
    result=[]
    if not poly:
        return result
    previous=poly[-1];dp=signed_distance(previous)
    for current in poly:
        dc=signed_distance(current)
        inside_current=dc>=-1e-7 if keep_positive else dc<=1e-7
        inside_previous=dp>=-1e-7 if keep_positive else dp<=1e-7
        if inside_current!=inside_previous:
            t=dp/(dp-dc)
            result.append(tuple(a+t*(b-a) for a,b in zip(previous,current)))
        if inside_current:
            result.append(current)
        previous,dp=current,dc
    return result


def _pieces(poly):
    # Split on both room corners and floor seams. UV values interpolate with
    # geometry, so a triangle spanning surfaces never bridges the room corner.
    for side, positive in [('left',False),('right',True)]:
        half=_clip(poly,lambda v:v[0]-527.0,positive)
        if not half:
            continue
        wall=_clip(half,lambda v:v[1]-_floor_y(v[0]),False)
        floor=_clip(half,lambda v:v[1]-_floor_y(v[0]),True)
        if len(wall)>=3:
            yield side,wall
        if len(floor)>=3:
            yield 'floor',floor


def build_chamber(scene, design_camera, architecture=None):
    """Build retained V1 paint and optionally one explicit cup corner.

    ``architecture=None`` preserves the rise-shot transfer. For the cup shot:
    ``{'kind':'cup_corner', 'hatch':cup_state(7954)['required_hatch'],
       'cameras':[cup_state(f)['camera'] for f in range(7954,7995)],
       'source_frames':list(range(7954,7995))}``.
    Use the same full scope for every render chunk so static architecture is
    identical. The caller must cut the hatch after this function returns.
    """
    import native_canvas
    from room_native import draw_room
    canvas=native_canvas.Canvas((0,0,960,540),2,name='ChamberSurfaceArtwork',scene=scene,depth=1,layer_step=.003)
    draw_room(canvas)
    stats=canvas.finalize()
    planes=_planes(design_camera,architecture)
    transferred=[];counts={'left':0,'right':0,'floor':0}
    canvas_objects=list(canvas.collection.all_objects)
    paint_anchor=max(int(o.get('canvas_order',0)) for o in canvas_objects)
    design_forward=basis(design_camera)[2]
    all_materials=set();base_materials={}
    for obj in canvas_objects:
        if obj.type!='MESH':
            continue
        mesh=obj.data
        order=int(obj.get('canvas_order',0))
        if order in (2,3) and mesh.materials:
            base_materials['left' if order==2 else 'right']=mesh.materials[0]
        for material in mesh.materials:
            if material.get('analytic_floor_field'):
                base_materials.setdefault('floor',material)
        # First full-screen fill is only backing. It cannot become a giant
        # triangle across all room surfaces; actual room layers provide them.
        if order <= 1:
            obj.hide_render=True
            continue
        uv_names=[u.name for u in mesh.uv_layers]
        # Vertex/corner pigment is authored V1 asset data, just like UVs.
        # Carry it through clipping; rebuilding only positions/UVs made the
        # opaque rear-bank material read a missing BasinPigment attribute.
        color_specs=[(a.name,a.data_type,a.domain) for a in mesh.color_attributes]
        vertices=[];faces=[];loop_uv=[];design_depths=[]
        for polygon in mesh.polygons:
            poly=[]
            for loop_id in polygon.loop_indices:
                loop=mesh.loops[loop_id];v=mesh.vertices[loop.vertex_index].co
                values=[float(v.x),float(-v.y)]
                for name in uv_names:
                    values.extend(mesh.uv_layers[name].data[loop_id].uv)
                for name,kind,domain in color_specs:
                    index=loop_id if domain=='CORNER' else loop.vertex_index
                    values.extend(mesh.color_attributes[name].data[index].color)
                poly.append(tuple(values))
            for side,part in _pieces(poly):
                point,normal=planes[side]
                # Anchor the nearest paint layer on the physical surface and
                # place lower orders behind it. This prevents wall paint from
                # covering a real hatch mounted on that surface in other views.
                for k in range(1,len(part)-1):
                    triangle=[part[0],part[k],part[k+1]]
                    ids=[]
                    for row in triangle:
                        x,y=row[:2]
                        p=ray_plane(design_camera,x,y,point,normal)
                        origin=design_camera.location
                        p=origin+(p-origin)*(1+(paint_anchor-order)*PAINT_LAYER_FRACTION)
                        design_depth=(p-design_camera.location).dot(design_forward)
                        ids.append(len(vertices));vertices.append(tuple(p));loop_uv.append(row[2:])
                        design_depths.append(design_depth)
                    faces.append(tuple(ids));counts[side]+=1
        if not faces:
            obj.hide_render=True
            continue
        original_materials=list(mesh.materials)
        transferred_mesh=bpy.data.meshes.new(obj.name+'_surface3d')
        transferred_mesh.from_pydata(vertices,[],faces)
        transferred_mesh.update()
        for mat in original_materials:
            transferred_mesh.materials.append(mat)
            all_materials.add(mat)
        depth_attribute=transferred_mesh.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT')
        depth_attribute.data.foreach_set('value',design_depths)
        for u,name in enumerate(uv_names):
            layer=transferred_mesh.uv_layers.new(name=name)
            for loop in transferred_mesh.loops:
                values=loop_uv[loop.vertex_index]
                depth=design_depths[loop.vertex_index]
                layer.data[loop.index].uv=(values[u*2]*depth,values[u*2+1]*depth)
        for c,(name,kind,domain) in enumerate(color_specs):
            attribute=transferred_mesh.color_attributes.new(name=name,type=kind,domain=domain)
            offset=len(uv_names)*2+c*4
            if domain=='CORNER':
                for loop in transferred_mesh.loops:
                    attribute.data[loop.index].color=loop_uv[loop.vertex_index][offset:offset+4]
            else:
                for vertex in transferred_mesh.vertices:
                    attribute.data[vertex.index].color=loop_uv[vertex.index][offset:offset+4]
        obj.data=transferred_mesh
        obj.matrix_world=Matrix.Identity(4)
        obj['source_role']='V1 authored surface pigment projected onto candidate 3D room planes'
        obj['reference_pixels']=False
        # Emission artwork stays camera-visible without lighting the character.
        for attr in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,attr):setattr(obj,attr,False)
        transferred.append(obj)
    visited=set();ao_materials=0
    for material in all_materials:
        _projective_uv(material.node_tree,visited)
        ao_materials+=int(_contact_occlusion(material))
    architecture_stats=None
    if architecture is not None:
        missing={'left','floor'}-set(base_materials)
        if missing:
            raise ValueError('Native base pigments missing for cup architecture: '+','.join(sorted(missing)))
        structural,architecture_stats=_build_cup_architecture(
            scene,design_camera,architecture,base_materials,paint_anchor)
        transferred.extend(structural)
    stats.update({'surface_triangles':counts,'transferred_meshes':len(transferred),
                  'camera_calibration':'candidate_not_original_camera',
                  'hidden_architecture':'bounded_cup_corner_only' if architecture_stats else 'not_implemented',
                  'reference_images':0,'camera_cache':False,
                  'pigment_mapping':'rational_design_uv_restores_affine_original_fields',
                  'paint_layer_fraction':PAINT_LAYER_FRACTION,
                  'paint_layer_anchor':paint_anchor,
                  'paint_stack_side':'behind_physical_surface',
                  'paint_layer_geometry':'uniform_camera_centred_homothety_preserves_planes',
                  'contact_ao_materials':ao_materials,
                  'directional_cast_shadow':'not_implemented'})
    if architecture_stats is not None:
        stats['architecture']=architecture_stats
    return {'objects':transferred,'stats':stats,'planes':planes}


def build_contact(scene, design_camera):
    """Retain V1's authored earth lip as a raised surface in the room.

    The visible bank is shallow (6.5 cm in the candidate scale). Its depth and
    sole overlap are still a visual gate; it is not a camera-space foot mask.
    """
    import native_canvas
    from contact_native import draw_contact_foreground
    canvas=native_canvas.Canvas((0,0,960,540),2,name='VolumeContactBank',scene=scene)
    draw_contact_foreground(canvas);stats=canvas.finalize()
    forward=basis(design_camera)[2];materials=set();objects=[]
    canvas_objects=list(canvas.collection.all_objects)
    paint_anchor=max(int(o.get('canvas_order',0)) for o in canvas_objects)
    for obj in canvas_objects:
        if obj.type!='MESH':continue
        mesh=obj.data;depths=[];order=obj.get('canvas_order',0)
        for vertex in mesh.vertices:
            x,y=vertex.co.x,-vertex.co.y
            p=ray_plane(design_camera,x,y,(0,0,.065),(0,0,1))
            origin=design_camera.location
            p=origin+(p-origin)*(1+(paint_anchor-order)*PAINT_LAYER_FRACTION)
            depths.append((p-design_camera.location).dot(forward))
            vertex.co=p
        attr=mesh.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',depths)
        for layer in mesh.uv_layers:
            for loop in mesh.loops:
                layer.data[loop.index].uv*=depths[loop.vertex_index]
        obj.matrix_world=Matrix.Identity(4)
        obj['source_role']='retained V1 raised bank pigment; contact not visually approved'
        for key in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,key):setattr(obj,key,False)
        materials.update(mesh.materials);objects.append(obj);mesh.update()
    visited=set()
    for mat in materials:_projective_uv(mat.node_tree,visited)
    stats.update({'reference_pixels':0,'height':.065,'status':'CONTACT_CANDIDATE_NOT_APPROVED'})
    return {'objects':objects,'stats':stats}


