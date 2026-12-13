"""Read/probe the actual R14 saved head pose without image rendering."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view

out=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
scene.frame_set(330);bpy.context.view_layer.update()
rig=bpy.data.objects['OFFICE PROTAGONIST Rig']
head=bpy.data.objects['OFFICE PROTAGONIST circular adult head']
bone=rig.pose.bones['head'];rest=rig.data.bones['head'];parent=rest.parent

def pixel(world):
    v=world_to_camera_view(scene,scene.camera,world)
    return [v.x*1920,(1-v.y)*1080,v.z]

def point(obj):
    if obj.type=='MESH':
        return sum((obj.matrix_world@v.co for v in obj.data.vertices),Vector())/len(obj.data.vertices)
    pts=[obj.matrix_world@Vector(p.co[:3]) for s in obj.data.splines for p in s.points]
    return sum(pts,Vector())/len(pts)

objects=[o for o in scene.objects if o.name.startswith('OFFICE PROTAGONIST ') and any(q in o.name for q in ('relaxed pupil','calm brow','small calm mouth','single crown curl'))]
rows=[]
for angle in (43,48,53,58,63,68,73,78,83):
    scene.frame_set(330);bpy.context.view_layer.update()
    desired=Matrix.Translation(rest.matrix_local.translation)@Matrix.Rotation(math.radians(angle),4,'Z')@rest.matrix_local.to_3x3().to_4x4()
    bone.matrix_basis=rest.convert_local_to_pose(desired,rest.matrix_local,parent_matrix=rig.pose.bones[parent.name].matrix,parent_matrix_local=parent.matrix_local,invert=True)
    bpy.context.view_layer.update()
    camvec=(scene.camera.matrix_world.translation-head.matrix_world.translation).normalized()
    forward=head.matrix_world.to_3x3()@Vector((0,-1,0));forward.normalize()
    rows.append({'head_angle_deg':angle,'head_center_px':pixel(head.matrix_world.translation),'front_view_dot':forward.dot(camvec),'features':{o.name:pixel(point(o)) for o in objects}})
result={'status':'SAVED_NATIVE_HEAD_POSE_PROBE_NOT_RENDERED','run':49098244508,'frame':330,'rows':rows,'camera_location':list(scene.camera.location),'camera_rotation':list(scene.camera.rotation_euler),'rig_rotation':list(rig.rotation_euler),'renders':0,'runtime_edited':False}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
