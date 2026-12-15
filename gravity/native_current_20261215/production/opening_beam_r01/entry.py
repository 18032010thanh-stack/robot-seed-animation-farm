#!/usr/bin/env python3
"""Native low-angle hero expression and hand-light sequence, F600..678."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve();SOURCE=HERE.parent.parent/'opening_throw_r01'/'entry.py'
spec=importlib.util.spec_from_file_location('frozen_throw_semantics',SOURCE)
T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)
D=T.D;N=T.N;LINE=T.LINE;WHITE=T.WHITE;SHADE=T.SHADE;SKIN=T.SKIN;GOLD=T.GOLD
P=T.P;morph=T.morph

def parent_objects(name,objects,pivot=(0,0)):
    # Shift object coordinates, leaving native point animation curves intact.
    # The frozen legacy helper only shifted raw geometry, which is unsuitable
    # when nonzero-pivot drawings already have point-coordinate keys.
    group=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(group)
    for ob in [o for o in objects if o.parent not in objects]:
        ob.parent=group;ob.location.x-=pivot[0];ob.location.y-=pivot[1]
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                if fc.data_path=='location' and fc.array_index<2:
                    d=pivot[fc.array_index]
                    for kp in fc.keyframe_points:
                        kp.co.y-=d;kp.handle_left.y-=d;kp.handle_right.y-=d
    return group

def facet_grid(name,q,cols,rows,z=-20,bright=False):
    rng=random.Random(627+cols);D.batch_poly(q,'#3a3b4d',z)
    colors=['#111527','#171a2d','#292735','#433d35','#5b503c'] if not bright else ['#e8e3c4','#ded7b2','#a89b77','#c4b991','#fff2cd']
    for r in range(rows):
        for c in range(cols):
            u0=(c+.13)/cols;u1=(c+.84)/cols;v0=(r+.10)/rows;v1=(r+.85)/rows
            D.batch_poly([D.qlerp(q,u0,v0),D.qlerp(q,u1,v0),D.qlerp(q,u1,v1),D.qlerp(q,u0,v1)],rng.choice(colors),z+.01)
    for c in range(cols+1):
        u=c/cols;v=min(1,u+.028/cols);D.batch_poly([D.qlerp(q,u,0),D.qlerp(q,v,0),D.qlerp(q,v,1),D.qlerp(q,u,1)],'#65616a' if not bright else '#49485c',z+.02)
    for r in range(rows+1):
        u=r/rows;v=min(1,u+.065/rows);D.batch_poly([D.qlerp(q,0,u),D.qlerp(q,1,u),D.qlerp(q,1,v),D.qlerp(q,0,v)],'#605f6d' if not bright else '#565363',z+.03)

def tower_medium():
    T.gradient('medium_tower_night',[(-200,-200),(2200,-200),(2200,1300),(-200,1300)],['#5a3a2b','#101524'],z=-30)
    facet_grid('looming_dark_glass',[(-150,-350),(2200,20),(2200,1450),(-260,1030)],30,21)
    for x in [90,774,1476,2130]:
        D.draw('medium_tower_column',[(x,-300),(x+55,-300),(x-122,1400),(x-180,1400)],'#4a4243',None,z=-19.7)
        D.line('medium_tower_column_edge',[(x+52,-300),(x-122,1400)],'#6c5b54',4,z=-19.6)
    D.flush_batches()
    for ob in bpy.context.scene.objects:
        if ob.type in ('CURVE','MESH'):ob.pass_index=1
    D.Z=0

def face_frontal(first=600,last=626):
    # Facial landmarks remain individual authored native curves. Teeth and brow
    # poses change without moving the anatomical outline between expression keys.
    D.draw('front_neck','M 971 387 L 957 447 L 1043 480 L 1102 442 L 1096 390 Z','#cba181',LINE,3)
    D.draw('front_face','M 965 277 Q 971 206 1026 192 Q 1095 168 1134 219 Q 1156 252 1133 319 L 1112 399 Q 1094 448 1051 446 L 999 432 Q 964 421 957 377 Z',SKIN,LINE,4.2)
    D.draw('front_face_shadow','M 1108 230 Q 1140 227 1140 271 L 1129 326 L 1108 403 Q 1096 437 1065 445 L 1037 438 L 1051 414 L 1085 388 L 1092 347 Z','#b28a76',None)
    D.draw('front_cheek_shadow','M 973 288 L 1008 302 L 1002 331 L 980 362 L 969 398 Q 955 377 958 348 Z','#c29a80',None)
    D.draw('front_hair_cap','M 957 300 Q 948 263 969 221 Q 987 188 1024 180 Q 1086 161 1127 204 Q 1149 222 1139 259 L 1124 303 L 1110 287 L 1100 295 L 1097 277 L 1086 289 L 1083 272 L 1070 286 L 1071 264 L 1052 282 L 1056 257 L 1034 276 L 1033 261 L 1015 278 L 1012 262 L 994 283 L 989 267 L 978 293 L 967 288 Z','#a8997e',LINE,3.5)
    D.draw('front_hair_crown','M 961 267 Q 967 205 1023 188 Q 1082 172 1128 216 L 1139 241 Q 1091 211 1036 214 Q 986 222 961 267 Z','#8c8c87',None)
    D.line('front_cool_rim','M 961 257 Q 972 202 1024 185 Q 1083 170 1129 215','#c5e0e5',4.4)
    D.draw('front_hair_glint','M 1063 196 Q 1088 196 1094 213 Q 1079 224 1069 209 Z','#d1b38b',None)
    for p in ['M 991 226 Q 990 252 980 281','M 1013 220 Q 1014 246 994 272','M 1038 217 Q 1045 238 1020 266','M 1053 219 Q 1062 240 1038 266','M 1084 222 Q 1078 251 1063 272','M 1100 229 Q 1105 253 1091 278','M 1119 238 Q 1125 259 1115 286']:
        D.line('front_hair_strand',p,'#d5ba91',2.2)
    D.draw('front_ear','M 968 287 Q 951 278 953 307 Q 955 333 967 340 L 976 318 Z','#c29a83',LINE,2.4)
    D.line('front_ear_fold','M 962 294 Q 954 302 962 321','#7d5b57',1.3)
    browL0='M 997 300 Q 1018 288 1038 305';browL1='M 992 312 Q 1010 303 1039 325'
    browR0='M 1071 308 Q 1090 299 1113 316';browR1='M 1067 326 Q 1090 307 1113 319'
    for name,p0,p1 in [('left',browL0,browL1),('right',browR0,browR1)]:
        morph('front_brow_'+name,{600:p0,608:p0,613:p1,626:p1},None,'#6e5545',7,50,False)
    for name,p0,p1 in [('left','M 998 310 Q 1018 302 1036 316 Q 1016 323 998 310 Z','M 996 320 Q 1015 312 1035 328 Q 1015 333 996 320 Z'),('right','M 1072 319 Q 1092 311 1110 323 Q 1091 333 1072 319 Z','M 1072 330 Q 1093 318 1108 325 Q 1094 337 1072 330 Z')]:
        morph('front_eye_'+name,{600:p0,608:p0,613:p1,626:p1},'#f2d4b3',LINE,2.1,70)
    for name,xy,xy1 in [('left',(1019,314),(1017,325)),('right',(1093,322),(1091,331))]:
        morph('front_iris_'+name,{600:D.ellipse(*xy,4.8,5.4),608:D.ellipse(*xy,4.8,5.4),613:D.ellipse(*xy1,4.8,5.1),626:D.ellipse(*xy1,4.8,5.1)},'#282337',None,0,32)
        morph('front_eye_glint_'+name,{600:D.ellipse(xy[0]-1,xy[1]-2,1.2,1.5),608:D.ellipse(xy[0]-1,xy[1]-2,1.2,1.5),613:D.ellipse(xy1[0]-1,xy1[1]-2,1.2,1.5),626:D.ellipse(xy1[0]-1,xy1[1]-2,1.2,1.5)},'#f7edd9',None,0,20)
    D.draw('front_nose_shadow','M 1048 302 Q 1041 333 1035 345 L 1025 360 Q 1022 369 1033 371 L 1049 361 L 1056 342 Z','#ad805f',None)
    D.line('front_nose','M 1062 305 Q 1054 341 1063 361 Q 1051 377 1035 368','#77503e',2.4)
    for p in ['M 994 328 Q 1012 341 1031 332','M 990 336 Q 1000 348 1014 350','M 1073 341 Q 1089 350 1105 341','M 1075 351 Q 1090 363 1100 353','M 1014 357 Q 998 368 995 386','M 1076 363 Q 1094 373 1092 392','M 992 392 L 993 408','M 1024 431 L 1027 437']:
        D.line('front_face_crease',p,'#8c6254',1.9)
    mouth0='M 996 372 Q 1044 396 1089 384 Q 1086 420 1057 427 Q 1013 431 997 398 Z'
    mouth1='M 1002 377 Q 1046 399 1088 384 L 1085 402 Q 1046 418 1007 396 Z'
    mouth2='M 1008 412 Q 1040 406 1074 417 L 1071 421 Q 1039 414 1008 416 Z'
    morph('front_expression_mouth',{600:mouth0,608:mouth1,613:mouth2,626:mouth2},'#492b30',LINE,2.5)
    teeth0='M 999 376 Q 1046 398 1087 387 L 1083 398 Q 1040 411 1002 387 Z'
    teeth1='M 1005 380 Q 1047 401 1086 388 L 1083 397 Q 1041 409 1008 391 Z'
    ob=morph('front_teeth',{600:teeth0,608:teeth1},'#f2e6d0',None,0)
    ob.hide_render=False;ob.keyframe_insert('hide_render',frame=611);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=612)
    for x in [1014,1026,1038,1050,1062,1074]:
        ob=D.line('front_tooth_separation',[(x,387+(x-1014)*.11),(x-1,396+(x-1014)*.04)],'#9d8a77',1.0)
        ob.hide_render=False;ob.keyframe_insert('hide_render',frame=608);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=609)
    morph('front_chin_fold',{600:'M 1018 435 Q 1040 441 1066 434',608:'M 1018 424 Q 1042 433 1070 419',613:'M 1022 430 Q 1044 434 1064 429',626:'M 1022 430 Q 1044 434 1064 429'},None,'#9e6f59',1.7,44,False)

def hanging_hand(name,cx,cy,s=1,angle=0):
    # Single joined palm/finger silhouette, four fingers and opposed thumb.
    p='M -30 -23 L 29 -23 L 30 15 Q 45 23 60 40 Q 64 49 56 54 Q 50 56 39 45 L 24 37 L 31 79 Q 34 92 25 94 Q 16 95 14 81 L 8 57 L 12 104 Q 13 116 4 116 Q -5 117 -6 103 L -11 62 L -10 111 Q -10 123 -20 122 Q -28 122 -28 109 L -29 62 L -35 105 Q -37 117 -45 113 Q -52 110 -47 94 L -39 51 Q -45 36 -38 17 Z'
    aa=math.radians(angle)
    tr=lambda q:(cx+s*(q[0]*math.cos(aa)-q[1]*math.sin(aa)),cy+s*(q[0]*math.sin(aa)+q[1]*math.cos(aa)))
    D.draw(name,[tr(q) for q in P(p)],SKIN,LINE,3*s)
    for pp in ['M -27 44 L -27 80','M -11 43 L -10 74','M 7 42 L 12 70','M -24 18 Q -5 28 21 21']:
        D.line(name+'_fold',[tr(q) for q in P(pp)],'#946b57',1.4*s)

def front_actor():
    before=set(bpy.data.objects)
    T.halo(1035,274,182,190)
    D.draw('front_cape','M 1136 486 Q 1226 520 1221 663 Q 1233 808 1148 944 L 1087 951 L 1112 711 Z','#b47e21',LINE,3.8)
    D.draw('front_hips','M 841 937 L 1133 976 Q 1204 1039 1204 1180 L 748 1180 Q 759 1009 841 937 Z',WHITE,LINE,4)
    D.draw('front_hips_shadow','M 843 969 L 946 1007 L 932 1080 L 785 1113 Q 785 1002 843 969 Z',SHADE,None)
    D.draw('front_torso','M 862 450 Q 929 442 1029 461 L 1188 503 Q 1249 530 1240 624 Q 1225 702 1174 797 L 1143 934 Q 1034 968 844 921 L 809 786 L 774 645 Q 753 563 796 503 Z',WHITE,LINE,4.6)
    D.draw('front_torso_shadow','M 863 460 Q 942 487 1012 497 L 1191 521 Q 1240 544 1242 619 L 1159 605 Q 1112 593 1062 616 L 979 639 L 936 681 L 925 758 L 939 926 L 850 924 L 817 789 L 790 657 Q 766 558 812 504 Z',SHADE,None)
    D.draw('front_high_collar','M 953 406 L 1094 422 Q 1124 453 1183 494 L 1038 464 L 879 448 Z',WHITE,LINE,3.2)
    D.draw('front_collar_underlight','M 886 463 L 1036 478 L 1183 517 L 1198 541 L 1030 502 L 905 485 Z','#f5d38e',None)
    D.line('front_collar_split',[(1031,435),(1040,461),(1025,475)],LINE,3)
    D.line('front_torso_piping_left','M 878 460 Q 959 489 982 554 Q 995 578 979 608 L 961 898',GOLD,7)
    D.line('front_torso_piping_right','M 1187 508 Q 1147 555 1139 603 L 1143 750 L 1107 913',GOLD,6.6)
    T.sun(1058,613,50)
    for p in ['M 946 646 Q 999 675 1034 655','M 1075 659 Q 1118 686 1160 667']:D.line('front_pectoral_fold',p,'#6f6576',1.8)
    D.draw('front_left_sleeve','M 864 455 Q 807 405 756 428 Q 709 441 685 498 L 578 665 Q 537 707 563 801 L 576 851 L 675 845 L 706 775 Q 723 742 716 705 L 782 636 Q 842 598 872 552 Q 900 508 864 455 Z',WHITE,LINE,4.5)
    D.draw('front_left_sleeve_shadow','M 859 451 Q 806 425 769 445 L 730 495 L 703 566 L 646 643 L 610 683 L 589 736 L 592 815 L 578 851 L 562 803 Q 537 710 579 665 L 686 496 Q 708 443 755 429 Q 808 404 859 451 Z',SHADE,None)
    D.draw('front_left_forearm_shadow','M 594 684 Q 653 675 693 715 L 716 722 L 706 773 L 675 845 L 579 850 L 565 806 Z',SHADE,None)
    D.line('front_elbow_gold','M 570 708 Q 609 651 699 702',GOLD,3.4)
    D.line('front_bicep_fold','M 693 666 L 713 705',LINE,1.8)
    D.draw('front_left_cuff','M 576 803 Q 619 773 660 805 L 680 833 L 670 861 Q 621 812 578 853 Z',GOLD,LINE,3.5)
    D.draw('front_left_cuff_inner','M 579 841 Q 616 800 664 839 L 669 863 L 650 875 L 586 870 Z','#827182',LINE,2.2)
    hanging_hand('front_left_hand',622,854,1.16,-12)
    D.draw('front_right_sleeve','M 1175 484 Q 1244 477 1275 537 Q 1294 587 1306 650 L 1373 748 Q 1433 802 1446 888 L 1441 936 L 1365 969 Q 1320 921 1292 855 L 1260 809 Q 1230 771 1211 722 L 1180 644 Z',WHITE,LINE,4.2)
    D.draw('front_right_sleeve_shadow','M 1193 489 Q 1244 483 1277 539 L 1292 588 L 1268 569 L 1240 553 L 1213 551 Z',SHADE,None)
    D.draw('front_right_forearm_shadow','M 1292 812 Q 1339 778 1391 793 Q 1432 829 1446 890 L 1441 936 L 1365 969 Q 1326 919 1292 855 Z',SHADE,None)
    D.line('front_right_elbow_gold','M 1300 809 Q 1335 778 1385 787',GOLD,3.7)
    D.draw('front_right_cuff','M 1355 920 Q 1391 875 1440 903 L 1450 928 L 1444 959 Q 1403 916 1368 965 Z',GOLD,LINE,3.2)
    hanging_hand('front_right_hand',1412,965,1.07,-5)
    D.draw('front_belt','M 844 898 Q 1000 886 1144 928 L 1131 990 Q 1006 958 844 963 Q 821 940 844 898 Z',GOLD,LINE,4.5)
    D.draw('front_belt_shadow','M 843 900 Q 912 888 976 901 L 942 947 L 835 958 L 832 924 Z','#947020',None)
    D.draw('front_buckle',D.ellipse(1044,934,22,26,-10),'#efbf53','#a97625',3)
    face_frontal()
    group=parent_objects('medium_hero_camera_push',set(bpy.data.objects)-before,D.xyz((1045,315),0)[:2])
    T.pose_parent(group,[(600,1045,315,1,0),(608,1045,315,1,0),(615,1045,315,1.04,0),(626,1040,315,1.08,0)])

def build_medium():
    tower_medium();front_actor();T.floating_shards(600,626,count=24)

def soft_glow(name,cx,cy,r,color,alpha=.7,strength=2):
    mesh=bpy.data.meshes.new(name+'_mesh');q=[(cx-r,cy-r),(cx+r,cy-r),(cx+r,cy+r),(cx-r,cy+r)]
    mesh.from_pydata([D.xyz(p,0) for p in q],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new(name='NativeUV')
    for i,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=v
    ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob);ob.location.z=D.layer()
    ma=bpy.data.materials.new(name+'_radial_emission');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*D.rgb(color),1);em.inputs['Strength'].default_value=strength
    tc=nt.nodes.new('ShaderNodeTexCoord');dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,0);nt.links.new(tc.outputs['UV'],dist.inputs[0])
    mp=nt.nodes.new('ShaderNodeMapRange');mp.interpolation_type='SMOOTHERSTEP';mp.clamp=True;mp.inputs['From Min'].default_value=.02;mp.inputs['From Max'].default_value=.5;mp.inputs['To Min'].default_value=alpha;mp.inputs['To Max'].default_value=0;nt.links.new(dist.outputs['Value'],mp.inputs[0]);nt.links.new(mp.outputs[0],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0]);mesh.materials.append(ma)
    return ob

def tower_wide():
    T.gradient('wide_night_sky',[(-200,-200),(2200,-200),(2200,1300),(-200,1300)],['#273d50','#152439'],z=-35)
    rng=random.Random(627)
    for i in range(18):
        x=rng.uniform(400,1800);y=rng.uniform(-200,1050);w=rng.uniform(450,950);h=rng.uniform(20,70)
        D.draw('high_streak_cloud',[(x,y),(x+w*.45,y-h*.8),(x+w,y-h*.2),(x+w*.78,y+h*.35),(x+w*.13,y+h)],rng.choice(['#1b2b3b','#26384a','#2c4052']),None,z=-34+i*.002,alpha=.55)
    before=set(bpy.data.objects)
    facet_grid('low_angle_front',[(-500,-920),(900,-1500),(497,1200),(-1200,1870)],65,120,z=-24)
    facet_grid('low_angle_bright',[(695,-95),(843,-68),(865,1220),(497,1200)],16,65,z=-23.6,bright=True)
    D.draw('tower_corner_spine',[(476,1200),(680,-150),(706,-115),(522,1200)],'#716859',None,z=-23.3)
    D.draw('tower_right_spine',[(839,-100),(858,-100),(880,1200),(859,1200)],'#615b50',None,z=-23.2)
    D.line('tower_roof_rim',[(693,-101),(842,-63),(854,32)],'#aecbd6',3,z=-23)
    D.flush_batches()
    group=parent_objects('wide_camera_wall',set(bpy.data.objects)-before)
    for f,s,x,y in [(627,1,0,0),(637,1,0,0),(657,1.06,0,15),(667,1.06,0,15),(668,1.25,155,-12),(669,1.29,178,-10)]:
        group.location=(x,-y,0);group.scale=(s,s,1);group.keyframe_insert('location',frame=f);group.keyframe_insert('scale',frame=f)
    # The curved distant tower stays small under the feet until the push-in.
    for k in range(10):
        xx=952+k*17;y=757+abs(4.5-k)*8
        D.facade('far_cylinder',[(xx,y),(xx+18,y-3),(xx+44,1200),(xx+22,1200)],2,21,'#426171',-30+k*.002,600+k)
    D.curve('far_cylinder_crown',D.ellipse(1035,781,70,36,-9),'#81d3db',-29.8,width=4,closed=True,strength=1.3)
    D.flush_batches()
    for ob in bpy.context.scene.objects:
        if ob.type in ('CURVE','MESH'):ob.pass_index=1
    D.Z=0

def face_low_angle():
    D.draw('charge_neck','M 960 431 L 950 456 L 986 486 L 1018 459 L 1001 432 Z','#d9aa78',LINE,2.4)
    D.draw('charge_head','M 954 402 Q 953 375 977 369 Q 1006 361 1020 383 Q 1027 400 1015 420 L 1012 447 Q 1001 462 978 453 Q 957 447 952 429 Z','#e2b17d',LINE,3)
    D.draw('charge_face_shadow','M 995 374 Q 1022 376 1022 396 L 1012 418 L 1014 442 L 1004 447 L 992 431 L 990 420 L 1002 412 L 1005 402 Z','#926e57',None)
    D.draw('charge_chin_light','M 959 421 Q 974 417 988 427 L 1011 445 Q 1001 459 980 451 L 963 442 Z','#eabd8a',None)
    D.draw('charge_hair','M 954 405 Q 950 378 976 368 Q 1004 355 1020 375 Q 1027 388 1018 406 L 1011 395 L 1004 399 L 1004 389 L 996 394 L 994 384 L 986 391 L 987 380 L 977 388 L 973 379 L 965 393 L 960 389 Z','#766953',LINE,2.4)
    D.draw('charge_hair_light','M 957 389 Q 963 373 976 369 L 988 368 Q 994 372 981 378 L 970 381 L 967 390 Z','#d8c28c',None)
    for p in ['M 989 369 L 986 380','M 998 371 L 996 384','M 1007 376 L 1003 387','M 1014 381 L 1010 392']:
        D.line('charge_hair_strand',p,'#b4a279',1.2)
    D.draw('charge_ear','M 959 399 Q 948 397 951 411 Q 954 420 960 418 L 966 405 Z','#d0a37e',LINE,1.7)
    D.line('charge_ear_fold','M 958 404 Q 951 407 955 413','#775446',1)
    D.line('charge_brow','M 986 394 Q 997 393 1005 401','#513e34',3)
    D.draw('charge_eye','M 988 401 Q 997 398 1004 405 Q 996 408 988 401 Z','#d7c0a3',LINE,1)
    D.draw('charge_iris',D.ellipse(999,404,2.3,2.1),'#2f2630',None)
    D.line('charge_nose','M 1006 399 L 1007 409 L 1015 413 Q 1007 419 1001 415','#654533',1.6)
    D.line('charge_nose_fold','M 1003 410 L 999 413','#8b6246',1)
    laugh='M 990 416 Q 1000 425 1014 420 L 1013 440 Q 1006 444 999 436 Z'
    closed='M 995 425 Q 1007 426 1010 430 L 1008 431 Q 1000 427 995 427 Z'
    morph('charge_mouth',{627:laugh,647:laugh,651:closed,669:closed},'#4e302f',LINE,1.2,50)
    teeth=morph('charge_laugh_teeth',{627:'M 993 418 Q 1001 425 1012 422 L 1011 426 Q 1003 428 995 422 Z',647:'M 993 418 Q 1001 425 1012 422 L 1011 426 Q 1003 428 995 422 Z'},'#f6dfbb',None,0,36)
    teeth.hide_render=False;teeth.keyframe_insert('hide_render',frame=648);teeth.hide_render=True;teeth.keyframe_insert('hide_render',frame=649)
    for p in ['M 982 407 Q 988 413 994 413','M 982 414 L 989 417','M 992 436 L 1000 442']:D.line('charge_face_fold',p,'#997153',1)

def wide_actor():
    before=set(bpy.data.objects)
    halo_before=set(bpy.data.objects);T.halo(954,407,57,61)
    for ob in set(bpy.data.objects)-halo_before:
        ob.hide_render=False;ob.keyframe_insert('hide_render',frame=651);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=652)
    D.draw('charge_cape','M 941 496 Q 888 553 875 714 L 882 760 Q 919 747 955 708 L 987 583 Z','#bc8729',LINE,3)
    D.draw('charge_cape_shadow','M 937 514 Q 900 579 892 692 L 887 751 L 876 758 L 874 714 Q 885 580 937 514 Z','#775822',None)
    D.draw('charge_far_leg','M 1001 588 Q 1066 622 1096 667 Q 1134 697 1125 743 Q 1114 791 1074 864 L 1035 857 L 1051 793 L 1052 746 Q 1022 711 989 680 L 965 618 Z',WHITE,LINE,3)
    D.draw('charge_far_leg_shadow','M 1093 675 Q 1132 708 1125 743 Q 1113 795 1074 864 L 1049 857 L 1082 784 Q 1098 745 1087 720 L 1041 678 Z',SHADE,None)
    D.draw('charge_near_leg','M 962 568 Q 992 561 1029 592 Q 1075 626 1084 666 Q 1092 691 1072 733 L 1024 842 L 976 827 Q 987 767 1009 718 L 1021 684 Q 971 667 945 629 Q 922 595 962 568 Z',WHITE,LINE,3.5)
    D.draw('charge_near_leg_shadow','M 982 575 Q 1018 586 1044 615 Q 1081 646 1084 672 Q 1086 699 1066 740 L 1024 841 L 1002 834 L 1040 733 Q 1059 687 1042 650 L 1003 610 Z',SHADE,None)
    D.line('charge_leg_gold','M 947 589 L 1011 638 Q 1044 659 1028 700 L 1012 735',GOLD,3.5)
    D.line('charge_knee_fold','M 1067 673 Q 1070 697 1080 699',LINE,1.2)
    for p in ['M 997 725 Q 1022 727 1058 747','M 1055 763 L 1098 789']:D.line('charge_boot_trim',p,GOLD,10)
    D.draw('charge_far_boot','M 1035 856 L 1073 865 L 1060 888 Q 1071 899 1057 908 L 1030 920 L 1006 901 L 1003 887 Z',WHITE,LINE,2.7)
    D.draw('charge_far_boot_shadow','M 1035 867 L 1058 871 L 1045 891 L 1060 899 L 1032 911 L 1013 894 Z',SHADE,None)
    D.draw('charge_near_boot','M 977 816 L 1026 842 L 1020 861 Q 1036 873 1033 883 L 1015 895 Q 995 899 982 882 L 953 840 Q 948 831 960 820 Z',WHITE,LINE,2.9)
    D.draw('charge_near_boot_shadow','M 963 831 L 980 843 Q 995 867 1013 867 L 1027 880 L 1014 887 L 999 887 L 981 870 Z',SHADE,None)
    D.line('charge_boot_sole','M 955 835 L 979 879 Q 997 902 1018 890 L 1031 881','#8b8192',2)
    D.draw('charge_far_sleeve','M 1026 501 Q 1050 522 1054 574 L 1084 634 L 1066 647 L 1032 607 L 1007 543 Z',WHITE,LINE,2.5)
    D.draw('charge_far_cuff',[(1075,630),(1087,640),(1078,656),(1065,647)],GOLD,LINE,1.5)
    D.draw('charge_far_hand','M 1085 643 Q 1096 644 1103 653 L 1119 661 Q 1134 672 1133 685 L 1126 696 L 1118 691 L 1110 688 L 1106 681 L 1099 679 L 1094 672 L 1084 663 L 1078 651 Z',SKIN,LINE,2.3)
    for p in ['M 1103 658 Q 1107 664 1103 673','M 1113 665 Q 1119 674 1111 680','M 1123 672 Q 1128 681 1120 688']:D.line('charge_far_finger_fold',p,'#795540',1.6)
    torso='M 917 439 Q 941 426 975 445 Q 1002 448 1024 465 Q 1065 486 1057 540 L 1044 594 Q 1005 567 946 563 L 927 529 Q 902 484 917 439 Z'
    torso_front='M 912 443 Q 940 423 974 445 Q 1007 449 1037 472 Q 1066 495 1059 538 L 1034 594 Q 1003 568 946 563 L 922 527 Q 904 480 912 443 Z'
    morph('charge_torso',{627:torso,657:torso,664:torso_front,667:torso_front,668:torso_front,669:torso_front},WHITE,LINE,3.2)
    D.draw('charge_torso_shadow','M 985 452 L 1024 464 Q 1062 486 1057 541 L 1044 594 L 1018 574 L 1019 533 L 1007 490 Z',SHADE,None)
    D.line('charge_chest_gold','M 929 455 Q 941 490 944 526 L 948 558',GOLD,4)
    D.line('charge_far_gold','M 1021 468 L 1018 550 L 1017 579','#927029',3.1)
    T.sun(1040,487,12)
    D.draw('charge_belt','M 946 551 Q 992 535 1039 571 L 1044 597 Q 993 560 940 582 Z',GOLD,LINE,2.9)
    D.draw('charge_belt_shadow','M 985 545 Q 1012 547 1039 571 L 1044 597 Q 1017 577 993 568 Z','#876320',None)
    # A small number of explicit semantic elbow/wrist poses describes the throw.
    down='M 913 408 Q 942 399 958 421 L 968 450 L 941 468 L 923 464 Q 915 484 939 491 L 929 503 Q 892 499 876 480 Q 863 461 877 436 Z'
    raised='M 919 444 Q 899 421 883 389 Q 863 360 878 341 Q 895 324 921 315 L 938 331 Q 916 352 916 363 Q 935 393 951 424 L 947 444 Z'
    cocked='M 919 443 Q 890 428 868 439 L 829 457 Q 814 466 826 484 Q 838 498 868 489 L 902 485 L 934 471 Z'
    extended='M 919 425 Q 936 408 956 420 Q 989 445 1017 442 L 1094 426 L 1100 450 L 1022 476 Q 966 486 934 468 Q 909 451 919 425 Z'
    strike='M 919 443 Q 890 428 868 439 L 829 457 Q 814 466 826 484 Q 839 495 864 489 L 917 528 L 940 507 L 891 467 L 934 471 Z'
    poses={627:down,629:down,635:raised,657:raised,660:raised,664:cocked,667:cocked,668:strike,669:extended}
    morph('charge_active_sleeve',poses,WHITE,LINE,3.2,150)
    shade={627:'M 916 412 Q 938 407 952 427 L 959 449 L 937 465 L 927 460 Q 916 474 920 484 L 901 486 L 882 477 Q 869 461 878 444 Z',635:'M 902 333 L 920 315 L 938 331 Q 916 352 916 363 L 950 423 L 934 435 Q 911 411 897 382 Q 885 355 902 333 Z',660:'M 902 333 L 920 315 L 938 331 Q 916 352 916 363 L 950 423 L 934 435 Q 911 411 897 382 Q 885 355 902 333 Z',664:'M 835 476 Q 864 481 891 463 L 914 450 L 932 469 L 900 484 L 866 490 Q 847 498 835 488 Z',667:'M 835 476 Q 864 481 891 463 L 914 450 L 932 469 L 900 484 L 866 490 Q 847 498 835 488 Z',668:'M 920 447 Q 951 459 983 459 L 1022 454 L 1097 435 L 1100 450 L 1023 477 Q 967 487 935 468 Z',669:'M 920 447 Q 951 459 983 459 L 1022 454 L 1097 435 L 1100 450 L 1023 477 Q 967 487 935 468 Z'}
    shade[629]=shade[627];shade[657]=shade[635]
    shade[668]='M 834 477 Q 854 482 870 476 L 936 512 L 918 529 L 864 489 Q 839 497 834 488 Z'
    morph('charge_active_shadow',shade,SHADE,None,0,100)
    cuff={627:'M 932 459 Q 946 453 957 467 L 951 492 Q 938 492 928 479 Z',629:'M 932 459 Q 946 453 957 467 L 951 492 Q 938 492 928 479 Z',635:'M 918 316 L 929 305 L 945 321 L 936 333 Z',660:'M 918 316 L 929 305 L 945 321 L 936 333 Z',664:'M 883 470 L 905 464 L 910 479 L 885 485 Z',667:'M 883 470 L 905 464 L 910 479 L 885 485 Z',668:'M 1091 427 L 1103 424 L 1110 448 L 1097 453 Z',669:'M 1091 427 L 1103 424 L 1110 448 L 1097 453 Z'}
    cuff[668]='M 920 511 L 932 501 L 946 512 L 930 530 Z'
    morph('charge_active_cuff',cuff,GOLD,LINE,2.1,70)
    hand0='M 951 466 Q 967 470 974 484 L 988 498 L 984 508 L 990 516 L 984 524 L 977 526 L 974 531 L 967 530 L 968 521 L 962 524 L 959 518 L 964 507 L 957 501 L 950 488 L 941 484 Z'
    handup='M 929 307 L 933 297 L 948 277 L 957 272 Q 963 270 964 275 L 961 280 L 952 288 L 944 303 L 952 311 L 949 316 L 941 311 L 936 320 Z'
    handcock='M 901 466 Q 921 463 925 470 L 917 477 L 910 482 L 904 479 L 891 483 L 889 474 Z'
    handend='M 1103 425 L 1119 424 L 1132 421 L 1141 424 L 1156 424 L 1163 428 L 1181 430 Q 1188 434 1185 440 L 1176 439 L 1159 433 L 1142 434 L 1137 439 L 1155 445 Q 1160 448 1156 451 L 1146 447 L 1134 444 L 1113 447 Z'
    handstrike='M 934 509 Q 945 511 954 522 L 970 528 L 980 538 L 977 543 L 961 535 L 953 534 L 954 543 L 966 551 L 961 555 L 950 550 L 941 539 L 930 529 Z'
    morph('charge_active_hand',{627:hand0,629:hand0,635:handup,660:handup,664:handcock,667:handcock,668:handstrike,669:handend},SKIN,LINE,2.6,120)
    face_low_angle()
    # The charging light first appears at652; the straight ray grows653..657.
    lightposes={652:[(959,276),(960,275)],653:[(959,276),(977,256)],654:[(959,276),(1006,225)],657:[(959,276),(1073,143)],660:[(959,276),(1073,143)],664:[(900,475),(917,476)],667:[(900,475),(917,476)]}
    for w,col,alpha,strength in [(8,'#fff0bf',.25,2),(5.2,'#fff3ce',1,7)]:
        ob=morph('charge_light_ray',lightposes,None,col,w,36,False);ob.data.materials.clear();ob.data.materials.append(D.mat(col,alpha,strength))
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=651);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=652);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=668)
    aura=soft_glow('hand_charge_aura',946,303,90,'#fff0bf',.38,2)
    for f,x,y in [(652,0,0),(660,0,0),(664,-46,-172),(667,-46,-172)]:
        aura.location.x=x;aura.location.y=y;aura.keyframe_insert('location',frame=f)
    aura.hide_render=True;aura.keyframe_insert('hide_render',frame=651);aura.hide_render=False;aura.keyframe_insert('hide_render',frame=652);aura.hide_render=True;aura.keyframe_insert('hide_render',frame=668)
    # Bright single-frame discharge uses native emission curves and compositor glow.
    for w,col,alpha,strength in [(75,'#fff7de',.35,2),(55,'#ffffff',1,8)]:
        ob=D.curve('single_frame_discharge',[(945,530),(1600,915)],col,D.layer(),width=w,alpha=alpha,strength=strength)
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=667);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=668);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=669)
    glow=soft_glow('discharge_broad_glow',945,530,270,'#ffffff',.30,1.5)
    glow.hide_render=True;glow.keyframe_insert('hide_render',frame=667);glow.hide_render=False;glow.keyframe_insert('hide_render',frame=668);glow.hide_render=True;glow.keyframe_insert('hide_render',frame=669)
    group=parent_objects('wide_hero_camera_push',set(bpy.data.objects)-before,D.xyz((985,415),0)[:2])
    T.pose_parent(group,[(627,985,415,1,0),(637,985,415,1,0),(647,1000,475,1.27,0),(657,1040,530,1.5,0),(667,1072,548,1.5,0),(668,1180,465,1.48,0),(669,1390,245,1.50,0)])

def build_wide():
    tower_wide();wide_actor()
    flash=D.draw('discharge_screen_bounce',[(-100,-100),(2020,-100),(2020,1180),(-100,1180)],'#eef3f8',None,alpha=.17)
    flash.hide_render=True;flash.keyframe_insert('hide_render',frame=667);flash.hide_render=False;flash.keyframe_insert('hide_render',frame=668);flash.hide_render=True;flash.keyframe_insert('hide_render',frame=669)

def rear_hero():
    before=set(bpy.data.objects)
    D.draw('rear_far_leg','M 424 725 Q 497 708 539 756 Q 560 783 556 830 L 565 896 Q 553 917 512 911 L 504 859 L 495 814 L 443 811 Z',WHITE,LINE,4)
    D.draw('rear_far_leg_shade','M 508 748 Q 551 771 554 805 L 557 857 L 538 887 L 513 887 L 504 846 L 493 806 Z',SHADE,None)
    D.line('rear_far_boot_trim','M 502 824 Q 528 833 558 817',GOLD,9)
    D.draw('rear_near_leg','M 348 740 L 438 723 Q 486 753 482 788 L 467 834 L 474 900 L 435 916 L 419 871 L 403 815 Q 369 820 350 787 Z',WHITE,LINE,4)
    D.draw('rear_near_leg_shade','M 377 760 Q 403 799 442 795 L 452 817 L 457 880 L 437 904 L 421 868 L 402 815 Q 372 822 356 791 Z',SHADE,None)
    D.line('rear_near_boot_trim','M 411 830 Q 433 842 469 827',GOLD,9)
    D.draw('rear_far_boot','M 511 890 Q 536 902 562 890 L 565 910 Q 539 921 510 914 L 504 907 Z',WHITE,LINE,3.2)
    D.draw('rear_near_boot','M 435 895 Q 451 888 469 901 L 479 925 Q 469 944 431 941 L 415 930 L 417 914 Z',WHITE,LINE,3.2)
    D.draw('rear_near_boot_shade','M 437 922 Q 457 913 473 925 L 471 937 L 433 937 L 421 930 Z',SHADE,None)
    D.line('rear_near_sole','M 416 927 Q 432 944 473 935','#776c84',2.3)
    D.draw('rear_torso','M 277 519 Q 330 503 376 526 Q 423 539 446 574 L 452 648 Q 468 688 458 718 Q 407 763 338 743 L 310 700 L 271 626 Z',WHITE,LINE,4)
    D.draw('rear_torso_shade','M 276 566 Q 323 578 349 613 L 374 671 Q 402 703 438 719 L 409 744 L 340 741 L 310 698 L 276 639 Z',SHADE,None)
    D.line('rear_shoulder_seam','M 276 609 Q 345 651 420 624',LINE,2.8)
    D.line('rear_back_fold','M 323 650 Q 334 687 363 704',LINE,1.4)
    D.line('rear_side_fold','M 331 685 Q 339 713 365 722','#82758f',1.3)
    D.draw('rear_left_arm','M 278 523 Q 238 514 222 545 Q 199 572 203 614 Q 202 643 230 655 L 262 644 L 285 582 Z',WHITE,LINE,3.8)
    D.draw('rear_left_arm_shade','M 224 552 Q 206 576 207 613 Q 208 641 229 650 L 249 643 L 257 609 Z',SHADE,None)
    D.draw('rear_cape','M 258 522 Q 281 527 308 568 L 290 590 L 311 840 Q 283 853 259 849 Q 233 838 232 808 L 234 601 Q 218 550 258 522 Z','#bd8f2b',LINE,4)
    D.draw('rear_cape_shadow','M 239 587 L 271 618 L 299 838 L 281 851 Q 238 843 235 811 Z','#71521c',None)
    D.draw('rear_cape_tip','M 286 816 L 301 840 L 273 848 Z','#e8bb5a',None)
    D.line('rear_cape_fold','M 267 609 Q 261 714 286 827','#554118',2.1)
    D.draw('rear_cape_fastener','M 257 521 Q 283 527 309 567 L 290 592 Q 256 580 235 563 Z','#d5aa48',LINE,2.6)
    D.draw('rear_belt','M 337 733 Q 407 762 458 713 L 473 735 Q 414 789 341 757 Z',GOLD,LINE,3.5)
    D.draw('rear_belt_shadow','M 341 753 Q 410 775 468 729 L 473 735 Q 413 789 341 759 Z','#7e5818',None)
    # Elbow lowers after the discharge. The upper arm keeps its shoulder join.
    aimed='M 413 554 Q 448 524 474 523 L 490 516 L 513 521 Q 524 529 517 552 L 501 585 Q 490 625 458 649 Q 435 661 410 642 Q 391 618 403 589 Z'
    lowered='M 412 552 Q 438 535 458 549 Q 487 566 476 596 L 459 620 Q 450 646 428 653 Q 406 650 400 629 Q 388 603 405 578 Z'
    morph('rear_aim_sleeve',{670:aimed,673:aimed,678:lowered},WHITE,LINE,3.8)
    morph('rear_aim_sleeve_shade',{670:'M 440 548 Q 465 526 488 524 L 505 537 L 487 565 L 479 588 Q 460 621 446 629 L 422 624 Q 414 609 419 592 Z',673:'M 440 548 Q 465 526 488 524 L 505 537 L 487 565 L 479 588 Q 460 621 446 629 L 422 624 Q 414 609 419 592 Z',678:'M 446 544 Q 473 552 477 577 Q 475 593 459 607 L 438 633 L 416 628 Q 401 605 414 578 Z'},SHADE,None,0)
    D.line('rear_sleeve_gold','M 455 615 L 451 667',GOLD,5)
    morph('rear_aim_cuff',{670:'M 489 519 L 510 512 L 526 519 L 519 531 L 498 530 Z',673:'M 489 519 L 510 512 L 526 519 L 519 531 L 498 530 Z',678:'M 452 555 L 470 561 L 477 572 L 467 579 L 449 570 Z'},GOLD,LINE,2)
    morph('rear_pointing_fingers',{670:'M 502 516 L 511 507 L 531 504 L 535 508 L 523 516 L 520 522 Z',673:'M 502 516 L 511 507 L 531 504 L 535 508 L 523 516 L 520 522 Z',678:'M 454 556 L 463 547 L 473 549 L 480 560 L 470 566 Z'},SKIN,LINE,2.1)
    D.draw('rear_neck','M 300 488 L 298 520 Q 332 542 366 522 L 361 485 Z','#d5b19a',LINE,2.8)
    D.draw('rear_head','M 284 456 Q 277 418 315 407 Q 355 398 378 425 L 380 474 L 367 515 Q 347 531 311 514 L 293 492 Z','#b8b5a7',LINE,4)
    D.draw('rear_hair_dark','M 286 454 Q 282 423 313 412 L 334 408 L 347 419 Q 322 432 320 459 L 310 481 L 309 511 L 294 492 Z','#35343a',None)
    D.draw('rear_hair_light','M 294 440 Q 303 410 332 408 Q 366 405 377 431 L 378 458 L 365 481 L 348 490 L 318 484 L 320 460 Q 322 434 347 419 Z','#d1d0c2',None)
    D.line('rear_head_rim','M 293 437 Q 304 407 338 409 Q 366 409 375 430','#f0e8d2',3)
    D.draw('rear_ear','M 363 472 Q 369 467 371 474 L 368 490 L 362 496 L 360 485 Z','#a08478',LINE,1.7)
    D.draw('rear_collar','M 294 517 Q 329 505 366 521 L 377 545 Q 334 535 291 548 L 282 538 Z',WHITE,LINE,3)
    D.line('rear_collar_edge','M 290 534 Q 328 522 374 540','#8d8794',2)
    group=parent_objects('rear_hero_followthrough',set(bpy.data.objects)-before,D.xyz((337,470),0)[:2])
    T.pose_parent(group,[(670,337,470,1,0),(673,320,455,1.05,0),(678,170,430,1.18,0)])

def smoke_native():
    # Procedural UV field on a native mesh; no raster image or external texture.
    cx,cy=975,534;rx,ry=245,205
    mesh=bpy.data.meshes.new('beam_smoke_native_mesh');q=[(cx-rx,cy-ry),(cx+rx,cy-ry),(cx+rx,cy+ry),(cx-rx,cy+ry)]
    mesh.from_pydata([D.xyz(p,D.layer()) for p in q],[],[(0,1,2,3)]);mesh.update()
    uv=mesh.uv_layers.new(name='NativeUV')
    for i,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=v
    ob=bpy.data.objects.new('native_billowing_smoke',mesh);bpy.context.scene.collection.objects.link(ob)
    ma=bpy.data.materials.new('native_smoke_noise');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');mix=nt.nodes.new('ShaderNodeMixShader');trans=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission')
    tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=4.8;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.65;nt.links.new(tc.outputs['UV'],noise.inputs['Vector'])
    noise.inputs['W'].default_value=0;noise.inputs['W'].keyframe_insert('default_value',frame=674);noise.inputs['W'].default_value=.65;noise.inputs['W'].keyframe_insert('default_value',frame=678)
    dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,0);nt.links.new(tc.outputs['UV'],dist.inputs[0])
    multiply=nt.nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY';multiply.inputs[1].default_value=2.0;nt.links.new(dist.outputs['Value'],multiply.inputs[0])
    sub=nt.nodes.new('ShaderNodeMath');sub.operation='SUBTRACT';nt.links.new(noise.outputs['Fac'],sub.inputs[0]);nt.links.new(multiply.outputs[0],sub.inputs[1])
    alpha=nt.nodes.new('ShaderNodeMapRange');alpha.clamp=True;alpha.inputs['From Min'].default_value=-.14;alpha.inputs['From Max'].default_value=.20;alpha.inputs['To Min'].default_value=0;alpha.inputs['To Max'].default_value=.88;nt.links.new(sub.outputs[0],alpha.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[0].color=(*D.rgb('#676f84'),1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(*D.rgb('#f5e8cd'),1);ramp.color_ramp.elements.new(.52).color=(*D.rgb('#b9bbc0'),1);nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],em.inputs[0])
    nt.links.new(alpha.outputs[0],mix.inputs[0]);nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0]);mesh.materials.append(ma)
    ob.hide_render=True;ob.keyframe_insert('hide_render',frame=673);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=674)
    return ob

def build_rear(scene):
    global G,GEOMETRY_SOURCE
    GEOMETRY_SOURCE=HERE.parent.parent/'opening_plaza_r01'/'geometry.py'
    sp=importlib.util.spec_from_file_location('frozen_shared_plaza',GEOMETRY_SOURCE);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
    # Shot-local visibility excludes entire decorative assemblies whose shared
    # world spacing would intersect this close view. The imported module exists
    # only inside this scene build; no frozen source or other shot is mutated.
    G.camera_pose(scene.camera);anchor_cr=G.ground_at(scene.camera,976,669)
    def omit_near(fn,radius):
        def decorated(g,x,y,*aa,**kw):
            if math.hypot(x-anchor_cr.x,y-anchor_cr.y)>=radius:return fn(g,x,y,*aa,**kw)
        return decorated
    fountain_native=G.fountain
    G.statue=omit_near(G.statue,8.0);G.tree=omit_near(G.tree,8.0);G.fountain=omit_near(G.fountain,12.0)
    env=G.build_environment(scene.camera,crater=True);env['before'].hide_render=True;env['after'].hide_render=False
    cr=env['crater_center']
    # Warm bounced light on stone surfaces grows together with the fissures.
    stone=env['after'].data.materials[0];nt=stone.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');original=em.inputs['Color'].links[0].from_socket
    warm=nt.nodes.new('ShaderNodeMixRGB');warm.blend_type='ADD';warm.inputs[2].default_value=(*D.rgb('#b08a54'),1);nt.links.new(original,warm.inputs[1]);nt.links.new(warm.outputs[0],em.inputs['Color'])
    for f,v in [(670,0),(671,0),(673,.70),(678,.42)]:warm.inputs[0].default_value=v;warm.inputs[0].keyframe_insert('default_value',frame=f)
    G.camera_pose(scene.camera,18.5,cr)
    q=scene.camera.rotation_euler.to_quaternion();target=cr-q@Vector((20*18.5/1920,10*18.5/1920,0));G.camera_pose(scene.camera,18.5,target)
    # Native emissive floor under the slab holes, ramped at the hit.
    floor=G.Geometry('BEAM_LIT_CRATER_FISSURES');floor.disk((cr.x,cr.y,-1.40),5.02,'#fbe4a0');ob=floor.flush(0)
    ma=ob.data.materials[0];em=next(n for n in ma.node_tree.nodes if n.type=='EMISSION')
    for f,strength in [(670,0),(671,0),(672,.6),(673,1.0),(674,1.1),(678,1.0)]:em.inputs['Strength'].default_value=strength;em.inputs['Strength'].keyframe_insert('default_value',frame=f)
    ob.hide_render=True;ob.keyframe_insert('hide_render',frame=671);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=672)
    # Overlay in a plane facing the actual shared world camera. Geometry remains
    # editable in Blender; its relationship to the plaza camera is explicit.
    start=set(bpy.data.objects);D.Z=0
    D.draw('distant_prone_head',D.ellipse(975,511,43,30),'#344459','#243347',2)
    D.draw('distant_prone_face',D.ellipse(975,508,29,20),'#8193a7',None)
    D.draw('distant_prone_sleeve','M 942 529 L 922 535 L 924 546 L 963 541 L 965 532 Z','#b9c6d4',None)
    rear_hero()
    for w,col,alpha,strength in [(22,'#f4e2ae',.15,2),(7,'#fff5df',1,5)]:
        beam=D.curve('rear_flying_ray',[(926,540),(961,535)],col,D.layer(),width=w,alpha=alpha,strength=strength)
        beam.hide_render=False;beam.keyframe_insert('hide_render',frame=670);beam.hide_render=True;beam.keyframe_insert('hide_render',frame=671)
    ob=soft_glow('crater_hit_bloom',977,529,270,'#fff6e8',.22,1.4)
    ob.hide_render=True;ob.keyframe_insert('hide_render',frame=671);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=672);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=674)
    star=[]
    for i in range(16):
        a=math.pi*i/8;r=(290 if i%4==0 else 150) if i%2==0 else 6;star.append((977+math.cos(a)*r,529+math.sin(a)*r*.75))
    ob=D.draw('crater_hit_star',star,'#fff8e4',None);ob.data.materials.clear();ob.data.materials.append(D.mat('#fff8e4',1,4.5));ob.hide_render=True;ob.keyframe_insert('hide_render',frame=671);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=672);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=674)
    smoke_native()
    overlay=parent_objects('native_camera_facing_actor_fx',set(bpy.data.objects)-start)
    q=scene.camera.rotation_euler.to_quaternion();overlay.location=scene.camera.location+q@Vector((0,0,-10));overlay.rotation_euler=scene.camera.rotation_euler;sc=scene.camera.data.ortho_scale/1920;overlay.scale=(sc,sc,sc)
    return env

def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args)
    if shot==29:build_medium();first,last=600,626
    elif shot==30:build_wide();first,last=627,669
    else:build_rear(scene);first,last=670,678
    D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round(2*args.width/1920));node.size_y=node.size_x
        elif node.type=='GLARE':node.size=8;node.threshold=1.2
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=first;scene.frame_end=last
    return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);fs=D.parse_frames(args.frames)
    if any(not 600<=f<=678 for f in fs):raise ValueError('Beam route covers600..678')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b in [(29,600,626),(30,627,669),(31,670,678)]:
        frames=[f for f in fs if a<=f<=b]
        if not frames:continue
        start=time.monotonic();scene=build(args,shot);build_seconds=time.monotonic()-start
        for f in frames:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':f,'output':scene.render.filepath,'shot':shot,'render_seconds':time.monotonic()-start,'build_seconds':build_seconds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(frames[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    deps=[SOURCE,T.SOURCE,N.SOURCE,HERE.parent.parent/'opening_plaza_r01'/'geometry.py',HERE.parent.parent/'opening_impacts_r01'/'build_impacts.py']
    receipt={'schema':'gravity-opening-beam/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'entry_sha256':hashlib.sha256(HERE.read_bytes()).hexdigest(),'dependencies':{str(p.relative_to(HERE.parent.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'BEAM_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('BEAM_COMPLETE '+json.dumps({'frames':fs,'out':str(args.out)}))

if __name__=='__main__':main()
