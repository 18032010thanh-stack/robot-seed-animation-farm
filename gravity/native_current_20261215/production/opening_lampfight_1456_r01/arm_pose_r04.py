"""Explicit shoulder/elbow/wrist poses for the alarm, never screen-stretched arms."""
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
        key=lambda a,b:{first:a,first+16:b,last:b}
        N.morph('alarm_'+side+'_native_sleeve',key(p['a'],p['b']),WHITE,LINE,4.2,150)
        N.morph('alarm_'+side+'_native_sleeve_shade',key(p['sa'],p['sb']),SHADE,None,0,130)
        if side=='right':
            N.morph('alarm_right_forearm_shade',key('M1292 812 Q1339 778 1391 793 Q1432 829 1446 890 L1441 936 L1365 969 Q1326 919 1292 855 Z','M1354 685 Q1415 683 1462 711 Q1490 727 1500 736 L1465 781 L1419 780 L1377 737 Z'),SHADE,None,0,100)
        else:
            N.morph('alarm_left_forearm_shade',key('M594 684 Q653 675 693 715 L716 722 L706 773 L675 845 L579 850 L565 806 Z','M614 683 Q650 673 685 700 L688 719 L685 748 L642 768 L606 737 Q588 707 614 683 Z'),SHADE,None,0,100)
        N.morph('alarm_'+side+'_native_cuff',key(p['ca'],p['cb']),GOLD,LINE,3,100)
        hs=set(bpy.data.objects);B.hanging_hand('alarm_'+side+'_hanging_hand',*p['w0'],1.07,p['angle0']);hs=set(bpy.data.objects)-hs
        h=C.group('alarm_'+side+'_wrist_follow',hs,p['w0']);C.pose(h,[(first,*p['w0'],1,0),(first+16,*p['w1'],.90,0),(last,*p['w1'],.90,0)]);C.visible(hs,first,first+15)
        hs=set(bpy.data.objects);D.Z=35;hx,hy=p['w1']
        D.draw('alarm_'+side+'_foreshortened_palm',T.moved('M-34 -23 L32 -23 L40 10 L28 45 L7 57 L-18 48 L-38 24 Z',hx,hy),SKIN,LINE,3)
        D.draw('alarm_'+side+'_palm_plane',T.moved('M-30 9 L34 5 L28 45 L7 57 L-18 48 Z',hx,hy),'#b68c71',None)
        for j in range(4):
            xx=hx-26+j*17;yy=hy+4+j*2;base,sh,nail=N.close_finger(xx,yy,46+8*(1-abs(j-1.5)/2),86,18)
            D.draw('alarm_'+side+'_curled_finger',base,SKIN,LINE,2);D.draw('alarm_'+side+'_curled_finger_shadow',sh,'#9d7662',None);D.draw('alarm_'+side+'_short_nail',nail,'#d9bca0','#8b6656',1)
        C.line('alarm_'+side+'_palm_fold',T.moved('M-25 -3 Q-3 5 23 -3',hx,hy),'#8d6655',1.4)
        C.visible(set(bpy.data.objects)-hs,first+16,last)
