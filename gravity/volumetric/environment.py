"""Transfer authored V1 chamber geometry onto inferred room surfaces.

This keeps original authored pigment, outlines and UVs, not source pixels.
The perspective calibration is a reconstruction candidate. A surface transfer
is not an automatic solution for vault thickness, hidden surfaces or a new
camera: those remain separately gated. No cached image is accepted here.
"""
import bpy
from mathutils import Vector, Matrix
from .camera import ray_plane, ray, basis

# Scale each paint plane uniformly about the design camera. Offsetting each
# vertex by a constant length along its normalized ray bends broad triangles;
# that put later thin strokes behind the floor. Homothety preserves a plane
# and its source projection, while making draw order strictly monotone.
# 3e-6 corresponds to V1's .003 layer /1000 camera-depth ratio.
PAINT_LAYER_FRACTION=.000003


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
    ao.only_local=False;ao.inside=False
    ao.inputs['Distance'].default_value=.65
    normal=nodes.new('ShaderNodeCombineXYZ');normal.inputs['Z'].default_value=1
    links.new(normal.outputs['Vector'],ao.inputs['Normal'])
    factor=nodes.new('ShaderNodeMapRange')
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


def _floor_y(x):
    if x <= 527.0:
        return 306.0+(527.0-x)*24.0/927.0
    return 306.0+(x-527.0)*13.0/833.0


def _planes(camera):
    up=Vector((0,0,1))
    corner=ray_plane(camera,527,306,(0,0,0),up)
    left=ray_plane(camera,-400,330,(0,0,0),up)
    right=ray_plane(camera,1360,319,(0,0,0),up)
    return {'left':(corner,(left-corner).cross(up).normalized()),
            'right':(corner,(right-corner).cross(up).normalized()),
            'floor':(Vector((0,0,0)),up)}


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


def build_chamber(scene, design_camera):
    import native_canvas
    from room_native import draw_room
    canvas=native_canvas.Canvas((0,0,960,540),2,name='ChamberSurfaceArtwork',scene=scene,depth=1,layer_step=.003)
    draw_room(canvas)
    stats=canvas.finalize()
    planes=_planes(design_camera)
    transferred=[];counts={'left':0,'right':0,'floor':0}
    canvas_objects=list(canvas.collection.all_objects)
    paint_anchor=max(int(o.get('canvas_order',0)) for o in canvas_objects)
    design_forward=basis(design_camera)[2]
    all_materials=set()
    for obj in canvas_objects:
        if obj.type!='MESH':
            continue
        mesh=obj.data
        order=int(obj.get('canvas_order',0))
        # First full-screen fill is only backing. It cannot become a giant
        # triangle across all room surfaces; actual room layers provide them.
        if order <= 1:
            obj.hide_render=True
            continue
        uv_names=[u.name for u in mesh.uv_layers]
        vertices=[];faces=[];loop_uv=[];design_depths=[]
        for polygon in mesh.polygons:
            poly=[]
            for loop_id in polygon.loop_indices:
                loop=mesh.loops[loop_id];v=mesh.vertices[loop.vertex_index].co
                values=[float(v.x),float(-v.y)]
                for name in uv_names:
                    values.extend(mesh.uv_layers[name].data[loop_id].uv)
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
    stats.update({'surface_triangles':counts,'transferred_meshes':len(transferred),
                  'camera_calibration':'candidate_not_original_camera',
                  'hidden_architecture':'not_implemented',
                  'reference_images':0,'camera_cache':False,
                  'pigment_mapping':'rational_design_uv_restores_affine_original_fields',
                  'paint_layer_fraction':PAINT_LAYER_FRACTION,
                  'paint_layer_anchor':paint_anchor,
                  'paint_stack_side':'behind_physical_surface',
                  'paint_layer_geometry':'uniform_camera_centred_homothety_preserves_planes',
                  'contact_ao_materials':ao_materials,
                  'directional_cast_shadow':'not_implemented'})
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


