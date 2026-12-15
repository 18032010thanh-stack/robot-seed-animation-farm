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
WIDE_TABLE_LOCATION=(-30,-170,220)
WIDE_TABLE_YAW_DEGREES=-20

def is_room(frame):return any(a<=frame<=b for a,b in ROOM_RANGES)

def activate(frame):
    scene=bpy.context.scene
    scene.camera=bpy.data.objects['EXAM_WIDE_CAMERA' if 9009<=frame<=9080 else ('EXAM_SHARED_ROOM_CAMERA' if is_room(frame) else 'EXAM_SHARED_PORTRAIT_CAMERA')]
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
    # Keep the original room camera and all of its orbit/side curves intact.
    # The new wide lens has its own two authored beats and native timeline cut.
    wide_data=bpy.data.cameras.new('EXAM_WIDE_CAMERA_DATA')
    wide_data.type='PERSP';wide_data.sensor_fit='HORIZONTAL';wide_data.sensor_width=36
    wide_data.lens=24;wide_data.clip_start=.1;wide_data.clip_end=6000
    wide=bpy.data.objects.new('EXAM_WIDE_CAMERA',wide_data);scene.collection.objects.link(wide)
    for frame,eye,target in [(9009,(-100,-730,700),(-300,375,190)),
                             (9080,(-95,-710,700),(-290,375,200))]:
        wide.location=eye
        wide.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        wide.keyframe_insert('location',frame=frame);wide.keyframe_insert('rotation_euler',frame=frame)
    smooth(wide)
    scene.timeline_markers['EXAM_NATIVE_CAMERA_9009'].camera=wide
    # R03 head construction binds to the original room camera. A separate
    # camera-facing constraint below overrides it only during the wide shot.
    scene.camera=camera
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


def bind_wide_camera_facing_control():
    """Change only camera-facing orientation; R03 head art/roll/joint are intact."""
    head=bpy.data.objects['EXAM_NATIVE_CEL_HEAD_CAMERA_CONTROL']
    original=next(c for c in head.constraints if c.type=='COPY_ROTATION')
    original.target=bpy.data.objects['EXAM_SHARED_ROOM_CAMERA']
    wide=head.constraints.new('COPY_ROTATION');wide.name='WIDE_CAMERA_FACING_ONLY'
    wide.target=bpy.data.objects['EXAM_WIDE_CAMERA']
    for frame,on in [(FIRST,1.0),(9080,1.0),(9081,0.0),(LAST,0.0)]:
        original.influence=1.0-on;original.keyframe_insert('influence',frame=frame)
        wide.influence=on;wide.keyframe_insert('influence',frame=frame)
    for curve in head.animation_data.action.fcurves:
        for key in curve.keyframe_points:key.interpolation='CONSTANT'


def make_wide_coverage(parent):
    """Extend actual room surfaces only where the wider lens needs coverage.

    These native surfaces are hidden outside9009–9080. The R03 orbit and side
    shots retain their original geometry/visibility/camera exactly.
    """
    before=set(bpy.data.objects)
    mesh('EXAM_WIDE_FLOOR_EXTENSION',[(-1600,-720,0),(-950,-720,0),(-950,520,0),(-1600,520,0)],[(0,1,2,3)],'#718997',parent)
    mesh('EXAM_WIDE_BACK_EXTENSION',[(-1600,520,0),(-950,520,0),(-950,520,1100),(-1600,520,1100)],[(0,1,2,3)],'#2e475b',parent)
    mesh('EXAM_WIDE_BACK_UPPER_EXTENSION',[(-950,520,580),(950,520,580),(950,520,1100),(-950,520,1100)],[(0,1,2,3)],'#2e475b',parent)
    mesh('EXAM_WIDE_RIGHT_UPPER_EXTENSION',[(950,-720,580),(950,520,580),(950,520,1100),(950,-720,1100)],[(0,1,2,3)],'#344c60',parent)
    mesh('EXAM_WIDE_LEFT_ENCLOSURE',[(-1600,-720,0),(-1600,520,0),(-1600,520,1100),(-1600,-720,1100)],[(0,1,2,3)],'#344c60',parent)
    for x in range(-1600,-959,80):tube('EXAM_WIDE_FLOOR_X',[(x,-720,.3),(x,520,.3)],.8,'#536e80',parent)
    for y in range(-720,521,80):tube('EXAM_WIDE_FLOOR_Y',[(-1600,y,.3),(-950,y,.3)],.8,'#536e80',parent)
    mesh('EXAM_WIDE_BACK_TILE_EXTENSION',[(-1600,515,0),(-950,515,0),(-950,515,300),(-1600,515,300)],[(0,1,2,3)],'#6b8592',parent)
    for x in range(-1590,-950,40):tube('EXAM_WIDE_BACK_TILE_X',[(x,514,0),(x,514,300)],.55,'#314d63',parent)
    for z in range(0,301,40):tube('EXAM_WIDE_BACK_TILE_Z',[(-1600,514,z),(-950,514,z)],.55,'#314d63',parent)
    objects=set(bpy.data.objects)-before;show(objects,[(9009,9080)])
    return objects



def wide_scene_group_controls(table,doctor):
    """One authored wide placement; all307 later frames retain R03 transforms.

    The table only yaws about world Z. Its base remains on the same floor.
    The clinician occupies camera-right; the woman/counter remain at the rear.
    """
    scene=bpy.context.scene
    scene.frame_set(FIRST);bpy.context.view_layer.update()
    original_doctor=tuple(doctor.location)
    for frame,wide in [(FIRST,True),(9080,True),(9081,False),(LAST,False)]:
        table.location=WIDE_TABLE_LOCATION if wide else TABLE_LOCATION
        table.rotation_euler=(0,0,math.radians(WIDE_TABLE_YAW_DEGREES) if wide else 0)
        doctor.location=(150,original_doctor[1],original_doctor[2]) if wide else original_doctor
        table.keyframe_insert('location',frame=frame)
        table.keyframe_insert('rotation_euler',frame=frame)
        doctor.keyframe_insert('location',frame=frame)
    for owner in [table,doctor]:
        for curve in owner.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT'
    table['wide_world_yaw_only']=True
    doctor['wide_scene_position_camera_right']=True


def wide_frustum_gate():
    """Check native coverage plus the source's intentional foreground crop.

    Unlike R05, this gate does not require the whole child head to fit inside
    the wide. The source deliberately crops it at the lower/right edges.
    Physical joint linkage and pillow clearance remain independently gated.
    """
    scene=bpy.context.scene;rows=[]
    aspect=scene.render.resolution_x/scene.render.resolution_y
    faces=[('floor',2,0,0,(-1600,950),1,(-720,520)),
           ('back',1,520,0,(-1600,950),2,(0,1100)),
           ('right',0,950,1,(-720,520),2,(0,1100)),
           ('left',0,-1600,1,(-720,520),2,(0,1100))]
    def hit(origin,direction):
        found=[]
        for name,axis,value,axis_a,range_a,axis_b,range_b in faces:
            if abs(direction[axis])<1e-9:continue
            distance=(value-origin[axis])/direction[axis]
            if distance<=0:continue
            point=origin+direction*distance
            if range_a[0]<=point[axis_a]<=range_a[1] and range_b[0]<=point[axis_b]<=range_b[1]:
                found.append((distance,name))
        return min(found)[1] if found else None
    for frame in range(9009,9081):
        scene.frame_set(frame);activate(frame);bpy.context.view_layer.update()
        camera=scene.camera;basis=camera.matrix_world.to_quaternion()
        half_x=camera.data.sensor_width/(2*camera.data.lens);half_y=half_x/aspect
        samples=[hit(camera.location,basis@Vector((u*half_x,v*half_y,-1))) for u in [-1,0,1] for v in [-1,0,1]]
        rows.append({'frame':frame,'frustum_samples':samples,'pass':all(samples)})
    anchors=[]
    for frame in [9009,9046,9080]:
        scene.frame_set(frame);activate(frame);bpy.context.view_layer.update()
        woman=world_to_camera_view(scene,scene.camera,Vector((-426,370,300)))
        doctor=world_to_camera_view(scene,scene.camera,Vector((150,158,380)))
        head=bpy.data.objects['EXAM_CHILD_LYING_HEAD_ROLL'].matrix_world.translation
        child=world_to_camera_view(scene,scene.camera,head)
        face_objects=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('EXAM_CHILD_RESTING_HEAD')]
        points=[world_to_camera_view(scene,scene.camera,o.matrix_world@v.co) for o in face_objects for v in o.data.vertices]
        xmin,xmax=min(v.x for v in points),max(v.x for v in points)
        ymin,ymax=min(v.y for v in points),max(v.y for v in points)
        full_area=max(1e-9,(xmax-xmin)*(ymax-ymin))
        visible_area=max(0,min(1,xmax)-max(0,xmin))*max(0,min(1,ymax)-max(0,ymin))
        fraction=visible_area/full_area
        table=bpy.data.objects['EXAM_SHARED_NATIVE_3D_TABLE_AND_CHILD']
        foot=world_to_camera_view(scene,scene.camera,table.matrix_world@Vector((-270,0,38)))
        up=scene.camera.matrix_world.to_quaternion()@Vector((0,0,1))
        angle=math.degrees(math.asin(up.z))
        anchors.append({'frame':frame,'woman_head_xy':list(woman[:2]),'doctor_head_xy':list(doctor[:2]),
            'foreground_child_head_xy':list(child[:2]),'head_projected_bounds':[xmin,ymin,xmax,ymax],
            'head_visible_bounds_area_fraction':fraction,'table_foot_xy':list(foot[:2]),
            'camera_elevation_degrees':angle,'wide_table_yaw_degrees':WIDE_TABLE_YAW_DEGREES,
            'pass':.35<woman.x<.55 and .5<woman.y<.75 and .72<doctor.x<.9 and .45<doctor.y<.75
                   and .9<child.x<1.2 and -.12<child.y<.18 and ymin<0 and xmax>1
                   and .1<fraction<.8 and foot.x<child.x-.35 and foot.y>child.y+.12 and angle<25})
    scene.frame_set(FIRST);activate(FIRST);bpy.context.view_layer.update()
    return {'schema':'gravity-exam72-wide-scene-group-frustum-gate/1',
        'status':'PASS_BEFORE_NATIVE_RENDER' if all(x['pass'] for x in rows+anchors) else 'FAIL_BEFORE_NATIVE_RENDER',
        'wide_frames_checked':72,'native_scene_bounds':[-1600,950,-720,520,0,1100],
        'intentional_crop':'Source wide shows the child/table as a diagonal lower-right foreground layer; head crosses the lower and right frame edges.',
        'coverage':rows,'anchors':anchors,'visual_quality_pass':False}
