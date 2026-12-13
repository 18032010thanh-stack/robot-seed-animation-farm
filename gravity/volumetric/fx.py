"""Retained V1 chalk and explanatory graphics in a declared 3D billboard.

These source effects are drawn graphics, not anatomy. Their authored paths,
particle identities and exact source-frame timing remain intact. The volume
actor uses one rig throughout; only topology-changing chalk states are baked
as separate meshes with constant visibility keys. No raster inputs are used.
"""
import bpy
from mathutils import Matrix
from .camera import ray_plane,basis


def bake_rise_fx(scene,design_camera,start,end):
    import native_canvas
    from rise_fx import draw_rise_fx
    forward=basis(design_camera)[2]
    # The source chalk is an intentionally foreground explanatory graphic.
    # This fixed room-space plane is perpendicular to the reference view.
    plane_point=design_camera.location+forward*6.8
    objects=[];per_frame={};triangles=0
    for frame in range(start,end+1):
        canvas=native_canvas.Canvas((0,0,960,540),2,name=f'VolumeChalk_F{frame:06d}',scene=scene)
        draw_rise_fx(canvas,frame);stats=canvas.finalize();per_frame[frame]=stats
        triangles+=stats['triangles']
        # Keyframe insertion invalidates Blender's recursive live collection
        # iterator. Snapshot the datablocks before assigning animation data.
        for obj in list(canvas.collection.all_objects):
            if obj.type!='MESH':continue
            for vertex in obj.data.vertices:
                x,y=vertex.co.x,-vertex.co.y
                p=ray_plane(design_camera,x,y,plane_point,forward)
                p-=forward*(obj.get('canvas_order',0)*.000002)
                vertex.co=p
            obj.matrix_world=Matrix.Identity(4);obj.data.update()
            obj['source_frame']=frame;obj['role']='retained_V1_explanatory_2D_FX_in_3D_scene'
            for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
                if hasattr(obj,name):setattr(obj,name,False)
            for f,hidden in [(start-1,True),(frame-1,True),(frame,False),(frame+1,True)]:
                obj.hide_render=hidden;obj.hide_viewport=hidden
                obj.keyframe_insert(data_path='hide_render',frame=f)
                obj.keyframe_insert(data_path='hide_viewport',frame=f)
            for curve in obj.animation_data.action.fcurves:
                for point in curve.keyframe_points:point.interpolation='CONSTANT'
            objects.append(obj)
    return {'objects':objects,'stats':{'frame_scope':[start,end],'objects':len(objects),
             'triangles':triangles,'reference_pixels':0,
             'status':'REUSED_V1_FX_NOT_VISUALLY_APPROVED','depth_role':'foreground_explanatory_graphics'}}
