#!/usr/bin/env python3
"""Native city portrait and broadcast sequence F1141..1323."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();sp=importlib.util.spec_from_file_location('broadcast_native_art',HERE.parent/'art.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
D=C.D;T=C.T;B=C.B;N=C.N;LINE=C.LINE

def portrait():
    start=set(bpy.data.objects);C.night_city('portrait');C.portrait_actor();T.floating_shards(1141,1171,count=15,small=True)
    g=C.group('portrait_camera_slow_push',set(bpy.data.objects)-start,(930,500));C.pose(g,[(1141,930,500,1,0),(1151,930,500,1,0),(1171,920,512,1.08,0)])

def small_person(x,y,s,cheer=False):
    before=set(bpy.data.objects);D.draw('watcher_head',D.ellipse(x,y-56*s,6*s,8*s),'#080d19',None,z=170)
    D.draw('watcher_body',C.P(f'M{x-9*s} {y-45*s} Q{x} {y-50*s} {x+9*s} {y-45*s} L{x+9*s} {y-14*s} L{x+5*s} {y-12*s} L{x+5*s} {y+14*s} L{x-1*s} {y+14*s} L{x-2*s} {y-9*s} L{x-5*s} {y+14*s} L{x-11*s} {y+13*s} L{x-10*s} {y-18*s} L{x-13*s} {y-19*s} Z'),'#080d19',None,z=171)
    if cheer:C.line('watcher_raised_arm',[(x+6*s,y-42*s),(x+15*s,y-57*s),(x+20*s,y-76*s)],'#080d19',7*s,z=172)
    else:C.line('watcher_arm',[(x+9*s,y-42*s),(x+13*s,y-19*s)],'#080d19',4*s,z=172)
    return set(bpy.data.objects)-before

def billboard():
    allstart=set(bpy.data.objects)
    T.gradient('city_evening_background',[(-200,-200),(2120,-200),(2120,1300),(-200,1300)],['#333541','#15283a'],z=-70)
    q=[(270,-280),(1665,-280),(2000,730),(-70,740)]
    D.draw('billboard_glass_facade',q,'#282a3d',None,z=-55)
    rng=random.Random(1172)
    for row in range(13):
        for col in range(18):
            u0=(col+.05)/18;u1=(col+.95)/18;v0=(row+.06)/13;v1=(row+.94)/13
            D.batch_poly([D.qlerp(q,u0,v0),D.qlerp(q,u1,v0),D.qlerp(q,u1,v1),D.qlerp(q,u0,v1)],rng.choice(['#252739','#292b3c','#303041']),-54.9)
            if rng.random()<.27:
                va=(row+.55)/13;vb=(row+.89)/13
                D.batch_poly([D.qlerp(q,u0,va),D.qlerp(q,u1,va),D.qlerp(q,u1,vb),D.qlerp(q,u0,vb)],rng.choice(['#e7c18b','#d4b57e','#ecd09f','#b0c5d7']),-54.8)
    D.flush_batches()
    D.draw('building_ground_floor',[(-200,728),(2120,724),(2120,950),(-200,952)],'#38303b',None,z=-45)
    for x in range(-20,1930,150):
        D.draw('warm_lobby_windows',[(x,748),(x+43,748),(x+45,802),(x-3,802)],'#d5b478',None,z=-44)
        C.line('ground_floor_dividers',[(x+81,730),(x+90,944)],'#292735',4,z=-43)
    screen=[(518,292),(1395,265),(1510,713),(421,726)]
    C.feed_bg(screen,-12)
    start=set(bpy.data.objects);actor,objects=C.hero(1172,1226,False)
    C.pose(actor,[(1172,980,412,.31,0),(1207,982,413,.31,0),(1214,1004,456,.52,0),(1226,1030,523,.94,0)])
    C.clip_materials(set(bpy.data.objects)-start,screen,'billboard_live_crop')
    C.logo(554,324,1);C.live(1314,306,.92)
    ob=B.soft_glow('broadcast_searchlight_haze',1300,141,190,'#ced3e6',.30,1);ob.location.z=149
    # Structural mullions stay physically in front of the emitted live display.
    for k in range(19):
        u=k/18;a=D.qlerp(q,u,0);b=D.qlerp(q,u,1)
        C.line('facade_vertical_mullion',[a,b],'#323042',12,z=150);C.line('facade_vertical_rim',[(a[0]+4,a[1]),(b[0]+4,b[1])],'#5b5363',2,z=151)
    for k in range(14):
        v=k/13;a=D.qlerp(q,0,v);b=D.qlerp(q,1,v);C.line('facade_crossbeam',[a,b],'#393444',8,z=150);C.line('facade_crossbeam_rim',[(a[0],a[1]-3),(b[0],b[1]-3)],'#625a65',1.8,z=151)
    D.draw('building_base_beam',[(-150,716),(2100,710),(2100,733),(-150,740)],'#4f4c60','#292633',3,z=154)
    for x in [325,780,1240,1730]:
        C.line('city_banner_pole',[(x,627),(x-5,942)],'#414052',5,z=156)
        for j,col in enumerate(['#665058','#84704c','#b79754']):D.draw('city_vertical_banner',[(x+6+j*6,632),(x+12+j*6,634),(x+15+j*6,694),(x+8+j*6,691)],col,None,z=156.1)
    D.draw('pavement_native',[(-100,943),(2100,940),(2100,1200),(-100,1200)],'#52616e',None,z=159)
    for y in [952,970,1005,1055,1140]:C.line('paving_row',[(-100,y),(2100,y-8)],'#343d50',2,z=160)
    for x in range(-1000,3000,340):C.line('paving_recession',[(900+(x-900)*.15,946),(x,1210)],'#373e4c',2,z=160)
    # Warm lamp pool is procedural emission and transparency.
    B.soft_glow('lamp_pool',1455,828,238,'#f2cf8c',.26,1).location.z=161
    C.line('street_lamp_post',[(1483,950),(1467,790)],'#1e2330',11,z=166)
    D.draw('street_lamp_glass',[(1455,746),(1482,744),(1486,780),(1458,783)],'#f7ebbb','#262639',4,z=168)
    D.draw('street_lamp_roof',[(1453,748),(1466,734),(1481,736),(1487,747)],'#272537',None,z=169)
    for x,y,s,cheer in [(564,925,1.1,False),(669,928,.83,False),(1314,924,1.3,True),(1400,926,1.05,False)]:small_person(x,y,s,cheer)
    for x,y,s in [(355,987,2.8),(1620,999,3.2)]:
        for ob in small_person(x,y,s):ob.pass_index=1
    # Trees read as irregular distant crowns, without duplicating pixels.
    rng=random.Random(1191)
    for cx in [-35,1910]:
        for k in range(55):
            x=cx+rng.uniform(-130,140);y=rng.uniform(435,681);rx=rng.uniform(16,55)
            D.draw('native_tree_dark_crown',D.ellipse(x,y,rx,rx*.68),rng.choice(['#172533','#182b37','#1d303b']),None,z=158)
    T.floating_shards(1172,1226,count=15,small=True)
    allobj=set(bpy.data.objects)-allstart;g=C.group('billboard_camera_drift',allobj,(960,520));C.pose(g,[(1172,960,520,1,0),(1226,915,504,1.05,0)])


def bar_viewer():
    D.Z=200
    D.draw('viewer_shirt','M363 630 Q405 604 431 572 L524 562 L565 606 Q606 613 621 651 L622 751 L591 754 L594 912 L355 914 L366 755 L317 745 L318 680 Q318 648 363 630 Z','#100e23',LINE,4)
    D.draw('viewer_neck','M426 520 L495 516 Q494 557 526 602 Q492 634 435 615 L411 606 Z','#63565a',LINE,3)
    D.draw('viewer_neck_shadow','M430 532 L472 538 L486 593 L438 607 L415 600 Z','#302a38',None)
    D.draw('viewer_head','M420 412 Q437 382 485 388 Q539 395 545 444 L537 496 Q528 544 497 548 L447 524 Q414 497 414 455 Z','#4a3b46',LINE,3)
    D.draw('viewer_hair','M420 477 Q397 447 420 408 Q447 367 500 373 Q533 384 542 409 L548 435 L528 431 L502 404 Q481 433 447 449 Q435 472 420 477 Z','#090912',LINE,3)
    for p in ['M425 415 Q438 391 465 388','M445 401 Q468 376 486 384','M484 383 Q510 392 528 416','M523 411 L538 432']:C.line('viewer_hair_glint',p,'#9e9b9b',2)
    C.line('viewer_side_rim','M538 437 L538 480 Q535 510 515 531 L528 577 L562 612 Q598 625 614 650 L620 746 L591 752 L603 911','#bcb2c5',3)
    C.line('viewer_shirt_cuffs','M319 742 L363 751 M557 750 L620 742','#696179',5)
    D.draw('viewer_arm_left','M323 749 L363 753 L353 911 L324 913 Z','#4c424e',LINE,2)
    D.draw('viewer_arm_right','M575 751 L616 748 L637 910 L600 914 Z','#4d424e',LINE,2)
    C.line('viewer_arm_rim','M616 751 L636 909','#b2a6b8',2)
    D.draw('viewer_hand_neck','M424 541 Q432 519 452 516 L475 525 Q488 549 482 578 L487 615 L429 617 L423 587 Z','#4b414c','#201c2d',3)
    D.draw('viewer_hand_light','M426 606 Q458 597 486 615 Q475 628 433 619 Z','#c8bc92',None)


def bar_cheerer(first,last):
    before=set(bpy.data.objects);D.Z=220
    D.draw('cheerer_torso','M1682 719 L1733 703 L1770 742 L1793 889 L1632 891 L1622 781 Q1624 749 1682 719 Z','#587d70',LINE,3)
    D.draw('cheerer_torso_shade','M1641 751 L1687 738 L1694 889 L1636 891 L1626 797 Z','#284f49',None)
    C.line('cheerer_buttons','M1722 755 L1731 889','#253e3b',2)
    for y in [777,819,858]:D.draw('cheerer_button',D.ellipse(1724+(y-777)*.09,y,2.5,3),'#213934',None)
    D.draw('cheerer_neck','M1690 684 L1736 674 L1744 724 L1716 747 L1677 730 Z','#b79d77',LINE,2)
    D.draw('cheerer_head','M1671 634 Q1690 608 1720 621 Q1748 627 1749 663 L1739 696 Q1723 724 1704 710 L1683 695 Z','#c2aa84',LINE,2.6)
    D.draw('cheerer_face_shadow','M1717 629 L1740 643 L1746 663 L1739 697 Q1724 719 1707 708 L1712 681 Z','#947958',None)
    D.draw('cheerer_hair','M1666 665 Q1656 630 1682 611 Q1710 590 1736 617 L1746 643 L1734 633 L1727 615 L1721 636 L1709 622 L1699 644 L1688 630 L1680 654 Z','#aab7b5',LINE,2)
    C.line('cheerer_hair_strands','M1673 647 L1680 622 M1690 636 L1701 611 M1710 627 L1715 609','#dce0d6',1.5)
    C.line('cheerer_eyes','M1697 660 L1709 664 M1728 664 L1738 666',LINE,2.4)
    D.draw('cheerer_mouth','M1708 686 Q1724 695 1737 681 Q1732 705 1717 699 Z','#422d2f',LINE,1.5)
    C.line('cheerer_nose','M1723 663 L1725 678 L1719 680','#6a5143',1.4)
    arm0='M1640 783 Q1600 761 1618 720 L1657 648 L1670 657 L1652 730 L1661 767 Z';arm1='M1640 783 Q1602 773 1610 729 L1620 641 L1631 570 L1659 575 L1649 651 L1653 735 Z'
    N.morph('cheerer_up_sleeve',{first:arm0,first+8:arm1,last:arm1},'#4d796a',LINE,3,90)
    hand0='M1657 650 L1649 626 L1667 597 L1680 603 L1687 621 L1672 656 Z';hand1='M1632 574 L1627 552 L1611 542 L1617 529 L1635 534 L1633 518 L1648 519 L1651 533 L1666 533 L1673 548 L1660 574 Z'
    N.morph('cheerer_fist',{first:hand0,first+8:hand1,last:hand1},'#b79a72',LINE,2.4,80)
    C.line('cheerer_right_sleeve',[(1772,780),(1810,865),(1859,815)],'#476e62',32)
    D.draw('cheerer_right_fist','M1856 817 L1858 792 L1873 777 L1885 786 L1896 807 L1889 823 L1874 827 Z','#a88b68',LINE,2.5)
    return set(bpy.data.objects)-before


def bar():
    start=set(bpy.data.objects)
    T.gradient('bar_plaster',[(-300,-150),(2220,-150),(2220,1200),(-300,1200)],['#211b29','#3f3436'],z=-40)
    # A native window reveals softly blurred exterior geometry.
    bg=set(bpy.data.objects);D.facade('bar_window_exterior',[(72,132),(588,132),(588,601),(72,601)],11,16,'#344653',-30,1227);D.flush_batches()
    for ob in set(bpy.data.objects)-bg:ob.pass_index=1
    for q in [[(53,112),(608,112),(608,131),(53,131)],[(53,600),(609,600),(609,618),(53,618)],[(53,112),(72,112),(72,618),(53,618)],[(589,112),(608,112),(608,618),(589,618)],[(324,130),(338,130),(338,606),(324,606)],[(67,360),(601,360),(601,374),(67,374)]]:D.draw('window_native_frame',q,'#111320',None,z=-10)
    D.draw('wood_wainscot',[(-100,653),(2100,653),(2100,950),(-100,950)],'#30252d',None,z=-9)
    for x in range(0,2100,75):C.line('wood_panel_seams',[(x,659),(x,944)],'#1d1924',2,z=-8)
    C.line('wood_dado',[(-100,655),(2100,655)],'#67544a',10,z=-7)
    C.line('pendant_wire',[(679,-40),(681,111)],'#211b25',2,z=-6)
    D.draw('pendant_shade','M628 137 Q676 86 733 145 Z','#191424','#0e0c17',3,z=-5);D.draw('pendant_light',D.ellipse(682,142,26,8),'#f8d492',None,z=-4)
    D.draw('television_frame',C.roundrect(865,125,890,516,12),'#080c15','#070911',3,z=-2)
    q=[(880,140),(1740,140),(1740,624),(880,624)];C.feed_bg(q,-1)
    bs=set(bpy.data.objects);a,o=C.hero(1227,1258,True);C.pose(a,[(1227,1310,282,.55,0),(1258,1310,282,.55,0)]);C.clip_materials(set(bpy.data.objects)-bs,q,'bar_tv_crop')
    C.logo(922,178,1);C.live(1650,184,.85);C.hero_tag(907,450,427,74,1245,1258)
    # Bottles have individual necks, shoulders, glass bodies and highlight strips.
    rng=random.Random(1258)
    for j in range(13):
        x=930+j*57;h=rng.uniform(62,95);col=['#315c57','#615536','#3d4b67'][j%3];D.draw('bar_bottle',[(x,698),(x-4,690),(x-4,644),(x+3,635),(x+3,625),(x+13,625),(x+13,635),(x+20,645),(x+20,692),(x+16,698)],col,'#191c25',2,z=151);C.line('bottle_glint',[(x+12,640),(x+12,684)],'#8c9a96',3,z=152,alpha=.65)
    D.draw('bottle_shelf',[(898,699),(1768,699),(1768,719),(898,719)],'#70523d',None,z=154);C.line('shelf_highlight',[(900,702),(1768,702)],'#a67d51',3,z=155)
    bar_viewer();bar_cheerer(1227,1258)
    D.draw('bar_counter_foreground',[(-120,929),(2120,876),(2120,1240),(-120,1240)],'#160e16','#0c0b12',4,z=250)
    C.line('counter_edge_glint',[(-100,926),(1500,895)],'#725f52',2,z=251)
    allobj=set(bpy.data.objects)-start;g=C.group('bar_camera_slow_push',allobj,(1230,430));C.pose(g,[(1227,1230,430,1,0),(1258,1108,430,1.12,0)])


def mugshot(first,last):
    start=set(bpy.data.objects);D.Z=5
    D.draw('mugshot_wall',[(0,-200),(1920,-200),(1920,1600),(0,1600)],'#c4c4bf',None,z=1)
    for y in range(-100,1600,80):C.line('mugshot_height_grid',[(0,y),(1920,y)],'#a6a7a2',1.3,z=2)
    D.draw('mugshot_neck_body','M855 698 Q858 765 820 785 L710 819 Q678 837 671 882 L643 1080 L1260 1080 L1228 882 Q1221 837 1189 819 L1079 785 Q1041 765 1044 698 Z','#cacac7','#555657',8)
    D.draw('mugshot_shade','M1099 797 L1190 820 Q1222 838 1228 883 L1260 1080 L1198 1080 L1170 884 L1091 848 Z','#a9aaa6',None)
    C.line('mugshot_body_seams','M816 840 Q864 835 919 852 M988 852 Q1041 833 1090 839 M743 893 Q810 930 900 919 M984 920 Q1072 935 1152 896','#8b8d88',5)
    D.draw('mugshot_head',D.ellipse(950,455,270,264),'#d2d2cc','#515352',8)
    D.draw('mugshot_lower_shade',C.P('M702 554 Q767 726 950 718 Q1140 709 1205 520 Q1178 688 1045 713 Q824 777 724 626 Z'),'#adb0aa',None)
    for x in [856,1040]:
        C.line('mugshot_brow',[(x-42,397),(x+38,400)],'#555657',10)
        D.draw('mugshot_eyelid',[(x-35,449),(x+34,452),(x+29,460),(x-34,457)],'#555657',None)
        D.draw('mugshot_eye',C.P(f'M{x-23} 452 Q{x-26} 494 {x} 498 Q{x+28} 495 {x+25} 456 Z'),'#555657',None)
    C.line('mugshot_neutral_mouth',[(927,565),(968,566)],'#555657',8)
    D.draw('prison_number_board',[(733,938),(1168,938),(1185,1082),(718,1082)],'#515452','#333936',7)
    C.text('native_100_G','100 G',766,1055,110,'#e6e8dd',30,True)
    return C.group('native_mugshot_camera',set(bpy.data.objects)-start,(950,540)),set(bpy.data.objects)-start


def phone():
    T.gradient('phone_defocused_city',[(-600,-500),(2600,-500),(2600,1600),(-600,1600)],['#11131f','#0c101d'],z=-80)
    for gi,(x,y,r,col,alpha) in enumerate([(302,167,180,'#af8d52',.60),(1495,334,290,'#6c8d9c',.66),(1508,566,162,'#4c6c85',.36),(247,603,176,'#344764',.38),(610,900,240,'#5a3448',.27),(1597,716,67,'#587a91',.5),(225,320,62,'#b7b6b0',.4)]):
        ob=B.soft_glow('native_defocused_lamp',x,y,r,col,alpha,1);ob.location.z=-70+gi*.1;ob.pass_index=1
    allstart=set(bpy.data.objects);D.Z=-20
    D.draw('phone_wrist','M1260 750 L1361 792 L1375 1200 L1177 1200 L1192 940 Z','#926649',LINE,6,z=-20)
    D.draw('phone_wrist_shade','M1304 782 L1360 795 L1377 1200 L1334 1200 Z','#704c3b',None,z=-19)
    D.draw('phone_case',C.roundrect(732,75,487,933,50),'#242b35','#151923',7,z=-10)
    D.draw('phone_screen',C.roundrect(755,99,441,885,34),'#111b2a',None,z=-9)
    topq=[(755,172),(1196,172),(1196,659),(755,659)]
    C.feed_bg(topq,-8)
    start=set(bpy.data.objects);h,obs=C.hero(1259,1323,True);C.pose(h,[(1259,979,384,1.06,0),(1263,979,384,1.06,0),(1291,978,234,.37,0),(1323,978,234,.37,0)])
    hero_objects=set(bpy.data.objects)-start;C.clip_materials(hero_objects,topq,'phone_hero_crop');C.visible(hero_objects,1259,1263)
    # A second native live feed enters the top comparison panel.
    start=set(bpy.data.objects);h2,_=C.hero(1291,1323,True);C.pose(h2,[(1291,979,206,.32,0),(1300,979,222,.40,0),(1323,979,222,.40,0)]);C.clip_materials(set(bpy.data.objects)-start,[(755,172),(1196,172),(1196,336),(755,336)],'phone_comparison_hero_crop');C.visible(set(bpy.data.objects)-start,1291,1323)
    start=set(bpy.data.objects);m,mo=mugshot(1264,1323);C.pose(m,[(1264,976,364,.55,0),(1290,976,364,.55,0),(1300,976,450,.40,0),(1323,976,450,.40,0)])
    C.clip_materials(set(bpy.data.objects)-start,topq,'phone_mugshot_crop');C.visible(set(bpy.data.objects)-start,1264,1323)
    comparison_bg=D.draw('phone_comparison_background',[(755,172),(1196,172),(1196,336),(755,336)],'#24364b',None,z=2.04);C.visible(comparison_bg,1291,1323)
    D.draw('phone_header',[(755,99),(1196,99),(1196,172),(755,172)],'#27334a',None,z=90)
    C.logo(779,134,.82);C.live(1127,137,.73)
    # Chat comments are native shapes with separate authors and text rows.
    D.draw('phone_chat_panel',[(755,660),(1196,660),(1196,955),(1177,983),(775,983),(755,965)],'#17202d',None,z=100)
    for j,col in enumerate(['#616c80','#775e77','#547e79','#77749c','#85774d']):
        y=705+j*57;D.draw('chat_author_avatar',D.ellipse(791,y,15,15),col,None,z=101)
        C.line('chat_comment_line',[(820,y-4),(1010+(j%3)*40,y-4)],'#495363',8,z=101)
        C.line('chat_comment_reply',[(820,y+12),(927+(j%2)*70,y+12)],'#3f4959',5,z=101)
    tags=set(bpy.data.objects);D.draw('villain_banner',[(781,190),(1145,190),(1145,262),(781,262)],'#222733',None,z=145);C.text('villain_label','VILLAIN',807,248,55,'#f4f5ef',146,True);tagroot=C.group('villain_label_slide',set(bpy.data.objects)-tags,(960,227));C.pose(tagroot,[(1275,960,227,1,0),(1290,960,227,1,0),(1300,960,385,.92,0),(1323,960,385,.92,0)]);C.visible(set(bpy.data.objects)-tags,1275,1323)
    C.hero_tag(772,284,407,70,1295,1323)
    # Four curled fingers on left plus the opposing thumb on the right.
    D.Z=190
    for j in range(4):
        x=722;y=674+j*37;D.draw('phone_wrapped_finger',C.roundrect(x,y,58,36,13),'#a67a5b',LINE,5)
        D.draw('phone_finger_shade',C.roundrect(x+3,y+19,52,14,7),'#83553f',None)
        C.line('phone_finger_joint',[(x+18,y+4),(x+19,y+28)],'#704a3a',2)
        C.line('phone_finger_nail_rim',C.P(f'M{x+43} {y+5} Q{x+59} {y+17} {x+43} {y+29}'),'#d8b99c',3)
    D.draw('phone_opposing_thumb','M1191 615 Q1180 588 1190 572 Q1201 563 1214 577 Q1257 629 1268 690 L1285 804 L1226 818 L1220 733 Q1213 676 1191 615 Z','#ae7e60',LINE,6)
    D.draw('phone_thumb_shade','M1214 582 Q1255 628 1268 688 L1286 803 L1258 810 L1248 722 Q1237 653 1214 615 Z','#7e5340',None)
    C.line('phone_thumb_nail','M1191 593 Q1192 580 1203 579 L1216 594','#e2bea3',4)
    allobj=set(bpy.data.objects)-allstart;g=C.group('handheld_phone_push',allobj,(977,538));C.pose(g,[(1259,977,538,1,3.2),(1290,977,538,1.03,3.2),(1305,975,538,1.10,3.2),(1323,982,533,1.55,1)])


def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    if shot==52:portrait();a,b=1141,1171
    elif shot==53:billboard();a,b=1172,1226
    elif shot==54:bar();a,b=1227,1258
    else:phone();a,b=1259,1323
    D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round((8 if shot==52 else 3)*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.2
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 1141<=f<=1323 for f in frames):raise ValueError('Broadcast route covers1141..1323')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b in [(52,1141,1171),(53,1172,1226),(54,1227,1258),(55,1259,1323)]:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        start=time.monotonic();scene=build(args,shot);build_seconds=time.monotonic()-start
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True);receipts.append({'source_frame':f,'shot':shot,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':build_seconds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    sourcepaths=[HERE,HERE.parent/'art.py',C.ROOT/'opening_beam_r01'/'entry.py',C.ROOT/'opening_throw_r01'/'entry.py',C.ROOT/'opening_necklift_r01'/'entry.py',C.ROOT/'opening_rooftop_r01'/'entry.py',C.ROOT/'opening_monument_r01'/'art.py',C.ROOT/'opening_plaza_r01'/'entry.py',C.ROOT/'opening_plaza_r01'/'geometry.py',C.ROOT/'opening_impacts_r01'/'build_impacts.py']
    receipt={'schema':'gravity-opening-broadcast/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(C.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sourcepaths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'BROADCAST_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('BROADCAST_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))
if __name__=='__main__':main()
