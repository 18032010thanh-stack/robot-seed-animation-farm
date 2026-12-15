"""Examination/orange scene group F9009–9387, eight real editorial cuts."""
import bpy
import math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from common import E,P,V,WHITE,INK,FIRST,LAST,ROOT,module,group,pose,show,static_import
import spatial as S

HERE=ROOT/'medical_exam_9009_r06'
R=module('medical_exam_new_room',HERE/'environment.py')
T=module('medical_exam_new_3d_table',HERE/'table.py')
W=module('medical_exam_new_orange_woman',HERE/'woman.py')

SHOTS=[(9009,9080,'exam_table_room_wide'),(9081,9108,'woman_peels_orange'),
       (9109,9134,'orange_and_linked_gloves_insert'),(9135,9188,'orange_piece_to_mouth'),
       (9189,9227,'table_orbit_with_clinicians'),(9228,9264,'woman_reaction'),
       (9265,9302,'table_side_push_to_face'),(9303,9387,'woman_puff_drop_and_orange_close')]
LAYOUT_KEYS=[9046,9091,9121,9166,9189,9211,9241,9286,9361,9376]

def clinicians():
    before=set(bpy.data.objects)
    WHITE.build(7523)  # Reuse the static V1 gray-haired clinician geometry.
    d=E.Draw('EXAM_GRAY_CLINICIAN_LOWER_BODY')
    for x in [558,626]:
        d.shape([(x-16,550),(x+18,550),(x+14,725),(x-14,725)],'#424349',1,INK,2)
        d.shape([(x-15,713),(x+15,713),(x+40,733),(x+38,743),(x-17,743)],'#23232c',1.1,INK,2)
    d.flush();objects=set(bpy.data.objects)-before;static_import(objects)
    doctor=group('EXAM_SHARED_GRAY_CLINICIAN',objects,(600,400))
    pose(doctor,[(9009,772,320,.35),(9080,791,312,.40),
                 (9189,324,225,.35),(9197,445,253,.36),(9227,476,257,.37),
                 (9265,91,209,.39),(9302,-204,196,.64)],cut_after=[9080,9227])
    show(objects,R.ROOM_RANGES)
    start=set(bpy.data.objects);q=E.Draw('EXAM_MASKED_CLINICIAN')
    q.shape('M147 309 L128 328 L126 383 L133 462 L196 463 L205 383 L198 327 L181 311 Z','#d3d7d7',20,INK,1.8)
    q.poly('M137 327 L147 343 L145 388 L151 456 L134 460 L128 380 Z','#91a2b0',20.1)
    q.shape('M146 461 L167 462 L165 523 L150 525 Z','#31505c',20.2,INK,1.3)
    q.shape('M178 462 L195 462 L194 524 L179 526 Z','#2f4d59',20.2,INK,1.3)
    for x in [151,181]:q.shape([(x,520),(x+13,521),(x+23,532),(x+15,537),(x-3,532)],'#222b37',20.3,INK,1.2)
    # This profile uses the prior masked-clinician head vocabulary, with a
    # white coat and a shared hand-to-console action instead of a guard face.
    q.shape('M147 275 Q157 260 173 270 L183 283 L179 310 L162 320 L144 306 Z','#ba9174',21,INK,1.5)
    q.shape('M145 293 Q137 271 153 265 Q173 255 183 275 L179 291 L167 280 L153 282 Z','#171e2c',21.1,INK,1.3)
    q.shape('M145 295 L161 303 L181 296 L179 313 L164 321 L148 312 Z','#779cae',21.3,INK,1.1)
    q.stroke('M150 301 L175 308','#b3cfd2',.8,21.4)
    q.shape('M139 329 L128 352 L135 389 L176 402 L183 392 L152 377 L156 343 Z','#d3d8d7',22,INK,1.4)
    q.shape('M194 331 L204 354 L213 380 L238 391 L235 402 L199 390 L181 351 Z','#c3ced0',22.1,INK,1.4)
    q.shape('M176 391 L187 391 L196 399 L189 407 L177 401 Z','#bf9679',22.2,INK,1)
    q.shape('M235 391 L245 393 L253 400 L247 408 L235 403 Z','#bf9679',22.3,INK,1)
    q.stroke('M161 331 L162 447','#8497a5',1.2,22.4);q.flush()
    masked_objects=set(bpy.data.objects)-start;masked=group('EXAM_MASKED_CONSOLE_CLINICIAN',masked_objects,(160,390))
    pose(masked,[(9189,799,164,.83),(9197,881,178,.88),(9227,960,190,.95),
                 (9265,702,178,.84),(9302,732,126,1.12)],cut_after=[9227])
    show(masked_objects,[(9189,9227),(9265,9302)])
    return doctor,masked

def build():
    S.cameras()
    room,room_objects=R.examination_room()
    S.make_wide_coverage(room)
    counter,counter_objects=R.counter_view()
    table,table_objects=T.build()
    S.set_table(table)
    S.bind_wide_camera_facing_control()
    woman,woman_objects=W.build()
    S.seated_actor(woman)
    doctor,masked=clinicians()
    S.standing_actor(doctor,(-180,160),.29,743,400)
    S.standing_actor(masked,(275,140),.80,537,390)
    S.wide_scene_group_controls(table,doctor)
    vignette=E.Draw('EXAM_NATIVE_ROOM_VIGNETTE')
    vignette.poly([(0,0),(960,0),(960,540),(0,540)],'#121b31',1200);vignette.flush()
    P.soft_alpha(vignette.objects[0],'#121b31',.25,.30,.78,invert=True)
    show(vignette.objects,R.WOMAN_RANGES)
    scene=bpy.context.scene;scene.frame_set(FIRST);bpy.context.view_layer.update()
    S.activate(FIRST)
    scene['native_build_count']=1;scene['native_geometry_rebuilt_per_frame']=False
    scene['source_pixels_loaded']=False;scene['AI_images']=False
    scene['physical_table_asset_count']=1;scene['table_view_modes']='wide / continuous orbit / side push'
    scene['hand_orange_attachment']='shared sparse wrist schedule'
    scene['peel_continuity']='one native ribbon mesh with sparse length control'
    return {'objects':len(scene.objects),
            'mesh_vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),
            'roots':{'room':room.name,'counter':counter.name,'table':table.name,
                     'woman':woman.name,'doctor':doctor.name,'masked':masked.name},
            'shots':len(SHOTS),'physical_table_assets':1,'linked_orange_hand_controls':2,
            'reference_frame_offset_replay':False,'native_geometry_rebuilt_per_frame':False}

def activate_camera(frame):return S.activate(frame)

def attachment_gate():
    """Verify evaluated native control links; rendered appearance stays HOLD."""
    scene=bpy.context.scene;rows=[]
    anchor=bpy.data.objects['EXAM_CHILD_PHYSICAL_HEAD_JOINT']
    face=bpy.data.objects['EXAM_NATIVE_CEL_HEAD_CAMERA_CONTROL']
    woman=bpy.data.objects['EXAM_SHARED_SEATED_WOMAN_AND_ORANGE']
    hand=bpy.data.objects['EXAM_WOMAN_LEFT_CLOSED_CONTACT_HAND_WRIST_CONTROL']
    fruit=bpy.data.objects['EXAM_ORANGE_WHOLE_CONTACT']
    peel=bpy.data.objects['EXAM_SPIRAL_PEEL_GRAVITY_ATTACHMENT']
    for frame in [9046,9189,9211,9286]:
        scene.frame_set(frame);bpy.context.view_layer.update()
        S.activate(frame)
        distance=(anchor.matrix_world.translation-face.matrix_world.translation).length
        rows.append({'frame':frame,'check':'cel head attached to physical table head joint',
                     'world_distance':distance,'pass':distance<.01})
    for frame in [9121,9166,9376]:
        scene.frame_set(frame);bpy.context.view_layer.update()
        S.activate(frame)
        scale=max(.01,woman.matrix_world.to_scale().x)
        for name,prop in [('orange',fruit),('peel',peel)]:
            distance=(hand.matrix_world.translation-prop.matrix_world.translation).length/(2*scale)
            rows.append({'frame':frame,'check':name+' follows the same hand wrist control',
                         'design_distance':distance,'pass':distance<28})
    table=bpy.data.objects['EXAM_SHARED_NATIVE_3D_TABLE_AND_CHILD']
    head_front=bpy.data.objects['EXAM_CHILD_LYING_HEAD_ROLL']
    rest=bpy.data.objects['EXAM_CHILD_DARK_HEADREST']
    for frame in [9046,9189,9211,9286]:
        scene.frame_set(frame);S.activate(frame);bpy.context.view_layer.update()
        axis=scene.camera.matrix_world.to_quaternion() @ Vector((0,0,1))
        front=head_front.matrix_world.translation
        margin=front.dot(axis)-max((rest.matrix_world @ Vector(c)).dot(axis) for c in rest.bound_box)
        anchor_xy=world_to_camera_view(scene,scene.camera,anchor.matrix_world.translation)
        front_xy=world_to_camera_view(scene,scene.camera,front)
        projection_error=(Vector(anchor_xy[:2])-Vector(front_xy[:2])).length
        up=table.matrix_world.to_quaternion() @ Vector((0,0,1))
        rows.append({'frame':frame,'check':'same world-horizontal table under the active shared room camera',
            'up_axis':list(up),'table_location':list(table.location),'camera':scene.camera.name,
            'view_elevation_degrees':math.degrees(math.asin(abs(axis.z))),
            'pass':(up-Vector((0,0,1))).length<1e-6 and tuple(table.location)==(S.WIDE_TABLE_LOCATION if 9009<=frame<=9080 else S.TABLE_LOCATION)
                   and (frame not in [9189,9211] or math.degrees(math.asin(abs(axis.z)))>25)})
        expected_front=anchor.matrix_world.translation+axis*70
        attachment_error=(front-expected_front).length
        rows.append({'frame':frame,'check':'head front clears pillow with preserved physical joint and camera-facing front offset',
            'minimum_front_depth_clearance':margin,'projected_joint_error':projection_error,
            'front_normalized_xy':list(front_xy[:2]),'native_front_attachment_error':attachment_error,
            'perspective_parallax_expected':scene.camera.data.type=='PERSP',
            'pass':margin>1 and attachment_error<1e-4 and (scene.camera.data.type=='PERSP' or projection_error<1e-5)})
        if frame in [9189,9211,9286]:
            rows.append({'frame':frame,'check':'child head center remains inside the room-camera frame',
                'normalized_xy':list(front_xy[:2]),'pass':0<front_xy.x<1 and 0<front_xy.y<1})
    foot=bpy.data.objects['EXAM_TABLE_FOOT_BASE']
    floor_contact=min((foot.matrix_world @ Vector(c)).z for c in foot.bound_box)
    rows.append({'check':'same physical table foot rests on the shared floor',
        'lowest_world_z':floor_contact,'pass':abs(floor_contact)<.01})
    piece=bpy.data.objects['EXAM_ORANGE_PIECE_CONTACT']
    head=bpy.data.objects['EXAM_WOMAN_HEAD_AND_EXPRESSION_CONTROL']
    for frame in [9166,9376]:
        scene.frame_set(frame);S.activate(frame);bpy.context.view_layer.update()
        mouth_world=head.matrix_world @ Vector((-6,20,28.7))
        piece_world=piece.matrix_world @ Vector((0,16,64))
        m=world_to_camera_view(scene,scene.camera,mouth_world)
        p=world_to_camera_view(scene,scene.camera,piece_world)
        distance=math.hypot((m.x-p.x)*960,(m.y-p.y)*540)
        down=(m.y-p.y)*540
        rows.append({'frame':frame,'check':'shared wrist mouth-to-chest action' if frame==9166 else 'piece contacts mouth rather than nose',
            'mouth_piece_distance_design_pixels':distance,'piece_below_mouth_design_pixels':down,
            'pass':down>20 if frame==9166 else distance<12})
    frustum=S.wide_frustum_gate()
    rows.append({'check':'wide camera native room frustum and story anchors','pass':frustum['status']=='PASS_BEFORE_NATIVE_RENDER','details':frustum})
    scene.frame_set(FIRST);S.activate(FIRST);bpy.context.view_layer.update()
    return {'schema':'gravity-exam379-evaluated-native-attachments/1',
            'status':'PASS_STRUCTURAL_ONLY' if all(x['pass'] for x in rows) else 'FAIL_STRUCTURAL',
            'rows':rows,'visual_quality_pass':False}
