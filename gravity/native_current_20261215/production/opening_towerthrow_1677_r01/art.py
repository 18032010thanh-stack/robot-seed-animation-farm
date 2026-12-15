"""Native roof, window and profile hero for source1677..1834."""
from pathlib import Path
import importlib.util,math,random
import bpy
ROOT=Path(__file__).resolve().parent.parent
sp=importlib.util.spec_from_file_location('shared_lampfight_native_art',ROOT/'opening_lampfight_1456_r01/art.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
C=A.C;D=A.D;T=A.T;B=A.B;N=A.N;P=A.P;LINE=A.LINE

def profile_hero(first,last):
    before=set(bpy.data.objects);D.Z=4
    C.line('window_halo_outline',D.ellipse(787,527,195,198),'#d7bd79',3,z=3,alpha=.58)
    D.draw('window_hero_gold_cape','M665 712 Q622 742 543 839 L339 1044 L371 1200 L702 1200 L760 864 Z','#b08239',LINE,5)
    D.draw('window_cape_shade','M646 749 L602 874 L401 1103 L376 1200 L340 1200 L341 1046 L542 839 Z','#79603c',None)
    C.line('window_cape_fold','M635 795 Q544 939 398 1095','#d0a95d',4)
    D.draw('window_hero_back_torso','M682 692 Q735 679 800 699 L961 735 Q1062 738 1157 788 L1205 904 L1075 945 L1058 1200 L670 1200 L634 937 L606 815 Q615 739 682 692 Z','#d9d5c9',LINE,5)
    D.draw('window_hero_back_shadow','M699 722 Q759 723 807 762 L851 832 L883 1200 L677 1200 L644 1019 L635 906 L608 812 Q616 757 652 732 Z','#acabb8',None)
    D.draw('window_hero_far_sleeve','M638 737 Q577 719 551 760 L501 806 L454 750 L428 767 L473 864 Q493 898 534 878 L611 834 L660 803 Z','#e4d8bd',LINE,4)
    D.draw('window_far_arm_shade','M638 747 L605 796 L530 851 L496 843 L451 766 L428 767 L473 864 Q493 898 534 878 L611 834 L660 803 Z','#8b8ba4',None)
    D.draw('window_hero_near_sleeve','M969 735 Q1041 736 1145 781 L1248 844 L1237 947 L1169 987 L1129 895 L1056 881 L995 851 Z','#e4ddcb',LINE,4)
    D.draw('window_near_sleeve_shadow','M1049 751 Q1121 767 1173 803 L1226 847 L1214 886 L1162 889 L1134 875 L1077 846 Z','#a4a8b8',None)
    C.line('window_back_gold_pipe','M704 723 Q675 858 701 1200','#d5b873',4)
    C.line('window_back_shoulder_seam','M671 768 Q791 816 957 774',LINE,3)
    C.line('window_back_fabric_folds','M777 875 Q789 932 780 1008 M893 863 Q927 918 955 913 M957 1010 L902 1097 M692 1071 L756 1104','#9b94a3',3)
    # Both palms press against the unseen glass; fingers are individual curves.
    for side,cx,cy,ss,aa in [('left',431,763,.76,155),('right',1242,923,1.12,172)]:
        start=set(bpy.data.objects);B.hanging_hand('window_'+side+'_open_palm',cx,cy,ss,aa);hand=set(bpy.data.objects)-start
        g=C.group('window_'+side+'_palm',hand,(cx,cy));C.pose(g,[(first,cx,cy,1,0),(last,cx,cy,1,0)])
    D.draw('window_hero_neck','M758 625 L888 622 L901 684 L954 719 L820 750 L700 711 L761 682 Z','#cfb687',LINE,4)
    D.draw('window_hero_profile_face','M740 462 Q764 411 816 416 Q869 421 891 461 L898 492 L924 514 L928 532 L909 542 L937 552 Q958 576 945 612 L928 638 L922 668 Q885 698 835 675 L785 665 Q751 634 744 591 Z','#d7bc86',LINE,4)
    D.draw('window_profile_face_shadow','M742 466 Q751 523 789 552 L800 604 L833 650 L877 678 L834 675 L785 665 Q752 635 744 591 Z','#b39776',None)
    D.draw('window_profile_bright_cheek','M829 477 Q868 464 890 490 L899 513 L884 541 L912 561 L898 608 L920 637 L912 656 L877 661 L845 637 L822 599 Z','#e5cb99',None)
    D.draw('window_profile_hair','M744 574 Q707 537 715 483 Q715 430 766 405 Q817 378 863 421 Q887 443 889 477 L869 469 L862 481 L848 467 L840 482 L830 465 L819 483 L807 470 L797 486 L780 476 L766 513 L760 555 Z','#a79c79',LINE,4)
    D.draw('window_hair_shadow','M738 432 Q713 464 716 501 Q719 539 743 574 L760 555 L759 500 L774 445 Z','#766e62',None)
    C.line('window_hair_warm_rim','M734 452 Q751 414 789 409 Q828 403 860 429','#eed397',4)
    for p in ['M792 417 L782 459','M811 419 L801 467','M832 425 L820 469','M849 436 L838 466','M865 449 L851 470']:C.line('window_hair_groove',p,'#d3c095',2)
    D.draw('window_profile_ear','M767 553 Q750 536 746 554 Q746 579 764 592 L777 579 Z','#c3a47e',LINE,2.8)
    C.line('window_profile_ear_fold','M759 551 Q749 559 760 578','#866a60',1.7)
    N.morph('window_profile_brow',{first:'M815 484 Q842 463 870 484',last:'M815 477 Q841 460 870 478'},None,'#645a4c',6,45,False)
    D.draw('window_profile_eye','M819 498 Q837 478 863 497 Q848 514 823 511 Z','#f3e4bd',LINE,2)
    D.draw('window_profile_iris',D.ellipse(849,497,5,7),'#363441',None)
    C.line('window_profile_nose','M876 489 L878 518 L901 532 L889 543 L879 538','#81705c',2.7)
    N.morph('window_profile_panic_mouth',{first:'M894 558 Q915 551 928 563 L935 588 Q928 610 908 614 L895 592 Z',last:'M894 555 Q918 549 934 568 L937 593 Q927 620 905 617 L891 591 Z'},'#5a4b43',LINE,2.8,65)
    D.draw('window_profile_teeth','M896 558 Q914 554 928 564 L929 574 L898 569 Z','#eee0be',None)
    C.line('window_profile_cheek_fold','M873 550 Q866 570 881 587 M879 632 L907 643','#9d866b',2)
    D.draw('window_hero_high_collar','M743 676 Q804 711 902 678 L957 720 Q821 750 697 716 Z','#d0ced1',LINE,4)
    C.line('window_hero_collar_rim','M706 713 Q814 739 944 716','#a0a1b3',3)
    return C.group('native_window_hero',set(bpy.data.objects)-before,(820,820)),set(bpy.data.objects)-before

def blue_window(first,last,hero=True):
    A.sky(first,last)
    # Deep blue transparent glazing, native pane highlights and a visible sill.
    D.draw('native_blue_glazing',[(-5000,-4000),(6000,-4000),(6000,4000),(-5000,4000)],'#10264d',None,z=-80,alpha=.62)
    for j in range(18):
        y=810+j*18;C.line('far_city_light_grid',[(-200,y),(2200,y+30)],'#8a8ba1',.8,z=-77,alpha=.23)
    if hero:
        h,obs=profile_hero(first,last);C.pose(h,[(first,820,1550,.95,-5),(1681,820,1550,.95,-5),(1685,820,840,.95,0),(last,820,840,1.02,0)]);C.visible(obs,1682,last)
    for j,x in enumerate([248,1310]):
        D.draw('blue_window_deep_post',[(x,-2400),(x+180,-2400),(x+153,3000),(x-30,3000)],'#14233d',LINE,3,z=90)
        D.draw('blue_window_post_lit_edge',[(x+165,-2400),(x+180,-2400),(x+153,3000),(x+140,3000)],'#4d4c61',None,z=91)
        rng=random.Random(j+1677)
        for k in range(14):
            xx=x+rng.uniform(15,135);yy=rng.uniform(-80,1150);C.line('painted_post_scuff',[(xx,yy),(xx+40,yy+8),(xx+55,yy+1)],'#31415b',2,z=92)
    D.draw('left_blue_office_wall',[(-5000,-4000),(253,-4000),(241,4000),(-5000,4000)],'#202d4b',None,z=93)
    D.draw('window_cross_rail',[(-5000,1235),(6000,1235),(6000,1290),(-5000,1290)],'#203351',LINE,3,z=94)
    for j,p in enumerate(['M421 427 L552 406 L531 553 L586 624 L655 658 L663 801 L720 878','M1255 290 L1296 489 L1210 563 L1067 578 L1040 695 L932 734','M657 801 L619 910 L721 961 L807 1037 L827 1200','M932 734 L910 849 L1007 892 L1026 1018 L1146 1077','M431 689 L531 615 L1067 578','M655 658 L795 621 L932 734']):
        ob=C.line('native_cracked_glass',p,'#d0cbd0',2.2,z=97+j*.01,alpha=.68);C.visible(ob,1687,last)
    for q in [[(427,-100),(540,-100),(785,1230),(663,1230)],[(1010,-100),(1117,-100),(1390,1230),(1270,1230)]]:
        D.draw('window_soft_vertical_reflection',q,'#8a91ad',None,z=96,alpha=.11)
    glow=B.soft_glow('glass_breath_haze',850,680,500,'#e9d6ad',.18,1);glow.location.z=95;C.visible(glow,1687,last)

def rooftop(first,last,rear=False):
    before=set(bpy.data.objects);A.sky(first,last,True)
    rng=random.Random(1765)
    for j in range(15):
        x=j*160-230;y=620+rng.uniform(-130,110);h=600-y
        A.facade('roof_distant_city',[(x,y),(x+155,y-10),(x+155,1200),(x,1200)],8,20,-77,j+1765,j%4==0)
    # A lit civic roof and a taller red-brick building establish this rooftop.
    A.facade('roof_red_block',[(1110,445),(1620,420),(1620,1000),(1110,1000)],10,14,-66,1770)
    D.draw('red_building_roof_triangle',[(1090,447),(1360,85),(1650,425)],'#2b4b59',LINE,4,z=-65)
    D.draw('civic_roof_front',[(-150,790),(830,734),(825,905),(-150,960)],'#333a50',LINE,4,z=-64)
    for j in range(27):
        x=-120+j*35;D.draw('civic_lit_window',[(x,809-x*.05),(x+15,808-x*.05),(x+15,876-x*.05),(x,877-x*.05)],'#c9b995',None,z=-63)
    C.line('civic_roof_light',[(-150,782),(830,726)],'#f6edc3',8,z=-62)
    # Projected roof slabs and fascia are authored for this camera view.
    top=[(-400,900),(1680,790),(2380,1040),(210,1370)] if rear else [(-300,780),(2300,780),(2300,1300),(-300,1300)]
    D.draw('native_rooftop_surface',top,'#304451',None,z=-20)
    for j in range(15):
        x=-300+j*175;C.line('roof_surface_long_seam',[(x,780),(x+100,1400)],'#596976',2,z=-19)
    for y in [930,1004,1117,1280]:C.line('roof_surface_transverse_seam',[(-300,y),(2300,y-20)],'#172b3c',3,z=-19)
    rng=random.Random(1766)
    for j in range(34):
        x=rng.uniform(-100,2100);y=rng.uniform(980,1320);w=rng.uniform(40,190);h=rng.uniform(20,65)
        q=[(x-w*.6,y-h*.3),(x+w*.6,y-h*.5),(x+w*.3,y+h),(x-w*.4,y+h*.6)]
        D.draw('roof_fractured_slab',q,'#484a55',LINE,3,z=-15+j*.001)
        D.draw('roof_exposed_break',[(q[2][0],q[2][1]),(q[3][0],q[3][1]),(q[3][0],q[3][1]+21),(q[2][0],q[2][1]+21)],'#695a60',LINE,2,z=-14+j*.001)
        C.line('roof_radiating_crack',[(x-w,y-h),(x-10,y),(x+w*.7,y+h*1.4)],'#172434',4,z=-13+j*.001)
    D.draw('roof_near_fascia',[(-300,1295),(2300,1275),(2300,1400),(-300,1400)],'#4c5267',LINE,5,z=-10)
    # Source flag: off-white field with one broad ochre horizontal stripe.
    flag_before=set(bpy.data.objects)
    C.line('roof_flagpole',[(750,970),(776,476)],'#8b94a2',5,z=0)
    flag0='M775 480 Q708 466 661 492 Q614 503 554 483 L547 615 Q611 638 662 614 Q713 592 771 614 Z'
    flag1='M775 480 Q713 505 662 479 Q611 467 550 493 L547 622 Q607 596 661 623 Q713 647 770 614 Z'
    N.morph('native_roof_flag',{first:flag0,last:flag1},'#d9d7cb','#9094a0',2,100)
    stripe0='M773 524 Q708 510 660 536 Q612 548 552 528 L550 570 Q613 594 662 569 Q714 547 772 571 Z'
    stripe1='M773 523 Q713 548 662 522 Q610 510 550 536 L549 580 Q609 553 660 580 Q713 603 771 570 Z'
    N.morph('roof_flag_gold_stripe',{first:stripe0,last:stripe1},'#c69d45',None,0,100)
    for ob in set(bpy.data.objects)-flag_before:ob.location.y+=150
    return set(bpy.data.objects)-before

def bright_shaft(first,last,position_keys=None,base=True):
    before=set(bpy.data.objects)
    p,obs=A.shaft(first,last,(-250,185),(1900,285),81,False,z=30);C.pose(p,[(first,825,235,1,0),(last,825,235,1,0)])
    D.draw('roof_shaft_bright_upper_face',[(-250,104),(1900,234),(1900,263),(-250,142)],'#b3bfd4',LINE,3,z=31.2)
    D.draw('roof_shaft_cool_lower_face',[(-250,142),(1900,263),(1900,336),(-250,265)],'#6c718c',LINE,3,z=31.1)
    C.line('roof_shaft_white_specular',[(-250,128),(1900,247)],'#e0e4f0',10,z=31.3)
    for x in [468,1765]:D.draw('roof_shaft_square_collar',[(x,128+x*.055),(x+42,130+x*.055),(x+24,326+x*.055),(x-18,324+x*.055)],'#6a6e83',LINE,3,z=32)
    if base:
        D.draw('roof_giant_concrete_base',[(1780,60),(2390,-160),(2390,800),(1780,760)],'#8a8ba0',LINE,4,z=26)
        D.draw('roof_base_dark_side',[(1780,320),(2380,100),(2380,510),(1780,660)],'#56586d',None,z=27)
        for x,y in [(1867,188),(2051,590),(2250,480)]:D.draw('roof_foundation_hole',D.ellipse(x,y,11,13),'#474a63',None,z=28)
    g=C.group('roof_native_lamp_assembly',set(bpy.data.objects)-before,(1000,235));C.pose(g,position_keys or [(first,1000,235,1,0),(last,1000,235,1,0)]);return g,set(bpy.data.objects)-before

def rooftop_actor(first,last,mode='side',keys=None):
    g,obs=A.protagonist(first,last,mode,'walk',(1020,600),.70,expression='bored')
    if mode!='rear':
        for ob in obs:
            if any(k in ob.name for k in ['city_eye','city_brow','city_mouth','city_glint']):ob.location.x=-75;ob.scale.x=.60
    h=next(o for o in obs if o.name.startswith('protag_head_rig'))
    for f in [first,last]:
        h.scale=(.55,.55,1);h.keyframe_insert('scale',frame=f)
    for ob in obs:
        if ob.name.startswith('protag_near_arm'):ob.location.z+=40
        elif ob.name.startswith(('native_curled_gripping_hand','grip_finger_knuckle')):ob.location.z+=18
    C.pose(g,keys or [(first,1020,600,.70,0),(last,1080,680,.82,0)])
    return g,obs


def fine_portrait_tower(first,last,keys):
    g,obs=A.portrait_tower(first,last,keys)
    for ob in list(obs):
        if ob.name.startswith(('portrait_tower_mullion','portrait_tower_horizontal_grid')):bpy.data.objects.remove(ob,do_unlink=True)
    before=set(bpy.data.objects)
    for x in range(620,1350,9):C.line('fine_native_portrait_mullion',[(x,75),(x,1190)],'#4d4c57',1.15,z=65)
    for y in range(80,1200,12):C.line('fine_native_portrait_crossbar',[(620,y),(1348,y)],'#5c5760',1.15,z=65.1)
    for ob in set(bpy.data.objects)-before:
        ob.parent=g;ob.location.x-=24;ob.location.y+=90
    return g

def rear_rooftop(first,last):
    before=set(bpy.data.objects);A.sky(first,last,False)
    # Left skyline remains visible beneath the diagonal roof edge.
    rng=random.Random(1793)
    for j,(x,y,w,h) in enumerate([(-400,560,220,700),(-150,460,250,900),(100,480,310,850),(430,620,230,650),(320,420,200,730),(650,500,170,700),(850,555,240,700),(1090,460,250,850)]):
        A.facade('rear_roof_distant_block',[(x,y),(x+w,y-25),(x+w,y+h),(x,y+h)],max(7,int(w/20)),max(15,int(h/25)),-75+j*.01,1793+j)
    A.facade('left_near_red_block',[(-320,725),(217,655),(245,1450),(-320,1450)],18,28,-58,1811)
    A.facade('left_near_red_side',[(217,655),(390,720),(418,1450),(245,1450)],7,28,-57,1812)
    D.draw('left_building_rooftop',[(-320,725),(-80,615),(217,655),(390,720),(245,755)],'#755f60',LINE,3,z=-56)
    # Lit avenue glimpsed between towers, perspective street lamps and markings.
    D.draw('rear_roof_avenue',[(395,650),(520,650),(655,1500),(430,1500)],'#16293c',None,z=-55)
    for y in range(760,1500,85):
        D.draw('distant_avenue_light',D.ellipse(450+(y-700)*.08,y,18+(y-700)*.02,4),'#caa476',None,z=-54)
        C.line('distant_avenue_lane',[(493+(y-700)*.07,y),(495+(y-700)*.07,y+28)],'#a39a8f',2,z=-54)
    # Camera-specific projected roof, left edge and vertical face.
    top=[(640,620),(2010,410),(2400,1080),(1480,1500)]
    D.draw('rear_native_roof_surface',top,'#293e4c',LINE,3,z=-20)
    D.draw('rear_roof_vertical_fascia',[(640,620),(1480,1500),(1390,1500),(620,695)],'#5c6074',LINE,4,z=-19)
    D.draw('rear_roof_deep_side',[(620,695),(1390,1500),(1190,1600),(620,1500)],'#34364e',LINE,4,z=-18)
    C.line('rear_roof_lit_edge',[(647,637),(1490,1500)],'#a6adb6',11,z=-17)
    for j in range(8):
        t=(j+1)/9;C.line('rear_roof_depth_seam',[(640+1370*t,620-210*t),(1480+920*t,1500-420*t)],'#112b3b',4,z=-16)
    for j in range(1,8):
        t=j/8;C.line('rear_roof_cross_seam',[(640+840*t,620+880*t),(2010+390*t,410+670*t)],'#60717b',2,z=-16)
    rng=random.Random(1819)
    for j in range(29):
        x=rng.uniform(820,2300);y=rng.uniform(760,1280);w=rng.uniform(30,140);h=rng.uniform(12,70)
        q=[(x-w,y-h),(x+w*.8,y-h*.8),(x+w*.5,y+h),(x-w*.6,y+h*.6)]
        D.draw('rear_roof_faceted_rubble',q,'#6b5c68',LINE,2.8,z=-10+j*.002)
        D.draw('rear_roof_rubble_shadow',[(x-w,y-h),(x+w*.5,y+h),(x-w*.6,y+h*.6)],'#36364c',None,z=-9.8+j*.002)
        C.line('rear_roof_irregular_crack',[(x-w*1.3,y-h),(x-15,y),(x+w*1.1,y+h*1.5)],'#102435',4,z=-9.5+j*.002)
    # Far civic building and flag above the roof, not an invented red triangle.
    A.facade('rear_civic_building',[(1440,475),(2320,320),(2320,710),(1440,650)],30,10,-29,1833)
    C.line('rear_civic_roof_light',[(1410,468),(2350,310)],'#f1e7bb',9,z=-28)
    C.line('rear_flagpole',[(1780,580),(1817,86)],'#94a2ae',5,z=-12)
    N.morph('rear_roof_native_flag',{first:'M1815 88 Q1769 99 1735 81 Q1692 74 1640 96 L1639 221 Q1683 200 1728 217 Q1769 234 1807 213 Z',last:'M1815 88 Q1769 72 1735 91 Q1692 107 1640 89 L1639 218 Q1683 235 1728 214 Q1769 196 1807 213 Z'},'#e2dfcd',LINE,1.6,100)
    N.morph('rear_flag_gold_stripe',{first:'M1813 130 Q1769 141 1734 123 Q1691 116 1640 138 L1640 178 Q1683 157 1730 174 Q1770 192 1810 171 Z',last:'M1813 130 Q1769 114 1734 133 Q1691 149 1640 131 L1640 175 Q1683 192 1730 171 Q1770 153 1810 171 Z'},'#cca746',None,0,100)
    return set(bpy.data.objects)-before

def arrival_hero(first,last):
    h,obs=C.hero(first,last,False);C.freeze_geometry(obs,first)
    fr=next(o for o in obs if o.name.startswith('broadcaster_native_face'))
    drop=('wave_smile','wave_teeth','wave_eye_a','wave_eye_b','wave_iris','wave_eye_white','wave_far_brow','wave_near_brow')
    for ob in list(obs):
        if ob.name.startswith(drop):bpy.data.objects.remove(ob,do_unlink=True)
    face_start=set(bpy.data.objects);D.Z=44
    D.draw('arriving_fear_mouth',D.ellipse(1038,351,19,25),'#4c3036',LINE,2.2)
    D.draw('arriving_upper_teeth','M1023 337 Q1037 332 1053 339 L1051 345 L1024 343 Z','#f1e2c8',None)
    for nm,x,y in [('left',1009,294),('right',1057,289)]:
        D.draw('arriving_open_eye_'+nm,D.ellipse(x,y,12,9),'#f4e5c7',LINE,1.6)
        D.draw('arriving_iris_'+nm,D.ellipse(x,y-1,3.5,4.7),'#2a2836',None)
        C.line('arriving_raised_brow_'+nm,[(x-12,y-16),(x-1,y-23),(x+12,y-17)],'#615950',2.4)
    for ob in set(bpy.data.objects)-face_start:ob.parent=fr;ob.location.x-=85;ob.location.y-=240
    obs=set(bpy.data.objects)-set() if False else obs
    arm_prefix=('broadcast_left_sleeve','broadcast_left_shadow','broadcast_sleeve_gold','broadcast_left_cuff','broadcast_left_hand','broadcast_right_sleeve','broadcast_right_shadow','broadcast_right_cuff','broadcast_right_hand')
    for ob in list(bpy.data.objects):
        if ob.name.startswith(arm_prefix):bpy.data.objects.remove(ob,do_unlink=True)
    start=set(bpy.data.objects);D.Z=18
    D.draw('arriving_open_left_sleeve','M866 386 Q831 382 815 411 L755 438 L660 416 L652 452 L772 490 Q820 501 852 469 L888 427 Z',C.WHITE,LINE,3.4)
    D.draw('arriving_left_sleeve_shade','M830 395 L813 430 L766 457 L657 438 L652 452 L772 490 Q820 501 852 469 L874 441 Z',C.SHADE,None)
    D.draw('arriving_open_right_sleeve','M1058 394 Q1090 390 1110 420 L1169 470 L1266 446 L1276 481 L1175 520 Q1126 525 1087 487 Z',C.WHITE,LINE,3.4)
    D.draw('arriving_right_sleeve_shade','M1080 411 L1110 443 L1167 492 L1271 465 L1276 481 L1175 520 Q1126 525 1087 487 Z',C.SHADE,None)
    C.line('arrival_left_cuff',[(657,414),(650,453)],C.GOLD,9)
    C.line('arrival_right_cuff',[(1268,446),(1277,481)],C.GOLD,9)
    B.hanging_hand('arrival_left_open_hand',642,433,.43,83);B.hanging_hand('arrival_right_open_hand',1280,462,.43,-75)
    arms=C.group('arrival_explicit_open_arms',set(bpy.data.objects)-start,(960,270));arms.parent=h;arms.location=(0,0,0)
    # Collect descendants after replacing anatomy, avoiding invalid removed refs.
    obs={h};front=[h]
    while front:
        ob=front.pop()
        for child in ob.children:obs.add(child);front.append(child)
    return h,obs

def crouch_legs(actor,objects,first,last):
    prefixes=('protag_far_trouser','protag_near_trouser','protag_leg_crease','protag_near_rolled_cuff','protag_far_rolled_cuff','protag_near_bare_foot','protag_far_bare_foot','near_toe_outline','far_toe_outline')
    for ob in list(objects):
        if ob.name.startswith(prefixes):bpy.data.objects.remove(ob,do_unlink=True)
    start=set(bpy.data.objects);D.Z=8
    near0='M912 720 L973 730 L956 854 L895 992 L854 979 L906 842 Z'
    near1='M914 720 L976 733 L983 812 L917 867 L951 986 L907 1008 L876 874 Q871 851 889 829 L930 782 Z'
    far0='M971 728 L1019 716 L1026 843 L1071 974 L1037 998 L968 861 Z'
    far1='M973 729 L1025 719 L1050 830 L1021 869 L1075 974 L1034 996 L985 874 L988 822 Z'
    N.morph('release_crouching_far_trouser',{first:far0,1812:far1,last:far1},'#777980',LINE,4,120)
    N.morph('release_crouching_near_trouser',{first:near0,1812:near1,last:near1},'#92908b',LINE,4,120)
    C.line('crouched_knee_fold','M935 797 L910 844 L931 861','#575c6e',3)
    for nm,dx in [('near',40),('far',-20)]:
        if nm=='near':
            cuff='M869 975 L915 990 L908 1012 L863 1003 Z';foot='M866 997 L908 1006 L918 1023 L955 1035 Q964 1049 946 1050 L878 1046 L851 1034 Z';skin='#d5c9d6'
        else:
            cuff='M1041 985 L1090 967 L1102 988 L1050 1011 Z';foot='M1053 1004 L1091 988 L1109 1007 L1141 1015 Q1157 1028 1135 1034 L1072 1038 Z';skin='#c5bdcc'
        N.morph('crouch_'+nm+'_cuff',{first:cuff,1812:T.moved(cuff,dx,0),last:T.moved(cuff,dx,0)},'#b4b0a8',LINE,3,70)
        N.morph('crouch_'+nm+'_bare_foot',{first:foot,1812:T.moved(foot,dx,0),last:T.moved(foot,dx,0)},skin,LINE,3.2,95)
    new=set(bpy.data.objects)-start;A.bound_visible(new,first,last)
    rig=C.group('release_explicit_crouching_legs',new,(960,700));rig.parent=actor;rig.location=(0,0,0)
