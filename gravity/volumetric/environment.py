"""Transfer authored V1 chamber geometry onto inferred room surfaces.

This keeps original authored pigment, outlines and UVs, not source pixels.
The perspective calibration is a reconstruction candidate. A surface transfer
is not an automatic solution for vault thickness, hidden surfaces or a new
camera: those remain separately gated. No cached image is accepted here.
"""
import bpy
from mathutils import Vector, Matrix
from .camera import ray_plane, ray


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
    for obj in list(canvas.collection.all_objects):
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
        vertices=[];faces=[];loop_uv=[]
        max_projection_error=0.0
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
                # Absolute layer depth is submillimetre and measured from the
                # original plane along each ray; it does not reshape anatomy.
                for k in range(1,len(part)-1):
                    triangle=[part[0],part[k],part[k+1]]
                    ids=[]
                    for row in triangle:
                        x,y=row[:2]
                        p=ray_plane(design_camera,x,y,point,normal)
                        origin,direction=ray(design_camera,x,y)
                        p-=direction.normalized()*(order*0.000001)
                        ids.append(len(vertices));vertices.append(tuple(p));loop_uv.append(row[2:])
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
        for u,name in enumerate(uv_names):
            layer=transferred_mesh.uv_layers.new(name=name)
            for loop in transferred_mesh.loops:
                values=loop_uv[loop.vertex_index]
                layer.data[loop.index].uv=(values[u*2],values[u*2+1])
        obj.data=transferred_mesh
        obj.matrix_world=Matrix.Identity(4)
        obj['source_role']='V1 authored surface pigment projected onto candidate 3D room planes'
        obj['reference_pixels']=False
        # Emission artwork stays camera-visible without lighting the character.
        for attr in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,attr):setattr(obj,attr,False)
        transferred.append(obj)
    stats.update({'surface_triangles':counts,'transferred_meshes':len(transferred),
                  'camera_calibration':'candidate_not_original_camera',
                  'hidden_architecture':'not_implemented',
                  'reference_images':0,'camera_cache':False})
    return {'objects':transferred,'stats':stats,'planes':planes}


def make_contact_receiver(scene, materials):
    """Real light/geometry shadows, multiplied over the authored floor.

    A small semi-transparent diffuse receiver keeps the patterned floor visible.
    This physical candidate is separately reviewed; it is not a source decal.
    """
    # Pure geometry depth/contact is available immediately; the final shadow
    # pass must be checked with actual source. No faked PASS from this helper.
    return {'status':'CAST_SHADOW_PASS_PENDING', 'objects':[]}
