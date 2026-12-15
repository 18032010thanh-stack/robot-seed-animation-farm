#!/usr/bin/env python3
"""Native authored wave, camera reflection, airborne pair and release F429..510.

All visible contours, glass, hardware and optical effects are Blender geometry
and native compositor nodes. No image/font/media files are read.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import sys
import time
import bpy

HERE=Path(__file__).resolve()
SOURCE=HERE.parent.parent/'opening_necklift_r01'/'entry.py'
spec=importlib.util.spec_from_file_location('frozen_necklift_semantics',SOURCE)
N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
D=N.D
LINE='#211b2d';WHITE='#f2f0ed';SHADE='#b7b0cf';SKIN='#e8be9c';GOLD='#e2ad3b'

def P(p):return D.path(p) if isinstance(p,str) else p
def moved(p,dx=0,dy=0,sx=1,sy=None,c=(0,0)):
    sy=sx if sy is None else sy
    return [(c[0]+(x-c[0])*sx+dx,c[1]+(y-c[1])*sy+dy) for x,y in P(p)]
def morph(name,poses,color,stroke=LINE,width=3,n=100,closed=True):
    return N.morph(name,poses,color,stroke,width,n,closed)
def parent_objects(name,objects,pivot=(0,0)):
    # Preserve existing semantic sub-rigs. Reparenting their children a second
    # time would silently discard the receiver's head-centered transform.
    return N.group_objects(name,[o for o in objects if o.parent not in objects],pivot)
def pose_parent(group,poses):
    for f,x,y,s,a in poses:
        group.location=D.xyz((x,y),0);group.scale=(s,s,1);group.rotation_euler.z=math.radians(a)
        for prop in ['location','scale','rotation_euler']:group.keyframe_insert(prop,frame=f)

def gradient(name,q,colors,axis='Y',low=-540,high=540,z=-30):
    ob=D.draw(name,q,colors[0],None,z=z)
    mat=bpy.data.materials.new(name+'_native_gradient');mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission')
    geo=nt.nodes.new('ShaderNodeNewGeometry');sep=nt.nodes.new('ShaderNodeSeparateXYZ');mp=nt.nodes.new('ShaderNodeMapRange');r=nt.nodes.new('ShaderNodeValToRGB')
    mp.inputs['From Min'].default_value=low;mp.inputs['From Max'].default_value=high
    for i,col in enumerate(colors):
        e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(i/(len(colors)-1))
        e.position=i/(len(colors)-1);e.color=(*D.rgb(col),1)
    nt.links.new(geo.outputs['Position'],sep.inputs[0]);nt.links.new(sep.outputs[axis],mp.inputs[0]);nt.links.new(mp.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
    ob.data.materials.clear();ob.data.materials.append(mat)
    return ob

def halo(cx,cy,rx,ry,z=None):
    z=D.layer() if z is None else z
    for w,col,alpha,strength in [(30,'#efbe48',.035,1),(16,'#efc454',.07,1),(6,'#e8bb45',.34,1),(2.8,'#ffe9a0',1,2)]:
        D.curve('native_golden_halo',D.ellipse(cx,cy,rx,ry,-8),col,z,width=w,closed=True,alpha=alpha,strength=strength);z+=.018

def sun(cx,cy,r=24):
    pts=[]
    for i in range(16):
        a=math.pi*i/8;rr=r if i%2==0 else r*.28
        pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr*1.35))
    D.draw('sun_emblem',pts,'#e3ba50','#695426',2.1)

def wave_wall():
    before=set(bpy.data.objects)
    gradient('glass_tower_underlight',[(-250,-400),(2200,-400),(2200,1500),(-250,1500)],['#63514b','#444454','#626970'],z=-30)
    # Different glass planes, structural mullions, and fractured upper panels.
    panes=[([(-200,60),(513,163),(510,1240),(-200,1115)],'#252733'), ([(553,-190),(1190,-80),(1200,1200),(556,1240)],'#6a6c71'), ([(1248,-150),(1960,25),(1960,1300),(1290,1200)],'#545964')]
    for q,c in panes:D.draw('large_glass_plane',q,c,'#25232f',3,z=-28)
    for xx in [-160,515,1210,1835]:
        D.draw('glass_vertical_mullion',[(xx,-200),(xx+38,-210),(xx+80,1350),(xx+30,1350)],'#31323c','#191b24',3,z=-27)
        D.line('mullion_reflection',[(xx+34,-130),(xx+65,1250)],'#77797b',2,z=-26.8)
    for y in [-60,590,1230]:
        D.draw('glass_crossbeam',[(-300,y),(2200,y+260),(2200,y+295),(-300,y+35)],'#35323a','#1c1c27',3,z=-26.7)
        D.line('beam_under_edge',[(-300,y+34),(2200,y+293)],'#70656b',2,z=-26.5)
    # An incandescent structural rib makes the diagonal warm reflection.
    for w,a,c in [(110,.11,'#e5ae72'),(63,.17,'#ebbd7f'),(24,.50,'#c89b5a')]:
        D.line('warm_tower_rib',[(844,1300),(1415,-400)],c,w,z=-26.2,alpha=a)
    rng=random.Random(442903)
    for i in range(27):
        x=rng.uniform(450,2050);y=rng.uniform(-370,560);w=rng.uniform(70,275);h=rng.uniform(90,330)
        q=[(x,y),(x+w*.7,y-20),(x+w,y+h*.50),(x+w*.64,y+h*.53),(x+w*.82,y+h),(x+w*.18,y+h*.77),(x-w*.18,y+h*.28)]
        D.draw('fractured_attached_glass',q,rng.choice(['#626971','#656b70','#505962','#71716d']),'#30343d',1.7,z=-25.9+i*.005)
        D.line('fracture_edge_glint',[q[0],q[1],q[2]],'#8c8c87',1,z=-25.75+i*.005)
    bg=set(bpy.data.objects)-before
    for ob in bg:ob.pass_index=1
    group=parent_objects('native_tracking_wall',bg)
    for f,y,a in [(429,-130,-.025),(450,0,0),(454,-90,.012),(467,-470,-.025)]:
        group.location=(0,-y,0);group.rotation_euler.z=a;group.keyframe_insert('location',frame=f);group.keyframe_insert('rotation_euler',frame=f)
    D.Z=0

def floating_shards(first,last,region=(-100,-100,2050,1200),count=36,small=False):
    rng=random.Random(132+first)
    for i in range(count):
        x=rng.uniform(region[0],region[2]);y=rng.uniform(region[1],region[3]);r=rng.uniform(3,8) if small else rng.uniform(5,18)
        q=[(x-r,y-r*.6),(x+r*.8,y-r*.3),(x+r*.45,y+r),(x-r*.4,y+r*.2)]
        q1=[(xx-110,yy+270) for xx,yy in q]
        ob=morph('floating_glass_chip',{first:q,last:q1},rng.choice(['#b8cbd2','#91aab7','#d7e0dc']),None,0,12)
        ob.data.materials.clear();ob.data.materials.append(D.mat('#d8e3e8',.36))
        ob.pass_index=2
        if i%3==0:
            ob=morph('glass_motion_glint',{first:[(x-r*2,y+r),(x+r*2,y-r)],last:[(x-r*2-110,y+r+270),(x+r*2-110,y-r+270)]},None,'#e6e9df',max(1.2,r*.12),20,False);ob.pass_index=2
            ob.data.materials.clear();ob.data.materials.append(D.mat('#e6e9df',.55))

def recolor_receiver(objects):
    remap={'#f1e9da':'#eeeef9','#eee7da':'#e6e6f2','#ece9e1':'#ececf5','#e7e4df':'#e7e8f4','#e9e5df':'#efeff8','#969182':'#777f93','#858073':'#6c7588','#6e6b66':'#656e83'}
    for ob in objects:
        if ob.name.startswith(('receiver_shadow','receiver_far_eye','receiver_near_eye','receiver_eye_glint','receiver_near_brow','receiver_far_brow','receiver_smile','receiver_head_warm')):ob.hide_render=True
        if getattr(ob.data,'materials',None):
            for i,ma in enumerate(ob.data.materials):
                for src,dest in remap.items():
                    if src in ma.name:ob.data.materials[i]=D.mat(dest)

def receiver_native(name,poses,eyes='closed'):
    before=set(bpy.data.objects);D.protagonist(False);objs=set(bpy.data.objects)-before;recolor_receiver(objs)
    # Front-facing facial drawing is independent of the body library's profile.
    for p in ['M 943 518 Q 953 516 961 519','M 977 519 Q 987 520 996 523']:
        D.line('receiver_front_brow',p,LINE,2.5)
    if eyes=='closed':
        for p in ['M 943 534 Q 952 542 962 535','M 977 536 Q 987 543 995 538']:D.line('receiver_closed_eye',p,LINE,2.3)
    else:
        D.draw('receiver_lidded_eye',[(944,530),(961,534),(956,542),(949,542)],LINE,None)
        D.draw('receiver_lidded_eye',[(979,534),(995,539),(991,546),(984,546)],LINE,None)
    D.line('receiver_neutral_mouth',[(962,552),(972,554)],LINE,2.0)
    objs=set(bpy.data.objects)-before
    group=parent_objects(name,objs,D.xyz((966,536),0)[:2]);pose_parent(group,poses);return group

def wave_face():
    # Face construction is authored as named anatomy, with independent facial
    # turning and mouth poses, rather than scaling a face bitmap.
    front='M 986 245 Q 1002 217 1046 218 Q 1092 220 1102 257 L 1102 321 Q 1096 361 1073 380 Q 1039 398 1008 375 Q 992 359 990 330 L 984 305 Z'
    side='M 987 245 Q 1017 215 1057 224 Q 1090 231 1101 260 L 1100 323 Q 1088 360 1064 383 Q 1024 390 999 373 L 992 355 L 990 339 L 976 337 L 974 328 L 986 312 L 985 278 Z'
    morph('wave_neck',{429:'M 1014 367 L 1015 395 L 1110 411 L 1093 346 Z',450:'M 1014 367 L 1015 395 L 1110 411 L 1093 346 Z'},'#b08a7b',LINE,3)
    morph('wave_head',{429:side,443:front,467:front},SKIN,LINE,4.2)
    morph('wave_face_shadow',{429:'M 1071 237 Q 1102 250 1103 279 L 1100 327 Q 1085 366 1064 383 L 1039 385 L 1039 361 L 1056 343 L 1065 294 Z',450:'M 1064 239 Q 1096 249 1102 275 L 1101 326 Q 1090 363 1074 379 L 1047 388 L 1053 357 L 1067 338 Z'},'#9b7374',None,0)
    D.draw('wave_hair','M 986 272 Q 975 237 1003 218 Q 1041 198 1081 219 Q 1111 233 1104 283 L 1081 276 L 1058 259 L 1051 270 L 1040 257 L 1032 271 L 1024 253 L 1014 274 L 1006 252 L 997 272 L 993 252 Z','#d1c9a9',LINE,3.3)
    D.draw('wave_hair_shadow','M 1043 214 Q 1085 211 1104 242 L 1104 283 L 1080 276 L 1060 261 L 1054 236 Z','#a39e88',None)
    for p in ['M 999 221 Q 991 238 997 257','M 1009 218 Q 1008 237 1016 256','M 1023 213 Q 1022 236 1031 259','M 1038 214 Q 1042 234 1047 256','M 1051 217 Q 1060 237 1058 256']:
        D.line('wave_hair_strand',p,'#77735e',1.1)
    D.draw('wave_ear','M 1087 284 Q 1098 280 1100 294 Q 1099 310 1092 320 L 1085 312 Z','#c39a84',LINE,2)
    D.line('wave_ear_fold','M 1091 290 Q 1097 289 1094 304','#6d5152',1.4)
    for nm,a,b in [
      ('far_brow','M 989 281 Q 997 274 1007 280','M 994 285 Q 1007 276 1021 285'),
      ('near_brow','M 1009 279 Q 1020 269 1034 278','M 1041 279 Q 1056 272 1070 281'),
      ('nose','M 997 287 L 994 306 L 983 317 Q 994 324 1005 315','M 1031 292 L 1029 311 L 1022 318 Q 1034 325 1044 317'),
      ('eye_a','M 989 290 Q 998 283 1007 291','M 995 293 Q 1007 285 1020 294'),
      ('eye_b','M 1010 288 Q 1021 280 1033 288','M 1043 288 Q 1055 281 1068 289')]:
        morph('wave_'+nm,{429:a,443:b,467:b},None,LINE,2.2 if 'brow' in nm else 1.9,40,False)
    for name,x0,y0,x1,y1 in [('left',999,291,1009,294),('right',1025,288,1057,289)]:
        morph('wave_iris_'+name,{429:D.ellipse(x0,y0,3.2,3.0),443:D.ellipse(x1,y1,3.2,3.4),467:D.ellipse(x1,y1,3.2,3.4)},'#262336',None,0,24)
        morph('wave_eye_white_'+name,{429:D.ellipse(x0-1,y0-1,.8,.8),443:D.ellipse(x1-1,y1-1,.8,.8),467:D.ellipse(x1-1,y1-1,.8,.8)},'#f6e6cd',None,0,16)
    for p in ['M 994 301 Q 1008 308 1020 300','M 1044 299 Q 1055 306 1068 298','M 1043 306 Q 1055 312 1066 306','M 1000 327 Q 996 343 1007 350','M 1071 322 Q 1081 334 1071 345','M 1026 373 L 1030 378']:
        D.line('wave_face_crease',p,'#765353',1.3)
    closed='M 1009 346 Q 1035 350 1055 333 Q 1044 355 1011 355 Z'
    opened='M 1004 341 Q 1030 351 1068 337 Q 1072 361 1050 371 Q 1022 378 1006 357 Z'
    morph('wave_smile',{429:'M 988 346 Q 1006 343 1019 336 Q 1005 356 990 359 Z',443:closed,457:closed,460:opened,467:opened},'#3d2431',LINE,2.2)
    morph('wave_teeth',{429:'M 990 347 Q 1004 343 1017 339 L 1008 347 L 994 351 Z',443:'M 1010 347 Q 1035 350 1052 337 L 1047 345 Q 1032 355 1012 352 Z',457:'M 1010 347 Q 1035 350 1052 337 L 1047 345 Q 1032 355 1012 352 Z',460:'M 1007 344 Q 1033 353 1066 341 L 1064 349 Q 1036 361 1009 352 Z',467:'M 1007 344 Q 1033 353 1066 341 L 1064 349 Q 1036 361 1009 352 Z'},'#f8e9cc',None,0)

def wave_actor(reflection=False):
    before=set(bpy.data.objects)
    if not reflection:receiver_native('wave_occluded_receiver',[(429,876,878,2.65,0),(467,876,878,2.65,0)])
    halo(1060,290,111,108)
    D.draw('wave_cape','M 1119 401 Q 1201 474 1228 655 L 1230 791 Q 1224 846 1188 833 L 1152 818 L 1125 601 Z','#d8a33a',LINE,4)
    D.draw('wave_cape_shadow','M 1154 433 Q 1212 531 1228 657 L 1228 784 Q 1198 750 1191 684 Z','#98701f',None)
    D.line('wave_cape_fold','M 1169 468 Q 1185 566 1183 667 Q 1190 768 1222 808','#6e501c',3)
    D.draw('wave_far_leg','M 985 749 Q 998 814 974 875 L 869 1026 Q 864 1047 899 1100 L 1029 1270 L 971 1290 L 837 1129 Q 786 1064 816 1001 L 945 794 Z',WHITE,LINE,4)
    D.draw('wave_near_leg','M 961 751 L 1118 764 Q 1149 805 1115 863 L 956 1014 Q 935 1033 954 1064 L 1069 1225 L 1006 1268 L 856 1076 Q 829 1035 858 997 L 984 836 Z',WHITE,LINE,4.5)
    D.draw('wave_leg_shadow','M 1109 780 Q 1142 811 1104 861 L 948 1016 Q 924 1040 950 1076 L 1051 1228 L 1011 1247 L 882 1067 Q 865 1040 887 1011 L 1052 831 Z',SHADE,None)
    D.line('wave_trouser_piping','M 1092 867 L 937 1024 Q 924 1042 938 1065 L 1028 1190',GOLD,9)
    D.draw('wave_torso','M 1007 381 Q 1062 377 1119 397 Q 1169 415 1172 480 L 1152 593 L 1126 738 Q 1042 762 947 735 L 923 626 Q 909 559 924 510 Q 932 468 968 449 Z',WHITE,LINE,4.5)
    D.draw('wave_torso_shadow','M 1150 439 Q 1176 470 1161 531 L 1149 597 L 1124 740 L 1083 747 L 1091 655 L 1115 561 L 1111 467 Z',SHADE,None)
    D.line('wave_chest_piping','M 1083 436 Q 1025 463 991 507 Q 972 530 982 580 L 995 737',GOLD,4.7)
    D.line('wave_flank_piping','M 1134 582 L 1106 739','#a9812c',5)
    D.draw('wave_collar','M 1009 381 L 1095 381 L 1133 420 L 1069 427 L 979 458 Z',WHITE,LINE,3.3)
    D.line('wave_collar_gold','M 1013 389 L 1039 387',GOLD,3.8)
    D.line('wave_collar_cleft','M 1013 390 L 1002 420 L 981 455',LINE,3)
    D.draw('wave_chest_notch','M 1043 430 L 1053 444 L 1067 429 Z','#c5977e',None)
    D.line('wave_pec_a','M 924 573 Q 936 602 958 596','#89828b',1.5)
    D.line('wave_pec_b','M 969 597 Q 990 599 1004 584','#9a8c94',1.5)
    sun(952,561,23)
    D.draw('wave_belt','M 947 735 Q 1034 742 1138 741 L 1141 777 Q 1034 786 949 772 Z',GOLD,LINE,3.8)
    D.draw('wave_belt_shadow','M 1093 743 L 1138 742 L 1141 776 L 1091 779 Z','#96702b',None)
    D.draw('wave_buckle',D.ellipse(963,755,9,18,-7),'#e9bf59','#89632a',2.2)
    D.draw('wave_holding_hand','M 998 791 Q 1007 785 1016 799 L 1021 818 L 1011 845 L 1011 861 L 1003 870 L 998 865 L 994 875 L 986 871 L 982 876 L 974 868 L 979 849 L 982 831 Z',SKIN,LINE,3.3)
    for p in ['M 1000 831 L 989 862','M 1008 835 L 998 864','M 993 826 L 981 856']:
        D.line('wave_holding_fingers',p,'#6f5050',2.0)
    # Free arm is down through450, rises in four frames, then waves at wrist.
    down='M 1120 408 Q 1172 398 1196 447 Q 1222 508 1222 567 Q 1217 621 1184 656 L 1113 727 L 1060 697 L 1119 606 Q 1137 590 1121 566 L 1096 520 Q 1083 477 1097 435 Z'
    up='M 1123 420 Q 1174 398 1191 365 Q 1179 298 1199 217 L 1291 203 Q 1317 266 1325 331 Q 1332 391 1287 438 Q 1242 491 1196 510 L 1125 476 Z'
    chest='M 1120 408 Q 1170 402 1211 445 L 1298 491 Q 1340 517 1331 559 Q 1325 604 1277 609 Q 1229 605 1184 586 L 1156 565 L 1181 505 Q 1150 499 1115 507 L 1096 476 Z'
    bent='M 1123 420 Q 1145 392 1183 390 L 1171 330 L 1248 295 Q 1290 340 1318 401 Q 1340 452 1304 482 Q 1275 506 1210 515 L 1159 510 L 1125 476 Z'
    morph('wave_free_sleeve',{429:down,450:down,451:chest,452:bent,453:up,454:up,467:up},WHITE,LINE,4.6)
    sleeve_shade={429:'M 1165 421 Q 1196 452 1215 528 Q 1237 595 1180 656 L 1114 726 L 1085 708 L 1163 623 Q 1189 583 1168 532 Z',451:'M 1145 414 Q 1192 430 1225 460 L 1298 494 Q 1331 513 1328 546 L 1303 577 L 1279 583 L 1272 548 L 1254 536 L 1233 545 L 1193 525 L 1181 505 L 1158 500 Z',452:'M 1240 302 Q 1292 361 1317 410 Q 1333 450 1302 482 Q 1270 505 1211 513 L 1184 499 Q 1250 485 1277 454 Q 1295 428 1278 384 Z',453:'M 1273 208 Q 1312 265 1318 334 Q 1325 386 1280 433 L 1221 491 L 1197 510 L 1178 474 Q 1237 441 1265 397 Q 1290 353 1273 307 Z'}
    sleeve_shade[450]=sleeve_shade[429];sleeve_shade[454]=sleeve_shade[453];sleeve_shade[467]=sleeve_shade[453]
    morph('wave_free_sleeve_shade',sleeve_shade,SHADE,None,0)
    arm_pipes={429:'M 1148 421 Q 1181 506 1180 560 Q 1183 594 1168 611 L 1080 698',451:'M 1148 421 Q 1205 453 1244 477 L 1296 495',452:'M 1248 313 Q 1283 359 1303 405 Q 1324 455 1288 481 L 1210 505',453:'M 1280 219 Q 1308 313 1295 360 Q 1281 425 1205 488'}
    arm_pipes[450]=arm_pipes[429];arm_pipes[454]=arm_pipes[453];arm_pipes[467]=arm_pipes[453]
    morph('wave_arm_piping',arm_pipes,None,GOLD,4.6,64,False)
    cuffs={429:'M 1059 685 Q 1084 677 1112 712 L 1116 733 L 1103 741 Q 1087 703 1050 707 Z',451:'M 1161 500 Q 1182 492 1190 514 Q 1203 548 1181 578 L 1154 575 Q 1182 541 1161 500 Z',452:'M 1182 324 L 1245 298 L 1257 313 Q 1227 332 1184 340 Z',453:'M 1198 189 L 1290 182 L 1296 218 L 1195 229 Z'}
    cuffs[450]=cuffs[429];cuffs[454]=cuffs[453];cuffs[467]=cuffs[453]
    morph('wave_free_cuff',cuffs,GOLD,LINE,3)
    hand_down='M 1053 703 Q 1075 698 1104 734 L 1026 811 L 1012 857 Q 1004 880 997 884 Q 990 887 990 878 L 983 891 Q 972 895 974 883 Q 961 889 963 878 Q 954 879 960 858 L 974 817 Q 983 792 1008 780 Z'
    hand_up='M 1210 190 L 1208 142 Q 1184 124 1151 105 Q 1141 94 1152 87 Q 1161 85 1193 102 L 1193 87 L 1170 28 Q 1165 15 1173 11 Q 1182 7 1188 20 L 1209 61 L 1208 10 Q 1206 -2 1215 -5 Q 1227 -7 1228 8 L 1230 58 L 1236 6 Q 1239 -5 1249 -1 Q 1257 2 1253 15 L 1252 63 L 1260 26 Q 1263 17 1271 21 Q 1278 24 1274 38 L 1270 88 L 1278 144 L 1278 189 Z'
    # All shape points are native keys; small wrist oscillation starts after454.
    def waved(p,deg):
        aa=math.radians(deg);cx,cy=1243,188
        return [(cx+(x-cx)*math.cos(aa)-(y-cy)*math.sin(aa),cy+(x-cx)*math.sin(aa)+(y-cy)*math.cos(aa)) for x,y in P(p)]
    # Explicit source-timed keys keep the wrist joined through the rapid lift.
    # A direct down-to-up contour morph reversed its perimeter at451/452.
    hand_chest='M 1163 508 Q 1179 537 1165 565 Q 1143 571 1114 559 L 1083 562 L 1048 579 Q 1030 595 1020 592 Q 1010 586 1023 575 L 1047 555 L 1023 549 L 1001 557 Q 987 567 977 561 Q 969 558 973 549 L 983 537 Q 990 525 1001 522 L 1022 516 Q 1031 503 1049 508 L 1063 501 L 1083 508 Z'
    hand_bent=moved(waved(hand_up,-22),-30,122)
    morph('wave_free_hand',{429:hand_down,450:hand_down,451:hand_chest,452:hand_bent,453:hand_up,454:hand_up,458:waved(hand_up,-4),462:waved(hand_up,4),467:hand_up},SKIN,LINE,4,150)
    for i,p in enumerate(['M 1201 97 Q 1220 96 1243 107','M 1214 119 Q 1222 130 1224 144','M 1211 83 Q 1225 85 1244 81']):
        ob=morph('wave_palm_crease',{454:p,458:waved(p,-4),462:waved(p,4),467:p},None,'#a47b6b',1.3,36,False)
        for o in [ob]:o.hide_render=True;o.keyframe_insert('hide_render',frame=453);o.hide_render=False;o.keyframe_insert('hide_render',frame=454)
    wave_face()
    actor=set(bpy.data.objects)-before
    group=parent_objects('native_wave_actor',actor)
    # Camera follows lower through the pose; actor geometry retains proportions.
    for f,x,y in [(429,-5,-137),(450,0,0),(454,0,18),(467,15,28)]:
        group.location=(x,-y,0);group.keyframe_insert('location',frame=f)
    return group

def build_wave():
    wave_wall();wave_actor();floating_shards(429,467,count=36)

def miniature_hero(cx,cy,s):
    # A complete native figure is visible inside the lens; no reflection bitmap.
    before=set(bpy.data.objects)
    for name,p0,p1,col in D.HERO_PARTS:
        if name in ('near_arm','arm_shadow','cuff','contact_hand'):continue
        D.draw('lens_actor_'+name,p1,col,None if 'shadow' in name else LINE,0 if 'shadow' in name else 2.8)
    halo(810,486,36,46)
    D.draw('lens_raised_sleeve','M 778 548 Q 764 542 749 559 L 721 557 L 708 522 L 694 529 L 703 570 Q 714 586 750 586 L 782 574 Z',WHITE,LINE,2.4)
    D.draw('lens_raised_cuff',[(694,526),(709,519),(712,531),(699,538)],GOLD,LINE,1.5)
    D.draw('lens_wave_hand','M 697 528 L 686 514 L 680 510 L 678 504 L 684 506 L 677 492 L 680 488 L 688 502 L 684 485 L 688 484 L 694 502 L 694 487 L 698 487 L 700 506 L 703 497 L 707 500 L 704 515 L 710 522 Z',SKIN,LINE,1.6)
    D.line('lens_face_eye',[(838,483),(846,484)],LINE,2)
    D.line('lens_face_grin',[(840,506),(848,507)],LINE,2)
    sun(829,578,8)
    group=parent_objects('lens_reflected_native_actor',set(bpy.data.objects)-before,D.xyz((824,488),0)[:2])
    group.location=D.xyz((cx,cy),0);group.scale=(s*1.35,s,1)
    return group

def build_lens():
    gradient('camera_environment',[(-100,-100),(2020,-100),(2020,1180),(-100,1180)],['#050b11','#080b12'],z=-30)
    for q in [[(-100,150),(700,-160),(837,-100),(-100,430)],[(-50,1000),(2100,-180),(2200,-40),(10,1120)]]:
        D.draw('camera_body_specular',q,'#5d5d69',None,z=-28,alpha=.19)
    D.draw('camera_rectangular_housing',[(340,103),(1174,74),(1231,1029),(322,1000)],'#191923',LINE,3,z=-15)
    D.line('camera_housing_gold_edge',[(1175,75),(1231,1030)],'#a18d6f',3,z=-14)
    cx,cy=1029,556
    for r,c,w in [(444,'#10121e',4),(438,'#30303e',0),(405,'#4c4c60',0),(397,'#20212c',0),(374,'#8f92a4',0),(371,'#172046',0)]:
        D.draw('camera_lens_ring',D.ellipse(cx,cy,r,r),c,LINE if w else None,w,z=D.layer())
    for k in range(88):
        a=math.tau*k/88;D.line('lens_focus_grip',[(cx+412*math.cos(a),cy+412*math.sin(a)),(cx+438*math.cos(a),cy+438*math.sin(a))],'#131420',3.4)
    # Analytic optical radial color falloff on native glass geometry.
    glass=D.draw('blue_camera_glass',D.ellipse(cx,cy,371,371),'#182759',None)
    ma=bpy.data.materials.new('analytic_lens_glass');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');geo=nt.nodes.new('ShaderNodeNewGeometry');dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=D.xyz((950,461),glass.location.z)
    mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=600
    ra=nt.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(*D.rgb('#293972'),1);ra.color_ramp.elements[1].color=(*D.rgb('#080e2c'),1)
    nt.links.new(geo.outputs['Position'],dist.inputs[0]);nt.links.new(dist.outputs['Value'],mp.inputs[0]);nt.links.new(mp.outputs[0],ra.inputs[0]);nt.links.new(ra.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);glass.data.materials.clear();glass.data.materials.append(ma)
    miniature_hero(999,510,.50)
    for p,c,w in [('M 744 485 Q 797 318 993 270','#a1a7ca',10),('M 1122 782 Q 1243 731 1264 600','#5a939b',3.5),('M 848 740 Q 917 804 1010 811','#79729e',3)]:
        D.line('lens_coating_arc',p,c,w,alpha=.66)
    D.draw('lens_diagonal_glaze',[(705,327),(1363,735),(1362,765),(695,351)],'#8b8b91',None,alpha=.12)
    for x,y,r,c in [(1180,698,20,'#b19c75'),(900,866,19,'#bb9868'),(857,803,21,'#7394c2'),(1297,710,24,'#7a9aca'),(1316,635,15,'#8e805e'),(1176,855,18,'#8b7753')]:
        for k in range(12):
            m=2-k*.12;D.draw('lens_bokeh',D.ellipse(x,y,r*m,r*m),c,None,alpha=.012)
    D.draw('record_led_halo',D.ellipse(546,257,36,36),'#d52e21',None,alpha=.10)
    D.draw('record_led',D.ellipse(546,257,17,17),'#fe3a2e','#080811',3)
    D.draw('record_led_spec',D.ellipse(541,251,5,5),'#ffd7c9',None)

def airborne_city():
    N.sky()
    # Tall illuminated tower and cylindrical skyline establish vertical scale.
    D.facade('tower_dark_front',[(-170,-300),(420,-170),(420,1300),(-170,1300)],21,43,'#2c304e',-18,901)
    D.facade('tower_warm_front',[(442,-200),(764,-170),(838,1270),(442,1300)],16,48,'#7c7b79',-17.6,902)
    D.batch_poly([(422,-200),(443,-200),(443,1300),(422,1300)],'#aea58a',-17.5)
    for c in range(16):
        for r in range(47):
            q=[(442,-200),(764,-170),(838,1270),(442,1300)]
            u0=(c+.13)/16;u1=(c+.73)/16;v0=(r+.16)/48;v1=(r+.79)/48
            D.batch_poly([D.qlerp(q,u0,v0),D.qlerp(q,u1,v0),D.qlerp(q,u1,v1),D.qlerp(q,u0,v1)],'#e3ddbf',-17.48)
    for k in range(9):
        xx=835+k*22;y=-100+abs(4-k)*15
        D.facade('cylindrical_sky_tower',[(xx,y),(xx+23,y-4),(xx+23,780),(xx,780)],2,38,'#5f7681',-19+k*.001,950+k)
    D.curve('cyan_tower_crown',D.ellipse(935,20,101,25),'#81e1e5',-18.8,width=5,closed=True,strength=1.5)
    D.facade('low_far_blue',[(1300,408),(1608,340),(1638,820),(1320,839)],14,24,'#3c566e',-18,924)
    D.facade('right_far_blue',[(1590,447),(2010,381),(2025,869),(1620,823)],22,22,'#3b536a',-17.8,925)
    D.facade('brick_plaza_edge',[(1467,577),(1869,542),(1940,818),(1518,840)],11,8,'#6b4c59',-16.9,926)
    D.facade('plaza_near_facade',[(879,829),(2050,725),(2050,1250),(895,1320)],23,9,'#8d8679',-16.5,927)
    D.batch_poly([(877,816),(2050,710),(2050,727),(880,839)],'#aaa69d',-16.3)
    for x,y in [(1375,730),(1450,724),(1550,718)]:
        D.line('plaza_flagpole',[(x,y-57),(x,y+65)],'#302e38',2,z=-16.2)
        for dy,hh,c in [(0,9,'#d4aa41'),(9,14,'#39838e'),(23,24,'#e6e2c8')]:D.draw('plaza_flag',[(x,y-35+dy),(x+52,y-39+dy),(x+52,y-39+dy+hh),(x,y-35+dy+hh)],c,None,z=-16.15+dy*.001)
    D.flush_batches();bg=[ob for ob in bpy.context.scene.objects if ob.type in ('CURVE','MESH')]
    for ob in bg:ob.pass_index=1
    D.Z=0

def airborne_actor():
    # Template body is remapped around the head, new raised reach is authored
    # separately. The receiver swings from a diagonal into vertical at494.
    before=set(bpy.data.objects)
    def tr(p):
        x,y=p;return(912+(x-824)*1.35,286+(y-488)*1.35)
    halo(874,290,47,60)
    D.draw('airborne_cape','M 877 334 Q 845 405 827 514 L 828 561 L 869 542 L 896 423 Z','#c79b38',LINE,3.1)
    D.draw('airborne_cape_shadow','M 865 355 Q 844 425 836 516 L 835 549 L 847 531 L 878 402 Z','#94702a',None)
    for name,p0,p1,col in D.HERO_PARTS:
        if name in ('near_arm','arm_shadow','cuff','contact_hand','head','head_shadow','hair','neck','far_leg','far_leg_shadow','far_boot','far_boot_sole','near_leg','near_leg_shadow','near_boot','near_boot_sole','cape','cape_shadow'):continue
        D.draw('airborne_'+name,[tr(p) for p in P(p1)],col,None if 'shadow' in name else LINE,0 if 'shadow' in name else 3)
    D.draw('airborne_far_leg','M 902 510 Q 934 520 955 557 Q 976 594 989 632 L 993 739 L 961 744 L 950 650 Q 921 612 898 578 Q 876 547 880 513 Z',WHITE,LINE,3.3)
    D.draw('airborne_far_leg_shadow','M 916 530 Q 941 552 965 601 L 986 639 L 991 738 L 973 740 L 966 644 Q 937 598 914 566 Z',SHADE,None)
    D.draw('airborne_near_leg','M 867 505 Q 898 501 927 529 Q 952 569 960 597 L 950 648 L 944 735 L 912 735 L 908 652 Q 923 625 901 604 Q 871 572 858 539 Z',WHITE,LINE,3.5)
    D.draw('airborne_near_leg_shadow','M 871 525 Q 885 570 922 600 Q 937 617 926 649 L 928 730 L 912 735 L 908 650 Q 924 626 900 603 Q 871 572 858 539 Z',SHADE,None)
    for p in ['M 914 682 L 947 683','M 964 680 L 992 681']:D.line('airborne_boot_gold_trim',p,GOLD,6)
    D.draw('airborne_near_boot','M 913 735 L 946 737 L 945 763 L 959 775 Q 959 783 949 786 L 916 785 L 899 753 Z',WHITE,LINE,3)
    D.draw('airborne_far_boot','M 963 737 L 993 738 L 999 764 L 1020 775 L 1018 784 L 983 789 L 956 758 Z',WHITE,LINE,3)
    D.line('airborne_boot_sole_a',[(901,751),(918,781),(957,779)],'#8c85a1',2.5)
    D.line('airborne_boot_sole_b',[(958,756),(984,785),(1017,780)],'#8c85a1',2.5)
    # Lifted arm, elbow and sleeve have anatomical bends, ending at shoulder grip.
    before_reach=set(bpy.data.objects)
    D.draw('airborne_lifted_sleeve','M 866 345 Q 890 321 930 315 L 1024 277 L 1057 281 L 1050 310 L 949 366 Q 896 390 868 378 Z',WHITE,LINE,3.6)
    D.draw('airborne_lift_shadow','M 870 361 Q 903 367 953 345 L 1049 290 L 1050 311 L 950 367 Q 900 392 869 377 Z',SHADE,None)
    D.draw('airborne_cuff',[(1034,278),(1058,281),(1054,310),(1030,306)],GOLD,LINE,2.3)
    # The receiver pivots around his head. Follow that shoulder arc with the
    # forearm endpoint so the grip remains attached through the end of the shot.
    for ob in set(bpy.data.objects)-before_reach:
        for sp in ob.data.splines:
            for pt in sp.points:
                pa=pt.co.copy();w=max(0,min(1,(pa.x+960-920)/130))
                pt.keyframe_insert('co',frame=486);pt.co.x=pa.x+56*w;pt.co.y=pa.y+8*w;pt.keyframe_insert('co',frame=494)
    D.draw('airborne_collar','M 886 318 L 936 319 L 948 338 L 880 346 Z',WHITE,LINE,2.5)
    # In this wider angle the head is a clear upward/right profile.
    D.draw('airborne_neck','M 891 304 L 891 324 L 930 321 L 926 301 Z','#cba88a',LINE,2.2)
    D.draw('airborne_head','M 878 267 Q 895 243 921 253 L 929 266 L 929 275 L 938 286 L 931 291 L 936 300 Q 930 315 916 316 L 895 309 Q 880 296 878 267 Z',SKIN,LINE,2.8)
    D.draw('airborne_head_shadow','M 878 271 L 894 276 L 897 298 L 915 314 L 901 310 Q 882 301 878 271 Z','#9c7c7a',None)
    D.draw('airborne_hair','M 877 279 Q 867 259 884 250 Q 903 237 922 250 L 929 263 L 920 260 L 916 267 L 910 257 L 904 266 L 899 257 L 891 269 L 888 282 Z','#d8cdb0',LINE,2.2)
    for p in ['M 910 272 L 923 274','M 915 279 L 925 280','M 924 301 Q 930 300 932 296','M 882 280 Q 889 274 889 286 L 886 290']:
        D.line('airborne_face_detail',p,LINE,1.5)
    sun(953,408,10)
    group=parent_objects('airborne_hero_rig',set(bpy.data.objects)-before)
    for f,y in [(486,0),(494,-6)]:group.location.y=y;group.keyframe_insert('location',frame=f)
    receiver_native('airborne_receiver',[(486,1143,211,1.30,-17),(490,1148,203,1.30,-8),(494,1153,196,1.30,0)],'half')
    grip='M 1055 282 Q 1073 278 1083 286 L 1085 293 L 1079 299 L 1080 307 L 1073 311 L 1054 305 Z'
    morph('airborne_grip',{486:grip,494:moved(grip,56,-8)},SKIN,LINE,2.5)
    for p in ['M 1058 288 L 1081 293','M 1056 296 L 1079 302']:morph('airborne_grip_finger',{486:p,494:moved(p,56,-8)},None,'#8b6256',1.4,36,False)

def build_airborne():
    airborne_city();airborne_actor();floating_shards(486,494,count=22)

def release_background():
    N.sky()
    D.facade('release_far_glass',[(560,-100),(1030,-100),(1030,1250),(560,1250)],18,24,'#263d4c',-18,913)
    D.facade('release_right_far',[(1430,256),(2040,175),(2040,1220),(1430,1220)],18,25,'#344751',-18,914)
    D.facade('release_left_far',[(-100,631),(516,762),(516,1300),(-100,1300)],13,16,'#61584c',-17.9,915)
    D.flush_batches()
    for ob in bpy.context.scene.objects:
        if ob.type in ('CURVE','MESH'):ob.pass_index=1
    D.Z=0

def release_receiver():
    before=set(bpy.data.objects)
    D.draw('release_receiver_neck','M 793 118 L 1211 146 L 1200 903 Q 1202 987 1604 1110 L 2800 1900 L -1200 1900 Q 687 1070 749 990 Z','#e9e9f7',LINE,5.2)
    D.draw('release_neck_shadow','M 794 122 L 1211 149 L 1207 240 Q 1084 168 950 188 Q 855 199 799 264 L 794 307 L 762 1100 L 744 1040 Z','#8d87b5',None)
    D.draw('release_under_hand_shadow','M 782 721 L 1201 775 L 1200 913 Q 1139 895 1088 916 Q 1052 921 1007 897 Q 918 881 838 948 L 755 1037 Z','#8d87b5',None)
    body=set(bpy.data.objects)-before
    group=parent_objects('released_receiver_native',body)
    for f,x,y,a in [(495,0,0,0),(501,0,0,0),(506,60,-35,-.12),(507,80,-50,-.14),(508,240,-130,-.17),(509,630,-220,-.30),(510,1110,-190,-.38)]:
        group.location=(x,-y,0);group.rotation_euler.z=a;group.keyframe_insert('location',frame=f);group.keyframe_insert('rotation_euler',frame=f)
    for ob in body:
        ob.hide_render=False;ob.keyframe_insert('hide_render',frame=508);ob.hide_render=True;ob.keyframe_insert('hide_render',frame=509)
    # The head passes close to the camera during departure. It is a separately
    # projected anatomical mass, not a rigid translation of the neck crop.
    hp={495:(1001,-223,637,382,0),501:(1001,-223,637,382,0),506:(1070,-245,637,382,-8),507:(1115,-245,660,410,-9),508:(1450,-200,720,520,-10),509:(2010,75,880,630,-10),510:(2415,390,900,740,-12)}
    morph('release_cropped_head',{f:D.ellipse(*v) for f,v in hp.items()},'#e7e8f6',LINE,6,180)
    def crescent(cx,cy,rx,ry,angle):
        aa=math.radians(angle)
        pts=[(rx*math.cos(math.pi-j*math.pi/60),ry*math.sin(math.pi-j*math.pi/60)) for j in range(61)]
        pts += [(rx*math.cos(j*math.pi/60),ry*.55*math.sin(j*math.pi/60)) for j in range(61)]
        return[(cx+x*math.cos(aa)-y*math.sin(aa),cy+x*math.sin(aa)+y*math.cos(aa)) for x,y in pts]
    morph('release_head_underlight',{f:crescent(*v) for f,v in hp.items()},'#8d87b5',None,0,180)

def release_hand():
    # Back of the hand faces the camera. Four separately articulated fingers
    # unfold only at507..508, while the thumb lifts out of the neck contact.
    D.draw('release_sleeve','M -200 -260 L 238 -150 L 658 320 L 475 677 L -150 302 Z',WHITE,LINE,6)
    D.draw('release_sleeve_shadow','M -150 228 L 417 594 L 476 677 L 400 626 L -180 305 Z','#8d88b2',None)
    for p in ['M 113 124 L 334 327','M -18 177 L 188 383']:
        D.line('release_sleeve_fold',p,'#777887',6)
    D.draw('release_gold_cuff','M 656 318 Q 496 311 408 494 Q 365 585 405 627 L 476 678 Q 550 596 590 496 Z','#f0c645',LINE,5)
    D.draw('release_cuff_highlight','M 618 330 Q 503 352 457 425 Q 494 491 558 505 Z','#fff5c4',None)
    D.draw('release_cuff_shadow','M 392 567 Q 394 611 405 627 L 476 678 L 505 641 Q 429 623 392 567 Z','#a17a30',None)
    # Palm outline remains stable until506. Its lower arch follows the opening.
    palm='M 621 326 Q 716 329 789 285 L 830 385 Q 882 346 931 356 L 1005 397 L 1056 762 L 1030 834 Q 986 865 918 840 Q 849 863 811 819 L 774 779 Q 686 750 597 741 Q 522 722 477 674 Q 554 561 621 326 Z'
    openp='M 621 326 Q 716 329 789 285 L 879 318 L 1005 397 L 1056 762 L 1030 834 Q 986 865 918 840 Q 849 863 811 819 L 774 779 Q 686 750 597 741 Q 522 722 477 674 Q 554 561 621 326 Z'
    morph('release_palm',{495:palm,506:palm,508:openp,510:openp},SKIN,LINE,5.5,140)
    morph('release_palm_shadow',{495:'M 478 644 Q 528 698 610 706 Q 716 727 758 755 L 779 745 L 815 813 Q 856 848 909 827 L 1014 829 L 1028 843 Q 982 868 920 846 Q 850 868 810 826 L 773 783 Q 690 754 599 744 Q 521 724 478 677 Z',506:'M 478 644 Q 528 698 610 706 Q 716 727 758 755 L 779 745 L 815 813 Q 856 848 909 827 L 1014 829 L 1028 843 Q 982 868 920 846 Q 850 868 810 826 L 773 783 Q 690 754 599 744 Q 521 724 478 677 Z',510:'M 478 644 Q 528 698 610 706 Q 716 727 758 755 L 779 745 L 815 813 Q 856 848 909 827 L 1014 829 L 1028 843 Q 982 868 920 846 Q 850 868 810 826 L 773 783 Q 690 754 599 744 Q 521 724 478 677 Z'},'#a27c7c',None,0)
    # Closed and open finger bones use the frozen anatomical finger constructor,
    # then a visible hinge at the base, avoiding a single stretched silhouette.
    settings=[(840,423,420,-2,185,594,-2),(831,563,432,-2,180,574,10),(817,682,414,-3,170,548,23),(812,782,376,-4,145,484,35)]
    for i,(bx,by,length,ang,thick,olen,oang) in reversed(list(enumerate(settings))):
        closed=N.close_finger(bx,by,length,ang,thick)
        opening=N.close_finger(bx,by,olen,oang,thick*.72)
        middle=N.close_finger(bx,by,length*.86+olen*.14,ang*.8+oang*.2,thick*.96)
        for j,(name,c,w) in enumerate([('finger',SKIN,4.8),('finger_shade','#a47d7c',0),('finger_nail','#ebd0bf',2.4)]):
            ps={495:closed[j],506:closed[j],507:middle[j],508:opening[j],510:opening[j]}
            ob=morph('release_'+name+'_'+str(i),ps,c,None if j==0 else ('#97747b' if j==2 else None),0 if j==0 else w,110)
            if j==0:
                # Leave the anatomical root open: it merges into the dorsum.
                morph('release_finger_outer_ink_'+str(i),ps,None,LINE,4.8,110,False)
            if j==2 and i<3:
                # In a clenched grip these nails turn around the neck and remain
                # almost edge-on. Reveal the dorsal nail with extension at507.
                ob.hide_render=True;ob.keyframe_insert('hide_render',frame=506);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=507)
                ink=bpy.data.objects.get(ob.name+'_ink')
                if ink:
                    ink.hide_render=True;ink.keyframe_insert('hide_render',frame=506);ink.hide_render=False;ink.keyframe_insert('hide_render',frame=507)
    # Continuous dorsal skin covers internal roots; fingers are not separate
    # cylinders. Knuckle creases are added afterwards at their actual joints.
    D.draw('release_continuous_dorsum','M 621 326 Q 717 331 788 288 L 831 389 Q 872 349 937 369 L 1044 414 Q 1005 478 1022 505 Q 998 530 1028 571 Q 1030 600 1007 636 Q 980 668 985 711 Q 970 744 954 772 L 880 807 Q 837 820 795 776 L 762 748 Q 667 723 610 705 L 481 645 Q 559 544 621 326 Z',SKIN,None)
    thumbclosed='M 779 291 Q 830 285 858 340 L 853 374 L 829 390 L 802 342 Z'
    thumbopen='M 788 318 Q 835 297 857 260 L 925 222 Q 976 198 1017 151 Q 1055 114 1082 127 Q 1121 140 1112 181 Q 1099 220 1052 258 L 1005 286 Q 970 308 954 356 L 906 383 L 829 393 Z'
    thumbposes={495:thumbclosed,506:thumbclosed,507:'M 779 291 Q 793 204 854 189 Q 914 176 928 221 Q 940 269 911 329 L 861 359 L 829 390 Z',508:thumbopen,510:thumbopen}
    thumb=morph('release_thumb',thumbposes,SKIN,None,0,120)
    thumbink=morph('release_thumb_outer_ink',thumbposes,None,LINE,4.8,120,False)
    for ob in [thumb,thumbink]:
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=506);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=507)
    thumb_nail=morph('release_thumb_nail',{508:'M 1017 154 Q 1048 118 1073 128 Q 1079 152 1054 175 Q 1030 199 1007 185 Z',510:'M 1017 154 Q 1048 118 1073 128 Q 1079 152 1054 175 Q 1030 199 1007 185 Z'},'#eed5c6','#9c7b7a',2.4,54)
    for ob in [thumb_nail,bpy.data.objects.get(thumb_nail.name+'_ink')]:
        if ob:ob.hide_render=True;ob.keyframe_insert('hide_render',frame=507);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=508)
    for p in ['M 634 495 L 827 443','M 624 542 L 823 557','M 617 590 L 799 655','M 617 633 Q 706 680 757 742']:
        D.line('release_dorsal_tendon',p,'#c2977e',1.8)
    for p in ['M 835 433 Q 823 469 844 491 L 869 491 Z','M 827 553 Q 813 589 834 614 L 876 640 Z','M 800 651 Q 783 694 814 726 L 848 744 Z']:
        D.draw('release_knuckle_shadow',p,'#a8817b',None)
    # Receiver leaves in three frames; circle and short speed lines are native
    # cues keyed on the same global frames, never inferred from render file names.
    ring=D.curve('release_air_ring',D.ellipse(864,659,626,481,-15),'#c4c2bd',D.layer(),width=1.7,closed=True,alpha=.55)
    ring.hide_render=True;ring.keyframe_insert('hide_render',frame=508);ring.hide_render=False;ring.keyframe_insert('hide_render',frame=509)
    for i,(a,b) in enumerate([((1530,562),(1684,547)),((1460,752),(1603,782)),((1349,921),(1445,994))]):
        ob=D.line('release_speed_line',[a,b],'#eceadf',4)
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=507);ob.hide_render=False;ob.keyframe_insert('hide_render',frame=508)

def build_release():
    release_background();release_receiver();release_hand()

def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args)
    first,last={20:(429,467),21:(468,485),22:(486,494),23:(495,510)}[shot]
    if shot==20:build_wave()
    elif shot==21:build_lens()
    elif shot==22:build_airborne()
    else:build_release()
    D.flush_batches()
    # Source foreground is clean cel ink, while city and falling glass are soft.
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':
            if node.name=='NativeDustSoftness':node.size_x=max(2,round(8*args.width/1920));node.size_y=max(2,round(4*args.width/1920))
            else:node.size_x=max(2,round((23 if shot==23 else 3)*args.width/1920));node.size_y=node.size_x
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=first;scene.frame_end=last
    return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    fs=D.parse_frames(args.frames)
    if any(not 429<=f<=510 for f in fs):raise ValueError('Throw route covers global frames429..510')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b in [(20,429,467),(21,468,485),(22,486,494),(23,495,510)]:
        frames=[f for f in fs if a<=f<=b]
        if not frames:continue
        start=time.monotonic();scene=build(args,shot);build_seconds=time.monotonic()-start
        for frame in frames:
            scene.frame_set(frame);scene.render.filepath=str(args.out/f'F{frame:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':frame,'output':scene.render.filepath,'shot':shot,'render_seconds':time.monotonic()-start,'build_seconds':build_seconds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:
            scene.frame_set(frames[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    backend='native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud'
    deps=[SOURCE,N.SOURCE]
    receipt={'schema':'gravity-opening-throw/1','backend':backend,'frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'entry_sha256':hashlib.sha256(HERE.read_bytes()).hexdigest(),'dependencies':{str(p.relative_to(HERE.parent.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'THROW_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('THROW_COMPLETE '+json.dumps({'frames':fs,'out':str(args.out)}))

if __name__=='__main__':main()
