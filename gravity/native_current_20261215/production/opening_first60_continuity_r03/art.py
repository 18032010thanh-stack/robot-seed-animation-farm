"""Isolated first60 controls. Frozen background/helpers are imported unchanged."""
from pathlib import Path
import importlib.util,math
import bpy
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
H=load('frozen_tower_art_first60_r03',ROOT/'opening_towerthrow_1677_r01/art.py')
A=H.A;C=H.C;D=H.D;T=H.T;B=H.B;N=H.N;P=H.P;LINE=H.LINE
R=load('first60_continuity_controls',HERE/'controls.py')
group=A.group;pose=A.pose

def back_hero(first,last):
    """Complete the same rear-facing actor below the inherited close torso.

    The waist and legs remain attached in actor coordinates when the camera is
    wide. They naturally leave the frame during the original close push-in.
    """
    root,original=H.profile_hero(first,last)
    before=set(bpy.data.objects)
    D.draw('r02_back_left_trouser',
           'M688 1180 Q768 1184 822 1201 L819 1324 L778 1536 L759 1801 L668 1807 L671 1561 L681 1366 Z',
           '#ddd8d3',LINE,4,z=3.1)
    D.draw('r02_back_left_trouser_shadow',
           'M689 1218 L735 1245 L724 1404 L710 1588 L707 1796 L671 1802 L673 1561 L682 1363 Z',
           '#aaa7b8',None,z=3.12)
    D.draw('r02_back_right_trouser',
           'M821 1198 Q930 1193 1051 1180 L1065 1326 L1094 1539 L1140 1794 L1053 1810 L994 1580 L953 1413 L860 1302 Z',
           '#ddd8d3',LINE,4,z=3.2)
    D.draw('r02_back_right_trouser_shadow',
           'M988 1223 L1048 1209 L1063 1326 L1092 1537 L1134 1790 L1105 1798 L1058 1571 L1027 1422 Z',
           '#aaa7b8',None,z=3.22)
    C.line('r02_back_seat_fold','M792 1234 Q834 1265 883 1231', '#9791a3',3,z=3.3)
    C.line('r02_back_knee_folds','M699 1531 Q730 1551 772 1546 M1028 1548 L1093 1535', '#9c96aa',3,z=3.31)
    D.draw('r02_back_left_boot',
           'M671 1752 L759 1750 L760 1805 L781 1840 Q773 1857 737 1857 L657 1850 L653 1832 Z',
           '#e2ded8',LINE,3,z=3.4)
    D.draw('r02_back_right_boot',
           'M1047 1757 L1132 1744 L1143 1804 L1187 1831 Q1203 1848 1170 1858 L1083 1864 L1058 1842 Z',
           '#e2ded8',LINE,3,z=3.41)
    C.line('r02_back_boot_gold','M672 1751 L758 1749 M1048 1757 L1132 1744', '#c5a35d',11,z=3.43)
    C.line('r02_back_boot_soles','M660 1847 Q720 1860 773 1848 M1082 1856 L1181 1847', '#817789',3,z=3.44)
    # A back belt has no front buckle or chest emblem; it covers the old flat crop.
    D.draw('r02_back_waist_belt',
           'M666 1169 Q848 1204 1061 1170 L1058 1220 Q866 1254 674 1214 Z',
           '#c4a15a',LINE,4,z=18)
    D.draw('r02_back_belt_side',
           'M1004 1181 L1061 1170 L1058 1220 L1008 1228 Z', '#9b804e',None,z=18.02)
    C.line('r02_back_belt_upper_rim','M675 1174 Q855 1208 1054 1175', '#e0c483',3,z=18.04)
    added=set(bpy.data.objects)-before
    lower=C.group('r02_back_lower_body_attachment',added,R.BACK_PIVOT)
    lower.parent=root;lower.location=(0,0,0)
    return root,original|added|{lower}

def human_alarm(first=1593,last=1648):
    before=set(bpy.data.objects);D.Z=4;B.front_actor();obs=set(bpy.data.objects)-before
    C.freeze_geometry(obs,600);bpy.context.view_layer.update()
    # Native elbow/wrist curves replace rigid shoulder rotation so the palms
    # remain correctly foreshortened inside the source camera framing.
    prefixes=('front_left_sleeve','front_left_forearm','front_left_cuff','front_left_hand','front_right_sleeve','front_right_forearm','front_right_cuff','front_right_hand','front_elbow_gold','front_bicep_fold','front_right_elbow_gold')
    for ob in list(obs):
        if ob.name.startswith(prefixes):bpy.data.objects.remove(ob,do_unlink=True)
    arms=load('first60_alarm_arms_r03',HERE/'alarm_arms.py')
    arms.build(D,T,N,C,B,LINE,first,last)
    obs=set(bpy.data.objects)-before
    for ob in list(obs):
        if ob.name.startswith(('front_expression_mouth','front_teeth','front_tooth_separation','front_chin_fold')):bpy.data.objects.remove(ob,do_unlink=True)
    laugh='M996 372 Q1044 396 1089 384 Q1086 420 1057 427 Q1013 431 997 398 Z'
    unsure='M1007 386 Q1044 382 1080 394 Q1060 409 1031 401 Z'
    fear='M1010 398 Q1045 392 1078 402 L1074 410 Q1045 415 1012 408 Z'
    N.morph('alarmed_hero_mouth',{first:laugh,first+17:unsure,last:fear},'#492b30',LINE,2.5,70)
    teeth=N.morph('alarmed_hero_teeth',{first:'M999 376 Q1046 398 1087 387 L1083 398 Q1040 411 1002 387 Z',first+17:'M1010 389 Q1045 386 1075 395 L1071 399 Q1042 394 1013 394 Z',last:'M1015 394 Q1045 382 1072 395 L1073 403 Q1049 394 1017 401 Z'},'#f2e6d0',None,0,65)
    # Wide eyes and raised inner brows preserve the same native facial outline.
    for nm,x,y in [('left',1018,314),('right',1091,322)]:
        eye=next(o for o in bpy.data.objects if o.name=='front_eye_'+nm)
        target=D.ellipse(x,y+2,19,14);count=len(eye.data.splines[0].points);target=D.resample(target,count,True)
        base=[pt.co.copy() for pt in eye.data.splines[0].points]
        phase=min(range(count),key=lambda i:(D.xyz(target[i],0)[0]-base[0].x)**2+(D.xyz(target[i],0)[1]-base[0].y)**2);target=target[phase:]+target[:phase]
        for pt,b,(xx,yy) in zip(eye.data.splines[0].points,base,target):
            pt.co=b;pt.keyframe_insert('co',frame=first);pt.co=(*D.xyz((xx,yy),0),1);pt.keyframe_insert('co',frame=first+20);pt.keyframe_insert('co',frame=last)
    obs=set(bpy.data.objects)-before;g=group('human_alarm_camera',obs,(1045,315));pose(g,[(first,1005,130,1.23,0),(first+23,1005,90,1.44,0),(last,1005,0,1.80,0)]);return g,obs

def alarm():
    cloud=set(bpy.data.objects);A.sky(1593,1676,True);cloud=set(bpy.data.objects)-cloud
    g,obs=human_alarm();A.bound_visible(obs,1593,1648)
    # Two-frame back turn precedes the native sweep across the cloud field.
    before=set(bpy.data.objects);D.Z=0;B.rear_hero();turn=set(bpy.data.objects)-before;C.freeze_geometry(turn,670);root=next(o for o in turn if o.name=='rear_hero_followthrough');A.pose(root,[(1649,1000,255,2.35,-12),(1650,1160,60,2.55,-25)]);A.visible(turn,1649,1650)
    skygroup=A.group('cloud_whip_pan',cloud,(960,540));A.pose(skygroup,[(1593,960,540,1,0),(1649,960,540,1,0),(1652,480,180,1.4,-27),(1654,1160,620,1.1,-17),(1655,960,540,1,0),(1676,960,540,1,0)])
    before=set(bpy.data.objects);tower,to=A.portrait_tower(1655,1676,[(1655,500,970,1.05,-20),(1676,260,930,1.08,-17)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    # Different rear view: cropped torso supports a shaft across both shoulders.
    before=set(bpy.data.objects);actor,ao=A.protagonist(1655,1676,'rear','bar',(1210,1230),.89);A.pose(actor,[(1655,1210,1230,.89,0),(1676,1110,1180,.89,0)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    before=set(bpy.data.objects);pole,po=A.shaft(1655,1676,(-180,920),(2040,920),62,False,z=30);A.pose(pole,[(1655,930,920,1,0),(1676,870,870,1,0)])
    bright=set(bpy.data.objects);A.shape('foreground_steel_upper_plane',[(-180,858),(2040,881),(2040,900),(-180,882)],'#bdc6d9',None,z=31.2);A.shape('foreground_steel_main_plane',[(-180,882),(2040,900),(2040,960),(-180,982)],'#727892',None,z=31.1)
    hg=A.group('foreground_steel_planes',set(bpy.data.objects)-bright,(930,920));A.pose(hg,[(1655,930,920,1,0),(1676,870,870,1,0)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    for j in range(22):
        y=-200+j*75;ob=A.line('whip_native_direction_streak',[(-300,y),(2400,y+950)],'#c1d2dd',1.2,z=110,alpha=.45);A.visible(ob,1651,1654)
    A.papers(1593,1676,33)

def window_arrival():
    # Camera starts wide on the empty facade; the hero flies in from the right,
    # turns toward the glass, and the camera settles into the cracked close view.
    start=set(bpy.data.objects);H.blue_window(1677,1706,False)
    D.draw('window_right_wide_wall',[(2160,-1000),(4000,-1000),(4000,2200),(2160,2200)],'#202d4b',None,z=94)
    for x in [-1876,-814]:
        D.draw('window_repeated_left_post',[(x,-800),(x+180,-800),(x+153,1800),(x-30,1800)],'#14233d',LINE,3,z=90)
        C.line('window_repeated_post_edge',[(x+177,-800),(x+150,1800)],'#6b6474',3,z=91)
    # Entering front view is authored separately from the back/profile contact.
    h,obs=H.arrival_hero(1682,1685)
    C.pose(h,R.FRONT_KEYS)
    A.bound_visible(obs,1682,1685)
    # Flight trail follows the right-to-left arrival; it is native transparent geometry.
    trail=D.draw('window_approach_light_trail',[(900,760),(2600,460),(2600,478),(900,777)],'#ffe8b8',None,z=-25,alpha=.62);C.visible(trail,1683,1687)
    h,obs=back_hero(1686,1706);C.pose(h,R.back_root_keys());A.bound_visible(obs,1686,1706)
    world=C.group('window_native_camera_move',set(bpy.data.objects)-start,(960,540))
    C.pose(world,R.CAMERA_KEYS)

