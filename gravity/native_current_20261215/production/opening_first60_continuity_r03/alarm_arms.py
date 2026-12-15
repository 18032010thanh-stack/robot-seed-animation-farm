"""Alarm R03: hold, lift, cup and release with joined palm/finger silhouettes.

The inherited straight close-up finger helper is intentionally not used for the
raised hand: its old86-degree direction pointed all four fingertips downward.
"""
HOLD_LAST=1612
CURL_FIRST=1613
LIFT_SETTLED=1614
RELEASE_START=1644


def raised_hand(D,T,N,C,LINE,SKIN,side,hx,hy,last):
    """One continuous hand mass; poses describe the gesture, not finger tracking."""
    # Same connected four fingers plus opposed thumb as the hanging source asset,
    # compressed in depth for the first lifted, palm-forward pose.
    opened='M-30 -23 L29 -23 L30 15 Q45 23 60 40 Q64 49 56 54 Q50 56 39 45 L24 37 L31 79 Q34 92 25 94 Q16 95 14 81 L8 57 L12 104 Q13 116 4 116 Q-5 117 -6 103 L-11 62 L-10 111 Q-10 123 -20 122 Q-28 122 -28 109 L-29 62 L-35 105 Q-37 117 -45 113 Q-52 110 -47 94 L-39 51 Q-45 36 -38 17 Z'
    cupped='M-35 -21 Q-29 -39 -12 -37 Q-5 -53 10 -49 Q24 -52 34 -36 Q49 -36 52 -20 Q62 -17 70 -4 Q76 6 68 13 Q59 18 49 5 L37 1 Q43 25 32 40 Q18 56 -4 49 Q-35 43 -45 24 Q-61 25 -65 12 Q-69 0 -57 -6 L-46 -7 Q-48 -20 -35 -21 Z'
    sign=1 if side=='left' else -1
    def put(path,open_pose=False):
        pts=T.P(path)
        if open_pose:
            # Forearm points toward the viewer; fingers shorten and fan slightly.
            pts=[(1.18*x+.22*y,.62*y) for x,y in pts]
        return [(hx+sign*x,hy+y) for x,y in pts]
    keys=lambda op,cu:{CURL_FIRST:put(op,True),LIFT_SETTLED:put(cu),RELEASE_START:put(cu),last:put(op,True)}
    D.Z=35
    N.morph('alarm_'+side+'_joined_lifted_hand',keys(opened,cupped),SKIN,LINE,3.2,180)
    open_shade='M-35 16 Q-16 26 22 19 L24 36 Q-5 51 -37 43 Z'
    cup_shade='M-41 4 Q-24 -4 -8 6 Q7 29 34 20 L32 40 Q16 55 -4 49 Q-33 43 -45 24 Z'
    N.morph('alarm_'+side+'_palm_depth_plane',keys(open_shade,cup_shade),'#b48b70',None,0,80)
    # Three broad crease curves make the raised knuckle arc legible without
    # isolated nail/phalange pieces or parallel hanging rods.
    folds=[('M-27 44 L-27 80','M-35 -20 Q-22 -14 -17 3'),
           ('M-11 43 L-10 74','M-10 -36 Q1 -28 4 -10'),
           ('M7 42 L12 70','M18 -36 Q29 -24 29 -7')]
    for i,(op,cu) in enumerate(folds):
        N.morph('alarm_'+side+'_raised_knuckle_fold_'+str(i),keys(op,cu),None,'#8e6655',1.7,32,False)

def build(D,T,N,C,B,LINE,first,last):
    import bpy
    WHITE=B.WHITE;SHADE=B.SHADE;GOLD=B.GOLD;SKIN=B.SKIN
    poses={
        'left':{
            'a':'M864 455 Q807 405 756 428 Q709 441 685 498 L578 665 Q537 707 563 801 L576 851 L675 845 L706 775 Q723 742 716 705 L782 636 Q842 598 872 552 Q900 508 864 455 Z',
            'b':'M864 455 Q809 415 766 440 Q730 470 711 510 L650 606 Q620 644 600 685 Q588 707 606 737 L642 768 L685 748 L688 719 L747 665 Q822 601 872 552 Q900 508 864 455 Z',
            'sa':'M859 451 Q806 425 769 445 L730 495 L703 566 L646 643 L610 683 L589 736 L592 815 L578 851 L562 803 Q537 710 579 665 L686 496 Q708 443 755 429 Q808 404 859 451 Z',
            'sb':'M859 451 Q806 431 770 451 L735 495 L715 549 L680 616 L633 671 L616 702 L633 742 L613 744 L601 725 Q587 707 600 685 L650 606 L711 510 Q730 470 766 440 Q810 415 859 451 Z',
            'ca':'M576 803 Q619 773 660 805 L680 833 L670 861 Q621 812 578 853 Z',
            'cb':'M607 727 Q641 711 674 732 L688 751 L678 779 Q642 746 607 765 Z',
            'w0':(622,854),'w1':(645,763),'angle0':-12,
        },
        'right':{
            'a':'M1175 484 Q1244 477 1275 537 Q1294 587 1306 650 L1373 748 Q1433 802 1446 888 L1441 936 L1365 969 Q1320 921 1292 855 L1260 809 Q1230 771 1211 722 L1180 644 Z',
            'b':'M1175 484 Q1244 477 1275 537 Q1300 585 1334 610 L1425 670 Q1480 695 1500 736 L1465 781 L1419 780 L1377 737 L1307 708 Q1245 679 1211 610 L1180 544 Z',
            'sa':'M1193 489 Q1244 483 1277 539 L1292 588 L1268 569 L1240 553 L1213 551 Z',
            'sb':'M1193 489 Q1244 483 1277 539 L1303 582 L1281 573 L1255 557 L1213 551 Z',
            'ca':'M1355 920 Q1391 875 1440 903 L1450 928 L1444 959 Q1403 916 1368 965 Z',
            'cb':'M1399 731 Q1437 712 1475 734 L1492 754 L1482 779 Q1437 743 1399 770 Z',
            'w0':(1412,965),'w1':(1450,765),'angle0':-5,
        }}
    for side,p in poses.items():
        D.Z=12
        key=lambda a,b:{first:a,HOLD_LAST:a,LIFT_SETTLED:b,last:b}
        N.morph('alarm_'+side+'_native_sleeve',key(p['a'],p['b']),WHITE,LINE,4.2,150)
        N.morph('alarm_'+side+'_native_sleeve_shade',key(p['sa'],p['sb']),SHADE,None,0,130)
        if side=='right':
            N.morph('alarm_right_forearm_shade',key('M1292 812 Q1339 778 1391 793 Q1432 829 1446 890 L1441 936 L1365 969 Q1326 919 1292 855 Z','M1354 685 Q1415 683 1462 711 Q1490 727 1500 736 L1465 781 L1419 780 L1377 737 Z'),SHADE,None,0,100)
        else:
            N.morph('alarm_left_forearm_shade',key('M594 684 Q653 675 693 715 L716 722 L706 773 L675 845 L579 850 L565 806 Z','M614 683 Q650 673 685 700 L688 719 L685 748 L642 768 L606 737 Q588 707 614 683 Z'),SHADE,None,0,100)
        N.morph('alarm_'+side+'_native_cuff',key(p['ca'],p['cb']),GOLD,LINE,3,100)
        hs=set(bpy.data.objects);B.hanging_hand('alarm_'+side+'_hanging_hand',*p['w0'],1.07,p['angle0']);hs=set(bpy.data.objects)-hs
        h=C.group('alarm_'+side+'_wrist_follow',hs,p['w0']);C.pose(h,[(first,*p['w0'],1,0),(HOLD_LAST,*p['w0'],1,0)]);C.visible(hs,first,HOLD_LAST)
        hs=set(bpy.data.objects);hx,hy=p['w1']
        raised_hand(D,T,N,C,LINE,SKIN,side,hx,hy,last)
        curled=set(bpy.data.objects)-hs
        wrist_mid=tuple((a+b)/2 for a,b in zip(p['w0'],p['w1']))
        h=C.group('alarm_'+side+'_curl_wrist_follow',curled,p['w1'])
        C.pose(h,[(CURL_FIRST,*wrist_mid,1,0),(LIFT_SETTLED,*p['w1'],1,0),(last,*p['w1'],1,0)])
        C.visible(curled,CURL_FIRST,last)
