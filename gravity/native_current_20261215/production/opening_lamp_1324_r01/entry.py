#!/usr/bin/env python3
"""Native pole touch, human reaction and compressed grip F1324..1455."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();ROOT=HERE.parent.parent
sp=importlib.util.spec_from_file_location('broadcast_semantic_assets',ROOT/'opening_broadcast_1141_r01'/'art.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
D=C.D;T=C.T;B=C.B;N=C.N;P=C.P;LINE=C.LINE


def street_background():
    start=set(bpy.data.objects);T.gradient('lamp_city_night',[(-300,-300),(2300,-300),(2300,1400),(-300,1400)],['#192433','#3e3c40'],z=-60)
    for q,cols,rows,seed in [([(-200,-350),(600,-120),(567,830),(-150,980)],25,24,1324), ([(770,-250),(2140,-440),(2120,885),(725,940)],32,18,1325)]:
        D.draw('glass_tower_plane',q,'#282933',None,z=-55)
        rng=random.Random(seed)
        for r in range(rows):
            for col in range(cols):
                u0=(col+.07)/cols;u1=(col+.93)/cols;v0=(r+.05)/rows;v1=(r+.95)/rows
                color=rng.choice(['#252731','#282b35','#30313b','#37353e'])
                D.batch_poly([D.qlerp(q,u0,v0),D.qlerp(q,u1,v0),D.qlerp(q,u1,v1),D.qlerp(q,u0,v1)],color,-54.9)
                if rng.random()<.045:D.batch_poly([D.qlerp(q,u0,v0+.01),D.qlerp(q,u1,v0+.01),D.qlerp(q,u1,v1-.01),D.qlerp(q,u0,v1-.01)],'#8a7c60',-54.8)
        for col in range(0,cols+1,4):C.line('glass_tower_structural_post',[D.qlerp(q,col/cols,0),D.qlerp(q,col/cols,1)],'#443b42',5,z=-53)
    D.flush_batches()
    D.draw('street_storefront',[(-100,844),(2100,743),(2100,958),(-100,996)],'#7d6c60',None,z=-42)
    for x in range(-120,2150,140):
        D.draw('shop_window_panel',[(x+5,840-x*.045),(x+131,835-x*.045),(x+132,942-x*.012),(x+5,947-x*.012)],'#82776f','#423740',4,z=-41)
    C.line('storefront_red_soffit',[(-100,839),(2100,738)],'#805854',9,z=-40)
    D.draw('street_pavement',[(-100,973),(2100,941),(2100,1300),(-100,1300)],'#24353e',None,z=-39)
    for y in [960,983,1020,1070,1160]:C.line('street_paving_joints',[(-100,y),(2100,y-36)],'#161f2e',3,z=-38)
    # Distant benches and spectators are articulated silhouettes.
    for x in [67,312,1160,1760]:
        D.draw('street_bench',[(x,913),(x+135,909),(x+138,952),(x,955)],'#1c2932','#101e2b',3,z=-35)
        for yy in [922,934]:C.line('bench_slats',[(x+5,yy),(x+132,yy-4)],'#42505a',2,z=-34)
    for i in range(35):
        x=i*57+13;y=948-(i%5)*4;s=4+(i%4)*1.5;D.draw('city_spectator_head',D.ellipse(x,y-s*8,s,s*1.2),'#6f7d81','#2c3743',1,z=-33)
        body=[(x-s*.8,y-s*6.8),(x-s*1.8,y-s*6.3),(x-s*2.4,y-s*4.1),(x-s*2.3,y-s*2.7),(x-s*1.7,y-s*2.8),(x-s*1.4,y-s*4.5),(x-s*.9,y-s*4.8),(x-s,y-s*2.2),(x-s*1.3,y+s*.7),(x-s*.5,y+s*.8),(x,y-s*1.4),(x+s*.5,y+s*.8),(x+s*1.3,y+s*.7),(x+s,y-s*2.2),(x+s*.9,y-s*4.8),(x+s*1.4,y-s*4.5),(x+s*1.7,y-s*2.8),(x+s*2.3,y-s*2.7),(x+s*2.4,y-s*4.1),(x+s*1.8,y-s*6.3),(x+s*.8,y-s*6.8)]
        D.draw('city_spectator_clothed_silhouette',body,['#63747c','#6b777b','#747b78','#5b6b73'][i%4],'#2c3743',1,z=-32.9)
        if i%6==0:C.line('city_spectator_cheering_arm',[(x-s*1.7,y-s*5.9),(x-s*3.0,y-s*8),(x-s*3.4,y-s*10)],'#6f7d81',s*.8,z=-32.8)
    rng=random.Random(1336)
    for tx,ty,r in [(170,775,130),(1390,655,215),(2030,659,186)]:
        C.line('native_tree_trunk',[(tx,987),(tx-8,ty),(tx+22,ty-85)],'#252d32',27,z=-31)
        for j in range(65):
            a=rng.uniform(0,math.tau);rr=rng.random()**.5*r;cx=tx+math.cos(a)*rr;cy=ty+math.sin(a)*rr*.58;rad=rng.uniform(18,50)
            pts=[(cx+math.cos(k*math.tau/9)*rad*rng.uniform(.8,1.2),cy+math.sin(k*math.tau/9)*rad*.7*rng.uniform(.8,1.2)) for k in range(9)]
            D.draw('native_tree_canopy',pts,rng.choice(['#1a3038','#1b3039','#21373d','#21353d']),None,z=-30+j*.005)
    # Leaning damaged upright reads behind the actor, not through its contour.
    D.draw('leaning_sign_support',[(1185,1200),(1390,719),(1416,725),(1225,1200)],'#4f423b','#222c35',4,z=-27)
    for x,y in [(70,696),(1543,571)]:
        C.line('streetlight_post',[(x-20,958),(x,y),(x+80,y-20)],'#242735',9,z=-28)
        D.draw('streetlight_head',[(x+68,y-23),(x+144,y-16),(x+147,y-5),(x+75,y-10)],'#8a7458','#2a2733',3,z=-27)
    for ob in set(bpy.data.objects)-start:ob.pass_index=1
    D.Z=0


def medium_pole(first,last):
    start=set(bpy.data.objects)
    T.gradient('native_metal_lamp_shaft',[(565,-150),(752,-150),(716,1300),(497,1300)],['#bf9c72','#7d7d80','#3c5661'],axis='X',low=-465,high=-200,z=0)
    C.line('lamp_left_edge',[(565,-150),(497,1300)],LINE,6,z=1)
    C.line('lamp_right_edge',[(752,-150),(716,1300)],LINE,6,z=1)
    C.line('lamp_long_specular',[(595,-150),(541,1300)],'#d6bc91',2,z=2,alpha=.6)
    C.line('lamp_blue_specular',[(706,-150),(669,1300)],'#79909a',1.3,z=2,alpha=.6)
    D.draw('lamp_join_band',[(545,365),(739,365),(739,382),(544,382)],'#3d434d',None,z=3,alpha=.75)
    # Metal stress scars become visible only after the first extension.
    scars=set(bpy.data.objects)
    for p in ['M623 674 L636 715 L628 779 L638 811 L620 848','M666 729 L656 762 L665 789 L651 822','M580 804 L592 825 L599 852 L586 875']:
        C.line('lamp_first_stress_line',p,'#323342',2.4,z=5)
    C.visible(set(bpy.data.objects)-scars,1336,last)
    return set(bpy.data.objects)-start


def medium_actor(first,last):
    start=set(bpy.data.objects);D.Z=9
    D.draw('protagonist_pants','M833 895 Q952 920 1049 899 L1072 1190 L831 1190 Z','#6c6c73',LINE,5)
    D.draw('protagonist_pants_light','M844 920 L925 941 L926 1190 L842 1190 Z','#8f8980',None)
    D.draw('protagonist_pants_shadow','M995 936 L1045 922 L1070 1190 L1019 1190 Z','#525965',None)
    C.line('protagonist_fly','M958 933 L954 1000 L943 1190',LINE,3)
    D.draw('native_skin_torso','M904 556 Q913 591 889 607 L825 621 Q801 622 786 649 L819 762 L836 888 Q948 915 1055 892 L1074 757 L1122 646 Q1102 622 1054 614 Q1010 604 1012 558 Z','#d2ceda',LINE,5)
    D.draw('native_torso_shadow','M1011 562 Q1008 602 1058 615 L1106 632 L1080 698 L1060 770 L1054 891 L1007 901 L1009 776 L1030 663 L1005 628 Z','#9896ae',None)
    D.draw('native_torso_neck_shade','M907 562 L1010 560 L1016 596 L937 585 L913 586 Z','#a7a0b7',None)
    C.line('native_collarbone','M866 624 Q899 624 920 637 M949 638 Q981 627 1011 634','#8e899e',3)
    C.line('native_pectoral','M829 695 Q861 740 911 726 M936 728 Q989 746 1026 711 M924 684 L921 746','#9993a8',2.6)
    C.line('native_abdomen_folds','M847 770 L866 782 M846 788 L865 798 M1004 775 L983 786 M1003 792 L984 802 M909 849 L915 859 L924 849','#9790a4',2.1)
    # Far arm remains pocketed throughout the motion.
    D.draw('native_pocketed_arm','M1084 627 Q1126 631 1143 675 L1175 797 Q1184 827 1166 845 L1058 933 L1030 906 L1117 816 L1096 758 L1068 712 Z','#cbc7d5',LINE,5)
    D.draw('native_pocketed_arm_shade','M1134 671 L1152 703 L1175 795 Q1188 824 1166 846 L1060 932 L1045 917 L1128 833 L1141 811 L1120 739 Z','#a09ab1',None)
    C.line('native_forearm_edge','M1136 745 L1150 795 L1134 826 L1054 909','#888297',2.5)
    C.line('native_arm_warm_rim','M1088 631 Q1131 648 1140 681 L1166 797 Q1174 817 1153 842 L1059 923','#eab979',3)
    D.draw('native_armband','M1090 703 Q1131 719 1160 698 L1168 727 Q1132 748 1098 731 Z','#87838c',LINE,4)
    for x in range(1103,1154,10):C.line('armband_marks',[(x,716),(x+3,730)],'#55515f',3)
    D.draw('armband_ribbon','M1158 712 L1172 710 L1211 740 L1202 755 L1186 744 L1170 723 L1164 728 Z','#292334',None)
    D.draw('armband_rivet',D.ellipse(1166,716,6,4),'#c6b38e',None)
    down='M815 622 Q789 625 779 654 L733 788 Q724 811 741 838 L803 904 L835 883 L780 807 L801 740 L828 690 Z'
    reaching='M815 622 Q785 622 771 650 L744 708 L704 739 L663 759 L670 798 L724 788 Q757 780 778 753 L815 700 L835 658 Z'
    full='M815 622 Q784 619 767 646 L728 704 L671 743 L639 756 L647 794 L686 783 Q739 769 764 746 L814 695 L834 656 Z'
    N.morph('native_reaching_arm',{first:down,1331:down,1334:reaching,1336:full,last:full},'#d6d0dc',LINE,5,130)
    shade0='M782 660 L761 756 L742 798 Q733 814 753 836 L811 899 L828 886 L773 810 L794 737 L815 673 Z'
    shade1='M791 641 L765 688 L741 729 L694 761 L652 778 L647 793 L686 782 Q741 769 765 746 L805 697 L817 665 Z'
    N.morph('native_reaching_arm_shade',{first:shade0,1331:shade0,1336:shade1,last:shade1},'#aaa3bb',None,0)
    warm0='M779 668 L734 790 Q723 810 744 839 L804 903';warm1='M796 628 Q774 638 755 675 L730 712 L674 752'
    N.morph('native_reaching_warm_edge',{first:warm0,1331:warm0,1336:warm1,last:warm1},None,'#edbd82',3,70,False)
    hand_down='M802 881 L834 865 L850 895 L829 913 L813 908 Z'
    hand_grip='M644 752 Q630 743 623 756 L619 770 L613 758 Q604 759 608 775 L601 766 Q592 768 600 786 L596 784 Q591 789 598 798 L614 808 L629 798 L649 792 Z'
    N.morph('native_medium_grip',{first:hand_down,1331:hand_down,1334:T.moved(hand_grip,22,-5),1336:hand_grip,last:hand_grip},'#ddd1ca',LINE,4,100)
    for x in [605,615,624]:
        ob=C.line('native_medium_finger_fold',[(x,771),(x+4,793)],'#777081',1.8);C.visible(ob,1336,last)
    D.draw('pants_waistband','M835 880 Q949 904 1056 887 L1055 919 Q941 934 831 909 Z','#6b6b71',LINE,3.5)
    for x,y in [(857,915),(1016,931)]:D.draw('pants_pocket_oval',D.ellipse(x,y,24,31,-20),'#77766f','#606269',2)
    C.line('pants_pocket_seam','M879 919 L890 945 M1015 956 L1031 973',LINE,2.5)
    hstart=set(bpy.data.objects);C.protag_head(1300,last,960,410,212,False);head=set(bpy.data.objects)-hstart
    # Warm left/cool right surface form is procedural in the head's local bounds.
    disc=next(o for o in head if o.name=='city_head_disc')
    ma=bpy.data.materials.new('lamp_head_native_surface');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*D.rgb('#e3cba9'),1);ramp.color_ramp.elements[1].color=(*D.rgb('#b4c0c9'),1);nt.links.new(sep.outputs['X'],ramp.inputs[0]);em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(ramp.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);disc.data.materials.clear();disc.data.materials.append(ma)
    right_brow=next(o for o in head if o.name.startswith('city_brow_right'))
    for frame,path in [(1324,'M951 344 Q980 347 1008 358'),(1364,'M951 344 Q980 347 1008 358'),(1387,'M951 346 Q980 341 1008 341')]:
        pts=D.resample(P(path),len(right_brow.data.splines[0].points),False)
        for pt,(x,y) in zip(right_brow.data.splines[0].points,pts):pt.co=(*D.xyz((x,y),0),1);pt.keyframe_insert('co',frame=frame)
    for ob in list(head):
        if ob.name.startswith('city_mouth'):bpy.data.objects.remove(ob,do_unlink=True);head.remove(ob)
    neutral='M903 480 L945 482 L946 488 L904 487 Z';talk='M901 473 Q924 461 944 477 Q940 505 924 510 Q908 499 901 473 Z';smile='M893 474 Q920 495 951 473 Q939 499 909 491 Z'
    mouth=N.morph('pole_actor_mouth',{first:neutral,1327:talk,1336:talk,1339:smile,last:smile},LINE,None,0,60);head.add(mouth)
    h=C.group('pole_actor_head_pose',head,(960,410));C.pose(h,[(first,960,410,.78,-3),(1336,967,410,.78,-3),(1339,967,410,.78,0),(last,967,410,.78,0)])
    return set(bpy.data.objects)-start


def little_chips(first,last):
    rng=random.Random(1340)
    for j in range(18):
        x=rng.uniform(580,705);y=rng.uniform(682,876);r=rng.uniform(2,8);before=set(bpy.data.objects)
        D.draw('pole_medium_native_chip',[(x-r,y-r),(x+r,y-r*.3),(x+r*.5,y+r),(x-r*.9,y+r*.3)],rng.choice(['#c0b9a4','#b9c4c2','#6e7884']),LINE,.7,z=60+j*.01)
        ob=next(iter(set(bpy.data.objects)-before));visible_start=1336+j%5;C.visible(set(bpy.data.objects)-before,visible_start,last)
        for o in set(bpy.data.objects)-before:
            o.location.x=0;o.location.y=0;o.keyframe_insert('location',frame=visible_start);o.location.x=rng.uniform(-55,35);o.location.y=-rng.uniform(65,180);o.keyframe_insert('location',frame=last)


def pole_medium(close=False):
    a,b=(1364,1387) if close else (1324,1363);start=set(bpy.data.objects)
    street_background();medium_pole(a,b);medium_actor(1324,1387 if close else 1363);little_chips(a,b)
    if close:
        # Explicit new camera projection for the close-up; source neutral mouth
        # and lowered eyes are independently keyed after the previous smile.
        mouth=next(o for o in bpy.data.objects if o.name=='pole_actor_mouth')
        neutral=P('M903 480 L945 482 L946 488 L904 487 Z')
        pp=D.resample(neutral,len(mouth.data.splines[0].points),True)
        for pt,(x,y) in zip(mouth.data.splines[0].points,pp):pt.co=(*D.xyz((x,y),0),1);pt.keyframe_insert('co',frame=1364);pt.keyframe_insert('co',frame=1387)
        g=C.group('pole_close_camera',set(bpy.data.objects)-start,(967,410));C.pose(g,[(1364,973,504,2.12,0),(1387,973,504,2.13,0)])
    else:
        g=C.group('pole_medium_camera',set(bpy.data.objects)-start,(960,540));C.pose(g,[(1324,960,540,1,0),(1363,934,535,1.035,0)])


def hero_reaction():
    C.feed_bg([(-200,-200),(2200,-200),(2200,1300),(-200,1300)],-30)
    start=set(bpy.data.objects);B.front_actor();obs=set(bpy.data.objects)-start
    root=next(o for o in obs if o.name=='medium_hero_camera_push');root.animation_data_clear()
    for ob in obs:
        if ob.data and ob.data.animation_data and ob.data.animation_data.action:
            for fc in ob.data.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    for pt in [kp.co,kp.handle_left,kp.handle_right]:pt.x=1388+(pt.x-600)*2.625
        if ob!=root and ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    for pt in [kp.co,kp.handle_left,kp.handle_right]:pt.x=1388+(pt.x-600)*2.625
    C.pose(root,[(1388,787,320,1,0),(1409,922,320,.98,0)])
    for x,y,r in [(1802,550,230),(1770,981,180)]:B.soft_glow('soft_broadcast_atmosphere',x,y,r,'#647a93',.15,1).location.z=-25
    T.floating_shards(1388,1409,count=12,small=True)


def close_city():
    start=set(bpy.data.objects);T.gradient('grip_dark_city',[(-200,-200),(2200,-200),(2200,1300),(-200,1300)],['#1c2434','#252738'],z=-50)
    rng=random.Random(1410)
    for j in range(30):
        x=rng.uniform(-100,2000);y=rng.uniform(-100,1200);w=rng.uniform(80,360);h=rng.uniform(15,50);D.draw('out_of_focus_native_windows',[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],rng.choice(['#4d4c4b','#72644e','#504d48','#383e49']),None,z=-49+j*.01)
    for ob in set(bpy.data.objects)-start:ob.pass_index=1


def compressed_hand(first,last,damaged=False):
    before=set(bpy.data.objects);D.Z=1
    T.gradient('grip_lamp_metal',[(307,-200),(1010,-200),(1154,1300),(367,1300)],['#b5a287','#b7a58a','#344b5a'],axis='X',low=-620,high=120,z=1)
    C.line('grip_pole_left_edge',[(307,-200),(367,1300)],LINE,7,z=2);C.line('grip_pole_right_edge',[(1010,-200),(1154,1300)],LINE,7,z=2)
    D.draw('pole_blue_shadow',[(790,-200),(1010,-200),(1154,1300),(900,1300)],'#374d5a',None,z=2.1)
    C.line('upper_pole_seam','M333 406 Q517 298 814 307 Q1005 302 1073 359',LINE,7,z=3)
    C.line('lower_pole_seam','M355 810 Q680 735 1098 752',LINE,6,z=3)
    C.line('upper_seam_light','M822 314 Q997 307 1065 359','#e4d4b4',2,z=3.1)
    if damaged:
        upper='M420 335 Q444 293 504 286 L660 260 Q741 247 807 261 Q877 253 909 281 Q944 308 930 335 Q917 355 882 350 L790 346 L713 356 L656 352 L644 370 L585 365 L526 371 L479 380 Q443 393 424 375 Z'
        lower='M442 780 Q472 754 513 762 L573 744 L637 752 L690 760 L746 744 Q795 759 842 769 L889 780 L877 812 Q850 846 805 837 L751 829 L685 841 L624 840 L564 846 L499 843 Q449 850 439 817 Z'
        for nm,p in [('upper',upper),('lower',lower)]:
            D.draw('crumpled_pole_'+nm+'_lip',p,'#b9a78d',LINE,5,z=6)
        D.draw('upper_metal_fold_shadow','M429 363 L512 337 L585 331 L673 309 L735 318 L786 306 L851 291 L915 293 Q947 320 925 338 L881 348 L791 343 L713 354 L655 350 L645 367 L587 363 L522 369 L480 380 Z','#3d5561',None,z=6.1)
        D.draw('lower_metal_fold_shadow','M459 825 L518 811 L574 820 L627 808 L694 816 L741 802 L785 812 L841 790 L879 789 Q876 819 846 831 L804 837 L752 828 L685 840 L625 838 L567 845 L499 843 Z','#3c525f',None,z=6.1)
    # Dorsum, wrist and forearm are one continuous authored silhouette.
    palm='M939 384 Q975 381 998 418 L1040 447 L1228 494 L1445 534 L1980 647 L2010 897 L1870 884 Q1751 919 1596 865 L1266 762 Q1185 730 1143 730 Q1102 741 1087 780 Q1065 814 1015 824 L961 852 Q943 887 895 902 Q861 914 831 887 Q799 866 821 828 Q842 798 880 780 L925 751 Q958 727 942 702 L920 689 L919 426 Z'
    D.draw('protagonist_gripping_hand',palm,'#f0d0af',LINE,7,z=10)
    shade='M958 406 Q977 413 996 432 L1055 483 L1108 543 L1164 513 L1199 545 L1231 540 L1263 626 L1309 662 L1355 613 L1393 646 L1420 620 L1471 676 L1499 783 Q1526 814 1551 786 L1621 695 Q1640 675 1661 710 L1710 796 L1762 751 Q1797 739 1823 772 L1880 792 L2009 813 L2010 895 L1868 882 Q1752 918 1597 862 L1267 760 Q1190 731 1142 730 Q1103 741 1088 780 Q1064 814 1015 824 L963 851 Q943 887 895 902 Q862 913 831 887 L862 849 L905 829 L943 778 L948 729 L921 689 L920 431 Z'
    D.draw('hand_cool_cel_shadow',shade,'#8588a5',None,z=10.1)
    # Finger roots remain open and merge into the palm; separate nails face camera.
    D.Z=12
    for i,(bx,by,length,thick) in reversed(list(enumerate([(957,401,303,91),(950,491,371,101),(933,582,408,105),(930,672,371,101)]))):
        base,sh,nail=N.close_finger(bx,by,length,0,thick)
        mirror=lambda pts:[(2*bx-x,y) for x,y in pts]
        base,sh,nail=mirror(base),mirror(sh),mirror(nail)
        compressed=[(x+((bx-x)/length)*(-7 if damaged else 0),y+(i-1.5)*(1.6 if damaged else 0)) for x,y in base]
        N.morph('pole_gripping_finger_'+str(i),{first:base,last:compressed},'#f0d0af',None,0,100)
        N.morph('pole_finger_open_root_ink_'+str(i),{first:base,last:compressed},None,LINE,5.5,100,False)
        D.draw('pole_finger_cel_shadow_'+str(i),sh,'#8588a5',None)
        D.draw('pole_finger_nail_'+str(i),nail,'#ead0c7','#8e7682',2.5)
    # Continuous back of hand masks anatomical finger roots, preserving open seams.
    D.draw('hand_dorsum_continuity','M943 386 Q978 384 998 420 L1041 448 L1100 474 L1151 538 L1119 653 L1085 741 L1014 784 L944 780 L956 734 L938 695 L922 689 Q949 655 933 625 Q943 595 941 561 Q955 529 947 500 Q964 468 954 440 Z','#8588a5',None)
    D.draw('thumb_warm_upper_plane','M944 765 Q911 767 871 793 Q821 824 810 856 Q810 880 833 895 L864 878 L893 860 L908 828 L930 800 L973 776 Z','#f0d0af',None)
    D.draw('thumb_nail','M842 851 Q861 837 887 842 Q903 855 890 868 L860 889 Q837 890 826 877 Q822 863 842 851 Z','#e7c7c4','#8e7482',3)
    for p in ['M1008 448 L1114 514','M978 503 L1107 548','M960 571 L1109 577','M960 648 L1105 607']:
        C.line('native_dorsal_tendon',p,'#646d89',2)
    # Curled metal flakes around the four finger indentations are distinct from nails.
    if damaged:
        for j,(x,y,w) in enumerate([(626,427,115),(588,521,126),(568,625,117),(610,733,151),(842,912,96)]):
            D.draw('native_curling_metal_flake',C.P(f'M{x-w*.5} {y} Q{x-w*.4} {y-22} {x+w*.3} {y-17} Q{x+w*.6} {y-12} {x+w*.5} {y+5} Q{x} {y+32} {x-w*.5} {y+7} Z'),'#a99e89',LINE,3)
            C.line('curling_flake_cool_edge',[(x-w*.4,y+6),(x,y+10),(x+w*.4,y+1)],'#435966',8)
    # Brittle paint cracks grow independently from the moving finger surfaces.
    for j,p in enumerate(['M480 326 L494 346 L508 371 L526 382','M592 270 L605 300 L599 317 L616 335','M691 234 L705 259 L692 289 L704 311','M452 455 L475 473 L499 478','M472 516 L466 546 L478 573 L480 604','M490 661 L504 703 L516 727','M544 730 L531 757 L553 774','M589 771 L580 795 L574 824','M702 774 L709 799 L712 832','M824 766 L849 793 L829 814']):
        ob=C.line('native_metal_stress_crack',p,'#3c373c',2,z=45)
        if not damaged and j>2:C.visible(ob,last+1,last+2)
    return set(bpy.data.objects)-before


def grip_particles(first,last):
    rng=random.Random(first)
    for j in range(27):
        x=rng.uniform(450,740);y=rng.uniform(330,860);sz=rng.uniform(2,7);start=set(bpy.data.objects)
        D.draw('native_grip_paint_chip',[(x-sz,y-sz),(x+sz,y-sz*.5),(x+sz*.5,y+sz),(x-sz*.8,y+sz*.3)],rng.choice(['#d6c5ae','#aebac0','#f0e2c9']),LINE,.6,z=55+j*.01)
        for ob in set(bpy.data.objects)-start:
            C.visible(ob,first+j%4,last);ob.location=(0,0,ob.location.z);ob.keyframe_insert('location',frame=first);ob.location.x=rng.uniform(-20,35);ob.location.y=-rng.uniform(30,120);ob.keyframe_insert('location',frame=last)


def flash_materials(objects,first):
    mats=[]
    for nm,colors in [('fill',['#202331','#e2c88f']),('line',['#e2c88f','#202331'])]:
        ma=bpy.data.materials.new('NATIVE_SQUEEZE_'+nm);ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0])
        for f,col in [(first,colors[0]),(first+1,colors[1])]:em.inputs[0].default_value=(*D.rgb(col),1);em.inputs[0].keyframe_insert('default_value',frame=f)
        mats.append(ma)
    for ob in objects:
        if ob.type not in ('CURVE','MESH'):continue
        ink=ob.type=='CURVE' and ob.data.bevel_depth>0
        ob.data.materials.clear();ob.data.materials.append(mats[1 if ink else 0])


def grip(first,last,damaged=False,zoom=False,flash=False):
    start=set(bpy.data.objects)
    if not flash:close_city()
    else:D.draw('native_flash_flat_background',[(-500,-500),(2500,-500),(2500,1500),(-500,1500)],'#202331',None,z=-50)
    compressed_hand(first,last,damaged)
    if first==1416:
        for ob in set(bpy.data.objects)-start:
            if ob.name.startswith(('crumpled_pole_','upper_metal_fold_shadow','lower_metal_fold_shadow','native_curling_metal_flake','curling_flake_cool_edge')):C.visible(ob,1417,1417)
    if not flash:grip_particles(first,last)
    obs=set(bpy.data.objects)-start
    if flash:flash_materials(obs,first)
    g=C.group('native_grip_camera',obs,(800,550))
    if first==1418:C.pose(g,[(1418,800,550,1,0),(1435,798,550,1.02,0),(1436,760,530,1.28,0),(1447,760,530,1.28,0)])
    elif zoom:C.pose(g,[(first,760,530,1.28,0),(last,760,530,1.29,0)])
    else:C.pose(g,[(first,800,550,1,0),(last,800,550,1,0)])


def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    a,b={56:(1324,1363),57:(1364,1387),58:(1388,1409),59:(1410,1415),60:(1416,1417),61:(1418,1447),62:(1448,1449),63:(1450,1455)}[shot]
    if shot==56:pole_medium(False)
    elif shot==57:pole_medium(True)
    elif shot==58:hero_reaction()
    else:grip(a,b,shot>=60,shot>=62,shot in (60,62))
    D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round((14 if shot>=59 else 3)*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.3
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' or shot in (60,62) else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);frames=D.parse_frames(args.frames)
    if any(not 1324<=f<=1455 for f in frames):raise ValueError('Lamp route covers1324..1455')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b in [(56,1324,1363),(57,1364,1387),(58,1388,1409),(59,1410,1415),(60,1416,1417),(61,1418,1447),(62,1448,1449),(63,1450,1455)]:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        t=time.monotonic();scene=build(args,shot);build_time=time.monotonic()-t
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True);receipts.append({'source_frame':f,'shot':shot,'output':scene.render.filepath,'render_seconds':time.monotonic()-t,'build_seconds':build_time,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    receipt={'schema':'gravity-opening-lamp/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'entry_sha256':hashlib.sha256(HERE.read_bytes()).hexdigest(),'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'LAMP_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('LAMP_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))
if __name__=='__main__':main()
