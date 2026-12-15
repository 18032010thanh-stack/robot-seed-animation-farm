"""Native proof controls shared by the single- and two-hand pole closeups.

One semantic squeeze value drives the finger joints, palm compression and
thumb opposition. All skin contours, ink, shadows, nails and tendons share
the same deformation. Pole, camera and background remain native frozen assets.
This isolated revision is still HOLD until image and motion review.
"""
import math
import bpy

def bind(module):
    global D,T,C,N,LINE
    D,T,C,N,LINE=module.D,module.T,module.C,module.N,module.LINE

STRENGTH_KEYS=[(1410,.30),(1415,.35),(1416,.45),(1417,.75),(1418,.78),
               (1435,.82),(1436,.82),(1455,.90),(1456,.38),(1459,.43),
               (1460,.64),(1464,1.)]


def strength(frame):
    for (a,x),(b,y) in zip(STRENGTH_KEYS,STRENGTH_KEYS[1:]):
        if a<=frame<=b:return x+(y-x)*(frame-a)/(b-a)
    return STRENGTH_KEYS[0][1] if frame<1410 else STRENGTH_KEYS[-1][1]

def smooth(value):
    v=max(0.,min(1.,value));return v*v*(3-2*v)

def skin_cage(points,amount):
    """Compress the dorsum toward the shaft and oppose the thumb.

    The forearm beyond x1400 is an exact anchor. Finger contact tips at
    x<720 are unaffected by dorsum compression. Thumb opposition rotates
    the thenar region upward toward the fourth finger, closing the grip.
    These are authored native geometry coordinates, not sampled pixels.
    """
    result=[]
    for x,y in points:
        palm=smooth((x-720)/220)*(1-smooth((x-1100)/300))
        thumb=smooth((y-660)/240)*(1-smooth((x-920)/260))
        result.append((x-32*amount*palm-22*amount*thumb,
                       y-120*amount*thumb-.08*amount*palm*(y-550)))
    return result

def joint_warp(points,bx,by,length,thick,amount):
    """Project one continuous finger onto the authored closed-grip target.

    The distal phalanx shortens in projection as it turns around the shaft.
    Knuckle rise stays modest, and rows pack toward the shared palm center.
    This mapping is reused by contour, open-root ink, shadow, nail and creases.
    """
    result=[]
    for x,y in points:
        q=max(0.,min(1.,(x-bx)/length))
        terminal=smooth((q-.60)/.40)
        projected=(x-bx)-length*.10*amount*terminal
        v=(y-by)*(1+.055*amount*math.exp(-((q-.45)/.16)**2))
        v-=thick*.22*amount*math.sin(math.pi*q)
        v+=thick*.11*amount*smooth((q-.65)/.35)
        px=bx-projected
        palm=smooth((px-720)/220)*(1-smooth((px-1100)/300))
        # Complete the same row packing on the distal finger where the
        # palm cage falls off, avoiding a spread hand under strong squeeze.
        v-=.08*amount*(by-550)*(1-palm)
        result.append((px,by+v))
    return skin_cage(result,amount)


def skin_surface(name,path,color,stroke=None,width=0,z=None,closed=True):
    points=N.poly(path)
    poses={f:skin_cage(points,strength(f)) for f in SKIN_FRAMES}
    if z is not None:D.Z=z
    return N.morph(name,poses,color,stroke,width,160 if closed else 40,closed)


def draw_curled_fingers(first,last,damaged):
    D.Z=12
    frames=sorted({first,last,*[f for f,v in STRENGTH_KEYS if first<=f<=last]})
    parameters=[(957,401,303,91),(950,491,371,101),(933,582,408,105),(930,672,371,101)]
    for i,(bx,by,length,thick) in reversed(list(enumerate(parameters))):
        base,shadow,nail=N.close_finger(bx,by,length,0,thick)
        def poses(points):
            result={}
            for f in frames:
                moved=joint_warp(points,bx,by,length,thick,strength(f))
                # Retain the original small pressing displacement at its
                # contact anchors, now coupled across all finger surfaces.
                t=(f-first)/max(1,last-first) if damaged else 0
                result[f]=[(x-7*t*max(0.,min(1.,(bx-x)/length)),
                            y+(i-1.5)*1.6*t) for x,y in moved]
            return result
        N.morph('pole_gripping_finger_'+str(i),poses(base),'#f0d0af',None,0,100)
        N.morph('pole_finger_open_root_ink_'+str(i),poses(base),None,LINE,5.5,100,False)
        N.morph('pole_finger_cel_shadow_'+str(i),poses(shadow),'#8588a5',None,0,80)
        N.morph('pole_finger_nail_'+str(i),poses(nail),'#ead0c7','#8e7682',2.5,64)
        for j,q in enumerate((.38,.70)):
            crease=[(bx+length*q-2,by-thick*.21),
                    (bx+length*q+3,by-thick*.03),
                    (bx+length*q,by+thick*.12)]
            N.morph('pole_finger_joint_crease_'+str(i)+'_'+str(j),poses(crease),
                    None,'#a28087',2,16,False)

def compressed_hand(first,last,damaged=False):
    global SKIN_FRAMES
    SKIN_FRAMES=sorted({first,last,*[f for f,v in STRENGTH_KEYS if first<=f<=last]})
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
    skin_surface('protagonist_gripping_hand',palm,'#f0d0af',LINE,7,z=10)
    shade='M958 406 Q977 413 996 432 L1055 483 L1108 543 L1164 513 L1199 545 L1231 540 L1263 626 L1309 662 L1355 613 L1393 646 L1420 620 L1471 676 L1499 783 Q1526 814 1551 786 L1621 695 Q1640 675 1661 710 L1710 796 L1762 751 Q1797 739 1823 772 L1880 792 L2009 813 L2010 895 L1868 882 Q1752 918 1597 862 L1267 760 Q1190 731 1142 730 Q1103 741 1088 780 Q1064 814 1015 824 L963 851 Q943 887 895 902 Q862 913 831 887 L862 849 L905 829 L943 778 L948 729 L921 689 L920 431 Z'
    skin_surface('hand_cool_cel_shadow',shade,'#8588a5',None,z=10.1)
    draw_curled_fingers(first,last,damaged)
    # Continuous back of hand masks anatomical finger roots, preserving open seams.
    skin_surface('hand_dorsum_continuity','M943 386 Q978 384 998 420 L1041 448 L1100 474 L1151 538 L1119 653 L1085 741 L1014 784 L944 780 L956 734 L938 695 L922 689 Q949 655 933 625 Q943 595 941 561 Q955 529 947 500 Q964 468 954 440 Z','#8588a5',None)
    skin_surface('thumb_warm_upper_plane','M944 765 Q911 767 871 793 Q821 824 810 856 Q810 880 833 895 L864 878 L893 860 L908 828 L930 800 L973 776 Z','#f0d0af',None)
    skin_surface('thumb_nail','M842 851 Q861 837 887 842 Q903 855 890 868 L860 889 Q837 890 826 877 Q822 863 842 851 Z','#e7c7c4','#8e7482',3)
    for p in ['M1008 448 L1114 514','M978 503 L1107 548','M960 571 L1109 577','M960 648 L1105 607']:
        skin_surface('native_dorsal_tendon',p,None,'#646d89',2,closed=False)
    skin_surface('thumb_opposition_fold','M977 735 Q947 754 925 787 Q909 814 896 829',
                 None,'#5c657d',2.5,closed=False)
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
