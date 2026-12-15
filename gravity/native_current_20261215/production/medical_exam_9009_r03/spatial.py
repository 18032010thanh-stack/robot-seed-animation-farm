"""One physical room and horizontal table, viewed by a shared moving camera.

The 2D close-view actor remains the same native master. Room cuts place it as
an upright cel actor in the same world as the staff, table, counter and floor.
"""
import math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from common import E,P,INK,FIRST,LAST,mesh,box,tube,empty,show,smooth

ROOM_RANGES=[(9009,9080),(9189,9227),(9265,9302)]
PORTRAIT_RANGES=[(9081,9188),(9228,9264),(9303,9387)]
TABLE_LOCATION=(-40,-60,220)

def is_room(frame):return any(a<=frame<=b for a,b in ROOM_RANGES)

def activate(frame):
    scene=bpy.context.scene
    scene.camera=bpy.data.objects['EXAM_SHARED_ROOM_CAMERA' if is_room(frame) else 'EXAM_SHARED_PORTRAIT_CAMERA']
    return scene.camera

def cameras():
    scene=bpy.context.scene
    portrait=scene.camera;portrait.name='EXAM_SHARED_PORTRAIT_CAMERA'
    data=bpy.data.cameras.new('EXAM_SHARED_ROOM_CAMERA_DATA');data.type='ORTHO';data.clip_end=6000
    camera=bpy.data.objects.new('EXAM_SHARED_ROOM_CAMERA',data);scene.collection.objects.link(camera)
    # Each row is an authored camera beat. The table never rotates to mimic a
    # camera move; all physical room geometry participates in this transform.
    keys=[
      (9009,(-520,180,245),(-1100,-900,850),1420),
      (9080,(-620,215,245),(-1100,-900,850),1260),
      (9189,(-40,-10,220),(0,-1200,1100),1060),
      (9197,(-5,0,240),(570,-1080,830),1110),
      (9227,(10,10,240),(650,-1050,810),1080),
      (9265,(-60,-60,285),(0,-1400,220),960),
      (9272,(90,-60,298),(0,-1400,220),620),
      (9302,(160,-60,300),(0,-1400,220),470)]
    for frame,target,offset,width in keys:
        target=Vector(target);camera.location=target+Vector(offset)
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        data.ortho_scale=width
        camera.keyframe_insert('location',frame=frame);camera.keyframe_insert('rotation_euler',frame=frame)
        data.keyframe_insert('ortho_scale',frame=frame)
    smooth(camera);smooth(data)
    for owner in [camera,data]:
        for curve in owner.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                if round(key.co.x) in [9080,9227]:key.interpolation='CONSTANT'
    for frame in [9009,9081,9189,9228,9265,9303]:
        marker=scene.timeline_markers.new('EXAM_NATIVE_CAMERA_'+str(frame),frame=frame)
        marker.camera=camera if is_room(frame) else portrait
    activate(FIRST)
    return camera,portrait

def set_table(root):
    root.animation_data_clear();root.location=TABLE_LOCATION
    root.rotation_euler=(0,0,0);root.scale=(1,1,1)
    root['fixed_world_horizontal_table']=True
    # The same console asset is lowered to the clinician's working height.
    for ob in root.children:
        if ob.name.startswith(('EXAM_MONITOR_','EXAM_CONSOLE_SWITCH_')):ob.location.z-=80
    # Cable endpoints follow the lowered console; their table end is unchanged.
    for ob in root.children:
        if ob.name.startswith('EXAM_HEAD_CONSOLE_CABLE_'):
            spline=ob.data.splines[0]
            for i,p in enumerate(spline.points):p.co.z-=80*(i/(len(spline.points)-1))**2

def standing_actor(root,position,scale,foot_design_y,pivot_y):
    root.animation_data_clear()
    root.location=(position[0],position[1],2*(foot_design_y-pivot_y)*scale)
    root.rotation_euler=(math.pi/2,0,0);root.scale=(scale,scale,.18)
    root['physical_upright_actor']=True

def seated_actor(root):
    # Retain the original close-view root keys, then replace only room modes
    # with one upright physical placement on the counter.
    scene=bpy.context.scene
    portrait_frames=[9081,9108,9109,9134,9135,9188,9228,9264,9303,9387]
    saved={}
    for frame in portrait_frames:
        scene.frame_set(frame);bpy.context.view_layer.update()
        saved[frame]=(tuple(root.location),tuple(root.scale))
    root.animation_data_clear()
    for frame in sorted(portrait_frames+[9009,9080,9189,9227,9265,9302]):
        if frame in saved:
            root.location,root.scale=saved[frame];root.rotation_euler=(0,0,0)
        else:
            root.location=(-430,375,225.5);root.scale=(.35,.35,.18);root.rotation_euler=(math.pi/2,0,0)
        root.keyframe_insert('location',frame=frame);root.keyframe_insert('scale',frame=frame)
        root.keyframe_insert('rotation_euler',frame=frame)
    smooth(root)
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if round(key.co.x) in [9080,9108,9134,9188,9227,9264,9302]:key.interpolation='CONSTANT'
    scene.frame_set(FIRST);activate(FIRST);bpy.context.view_layer.update()

def make_room():
    before=set(bpy.data.objects);root=empty('EXAM_PHYSICAL_MEDICAL_ROOM')
    # Dimensions are authored room geometry, not independently traced images.
    mesh('EXAM_PHYSICAL_FLOOR',[(-950,-720,0),(950,-720,0),(950,520,0),(-950,520,0)],[(0,1,2,3)],'#718997',root)
    for x in range(-960,961,80):tube('EXAM_FLOOR_GRID_X',[(x,-720,.3),(x,520,.3)],.8,'#536e80',root)
    for y in range(-720,521,80):tube('EXAM_FLOOR_GRID_Y',[(-950,y,.3),(950,y,.3)],.8,'#536e80',root)
    box('EXAM_PHYSICAL_BACK_WALL',(0,520,290),(1900,8,580),'#2e475b',root)
    box('EXAM_PHYSICAL_RIGHT_WALL',(950,-80,290),(8,1200,580),'#344c60',root)
    mesh('EXAM_BACK_WALL_TILE_PLANE',[(-950,515,0),(950,515,0),(950,515,300),(-950,515,300)],[(0,1,2,3)],'#6b8592',root)
    for x in range(-950,951,40):tube('EXAM_BACK_TILE_X',[(x,514,0),(x,514,300)],.55,'#314d63',root)
    for z in range(0,301,40):tube('EXAM_BACK_TILE_Z',[(-950,514,z),(950,514,z)],.55,'#314d63',root)
    mesh('EXAM_RIGHT_WALL_TILE_PLANE',[(945,-680,0),(945,520,0),(945,520,300),(945,-680,300)],[(0,1,2,3)],'#78919d',root)
    for y in range(-680,521,40):tube('EXAM_RIGHT_TILE_Y',[(944,y,0),(944,y,300)],.55,'#3c596d',root)
    for z in range(0,301,40):tube('EXAM_RIGHT_TILE_Z',[(944,-680,z),(944,520,z)],.55,'#3c596d',root)
    # Reusable cabinet bodies, tops, labels and handles keep the V1 room palette.
    for i in range(9):
        x=-790+i*109
        box('EXAM_LOWER_CABINET',(x,446,88),(106,126,176),'#b7cbd0',root)
        box('EXAM_LOWER_CABINET_FRONT',(x,380,90),(101,3,163),'#b5c7ce',root)
        box('EXAM_CABINET_PULL',(x+39,375,145),(4,5,29),'#2a4258',root)
        box('EXAM_UPPER_CABINET',(x,484,392),(106,65,144),'#546e83',root)
        box('EXAM_UPPER_CABINET_LABEL',(x-26,449,435),(22,2,5),'#b4bdc5',root)
        box('EXAM_UPPER_CABINET_HANDLE',(x+30,448,339),(18,3,4),'#263c52',root)
    box('EXAM_CONTINUOUS_COUNTERTOP',(-354,439,181),(1000,148,10),'#d3dad1',root)
    for x in [-700,-655,-610]:box('EXAM_COUNTER_CUP',(x,418,194),(13,13,21),'#d5d8d5',root)
    for x in [-95,-53,-11]:
        box('EXAM_SMALL_DRAWER_BOX',(x,484,207),(38,44,35),'#8b8699',root)
        box('EXAM_SMALL_DRAWER_LABEL',(x,460,208),(18,2,10),'#343447',root)
    # Native window and circular lamp occupy the same physical room for every view.
    box('EXAM_OBSERVATION_WINDOW',(-270,510,514),(400,10,104),'#273a4e',root)
    box('EXAM_OBSERVATION_GLASS',(-270,503,514),(385,3,91),'#79523d',root)
    for x in [-350,-190]:box('EXAM_WINDOW_MULLION',(x,500,514),(7,5,92),'#303a4a',root)
    tube('EXAM_OVERHEAD_LAMP_ARM',[(165,20,550),(165,20,500)],4,'#6b7783',root)
    ring=[(165+104*math.cos(i*math.tau/80),20+104*math.sin(i*math.tau/80),500) for i in range(81)]
    tube('EXAM_OVERHEAD_LAMP_RING',ring,5,'#9ca8ac',root)
    for i in range(12):
        a=i*math.tau/12
        box('EXAM_OVERHEAD_LAMP_BULB',(165+84*math.cos(a),20+84*math.sin(a),496),(17,17,5),'#ded8bb',root)
    for x,y in [(-550,-300),(-240,340),(595,230)]:
        verts=[]
        for z,radius in [(0,29),(78,34)]:
            verts.extend((x+radius*math.cos(i*math.tau/24),y+radius*math.sin(i*math.tau/24),z) for i in range(24))
        mesh('EXAM_NATIVE_METAL_BIN',verts,[(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)],'#9eacac',root)
        tube('EXAM_BIN_RIM',[(x+34*math.cos(i*math.tau/48),y+34*math.sin(i*math.tau/48),79) for i in range(49)],2,'#b89c6f',root)
    for x in [-270,-205]:tube('EXAM_STEP_LEG',[(x,318,0),(x,318,68)],2,'#334a62',root)
    box('EXAM_STEP_TOP',(-237,318,71),(82,48,7),'#718b99',root)
    objects=set(bpy.data.objects)-before;show(objects,ROOM_RANGES)
    return root,objects
