"""Reusable native actors and contacts for the seven medical arrival shots."""
import math
import bpy
import gait as WALK
from common import E,P,V,G,WHITE,INK,FIRST,LAST,group,pose,show,soft,strip,canvas_mesh,Draw,smooth,centered_to_scene,design_bounds

ESCORT_RANGES=[(8810,8939),(8966,9008)]
STEPS=[8810,8825,8840,8855,8870,8885,8900,8915,8930,8939,8966,9008]

def palm(name,x,y,angle=0,scale=1,z=45,child=False):
    before=set(bpy.data.objects)
    d=E.Draw(name)
    skin='#d9d6e4' if child else '#bd926d'
    if child:
        d.shape('M-9 -5 L8 -5 L10 4 L16 15 L16 27 Q13 31 10 25 L8 18 L9 37 Q6 41 3 37 L2 21 L2 42 Q-2 45 -5 40 L-5 23 L-6 38 Q-10 40 -12 35 L-12 18 Q-16 22 -18 17 L-13 6 Z',skin,z,INK,1.6)
        d.poly('M-10 8 L-4 15 L0 32 L0 40 L-5 39 L-6 23 L-8 35 L-12 34 L-12 18 L-16 17 Z','#9891b3',z+.1)
        for x0 in [-8,-2,5,11]:
            d.stroke([(x0,19),(x0+1,28)],'#786e91',.7,z+.2)
    else:
        # Native curved fingers wrap over the supported arm; palm and sleeve
        # share the exact wrist endpoint, with no free floating cuff.
        d.shape('M-14 -8 L3 -10 Q13 -12 20 -3 L27 6 Q29 12 23 13 L16 6 L22 16 Q23 22 17 21 L8 9 L13 22 Q11 28 6 23 L-2 11 L1 23 Q-3 28 -7 21 L-14 9 L-20 3 Z',skin,z,INK,1.1)
        d.poly('M-18 0 L-11 7 L-5 18 L-2 20 L-6 9 L0 7 L8 18 L11 20 L6 5 L12 3 L22 12 L24 11 L17 1 L8 -5 L-3 -5 Z','#946c57',z+.1)
        d.stroke('M-6 -3 Q2 -7 8 -1 L18 8 M1 1 L10 12 M-5 4 L2 17','#704d47',.65,z+.2)
    d.flush()
    root=group(name+'_WRIST',set(bpy.data.objects)-before,(0,0))
    pose(root,[(FIRST,x,y,scale,angle),(LAST,x,y,scale,angle)])
    return root,set(bpy.data.objects)-before

def foot(name,x,y,scale=1,z=39,boot=False):
    before=set(bpy.data.objects)
    d=E.Draw(name)
    if boot:
        d.shape('M-15 -54 L17 -56 L19 -9 Q28 0 43 7 Q51 15 42 20 L-17 20 Q-24 16 -21 5 Z','#1e2329',z,INK,2)
        d.poly('M-12 -51 L-3 -49 L-4 -7 L9 8 L37 13 L39 17 L-16 17 L-20 10 L-13 -7 Z','#353940',z+.1)
        d.stroke('M-19 13 L40 15','#0e1623',2,z+.2)
        d.stroke('M18 0 L29 2','#718090',1.1,z+.3)
    else:
        d.shape('M-15 -38 L16 -38 L18 -14 Q32 -5 42 2 Q56 6 55 14 Q50 22 34 23 L-14 20 Q-23 16 -23 7 L-17 -8 Z','#e4e0ea',z,INK,2.2)
        d.poly('M-17 -32 L-8 -31 L-9 -12 L-2 1 L16 7 L36 8 L50 15 L32 19 L-13 16 L-19 8 L-13 -8 Z','#a29ab9',z+.1)
        for i in range(5):
            xx=15+i*7
            d.stroke([(xx,4+i*.6),(xx+3,13+i*.4)],'#8e82a5',2.2,z+.2)
        d.stroke([(17,-28),(18,-14)],INK,2.8,z+.25)
    d.flush()
    root=group(name+'_ANKLE',set(bpy.data.objects)-before,(0,0))
    pose(root,[(FIRST,x,y,scale),(LAST,x,y,scale)])
    return root,set(bpy.data.objects)-before

def child_face():
    before=set(bpy.data.objects)
    d=E.Draw('MEDICAL_CHILD_HEAD_MASTER')
    d.ellipse(480,200,66,68,'#dfdce4',65,n=120)
    d.ring(480,200,66,68,INK,3.7,65.1,n=120)
    d.flush()
    V.H.disk_material(d.objects[0],[(0,'#f4e5ca'),(.33,'#e6e1df'),(.72,'#d0ccdf'),(1.1,'#a49cbd')])
    # Reuse the established V1 curl and round-head proportions with a newly
    # authored frontal acting view, independent of the former camera.
    q=E.Draw('MEDICAL_CHILD_FACE_FEATURES')
    q.poly('M526 158 Q550 187 539 224 Q529 252 503 262 Q530 258 541 239 Q557 210 548 180 Z','#a69dbc',66)
    q.stroke('M487 133 Q479 116 487 112 Q500 108 502 119 Q504 128 494 129 Q488 127 491 122 Q494 118 496 122',INK,4,66.1)
    q.stroke('M417 184 Q424 149 455 138','#f3c77e',2,66.2)
    q.flush()
    for side,x in enumerate([454,507]):
        e=E.Draw('MEDICAL_CHILD_EYE_'+str(side))
        e.ellipse(x,199,17,19,'#f4f0ec',68,n=80)
        e.ring(x,199,17,19,INK,2,68.1,n=80)
        e.ellipse(x+2,199,4,4.5,INK,68.2,n=48)
        e.flush()
        eye=group('MEDICAL_CHILD_LID_JOINT_'+str(side),e.objects,(x,199))
        for f,sy in [(FIRST,1),(8990,1),(8993,.8),(8997,.65),(LAST,.65)]:
            eye.scale.y=sy;eye.keyframe_insert('scale',frame=f)
        smooth(eye)
        V.opacity(e.objects,[(FIRST,1),(8992,1),(8997,0),(LAST,0)],'medical_open_eye_'+str(side))
        tired=E.Draw('MEDICAL_CHILD_TIRED_EYE_'+str(side))
        tired.shape(f'M{x-9} 199 L{x+9} 199 Q{x+9} 215 {x} 216 Q{x-9} 215 {x-9} 199 Z',INK,68.4,None,0)
        tired.stroke([(x-12,198),(x+11,200)],INK,3,68.5)
        tired.flush()
        V.opacity(tired.objects,[(FIRST,0),(8992,0),(8997,1),(LAST,1)],'medical_tired_eye_'+str(side))
    for side,x in enumerate([454,507]):
        b=E.Draw('MEDICAL_CHILD_BROW_'+str(side))
        b.stroke([(x-13,166),(x+12,166)],INK,3.4,69)
        b.flush();joint=group('MEDICAL_CHILD_BROW_JOINT_'+str(side),b.objects,(x,166))
        for f,angle in [(FIRST,-21 if side==0 else 23),(8990,-21 if side==0 else 23),(8997,-16 if side==0 else 18),(LAST,-16 if side==0 else 18)]:
            joint.rotation_euler.z=-math.radians(angle);joint.keyframe_insert('rotation_euler',frame=f)
        smooth(joint)
    mouth=E.Draw('MEDICAL_CHILD_WORRIED_MOUTH')
    mouth.stroke('M469 237 Q475 228 479 235 Q483 244 489 235',INK,3,70)
    mouth.flush()
    V.opacity(mouth.objects,[(FIRST,1),(8991,1),(8997,0),(LAST,0)],'medical_worried_mouth')
    flat=E.Draw('MEDICAL_CHILD_TIRED_MOUTH')
    flat.stroke([(470,238),(488,239)],INK,3,70.1);flat.flush()
    V.opacity(flat.objects,[(FIRST,0),(8991,0),(8997,1),(LAST,1)],'medical_tired_mouth')
    stress=E.Draw('MEDICAL_CHILD_STRESS_LINES')
    for x in [447,462,478,494,509]:
        stress.stroke([(x,142),(x-1,160)],'#a298ae',2.3,70.2)
    stress.shape('M536 166 Q531 176 536 179 Q543 178 536 166 Z','#8db7c3',70.4,INK,.8)
    stress.flush()
    V.opacity(stress.objects,[(FIRST,1),(8997,.8),(LAST,0)],'medical_child_stress_release')
    root=group('MEDICAL_CHILD_HEAD_CONTROL',set(bpy.data.objects)-before,(480,261))
    pose(root,[(FIRST,480,261,1,0),(8870,480,261,1,0),(8939,480,261,1,0),
               (8979,480,261,1,0),(8990,480,261,1,0),(9001,480,264,1,2),(LAST,480,264,1,2)])
    return root

def child_body():
    before=set(bpy.data.objects)
    d=E.Draw('MEDICAL_CHILD_SHARED_BODY')
    d.shape('M458 258 L458 281 L435 287 L414 300 L427 329 L438 329 L438 406 L519 406 L520 331 L533 328 L548 299 L528 286 L503 281 L502 260 Z','#9d9ba9',40,INK,2.7)
    d.poly('M442 305 L457 312 L488 312 L514 307 L511 361 L518 398 L444 401 L445 364 Z','#888795',40.1)
    d.shape('M459 263 L459 283 Q479 298 504 282 L503 264','#d7d2e3',40.3,INK,1.6)
    d.stroke('M435 288 Q475 319 528 287',INK,2.1,40.4)
    d.stroke('M444 395 L513 395','#bcb9c5',1.4,40.5)
    d.flush()
    label=V.H.stencil('MEDICAL_CHILD_100G','100 G',454,337,14,'#60606e',z=42,cut='#9d9ba9',spacing=.09)
    centered_to_scene(label)
    label_bounds=design_bounds(label)
    if not (443<=label_bounds[0]<label_bounds[2]<=516 and 320<=label_bounds[1]<label_bounds[3]<=385):
        raise RuntimeError('Native 100G marking leaves the authored central shirt panel')
    bpy.context.scene['medical_label_local_bounds']=label_bounds
    # Child arm chains and held positions are the same contact coordinates
    # used by the guards' wrist controls below.
    for side,sx,ex,wx in [('LEFT',421,389,386),('RIGHT',539,571,580)]:
        arm_keys=[(FIRST,[(sx,304),(ex,325),(wx,356)]),(LAST,[(sx,304),(ex,325),(wx,356)])]
        strip('MEDICAL_CHILD_'+side+'_ARM',arm_keys,[13,9,7],'#dad6e5',43,'#a49bbd')
        hand,objects=palm('MEDICAL_CHILD_'+side+'_HAND',wx,356,angle=-8 if side=='LEFT' else -22,scale=.64,z=45,child=True)
    for i,x in enumerate([459,496]):
        leg=E.Draw('MEDICAL_CHILD_TROUSER_'+str(i))
        leg.shape([(x-19,402),(x+19,402),(x+17,465),(x+14,511),(x-13,511),(x-19,456)],'#9998a7',39,INK,2)
        leg.poly([(x-17,405),(x-6,405),(x-5,454),(x+1,504),(x-12,507)],'#747286',39.1)
        leg.stroke([(x-8,459),(x+7,464),(x+13,458)],'#626174',1,39.2)
        leg.stroke([(x-11,504),(x+11,504)],'#686577',1.6,39.3)
        leg.flush()
        f,objects=foot('MEDICAL_CHILD_BARE_FOOT_'+str(i),x-5,519,.57,z=39.5)
    child_face()
    return set(bpy.data.objects)-before

def guard_head(index,x,y,scale=.65):
    if index==0:
        ob=canvas_mesh('MEDICAL_BUZZ_GUARD_FACE',lambda d:G.G.near_head(Draw(d.c,x,y,scale),turn=1),64)
    else:
        ob=canvas_mesh('MEDICAL_TALL_GUARD_FACE',lambda d:G.tall_head(Draw(d.c,x,y,scale),turn=1,openness=.22),64)
    return ob

def guard(index):
    before=set(bpy.data.objects)
    left=index==0
    x=343 if left else 616
    d=E.Draw('MEDICAL_GUARD_BODY_'+str(index))
    d.shape([(x-18,214),(x-48,228),(x-54,265),(x-43,353),(x-37,395),(x+37,395),(x+42,348),(x+52,264),(x+45,229),(x+20,213)],'#7b858e',32,INK,2.4)
    d.poly([(x-48,238),(x-29,256),(x-28,329),(x-6,343),(x-8,389),(x-37,393),(x-45,349)],'#545f72',32.1)
    d.poly([(x+23,235),(x+42,235),(x+43,331),(x+23,349)],'#8e989e',32.2)
    d.shape([(x-15,185),(x+16,184),(x+20,217),(x+31,232),(x-31,232),(x-17,216)],'#bb956f',33,INK,1.6)
    d.shape([(x-24,217),(x-34,244),(x+31,244),(x+24,216),(x+12,236),(x-11,235)],'#8b9296',34,INK,1.4)
    d.stroke([(x,244),(x,383)],'#4e5868',1.2,34.1)
    for yy in [258,301,344]:d.ellipse(x,yy,1.8,2,'#334454',34.2,n=24)
    d.shape([(x-40,382),(x+39,382),(x+37,395),(x-39,395)],'#252b36',34.3,INK,1)
    d.stroke([(x-33,354),(x-10,360),(x+1,356)],'#4e5868',.8,34.4)
    d.flush()
    guard_head(index,x,137 if left else 119,.63 if left else .58)
    for leg_index,dx in enumerate([-22,22]):
        keys=[];ankles=[]
        for j,f in enumerate(STEPS):
            phase=(-1 if (j+leg_index+index)%2 else 1)
            if f>=8939:phase=0
            knee=(x+dx+phase*5,451-phase*5)
            ankle=(x+dx+phase*14,522-abs(phase)*8 if phase>0 else 522)
            keys.append((f,[(x+dx,389),knee,ankle]));ankles.append((f,*ankle))
        strip('MEDICAL_GUARD_'+str(index)+'_LEG_'+str(leg_index),keys,[20,18,14],'#78838e',30,'#505d70')
        boot,objects=foot('MEDICAL_GUARD_'+str(index)+'_BOOT_'+str(leg_index),0,0,.71,z=31,boot=True)
        pose(boot,[(f,ax,ay,.71,(-8 if (j+leg_index+index)%2 else 4) if f<8939 else 0) for j,(f,ax,ay) in enumerate(ankles)])
    # Two distinct hands support each upper arm and forearm. Their contacts
    # remain fixed to the same child coordinates; only the legs articulate.
    contacts=[(414,305,8),(386,343,-17)] if left else [(546,305,171),(577,344,158)]
    shoulders=[(x+35,240),(x-38,245)] if left else [(x-35,240),(x+37,245)]
    elbows=[(x+59,280),(x-58,327)] if left else [(x-56,280),(x+59,327)]
    for arm_index,((wx,wy,angle),shoulder,elbow) in enumerate(zip(contacts,shoulders,elbows)):
        keys=[(FIRST,[shoulder,elbow,(wx-5 if left else wx+5,wy-6)]),
              (LAST,[shoulder,elbow,(wx-5 if left else wx+5,wy-6)])]
        strip('MEDICAL_GUARD_'+str(index)+'_SLEEVE_'+str(arm_index),keys,[17,15,11],'#848b91',47,'#606a79')
        palm('MEDICAL_GUARD_'+str(index)+'_SUPPORT_HAND_'+str(arm_index),wx,wy,angle,.68,z=49)
    return set(bpy.data.objects)-before

def escort():
    before=set(bpy.data.objects)
    for x in [346,480,617]:
        soft('MEDICAL_ESCORT_FLOOR_SHADOW_'+str(x),x,530,59,14,'#13283c',.44,22)
    guard(0);guard(1);child_body()
    original_objects=set(bpy.data.objects)-before
    def is_lower(ob):
        return ob.name.startswith(('MEDICAL_CHILD_TROUSER_','MEDICAL_CHILD_BARE_FOOT_',
            'MEDICAL_GUARD_0_LEG_','MEDICAL_GUARD_1_LEG_',
            'MEDICAL_GUARD_0_BOOT_','MEDICAL_GUARD_1_BOOT_'))
    old_lower={ob for ob in original_objects if is_lower(ob)}
    upper={ob for ob in original_objects if ob not in old_lower and not ob.name.startswith('MEDICAL_ESCORT_FLOOR_SHADOW_')}
    upper_root=group('MEDICAL_ESCORT_SHARED_WEIGHT_TRANSFER',upper,(480,389))
    upper_keys=[(FIRST,480,389,1),(8809,480,389,1)]
    upper_keys += [(f,480+WALK.upper_offset(f)[0],389+WALK.upper_offset(f)[1],1) for f in WALK.SAMPLE_FRAMES]
    upper_keys += [(8940,480,389,1),(LAST,480,389,1)]
    WALK.linear_pose(upper_root,upper_keys)
    gait_objects=WALK.build(foot)
    objects=set(bpy.data.objects)-before
    # Project the connected cast as one native rig for the diagonal-room cut.
    # Contact geometry remains linked under this root rather than independently
    # moving four hands, sleeves and shirt markings for individual frames.
    projection=group('MEDICAL_ESCORT_VIEW_PROJECTION',objects,(480,520))
    for frame,rx,ry in [(FIRST,0,0),(8870,0,0),(8871,7,-12),(8939,7,-12),
                         (8966,0,0),(8978,0,0),(8979,0,0),(LAST,0,0)]:
        projection.rotation_euler=(math.radians(rx),math.radians(ry),0)
        projection.keyframe_insert('rotation_euler',frame=frame)
    for curve in projection.animation_data.action.fcurves:
        for key in curve.keyframe_points:key.interpolation='CONSTANT'
    objects.add(projection)
    root=group('MEDICAL_ESCORT_CAMERA_AND_ADVANCE',objects,(480,520))
    pose(root,[(8810,491,378,.54),(8870,490,449,.72),
               (8871,489,459,.90),(8939,494,488,1.00),
               (8966,580,810,2.40),(8978,577,821,2.45),
               (8979,507,1304,3.20),(9008,505,1373,3.38)],cut_after=[8870,8939,8978])
    WALK.patch_advance(root)
    show(objects,ESCORT_RANGES)
    # Replace phase visibility rather than leaving keys from the outer
    # escort range (8966) in the newly authored walking meshes.
    for ob in old_lower | gait_objects:
        if ob.animation_data and ob.animation_data.action:
            for curve in list(ob.animation_data.action.fcurves):
                if curve.data_path=='hide_render':ob.animation_data.action.fcurves.remove(curve)
    show(old_lower,[(8966,9008)])
    show(gait_objects,[(8810,8939)])
    bpy.context.scene['escort_gait_phase_period_frames']=WALK.PERIOD
    bpy.context.scene['escort_gait_stance_frames']=WALK.STANCE
    return root,objects

def woman():
    before=set(bpy.data.objects)
    portrait=V.bob_portrait()
    if portrait.animation_data:portrait.animation_data_clear()
    # The old TV crop ends at the lower broadcast plate. Its triangular
    # shoulder cards cannot serve as a full seated upper-body rig. Retain the
    # established head, neck and collar, then author one connected torso.
    for ob in list(set(bpy.data.objects)-before):
        if ob.name.startswith(('bob_left_shoulder','bob_right_shoulder','bob_high_dark_bodice')):
            bpy.data.objects.remove(ob,do_unlink=True)
    centered_to_scene(set(bpy.data.objects)-before)
    d=E.Draw('MEDICAL_BOB_SEATED_BODY')
    d.shape('M585 244 L612 241 Q619 255 632 263 L638 280 L630 308 L639 334 Q638 349 632 356 L571 358 L560 333 L568 305 L559 278 Q567 258 585 244 Z','#292331',20,INK,1.7)
    d.poly('M568 280 L576 288 L581 317 L576 341 L574 356 L562 332 L570 306 Z','#582d74',20.1)
    d.poly('M622 270 L630 276 L624 306 L633 331 L628 348 L620 344 L622 317 L617 298 Z','#432854',20.15)
    d.stroke('M565 280 L573 304 L567 332 L576 352 M632 279 L626 307 L634 331','#aa78d0',1.4,20.2)
    d.shape('M574 352 Q592 347 614 359 L637 376 L625 389 L588 379 L565 369 Z','#b58a6e',20.3,INK,1.5)
    d.shape('M620 355 L643 367 L638 414 L623 435 L609 428 L616 402 Z','#342b3f',20.5,INK,1.7)
    d.shape('M581 374 L605 378 L594 414 L575 436 L561 432 L573 402 Z','#342b3f',20.6,INK,1.7)
    d.shape('M615 423 L631 431 L628 440 L600 447 L591 440 L604 431 Z','#211f2b',20.8,INK,1.3)
    d.shape('M564 428 L579 435 L577 445 L550 452 L542 445 L554 435 Z','#211f2b',20.9,INK,1.3)
    d.shape('M560 264 Q550 261 544 277 L533 308 L526 331 Q525 341 534 345 L541 340 L551 317 L563 292 L569 279 Z','#d8bca3',22,INK,1.3)
    d.shape('M632 264 Q644 261 651 276 L661 307 L669 331 L666 345 L655 345 L646 321 L635 302 L625 278 Z','#d7b99c',22.1,INK,1.3)
    # Forearm glove contours follow the same connected shoulder/arm outline.
    d.shape('M534 304 L548 311 L541 330 L537 339 L536 348 L526 348 L525 337 L529 320 Z','#593476',22.2,INK,1.1)
    d.shape('M647 305 L661 302 L666 322 L670 336 L669 348 L658 349 L656 337 L651 323 Z','#593476',22.3,INK,1.1)
    d.stroke('M534 307 L530 328 L528 338 M660 306 L663 323 L666 338','#a575cf',1.5,22.4)
    d.flush()
    objects=set(bpy.data.objects)-before
    root=group('MEDICAL_SHARED_BOB_WOMAN',objects,(603,222))
    pose(root,[(8744,817,262,.60,0),(8773,817,262,.60,0),
               (8774,480,300,2.65,0),(8793,480,300,2.70,-1),(8809,482,300,2.75,-2)],cut_after=[8773])
    show(objects,[(8744,8809)])
    return root

def clinicians():
    before=set(bpy.data.objects)
    old=WHITE.build(7523)
    d=E.Draw('MEDICAL_GRAY_CLINICIAN_LOWER_BODY')
    for x in [558,626]:
        d.shape([(x-16,550),(x+18,550),(x+14,725),(x-14,725)],'#424349',1,INK,2)
        d.shape([(x-15,713),(x+15,713),(x+40,733),(x+38,743),(x-17,743)],'#23232c',1.1,INK,2)
    d.flush()
    doctor=group('MEDICAL_SHARED_GRAY_CLINICIAN',set(bpy.data.objects)-before,(600,400))
    pose(doctor,[(8744,306,332,.28),(8773,306,332,.28)])
    show(set(bpy.data.objects)-before,[(8744,8773)])
    start=set(bpy.data.objects)
    d=E.Draw('MEDICAL_MASKED_CLINICIAN_WIDE')
    d.shape('M159 308 L137 321 L128 363 L132 462 L198 462 L210 378 L201 329 L181 311 Z','#4b5164',60,INK,2)
    d.poly('M142 335 L157 351 L160 451 L134 458 L132 371 Z','#353b4d',60.1)
    d.shape('M146 462 L166 462 L165 522 L150 523 Z','#2b3442',60.2,INK,1.5)
    d.shape('M176 461 L194 462 L195 523 L179 524 Z','#303743',60.2,INK,1.5)
    for x in [151,181]:d.shape([(x,518),(x+13,520),(x+23,531),(x+15,536),(x-3,531)],'#232630',60.3,INK,1.5)
    d.shape('M147 275 Q157 260 173 270 L183 283 L179 310 L162 320 L144 306 Z','#a08067',61,INK,1.7)
    d.shape('M145 293 Q137 271 153 265 Q173 255 183 275 L179 291 L167 280 L153 282 Z','#171e2c',61.1,INK,1.4)
    d.shape('M143 296 L158 302 L181 295 L179 312 L161 321 L146 311 Z','#273d50',61.3,INK,1.3)
    d.stroke('M149 304 L174 309','#627989',.8,61.4)
    d.shape('M140 326 L125 347 L107 379 L119 389 L141 366 L153 339 Z','#555e70',62,INK,1.5)
    d.shape('M194 331 L205 348 L218 380 L208 391 L193 370 L183 346 Z','#5d6678',62,INK,1.5)
    d.flush();show(set(bpy.data.objects)-start,[(8744,8773)])
    return doctor

def feet_contact():
    before=set(bpy.data.objects)
    d=E.Draw('MEDICAL_FEET_CONTACT_TILES')
    d.poly([(-200,-200),(1200,-200),(1200,800),(-200,800)],'#657b8b',-100)
    for x in range(-500,1500,180):d.stroke([(x,-100),(x+240,700)],'#344655',3,-99)
    for y in [-60,89,219,367,535,710]:d.stroke([(-200,y),(1200,y-11)],'#3a4c5a',3,-98)
    d.poly([(-200,133),(345,108),(1100,509),(1200,800)],'#273c57',-97,alpha=.6)
    d.flush()
    soft('MEDICAL_FEET_WARM_CONTACT',500,461,490,170,'#e4b479',.42,-95)
    for i,(x,y) in enumerate([(362,355),(489,358)]):
        start=set(bpy.data.objects)
        leg=E.Draw('MEDICAL_FEET_TROUSER_INSERT_'+str(i))
        leg.shape([(x-62,-100),(x+57,-100),(x+53,254),(x+46,313),(x-46,316),(x-63,275)],'#9995aa',25+i*2,INK,5)
        leg.poly([(x-55,-100),(x-21,-100),(x-19,260),(x+1,307),(x-46,309),(x-57,271)],'#6a687e',25.1+i*2)
        leg.stroke([(x-42,294),(x+38,291)],'#5c586f',4,25.2+i*2)
        leg.flush()
        f,objects=foot('MEDICAL_LANDING_FOOT_'+str(i),x,y,2.35,z=30+i*3)
        pose(f,[(8940,x,y-14,2.35,-16),(8946,x,y,2.35,0),(8950,x,y+4,2.35,0),(8958,x,y+4,2.35,0),(8965,x,y-10,2.35,-10)])
        show(set(bpy.data.objects)-start,[(8940,8965)])
    for i,(x,y,s) in enumerate([(-40,416,2.5),(653,233,2.4)]):
        boot,objects=foot('MEDICAL_GUARD_PASSING_BOOT_'+str(i),x,y,s,z=20,boot=True)
        pose(boot,[(8940,x,y-15,s,-9),(8947,x+35,y+9,s,0),(8954,x+43,y+6,s,0),(8965,x+83,y-27,s,-13)])
    # Crack branches grow only after contact; native points and stroke reveal
    # are authored independently, with no copied source geometry.
    center=(455,388)
    for i,(dx,dy) in enumerate([(-230,12),(-185,73),(-116,112),(-13,133),(119,125),(236,66),(281,-8),(178,-64),(-141,-57)]):
        crack=E.Draw('MEDICAL_CONTACT_CRACK_'+str(i))
        p=[center,(center[0]+dx*.33,center[1]+dy*.24),(center[0]+dx*.65+12,center[1]+dy*.68),(center[0]+dx,center[1]+dy)]
        crack.stroke(p,'#182431',2,15)
        crack.stroke([(x,y+2) for x,y in p],'#bdc2ba',.65,15.1)
        crack.flush();root=group('MEDICAL_CRACK_GROWTH_'+str(i),crack.objects,center)
        f=8948+i%3
        for frame,scale in [(8940,.001),(f,.001),(f+4,1),(8965,1)]:
            root.scale=(scale,scale,1);root.keyframe_insert('scale',frame=frame)
        smooth(root)
        show(crack.objects,[(f,8965)])
    objects=set(bpy.data.objects)-before
    show(objects,[(8940,8965)])
    root=group('MEDICAL_FOOT_CONTACT_CAMERA',objects,(480,380))
    pose(root,[(8940,480,380,1),(8965,477,379,1.035)])
    return root
