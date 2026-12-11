"""Independent editable cel reconstruction of the cuff close-up.
Authorship: hand-authored by the cuff reconstruction agent from the authorized raw video.
No reference image is loaded by this generator or packed into the resulting .blend.
Coordinates are manually placed contour control points in the 1920x1080 composition.
"""
import bpy, math, re, argparse, os, sys, random
from mathutils import Vector
W,H=1920,1080
M={}
COL={'ink':'191827','skin':'B1AFD9','shade':'8683B6','skin_hi':'BDBBDD','nail':'9898C6','nailink':'5D6086','steel':'464C64','steelside':'343D4F','steellight':'7680A2','rust':'5F3F36','number':'697393','number_shadow':'29253F'}

def linear(c):
    return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4

def rgba(h):
    if isinstance(h,str): return tuple(linear(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
    return tuple(linear(v) for v in h[:3])+(1,)

def mat(name,color,noise=False):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();lk=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=rgba(color);lk.new(em.outputs[0],out.inputs[0])
    if noise:
        geo=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.0045;t.inputs['Detail'].default_value=2;t.inputs['Roughness'].default_value=.7
        lk.new(geo.outputs['Position'],t.inputs['Vector']);r=n.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=rgba('3C435A');r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=rgba('515970')
        lk.new(t.outputs['Fac'],r.inputs[0])
        # Broad cool reflection follows the hand-authored plate's long diagonal.
        sep=n.new('ShaderNodeSeparateXYZ');lk.new(geo.outputs['Position'],sep.inputs[0]);axis=n.new('ShaderNodeMath');axis.operation='ADD';lk.new(sep.outputs['X'],axis.inputs[0]);lk.new(sep.outputs['Y'],axis.inputs[1])
        grad=n.new('ShaderNodeMapRange');grad.inputs['From Min'].default_value=750;grad.inputs['From Max'].default_value=1100;lk.new(axis.outputs[0],grad.inputs[0])
        shade=n.new('ShaderNodeMixRGB');lk.new(grad.outputs[0],shade.inputs[0]);shade.inputs[1].default_value=rgba('373C52');shade.inputs[2].default_value=rgba('535C79')
        var=n.new('ShaderNodeMixRGB');var.blend_type='MULTIPLY';var.inputs[0].default_value=.16;lk.new(shade.outputs[0],var.inputs[1]);lk.new(r.outputs[0],var.inputs[2]);lk.new(var.outputs[0],em.inputs[0])
    m.diffuse_color=rgba(color);M[name]=m;return m

def tokens(path):return re.findall(r'[MLCQZmlcqz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?',path)

def path_nodes(path):
    t=tokens(path);i=0;nodes=[];cmd=None;closed=False
    def point():
        nonlocal i
        p=(float(t[i]),float(t[i+1]));i+=2;return p
    while i<len(t):
        if t[i].isalpha():cmd=t[i].upper();i+=1
        if cmd=='M':
            p=point();nodes.append([p,p,p]);cmd='L'
        elif cmd=='L':
            p=point();nodes[-1][2]=nodes[-1][0];nodes.append([p,p,p])
        elif cmd=='C':
            a,b,p=point(),point(),point();nodes[-1][2]=a;nodes.append([p,b,p])
        elif cmd=='Q':
            a,p=point(),point();q=nodes[-1][0]
            c1=(q[0]+2*(a[0]-q[0])/3,q[1]+2*(a[1]-q[1])/3);c2=(p[0]+2*(a[0]-p[0])/3,p[1]+2*(a[1]-p[1])/3)
            nodes[-1][2]=c1;nodes.append([p,c2,p])
        elif cmd=='Z':closed=True;cmd=None
        else:raise ValueError(path)
    if closed and len(nodes)>1 and nodes[-1][0]==nodes[0][0]:
        nodes[0][1]=nodes[-1][1];nodes.pop()
    return nodes,closed

def path(name,data,color,z,stroke=0,ink=None,transform=None,parent=None):
    nd,closed=path_nodes(data)
    def coord(p):
        x,y=p
        if transform:x,y=transform(x,y)
        return (x,-y,0)
    def create(n,material,line):
        cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D' if line else '2D';cu.resolution_u=16
        if not line:cu.fill_mode='BOTH'
        else:cu.bevel_depth=line/2;cu.bevel_resolution=2;cu.resolution_u=16
        sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(nd)-1);sp.use_cyclic_u=closed
        for b,(p,l,r) in zip(sp.bezier_points,nd):
            b.co=coord(p);b.handle_left_type='FREE';b.handle_right_type='FREE';b.handle_left=coord(l);b.handle_right=coord(r)
        ob=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(ob);ob.data.materials.append(material);ob.location.z=z;ob.scale.z=.01
        if parent:ob.parent=parent
        return ob
    ob=None
    if color:ob=create(name,mat(color,COL.get(color,color)),0)
    if stroke:
        st=create(name+' · contour',mat(ink or 'ink',COL.get(ink or 'ink',ink or '191827')),stroke);st.location.z=z+.06
        if ob is None:ob=st
    return ob

def ellipse(name,x,y,rx,ry,color,z,stroke=0,parent=None):
    k=.55228475
    return path(name,f'M {x+rx} {y} C {x+rx} {y+k*ry} {x+k*rx} {y+ry} {x} {y+ry} C {x-k*rx} {y+ry} {x-rx} {y+k*ry} {x-rx} {y} C {x-rx} {y-k*ry} {x-k*rx} {y-ry} {x} {y-ry} C {x+k*rx} {y-ry} {x+rx} {y-k*ry} {x+rx} {y} Z',color,z,stroke,parent=parent)

def background():
    ob=path('Defocused grass and running track','M -20 -20 L 1940 -20 L 1940 1100 L -20 1100 Z','668E3F',-20)
    m=bpy.data.materials.new('Procedural defocused outdoor background');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');l.new(em.outputs[0],out.inputs[0]);geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.009;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.65;l.new(geo.outputs['Position'],noise.inputs['Vector'])
    grass=n.new('ShaderNodeValToRGB');grass.color_ramp.elements[0].position=.18;grass.color_ramp.elements[0].color=rgba('457A31');grass.color_ramp.elements[1].position=.82;grass.color_ramp.elements[1].color=rgba('7EA445');l.new(noise.outputs['Fac'],grass.inputs[0])
    a=n.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=.98;l.new(sep.outputs['Y'],a.inputs[0])
    b=n.new('ShaderNodeMath');b.operation='ADD';l.new(sep.outputs['X'],b.inputs[0]);l.new(a.outputs[0],b.inputs[1])
    c=n.new('ShaderNodeMapRange');c.inputs['From Min'].default_value=1000;c.inputs['From Max'].default_value=1100;l.new(b.outputs[0],c.inputs[0])
    band=n.new('ShaderNodeValToRGB');band.color_ramp.elements.remove(band.color_ramp.elements[1]);e=band.color_ramp.elements[0];e.position=0;e.color=(0,0,0,1)
    for p,col in [(.16,(1,1,1,1)),(.84,(1,1,1,1)),(1,(0,0,0,1))]:e=band.color_ramp.elements.new(p);e.color=col
    l.new(c.outputs[0],band.inputs[0])
    redmask=n.new('ShaderNodeValToRGB');redmask.color_ramp.elements[0].position=.82;redmask.color_ramp.elements[0].color=(0,0,0,1);redmask.color_ramp.elements[1].position=1;redmask.color_ramp.elements[1].color=(1,1,1,1);l.new(c.outputs[0],redmask.inputs[0])
    mix=n.new('ShaderNodeMixRGB');l.new(band.outputs[0],mix.inputs[0]);l.new(grass.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=rgba('F3E8BB')
    red=n.new('ShaderNodeMixRGB');l.new(redmask.outputs[0],red.inputs[0]);l.new(mix.outputs[0],red.inputs[1]);red.inputs[2].default_value=rgba('9C3D2D');l.new(red.outputs[0],em.inputs[0]);ob.data.materials.clear();ob.data.materials.append(m)
    for i,(x,y,r) in enumerate([(1281,41,3.1),(1717,388,2.4),(1813,536,2.8),(227,591,2),(120,819,1.7),(1789,911,2)]):ellipse('Ambient dust %02d'%i,x,y,r,r,'DDD9B0',-18)

def arms():
    path('Far forearm silhouette','M 155 -20 L 883 -20 C 909 28 926 72 949 113 L 790 456 L 681 384 C 620 363 564 340 511 307 C 465 282 421 242 381 200 C 350 174 325 141 288 100 C 250 66 203 15 155 -20 Z','skin',0,9)
    path('Far forearm cel shadow','M 265 -20 C 306 36 351 93 407 137 C 435 153 451 173 484 183 C 508 192 530 205 549 222 C 572 239 606 245 626 261 C 647 280 674 279 696 300 C 719 314 726 335 727 351 L 770 438 L 684 385 C 591 350 527 317 453 262 C 347 185 236 66 171 -20 Z','shade',.3)
    path('Far hand little finger behind fist','M 1669 895 C 1701 922 1734 960 1753 992 C 1769 1027 1753 1056 1737 1069 L 1694 1053 L 1669 895 Z','skin',.5,8)
    path('Far wrist and fist silhouette','M 1339 490 C 1398 555 1475 643 1534 700 C 1560 726 1572 744 1591 750 C 1623 761 1657 768 1677 791 C 1702 816 1712 852 1705 894 C 1702 909 1710 929 1705 947 C 1700 967 1707 986 1720 1010 C 1731 1034 1738 1060 1755 1104 L 1179 1104 C 1151 1070 1140 1044 1136 1001 C 1132 937 1099 825 1072 765 L 1339 490 Z','skin',1,9)
    path('Far wrist dominant cel shadow','M 1339 493 C 1403 561 1443 611 1484 659 C 1451 676 1415 695 1388 724 C 1354 762 1326 811 1303 844 C 1275 885 1258 907 1240 947 C 1222 978 1197 1007 1172 1044 C 1165 1054 1158 1067 1182 1082 L 1197 1100 L 1168 1100 C 1144 1065 1140 1034 1136 1001 C 1132 936 1102 834 1072 765 Z','shade',1.3)
    path('Far fist lower cel shadow','M 1188 1081 C 1251 1101 1285 1079 1314 1054 C 1349 1024 1361 1014 1374 1030 C 1381 1042 1384 1058 1394 1080 L 1414 1110 L 1185 1110 Z','shade',1.4)
    path('Far fist outer fold shadow','M 1703 899 C 1711 934 1694 962 1708 992 L 1723 1021 L 1745 1061 L 1738 1070 C 1729 1045 1706 1009 1690 990 L 1663 1002 C 1694 966 1700 935 1703 899 Z','shade',1.5)
    path('Far fist knuckle crease','M 1641 848 C 1674 862 1693 885 1704 912',None,2,4)
    path('Far fist curled crease','M 1645 952 C 1673 978 1674 1011 1675 1053 C 1677 1077 1675 1094 1674 1113',None,2,4)
    ellipse('Knuckle crease dot',1637,945,1.5,1.6,'ink',2)
    for i,p in enumerate(['M 1381 707 C 1410 770 1450 827 1496 884','M 1419 698 C 1469 755 1528 814 1579 852','M 1345 758 C 1382 830 1424 899 1456 962']):path('Soft wrist construction '+str(i),p,None,1.7,1.6,'AAA8D1')

def holding_hand():
    path('Near palm silhouette','M -25 739 C 72 740 163 699 244 654 C 304 629 358 612 405 591 L 570 518 L 695 594 C 768 678 810 735 824 798 C 843 844 803 892 760 906 C 729 916 704 910 677 906 C 660 910 645 906 631 910 C 620 927 602 951 577 964 C 549 983 521 983 490 978 C 457 983 415 1001 374 1006 C 352 1011 330 1007 309 1014 C 274 1025 242 1025 207 1036 C 159 1047 125 1065 95 1086 L -25 1100 Z','skin',3,9)
    path('Near palm lower shadow','M -25 1058 C 70 1019 157 990 241 971 C 304 956 365 943 435 929 C 465 937 496 938 519 928 C 551 915 564 896 582 878 C 601 861 619 870 637 867 C 660 864 663 857 658 840 C 652 821 665 803 682 796 C 702 787 729 794 748 783 L 772 761 L 798 778 C 813 812 816 835 791 864 C 767 894 737 904 699 900 L 676 906 C 657 908 642 905 631 910 C 611 944 579 973 549 978 C 523 984 507 979 490 978 C 452 986 417 1001 373 1007 C 353 1011 331 1007 308 1014 C 271 1026 235 1027 206 1036 C 161 1047 122 1066 94 1087 L -25 1100 Z','shade',3.2)
    path('Near palm line','M 461 731 C 473 734 483 732 494 730',None,3.5,2,'8B88B4')
    path('Upper gripping finger','M 400 591 C 387 574 391 545 392 519 C 395 484 418 475 448 470 C 479 468 495 459 514 446 C 539 428 564 428 583 437 C 600 443 614 454 623 472 C 620 495 598 505 579 521 C 554 549 524 564 493 580 C 474 591 460 608 439 612 C 420 616 407 607 400 591 Z','skin',4,7)
    path('Upper finger cel shadow','M 413 477 C 442 475 482 486 511 507 C 521 515 528 523 531 529 C 491 536 457 555 425 552 C 412 552 399 549 393 544 C 390 571 391 585 402 599 C 418 617 437 615 452 606 C 470 590 490 579 517 568 C 555 545 587 513 621 477 C 611 453 585 435 559 433 C 539 430 522 441 500 454 C 469 471 443 465 413 477 Z','shade',4.3)
    path('Upper finger tiny crease','M 396 557 C 409 574 419 591 405 602',None,4.4,2.5,'6D6C95')
    path('Middle gripping finger','M 618 474 C 590 481 574 492 554 517 C 525 550 491 563 463 585 C 441 602 441 623 446 646 C 450 668 470 684 491 689 C 523 678 551 651 582 635 C 606 622 628 615 647 594 C 665 573 664 542 645 519 L 618 474 Z','skin',4.8,7)
    path('Middle finger lower cel shadow','M 446 635 C 458 654 475 660 491 655 C 523 649 553 623 577 609 C 599 594 619 568 642 543 L 657 562 C 653 588 637 609 615 621 C 580 638 545 660 520 676 C 509 685 500 689 490 689 C 462 679 451 665 446 635 Z','shade',5)
    path('Ring finger silhouette','M 611 627 C 584 619 561 630 540 646 C 515 662 491 688 484 708 C 474 733 484 756 502 774 C 518 788 540 789 556 785 C 587 778 612 762 638 742 C 656 729 675 712 681 693 C 685 678 670 653 653 641 C 641 633 627 628 611 627 Z','skin',7,7)
    path('Ring finger lower shadow','M 486 738 C 501 755 512 763 530 757 C 558 746 586 731 616 720 C 641 712 662 696 677 679 C 687 696 670 718 643 738 C 613 761 589 777 556 785 C 527 792 497 778 486 751 Z','shade',7.2)
    path('Ring fingernail','M 493 697 C 504 684 522 672 539 666 C 548 662 551 677 557 693 C 565 715 563 725 548 735 C 534 745 517 748 505 741 C 492 734 486 713 493 697 Z','nail',7.6,3.4,'nailink')

def cuff():
    root=bpy.data.objects.new('CUFF · editable contour assembly',None);bpy.context.collection.objects.link(root)
    def P(name,p,c,z,s=0,ink=None):return path(name,p,c,z,s,ink,parent=root)
    P('Cuff underside rim','M 605 516 C 593 530 582 548 588 576 L 600 603 L 908 908 C 921 927 941 923 956 916 C 1006 896 1052 848 1098 804 L 1435 457 C 1471 420 1503 373 1498 339 L 1459 324 Z','steelside',5.1,9)
    P('Cuff face','M 607 510 C 724 363 887 164 1033 62 C 1070 35 1107 3 1138 3 C 1152 1 1164 10 1178 25 L 1484 316 C 1493 326 1494 332 1492 341 C 1384 427 1208 599 1069 751 L 955 863 C 948 871 942 869 933 862 L 616 561 C 599 546 600 528 607 510 Z','steel',5.8,8)
    face=bpy.data.objects['Cuff face'];face.data.materials.clear();face.data.materials.append(mat('Weathered steel','464C64',True))
    P('Cuff lower edge','M 617 563 L 938 865 C 945 873 953 871 960 865 L 1086 741 C 1060 784 1020 823 992 850 L 951 897 C 940 909 933 915 928 917 L 914 907 L 605 603 C 589 589 584 572 590 548 Z','343D50',6)
    P('Cuff bottom rim highlight','M 605 568 L 939 877 L 931 906 L 913 897 L 603 597 C 590 584 590 573 594 563 Z','3B465A',6.1)
    P('Cuff left edge bevel','M 608 507 C 735 341 882 171 1033 62 C 1075 30 1107 5 1136 4 C 1115 12 1089 33 1064 52 C 894 191 763 349 632 508 L 619 538 L 609 531 Z','66738E',6.2)
    P('Cuff right edge bevel','M 1485 327 L 1492 340 C 1380 429 1211 598 1069 751 L 955 863 L 945 864 C 999 802 1051 752 1110 691 C 1216 582 1344 458 1440 379 L 1468 351 L 1476 351 L 1476 335 Z','6E7C99',6.3)
    P('Cuff right bent wall','M 1492 341 C 1482 382 1462 407 1439 435 L 1075 788 L 1062 778 L 1360 474 C 1372 459 1381 474 1362 491 L 1347 506 L 1356 517 L 1437 435 C 1465 401 1486 371 1492 341 Z','343D4D',6.5,3.5)
    P('Cuff bent notch','M 1349 500 C 1359 483 1371 475 1368 469 C 1360 467 1342 482 1338 494 L 1347 511 L 1358 524',None,6.8,6)
    # Rust patches are independently placed drawing accents, not an extracted mask.
    rusts=['M 912 152 L 923 148 L 928 159 L 920 170 L 921 183 L 933 188 L 930 198 L 910 194 L 905 181 L 907 167 Z',
    'M 937 133 L 948 128 L 963 141 L 958 147 L 946 143 L 939 147 L 930 143 Z',
    'M 1003 135 C 1013 137 1022 143 1025 149 C 1015 151 1008 144 1003 135 Z',
    'M 796 359 L 808 367 L 814 377 L 811 386 L 823 401 L 830 410 L 827 421 L 845 438 L 852 454 L 840 452 L 824 437 L 812 432 L 809 421 L 796 418 L 788 406 L 798 399 L 814 408 L 815 400 L 799 394 L 793 382 L 799 377 Z',
    'M 1122 581 L 1138 570 L 1146 578 L 1140 589 L 1147 602 L 1141 610 L 1150 623 L 1145 633 L 1128 633 L 1122 646 L 1105 641 L 1094 632 L 1098 619 L 1106 610 L 1116 609 L 1121 598 Z',
    'M 635 483 L 646 489 L 649 500 L 642 509 L 650 522 L 641 527 L 631 516 L 626 505 Z',
    'M 1056 640 L 1065 643 L 1071 652 L 1063 660 L 1059 655 Z',
    'M 798 327 L 806 323 L 820 337 L 817 347 L 804 342 L 800 343 Z',
    'M 1343 429 L 1357 422 L 1362 430 L 1353 440 L 1344 439 Z',
    'M 1381 250 L 1390 253 L 1388 265 L 1394 269 L 1388 276 L 1376 268 Z']
    for i,p in enumerate(rusts):P('Oxide patch %02d'%i,p,'rust',6.6)
    rnd=random.Random(1703)
    spots=[(1089,173,4,2),(1108,173,5,3),(1113,159,4,2),(1127,163,5,3),(1154,132,11,4),(1144,101,3,2),(1162,105,3,2),(973,214,8,5),(988,207,4,4),(743,381,6,4),(766,352,6,3),(777,369,8,4),(699,499,4,4),(723,493,5,4),(859,349,5,4),(913,355,9,6),(1200,179,4,3),(1217,180,4,3),(1211,193,5,3),(1226,202,4,3),(1269,311,8,5),(1289,316,6,4),(1317,328,3,2),(1288,393,5,4),(1357,392,8,4),(1138,466,10,5),(1187,472,6,3),(1220,468,8,5),(1037,631,10,5),(1096,674,7,4),(1081,661,5,3),(1008,754,5,4),(953,691,5,4),(1068,710,6,4)]
    for i,(x,y,rx,ry) in enumerate(spots):
        pts=[]
        for k in range(6):
            a=2*math.pi*k/6;rr=rnd.uniform(.6,1.3);pts.append((x+math.cos(a)*rx*rr,y+math.sin(a)*ry*rr))
        s='M '+' L '.join(f'{a:.1f} {b:.1f}' for a,b in pts)+' Z';P('Oxide fleck %02d'%i,s,'rust',6.7)
    P('Upper scratch dark edge','M 969 172 C 1023 150 1090 133 1148 120 C 1115 139 1045 151 969 172 Z','20273B',6.9)
    P('Upper scratch highlight','M 969 169 C 1024 147 1092 128 1148 120 C 1106 123 1022 144 969 169 Z','8A96B9',7)
    P('Left scratch dark edge','M 675 477 L 784 394 L 741 441 Z','20273B',6.9)
    P('Left scratch highlight','M 675 475 L 782 393 L 731 440 Z','8795BC',7)
    P('Long diagonal score dark edge','M 1065 455 L 1029 590 L 986 711 L 996 634 Z','252C41',6.9)
    P('Long diagonal score highlight','M 1057 469 L 1064 456 L 1032 583 L 990 710 L 985 713 L 1006 610 Z','7888AC',7)
    P('Upper right tiny scratch','M 1391 231 L 1427 300 L 1412 280 Z','263045',7)
    P('Upper right scratch glint','M 1390 230 L 1424 295 L 1405 253 Z','8B99BA',7.1)
    return root

def numerals(root):
    zero='M 880 418 C 891 402 906 388 922 383 C 934 379 946 385 958 397 L 1024 461 C 1038 474 1040 487 1030 500 L 1008 524 C 995 537 980 536 965 524 L 886 452 C 875 442 873 429 880 418 Z'
    hole='M 904 429 C 916 415 925 411 936 419 L 991 471 C 1000 479 999 487 990 495 C 984 501 977 502 970 495 L 913 443 C 906 437 901 436 904 429 Z'
    shine='M 880 419 C 891 402 906 388 922 383 C 935 379 947 387 958 398 L 1025 463 C 1033 472 1028 478 1020 473 L 949 408 C 936 396 925 394 913 403 L 891 427 C 884 432 875 427 880 419 Z'
    lower='M 911 451 L 969 504 C 979 511 988 512 997 505 L 1007 496 C 1015 490 1022 495 1017 503 L 1004 516 C 995 525 982 526 970 517 L 913 464 C 905 457 903 447 911 451 Z'
    for i,(dx,dy) in enumerate([(0,0),(87,-89),(176,-177)]):
        tr=lambda x,y,dx=dx,dy=dy:(x+dx,y+dy)
        sh=lambda x,y,dx=dx,dy=dy:(x+dx,y+dy+18)
        path('Raised zero %d shadow'%i,zero,'number_shadow',8,transform=sh,parent=root)
        path('Raised zero %d body'%i,zero,'number',8.3,1,'59627E',transform=tr,parent=root)
        path('Raised zero %d inner opening'%i,hole,'number_shadow',8.5,transform=tr,parent=root)
        path('Raised zero %d recessed bottom'%i,'M 918 440 L 972 492 C 980 499 987 498 994 491 L 986 483 L 934 433 C 927 430 921 433 918 440 Z','3A4259',8.6,transform=tr,parent=root)
        path('Raised zero %d top bevel'%i,shine,'7C87AC',8.8,transform=tr,parent=root)
        path('Raised zero %d lower bevel'%i,lower,'7A87AA',8.8,transform=tr,parent=root)
    one='M 825 486 C 831 472 840 462 850 466 C 860 471 862 478 870 486 L 953 566 C 962 576 955 584 948 584 C 941 584 935 581 928 575 L 849 503 C 840 497 831 500 825 497 Z'
    path('Raised one shadow',one,'number_shadow',8,transform=lambda x,y:(x,y+22),parent=root)
    path('Raised one',one,'number',8.4,parent=root)
    path('Raised one upper glint','M 825 486 C 831 472 840 462 850 466 C 860 470 862 478 870 486 L 953 566 C 960 574 954 579 947 575 L 861 491 C 852 482 846 480 839 489 C 834 495 823 497 825 486 Z','7D88AD',8.6,parent=root)
    path('Raised one inner bevel','M 833 500 L 848 494 L 936 578 L 927 575 L 849 507 L 838 514 Z','5D6685',8.6,parent=root)
    # Small serial mounting panel and spindle above the weight numbers.
    path('Upper small serial panel depth','M 1215 120 L 1235 116 L 1345 218 C 1354 228 1350 237 1336 242 L 1212 136 Z','number_shadow',8,parent=root)
    path('Upper small serial panel','M 1209 125 L 1228 116 C 1235 115 1240 120 1248 128 L 1334 209 C 1341 216 1340 223 1332 227 L 1316 230 L 1209 138 C 1201 133 1206 128 1209 125 Z','number',8.3,parent=root)
    for i,(x,y) in enumerate([(1247,150),(1292,191)]):
        path('Serial inset '+str(i),f'M {x-8} {y-10} C {x-1} {y-18} {x+6} {y-10} {x+12} {y-3} L {x+26} {y+12} C {x+32} {y+20} {x+24} {y+26} {x+17} {y+20} L {x-3} {y+2} C {x-10} {y-3} {x-11} {y-7} {x-8} {y-10} Z','number_shadow',8.6,parent=root)
        path('Serial bevel '+str(i),f'M {x+14} {y+8} C {x+19} {y+3} {x+25} {y+9} {x+29} {y+14} C {x+35} {y+22} {x+26} {y+26} {x+20} {y+20} Z','8591B7',8.7,parent=root)
    path('Small spindle','M 1155 163 L 1166 158 L 1294 263 L 1276 279 L 1152 175 Z','687497',8.3,parent=root)
    ellipse('Spindle head',1160,166,12,8,'8591B1',8.5,1,parent=root)
    path('Spindle shadow','M 1222 217 C 1233 205 1250 209 1262 220 L 1298 251 C 1310 260 1301 273 1280 284 C 1274 286 1267 281 1260 275 L 1231 250 C 1219 240 1216 228 1222 217 Z','number_shadow',8.5,parent=root)
    ellipse('Spindle rounded shoulder',1248,234,28,22,'414B64',8.7,parent=root)
    path('Spindle pin glint','M 1263 235 L 1275 225 C 1280 222 1287 228 1282 235 L 1272 244 C 1265 249 1257 242 1263 235 Z','8793B8',8.9,parent=root)
    for i,p in enumerate(['M 1142 266 C 1151 259 1157 268 1152 277 L 1152 286 C 1148 295 1140 287 1140 278 Z','M 1196 271 C 1204 265 1211 274 1206 284 L 1208 293 C 1206 303 1199 295 1198 286 Z','M 991 372 L 1000 365 L 1004 373 L 998 384 L 992 381 Z','M 1003 481 L 1010 476 L 1013 482 L 1007 491 L 1001 488 Z','M 907 438 L 913 445 L 909 452 L 902 446 Z','M 980 529 L 989 523 L 998 521 L 994 531 L 982 538 Z','M 818 502 L 831 491 L 836 497 L 827 508 L 817 511 Z']):path('Numeral rust scar %d'%i,p,'rust',9,parent=root)

def latch(root):
    path('Latch left hinge dark','M 682 552 L 728 517 C 738 511 746 516 754 526 L 765 539 L 755 562 L 704 612 L 678 595 L 672 576 Z','steelside',10,6,parent=root)
    path('Latch left hinge top','M 683 551 L 728 517 C 736 511 743 518 751 526 L 761 538 L 711 590 C 700 601 690 598 680 588 C 669 577 673 565 683 551 Z','58647F',10.3,5,parent=root)
    path('Latch left hinge highlight','M 713 537 L 731 522 L 749 537 L 739 546 L 730 541 L 721 548 Z','7382A1',10.5,parent=root)
    path('Latch left hinge bevel','M 680 580 L 703 592 L 751 549 L 754 560 L 705 608 L 685 598 Z','414D65',10.6,parent=root)
    path('Latch central catch','M 728 580 C 736 576 742 578 752 586 L 860 689 C 867 697 865 706 859 715 L 795 830 C 787 843 775 851 764 844 L 678 756 C 666 743 670 733 678 718 L 716 602 Z','steel',10,7,parent=root)
    path('Latch central side','M 854 701 L 866 700 L 800 826 C 793 839 780 854 765 846 L 756 837 L 776 839 L 793 817 Z','333C4D',10.3,4,parent=root)
    path('Latch central lower blue bevel','M 682 729 C 695 689 715 666 739 671 C 766 676 792 701 801 726 L 784 765 L 762 773 L 725 720 C 711 702 692 720 682 737 Z','657197',10.4,parent=root)
    path('Latch top chamfer','M 734 585 C 740 581 746 586 751 591 L 854 688 C 860 695 858 700 852 705 L 842 709 L 727 601 Z','7D89AC',10.7,4,'293044',parent=root)
    path('Latch top chamfer glint','M 735 587 L 851 697 L 845 702 L 730 593 Z','8F9BBD',10.8,parent=root)
    path('Latch right hinge depth','M 845 714 L 882 682 C 892 673 899 680 907 688 L 924 704 L 920 733 L 875 776 L 843 756 L 832 736 Z','steelside',11,6,parent=root)
    path('Latch right hinge cap','M 845 709 L 880 679 C 888 672 895 678 901 684 L 921 704 L 873 753 C 861 765 847 757 839 748 C 830 737 834 720 845 709 Z','58647F',11.3,5,parent=root)
    path('Latch right hinge highlight','M 872 695 L 887 682 L 907 701 L 897 710 L 884 700 L 878 706 Z','75819F',11.5,parent=root)
    path('Latch right hinge bevel','M 839 741 L 864 754 L 912 714 L 913 727 L 875 768 L 852 758 Z','414C64',11.6,parent=root)
    # Thumb overlaps the catch; source silhouette controls this final foreground shape.
    path('Near thumb silhouette','M 627 747 C 647 725 668 703 693 696 C 711 689 736 698 751 715 C 768 732 775 746 770 767 C 766 792 749 814 744 837 C 740 862 728 887 707 898 C 684 910 665 904 646 906 C 630 907 623 917 617 926 L 570 897 L 588 798 Z','skin',12)
    path('Near thumb outer contour','M 627 747 C 647 725 668 703 693 696 C 711 689 736 698 751 715 C 768 732 775 746 770 767 C 766 792 749 814 744 837 C 740 862 728 887 707 898 C 684 910 665 904 646 906 C 630 907 623 917 617 926',None,12.5,7)
    path('Near thumb cel shadow','M 766 767 C 749 784 730 792 706 791 C 689 790 674 796 665 808 C 654 824 656 835 661 846 C 664 856 655 868 640 868 C 621 868 607 864 595 873 L 575 896 L 617 926 C 624 914 632 908 646 906 C 668 904 685 910 707 898 C 730 885 739 860 744 837 C 748 814 765 791 766 767 Z','shade',12.3)
    path('Near palm shadow join','M 556 891 L 614 930 L 633 909 L 592 870 Z','shade',12.4)
    path('Near palm restored outer contour','M 646 906 C 630 907 623 917 617 926 C 608 939 594 955 577 964',None,13,9)
    path('Near thumb nail crease','M 766 759 C 743 782 723 800 706 823 C 697 835 690 850 702 853 C 718 859 731 843 737 828',None,12.6,3.6,'676891')
    path('Near palm to ring finger fold','M 627 748 C 616 762 605 773 590 782 C 577 790 567 792 558 785',None,12.5,6)

def build_scene(source_frame:int=330,output_path:str=None,resolution=(1920,1080),samples:int=8):
    if int(source_frame)!=330:
        raise ValueError('Validated artwork currently supports only source frame330; motion is not yet authored.')
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for x in list(bpy.data.materials):bpy.data.materials.remove(x)
    M.clear();scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples;scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.render.resolution_x=resolution[0];scene.render.resolution_y=resolution[1];scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world.color=(0,0,0)
    background();arms();holding_hand();root=cuff();numerals(root);latch(root)
    # Keep the outer ink above its own cel-shading regions, below the next anatomy layer.
    outline_depths={'Far forearm silhouette':.6,'Far wrist and fist silhouette':1.9,'Far hand little finger behind fist':.9,'Near palm silhouette':3.7,'Upper gripping finger':4.6,'Middle gripping finger':5.4,'Ring finger silhouette':7.5,'Cuff face':6.8}
    for name,depth in outline_depths.items():
        bpy.data.objects[name+' · contour'].location.z=depth
    camera_data=bpy.data.cameras.new('Reference composition camera');camera=bpy.data.objects.new('Reference composition camera',camera_data);bpy.context.collection.objects.link(camera)
    camera.location=(960,-540,2000);camera.rotation_euler=(0,0,0);camera_data.type='ORTHO';camera_data.ortho_scale=1920;camera_data.clip_start=.1;camera_data.clip_end=5000;camera_data.sensor_fit='HORIZONTAL';scene.camera=camera
    scene.render.fps=30;scene.frame_start=331;scene.frame_end=331;scene.frame_set(source_frame+1)
    scene['authorship']='Independent manual contour reconstruction from authorized raw video; no other AI sources inspected.'
    scene['validated_source_frames']='330';scene['source_frame_zero_based']=source_frame;scene['reference_dimensions']='1920x1080';scene['scope']='Cuff close-up key pose at source frame 330. Editable curves and procedural background. Animation pending.'
    scene['source_image_usage']='No source image textures, reference plane, or per-pixel vectorization.'
    if output_path:scene.render.filepath=os.path.abspath(output_path)
    return scene

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    ap=argparse.ArgumentParser();ap.add_argument('--frame',type=int,default=330);ap.add_argument('--output',default='cuff_00330.png');ap.add_argument('--blend',default='scene.blend');ap.add_argument('--resolution',default='1920x1080');ap.add_argument('--samples',type=int,default=8);ap.add_argument('--no-render',action='store_true')
    a=ap.parse_args(args);res=tuple(int(v) for v in a.resolution.lower().split('x'))
    scene=build_scene(a.frame,a.output,res,a.samples);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    if not a.no_render:bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
