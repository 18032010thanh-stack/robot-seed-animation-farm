"""Second independent cuff version: native shape-key key-pose reconstruction.
This imports only this author's frozen frame330 generator. Every new pose comes
from direct inspection of the authorized raw video, never another AI's work.
"""
import bpy, math, os, sys, argparse, importlib.util, numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_cuff_still',HERE/'build_scene.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
KEYS=[315,330,345,360,375]
SUPPORTED_SOURCE_RANGE=(315,376)
SOURCE_QUAD=[(607,510),(1138,3),(1492,341),(955,863)]
TARGET_QUADS={315:[(624,553),(1141,-40),(1555,315),(1004,916)],330:SOURCE_QUAD,345:[(598,479),(1095,38),(1430,355),(884,812)],360:[(585,460),(1075,60),(1390,378),(850,782)],375:[(541,274),(969,-90),(1272,185),(794,560)]}

def homography(src,dst):
    a=[];b=[]
    for (x,y),(u,v) in zip(src,dst):
        a.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);b.extend([u,v])
    h=np.linalg.solve(np.asarray(a,float),np.asarray(b,float));return np.r_[h,1].reshape(3,3)
H={f:homography(SOURCE_QUAD,TARGET_QUADS[f]) for f in KEYS}

def affine(src,dst):
    a=np.asarray([[x,y,1] for x,y in src]);z=np.linalg.solve(a,np.asarray(dst));return np.array([[z[0,0],z[1,0],z[2,0]],[z[0,1],z[1,1],z[2,1]],[0,0,1]])
HAND_SRC=[(0,739),(560,432),(704,694)]
HAND_H={315:affine(HAND_SRC,[(0,801),(549,449),(745,746)]),330:np.eye(3),345:affine(HAND_SRC,[(0,682),(548,426),(650,650)]),360:affine(HAND_SRC,[(0,638),(535,403),(610,638)]),375:affine(HAND_SRC,[(-740,838),(-205,603),(-130,838)])}

def warp(points,m):
    a=np.c_[points,np.ones(len(points))]@m.T;return a[:,:2]/a[:,2,None]

def sample_nodes(nodes,closed,count):
    dense=[]
    for i in range(len(nodes) if closed else len(nodes)-1):
        p0=np.asarray(nodes[i][0]);p1=np.asarray(nodes[i][2]);p2=np.asarray(nodes[(i+1)%len(nodes)][1]);p3=np.asarray(nodes[(i+1)%len(nodes)][0])
        for t in np.linspace(0,1,25,endpoint=False):dense.append((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3)
    dense.append(np.asarray(nodes[0 if closed else -1][0]));dense=np.asarray(dense)
    ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(dense,axis=0),axis=1))]
    tgt=np.linspace(0,ds[-1],count,endpoint=not closed)
    return np.c_[np.interp(tgt,ds,dense[:,0]),np.interp(tgt,ds,dense[:,1])]

def sample_path(path,count):
    nd,closed=base.path_nodes(path);return sample_nodes(nd,closed,count)

OV={345:{
'Upper gripping finger':'M 389 552 C 373 536 378 517 389 493 C 400 462 407 439 434 437 C 460 433 481 443 507 435 C 539 424 557 419 576 430 C 591 438 596 448 598 458 C 578 473 553 482 535 502 C 520 521 506 532 485 535 C 462 541 449 568 426 573 C 408 576 396 566 389 552 Z',
'Upper finger cel shadow':'M 387 534 C 409 544 426 514 450 499 C 472 482 489 486 508 497 C 523 507 533 510 543 503 L 573 477 L 598 458 C 580 481 555 492 537 513 C 519 532 498 538 480 544 C 460 553 443 572 426 573 C 409 578 391 567 387 554 Z',
'Middle gripping finger':'M 590 463 C 561 468 548 480 530 500 C 507 526 483 533 461 550 C 437 568 432 587 438 609 C 440 631 455 648 472 653 L 512 626 L 590 590 C 621 580 632 561 628 538 L 590 463 Z',
'Middle finger lower cel shadow':'M 438 607 C 449 624 468 631 485 622 L 550 584 C 576 570 599 549 613 532 L 627 550 C 622 573 608 582 589 590 L 520 626 L 474 653 C 451 644 442 627 438 607 Z',
'Ring finger silhouette':'M 613 553 C 585 540 557 540 536 549 C 514 558 499 576 497 595 C 492 616 503 636 521 647 C 542 660 564 670 584 681 L 626 640 C 646 622 656 610 651 594 C 646 577 631 563 613 553 Z',
'Ring finger lower shadow':'M 501 616 C 514 638 537 641 553 632 C 571 621 583 597 598 582 C 618 593 637 597 649 595 C 656 610 644 625 626 640 L 584 681 C 553 665 523 650 508 636 Z',
'Ring fingernail':'M 564 549 C 579 548 596 551 612 559 C 626 566 630 583 632 596 C 634 609 619 612 605 607 C 586 599 568 578 564 561 Z',
'Near thumb silhouette':'M 583 687 C 596 665 616 649 637 649 C 663 646 683 661 696 680 C 708 697 707 716 696 738 C 684 759 682 780 677 804 C 673 826 659 844 638 852 C 617 859 600 853 584 861 C 573 877 557 894 545 902 L 499 871 L 531 751 Z',
'Near thumb outer contour':'M 583 687 C 596 665 616 649 637 649 C 663 646 683 661 696 680 C 708 697 707 716 696 738 C 684 759 682 780 677 804 C 673 826 659 844 638 852 C 617 859 600 853 584 861 C 573 877 557 894 545 902',
'Near thumb cel shadow':'M 697 707 C 685 732 662 741 647 761 C 629 784 634 800 620 820 C 612 833 592 836 580 833 C 559 830 551 845 539 857 L 511 877 L 546 902 C 560 892 573 878 584 861 C 600 853 617 859 638 852 C 659 844 673 826 677 804 C 682 780 684 759 696 738 Z',
'Near thumb nail crease':'M 696 699 C 677 726 657 745 645 765 C 636 782 631 798 644 801 C 661 807 673 789 677 777',
'Near palm restored outer contour':'M 606 853 C 592 852 586 858 578 870 C 568 883 557 894 545 902',
'Near palm shadow join':'M 510 860 L 548 903 L 582 870 L 551 844 Z',
'Near palm to ring finger fold':'M 583 687 C 574 705 560 722 546 741 C 534 746 521 740 511 735',
'Far forearm cel shadow':'M 234 -20 L 284 -20 C 364 87 435 177 486 246 C 513 266 547 280 578 293 C 609 307 638 320 663 339 L 700 360 L 655 366 C 596 340 531 310 486 276 C 419 223 321 89 234 -20 Z',
},360:{
'Latch central catch':'M 526 550 L 692 504 C 703 499 711 504 719 514 L 780 592 C 788 603 784 612 774 618 L 608 695 C 594 702 583 709 571 700 L 490 607 C 479 591 482 574 496 562 Z',
'Latch central side':'M 600 672 L 780 602 L 785 617 L 612 700 C 598 708 588 710 578 702 L 584 689 Z',
'Latch central lower blue bevel':'M 575 565 C 591 551 617 542 637 544 C 660 545 682 563 694 584 C 703 603 691 621 671 628 C 644 639 617 629 594 611 C 579 600 567 579 575 565 Z',
'Latch top chamfer':'M 496 561 C 509 550 521 554 534 568 L 608 652 C 618 663 614 677 602 690 L 586 704 C 578 710 568 701 558 691 L 488 608 C 477 593 481 573 496 561 Z',
'Latch top chamfer glint':'M 496 561 C 510 553 520 559 529 568 L 604 654 L 601 660 L 523 572 C 514 562 505 559 496 566 Z',
'Far wrist dominant cel shadow':'M 1218 488 C 1271 552 1360 651 1422 713 C 1444 734 1470 748 1493 760 C 1517 773 1531 794 1535 821 C 1517 799 1500 800 1484 818 C 1413 807 1352 797 1307 805 C 1203 793 1127 815 1070 850 C 1052 862 1039 878 1023 901 C 1009 846 1004 796 986 739 L 970 700 L 1218 488 Z',
'Far fist lower cel shadow':'M 1075 1003 C 1108 1004 1131 1002 1145 986 C 1172 958 1194 972 1207 995 C 1219 1014 1221 1052 1241 1083 L 1270 1100 L 1080 1100 Z',
},375:{
'Far wrist and fist silhouette':'M 1105 302 C 1171 378 1254 483 1318 535 C 1341 543 1375 553 1399 575 C 1422 596 1430 619 1430 646 C 1431 666 1437 689 1452 711 C 1460 728 1482 743 1487 764 C 1497 788 1491 805 1485 820 C 1504 839 1511 855 1514 881 C 1517 919 1518 940 1530 966 C 1543 995 1550 1030 1546 1100 L 1335 1100 C 1335 1066 1324 1033 1303 1001 C 1289 980 1280 966 1270 941 C 1258 912 1239 890 1223 868 C 1211 849 1196 832 1174 821 C 1154 812 1139 804 1128 787 C 1119 774 1114 759 1118 739 C 1107 759 1109 781 1113 797 C 1117 819 1128 847 1130 867 C 1132 887 1122 907 1119 921 C 1116 943 1114 956 1098 967 C 1086 977 1069 980 1051 973 C 1032 966 1019 950 1014 932 C 1011 917 1015 899 1011 884 C 1005 859 1008 841 1010 817 C 1013 797 1007 781 999 768 C 991 757 975 742 968 724 C 959 703 957 674 949 642 L 902 507 Z',
'Far hand little finger behind fist':'M 1426 681 C 1461 718 1481 741 1489 766 C 1497 791 1492 808 1485 821 L 1459 792 L 1426 681 Z',
'Far wrist dominant cel shadow':'M 1105 302 C 1171 378 1254 483 1318 535 C 1341 543 1375 553 1399 575 C 1416 590 1429 610 1430 638 C 1420 614 1406 604 1393 608 C 1379 613 1368 624 1361 638 C 1354 649 1348 661 1342 669 C 1297 646 1237 621 1191 612 C 1144 600 1115 624 1086 649 C 1054 674 1024 694 1003 716 L 978 743 C 968 719 958 680 949 642 L 902 507 Z',
'Far fist lower cel shadow':'M 977 701 C 996 724 1011 752 1036 765 C 1057 744 1075 725 1090 718 C 1110 710 1119 728 1123 744 C 1106 766 1106 791 1115 815 C 1124 837 1130 857 1130 877 C 1129 898 1119 916 1119 935 C 1105 947 1085 948 1065 945 C 1045 945 1034 935 1037 926 L 1072 906 C 1044 881 1025 863 1014 838 C 1009 815 1016 793 999 768 C 982 749 974 730 977 701 Z',
'Far fist outer fold shadow':'M 1427 646 C 1428 671 1437 689 1452 711 C 1469 735 1486 751 1490 779 C 1492 793 1488 808 1485 820 C 1468 793 1454 770 1437 748 C 1425 727 1422 707 1407 692 C 1394 681 1388 680 1376 681 C 1381 659 1400 649 1427 646 Z',
'Far fist knuckle crease':'M 1366 602 C 1398 620 1410 645 1417 678 C 1420 711 1436 744 1458 775 C 1471 796 1479 812 1485 821',
'Far fist curled crease':'M 1359 678 C 1380 710 1372 739 1389 768 C 1409 800 1433 832 1457 859 C 1475 882 1482 901 1486 926 C 1495 975 1525 1010 1543 1051',
'Soft wrist construction 0':'M 1129 511 C 1145 574 1164 638 1207 681',
'Soft wrist construction 1':'M 1184 505 C 1209 552 1237 605 1284 640',
'Soft wrist construction 2':'M 1233 523 C 1263 554 1295 582 1328 601',
'Latch central catch':'M 543 305 L 649 306 C 661 306 671 316 679 325 L 731 385 C 737 394 730 402 719 405 L 607 425 C 594 429 582 425 571 413 L 493 333 C 481 319 487 301 503 295 Z',
'Latch central side':'M 604 390 L 729 386 L 731 404 L 609 426 C 595 431 583 427 576 418 L 591 407 Z',
'Latch central lower blue bevel':'M 554 323 C 571 310 592 315 608 327 C 624 341 641 356 659 370 C 665 377 662 382 650 383 L 597 379 C 583 367 564 346 554 333 Z',
'Latch top chamfer':'M 496 295 C 511 287 521 295 534 307 L 607 384 C 614 393 610 404 599 412 L 584 424 C 577 430 563 415 554 406 L 490 337 C 477 323 478 306 496 295 Z',
'Latch top chamfer glint':'M 494 299 C 507 291 518 299 529 311 L 602 386 L 598 391 L 522 315 C 510 302 503 300 494 304 Z',
}}
OV[345].update({
'Near palm silhouette':'M -30 685 C 75 687 158 653 238 619 C 303 597 362 580 412 565 L 542 500 L 645 553 C 719 616 773 716 784 777 C 801 822 778 858 744 872 C 716 884 688 879 657 868 C 632 858 607 857 585 859 C 571 876 554 900 532 910 C 510 922 480 923 451 919 C 419 925 388 939 356 944 C 326 952 300 945 278 947 C 234 949 196 962 159 975 C 105 991 61 1012 -30 1065 Z',
'Near palm lower shadow':'M -30 967 C 74 929 169 929 245 909 C 290 915 335 906 386 907 C 428 908 466 898 498 881 C 530 862 554 842 580 833 L 609 842 L 585 859 C 571 876 554 900 532 910 C 510 922 480 923 451 919 C 419 925 388 939 356 944 C 326 952 300 945 278 947 C 234 949 196 962 159 975 C 105 991 61 1012 -30 1065 Z',
'Near lower curled finger':'M 497 624 C 477 634 465 653 469 674 C 473 699 493 720 513 730 L 540 741 L 581 683 C 556 670 533 654 514 638 Z',
'Near lower finger shadow':'M 473 676 C 486 693 498 704 512 699 L 551 671 L 581 683 L 540 741 L 513 730 C 493 720 478 701 473 676 Z',
})
OV[375]['Far wrist dominant cel shadow']='M 1105 302 C 1171 378 1254 483 1318 535 C 1341 543 1375 553 1399 575 C 1416 590 1429 610 1430 638 C 1420 617 1406 605 1393 608 C 1381 612 1372 618 1362 625 C 1324 608 1272 588 1220 579 C 1164 569 1119 581 1083 604 C 1045 627 1011 659 992 700 L 978 720 C 966 698 957 673 949 642 L 902 507 Z'
OV[375]['Cuff underside rim']='M 543 278 C 531 296 538 317 557 337 L 909 702 C 918 716 930 719 945 710 C 1064 618 1174 497 1258 398 C 1287 358 1299 315 1283 291 L 1266 271 L 1213 310 C 1103 421 1016 517 905 507 L 794 560 L 571 309 Z'

OV[315]={
'Far forearm silhouette':'M 75 -30 L 881 -30 C 906 25 930 74 975 115 L 750 450 L 710 416 C 624 380 559 354 496 316 C 411 264 340 209 269 148 C 193 81 75 27 75 -30 Z',
'Far forearm cel shadow':'M 200 -30 C 258 49 320 125 385 163 C 448 203 492 218 535 248 C 568 273 607 282 648 300 C 695 318 714 334 733 365 L 750 450 L 710 416 C 624 380 559 354 496 316 C 411 264 340 209 269 148 C 193 81 75 27 75 -30 Z'}
OV[345]['Far forearm silhouette']='M 214 -30 L 863 -30 C 885 22 899 70 920 109 L 745 415 L 655 366 C 597 339 531 311 486 276 C 419 223 321 89 214 -30 Z'
OV[360]['Far forearm silhouette']='M 239 -30 L 846 -30 C 870 22 890 78 908 112 L 700 397 L 637 352 C 578 325 528 302 482 267 C 411 207 309 70 239 -30 Z'
OV[360]['Far forearm cel shadow']='M 239 -30 L 279 -30 C 347 54 399 107 454 176 C 491 226 510 246 535 269 C 570 289 602 309 637 330 L 680 355 L 637 352 C 578 325 528 302 482 267 C 411 207 309 70 239 -30 Z'
OV[375]['Far forearm silhouette']='M 208 -30 L 827 -30 L 655 306 L 552 248 C 508 235 463 208 421 173 C 367 123 312 62 208 -30 Z'
OV[375]['Far forearm cel shadow']='M 208 -30 L 250 -30 C 320 50 401 86 450 161 C 477 183 519 190 551 205 L 590 221 L 552 248 C 508 235 463 208 421 173 C 367 123 312 62 208 -30 Z'

OV[345]['Near palm rear shadow']='M 665 718 C 713 706 758 748 778 788 C 790 820 766 851 740 861 C 714 873 676 867 650 853 L 611 840 Z'
OV[345]['Near palm shadow join']='M 475 894 C 503 874 521 865 541 850 L 567 836 L 590 845 L 579 868 L 547 902 L 523 913 Z'

OV[360].update({
'Near thumb silhouette':'M 578 707 C 595 687 613 675 631 677 C 646 678 658 690 657 704 C 655 721 648 740 644 759 C 640 781 628 797 610 804 C 592 811 574 808 555 813 C 542 830 524 850 509 860 L 472 836 L 496 770 Z',
'Near thumb outer contour':'M 578 707 C 595 687 613 675 631 677 C 646 678 658 690 657 704 C 655 721 648 740 644 759 C 640 781 628 797 610 804 C 592 811 574 808 555 813 C 542 830 524 850 509 860',
'Near thumb cel shadow':'M 652 707 C 637 724 622 732 609 747 C 595 762 596 781 580 790 C 564 798 552 792 540 804 L 506 837 L 509 860 C 528 848 542 830 555 813 C 574 808 592 811 610 804 C 628 797 640 781 644 759 C 648 740 655 721 652 707 Z',
'Near thumb nail crease':'M 635 699 C 613 714 598 734 592 750 C 585 765 592 774 605 768 C 621 759 634 739 639 723',
'Near palm restored outer contour':'M 574 808 C 558 809 546 821 536 834 C 529 844 518 852 509 860',
'Near palm shadow join':'M 470 840 C 500 830 520 814 540 800 L 565 790 L 584 807 L 550 836 L 520 860 Z',
'Near palm to ring finger fold':'M 551 706 C 545 713 536 720 526 720',
})
OV[375]['Cuff right bent wall']='M 1272 185 C 1297 208 1291 248 1267 277 C 1237 309 1167 334 1105 302 C 1043 386 1001 424 905 507 L 794 560 C 901 431 1093 246 1272 185 Z'
OV[375]['Cuff bent notch']='M 1112 295 C 1137 292 1153 299 1160 309 C 1164 330 1162 338 1161 338'

# At source360 the hand still grips, using the new finger arrangement drawn at345.
for name,p in OV[345].items():
    if name not in OV[360] and name!='Far forearm cel shadow':
        a=sample_path(p,128);m=HAND_H[360]@np.linalg.inv(HAND_H[345]);q=warp(a,m);OV[360][name]=q

def near_hand(name):return name.startswith(('Near ','Upper gripping','Upper finger','Middle gripping','Middle finger','Ring finger'))
def group(name):
    if near_hand(name):return 'near'
    if name.startswith('Far forearm'):return 'upperarm'
    if name.startswith(('Far wrist','Far fist','Far hand','Knuckle','Soft wrist')):return 'far'
    return 'metal'

def target_points(name,original,count,f):
    key=name.split(' · contour')[0]
    override=OV.get(f,{}).get(key)
    if override is not None:
        if isinstance(override,str):return sample_path(override,count)
        # Resample manually authored345 points after the360 grip placement.
        idx=np.linspace(0,len(override)-1,count);return np.c_[np.interp(idx,np.arange(len(override)),override[:,0]),np.interp(idx,np.arange(len(override)),override[:,1])]
    q=warp(original,HAND_H[f] if near_hand(key) else H[f])
    # Keep the authored off-camera closures outside the camera during pullback.
    q[original[:,1]<-1,1]=-500
    q[original[:,1]>1081,1]=1500
    if near_hand(key):q[original[:,0]<-1,0]=-500
    if f==375 and key.startswith(('Raised','Upper small','Serial','Small spindle','Spindle')):q+=np.array([-18,-20])
    return q

def curve_morph(ob):
    old=ob.data
    if len(old.splines)!=1 or old.splines[0].type!='BEZIER':return
    sp=old.splines[0];nd=[]
    for b in sp.bezier_points:nd.append([(b.co.x,-b.co.y),(b.handle_left.x,-b.handle_left.y),(b.handle_right.x,-b.handle_right.y)])
    closed=sp.use_cyclic_u
    count=max(32,min(240,len(nd)*12));orig=sample_nodes(nd,closed,count)
    cu=bpy.data.curves.new(ob.name+' · keyed contour','CURVE');cu.dimensions=old.dimensions;cu.resolution_u=1;cu.fill_mode=old.fill_mode;cu.bevel_depth=old.bevel_depth;cu.bevel_resolution=old.bevel_resolution
    poly=cu.splines.new('POLY');poly.points.add(count-1);poly.use_cyclic_u=closed
    for p,(x,y) in zip(poly.points,orig):p.co=(float(x),float(-y),0,1)
    for m in old.materials:cu.materials.append(m)
    ob.data=cu;ob.shape_key_add(name='Source330 · manual basis')
    for f in [315,345,360,375]:
        k=ob.shape_key_add(name='Source%d · manual pose'%f);q=target_points(ob.name,orig,count,f)
        for p,(x,y) in zip(k.data,q):p.co=(float(x),float(-y),0)
        for frame in KEYS:k.value=1 if frame==f else 0;k.keyframe_insert(data_path='value',frame=frame+1)
    ob['pose_source']='Direct reference inspection; manually drawn contour targets and manually anchored plate projection'

METAL_LIGHT={'number':'969794','number_shadow':'37304B','steel':'70727B','steelside':'454B5C','steellight':'CECEC5','rust':'925B40','7C87AC':'DADBD1','7A87AA':'D2D3CB','7D88AD':'DADBD1','3A4259':'666A74','8591B7':'DDDED4','8793B8':'DCDDD2','8591B1':'D6D7D0','58647F':'6B6F79','7382A1':'959BA4','7D89AC':'A1A5AC','8F9BBD':'BABDC2','657197':'D8D6C9','8591B1':'DEDED3','687497':'C4C6C5','414B64':'7E8287','5D6685':'8B8E91','343D4D':'4D5261','7A87AA':'CACBC3'}

def emission_color_key(material,values):
    e=next((n for n in material.node_tree.nodes if n.type=='EMISSION'),None)
    if e is None:return
    for f,col in values.items():e.inputs['Color'].default_value=base.rgba(col);e.inputs['Color'].keyframe_insert(data_path='default_value',frame=f+1)

def animate_palette(objects):
    cache={}
    for ob in objects:
        g=group(ob.name)
        for i,m in enumerate(ob.data.materials):
            if m is None:continue
            name=m.name;key=(g,name)
            if key in cache:ob.data.materials[i]=cache[key];continue
            values=None
            if g in ['near','upperarm']:
                if name=='skin':values={315:'B1AFD9',330:'B1AFD9',345:'F9F4F3',360:'F9F4F3',375:'F9F4F3'}
                elif name=='shade':values={315:'8683B6',330:'8683B6',345:'B1AFD9',360:'B1AFD9',375:'B1AFD9'}
                elif name=='nail':values={315:'9898C6',330:'9898C6',345:'D7D1DF',360:'D7D1DF',375:'D7D1DF'}
            elif g=='far':
                if name=='skin':values={315:'B1AFD9',330:'B1AFD9',345:'B1AFD9',360:'F9F4F3',375:'F9F4F3'}
                elif name=='shade':values={315:'8683B6',330:'8683B6',345:'8683B6',360:'B5B1DB',375:'B5B1DB'}
            elif g=='metal' and name in METAL_LIGHT:
                old=base.COL.get(name,name);values={315:old,330:old,345:METAL_LIGHT[name],360:METAL_LIGHT[name],375:METAL_LIGHT[name]}
            if values:
                c=m.copy();c.name=g+' · animated '+name;emission_color_key(c,values);ob.data.materials[i]=c;cache[key]=c
            else:cache[key]=m
    material=bpy.data.materials.get('Weathered steel')
    mixes=[n for n in material.node_tree.nodes if n.type=='MIX_RGB']
    shade=mixes[0]
    for f,dark,light in [(315,'373C52','535C79'),(330,'373C52','535C79'),(345,'56575C','696B6F'),(360,'56575C','696B6F'),(375,'56575C','696B6F')]:
        for i,c in [(1,dark),(2,light)]:shade.inputs[i].default_value=base.rgba(c);shade.inputs[i].keyframe_insert(data_path='default_value',frame=f+1)

def localize(ob,center=None):
    pts=[b.co for sp in ob.data.splines for b in sp.bezier_points]
    if center is None:center=(sum(p.x for p in pts)/len(pts),-sum(p.y for p in pts)/len(pts))
    x,y=center
    for sp in ob.data.splines:
        for b in sp.bezier_points:
            b.co.x-=x;b.co.y+=y;b.handle_left.x-=x;b.handle_left.y+=y;b.handle_right.x-=x;b.handle_right.y+=y
    ob.location.x=x;ob.location.y=-y
    return ob

def additional_hand_regions():
    # These new contour regions describe the relaxed hand visible at source375.
    entries=[('Relaxed index underside','M 1133 743 C 1150 775 1168 789 1185 796 C 1199 803 1212 821 1222 837 C 1235 861 1242 888 1259 914 C 1270 932 1285 947 1296 967 L 1312 1001 C 1327 1026 1336 1060 1336 1102 L 1393 1102 C 1389 1076 1371 1056 1361 1039 C 1342 1011 1350 987 1341 965 C 1333 944 1317 925 1305 905 L 1262 847 C 1240 814 1218 786 1195 766 C 1176 750 1159 741 1133 743 Z'),
    ('Relaxed middle underside','M 1302 766 C 1305 796 1327 824 1353 850 C 1384 885 1409 910 1420 935 C 1430 961 1429 986 1443 1011 C 1456 1033 1465 1065 1464 1100 L 1510 1100 C 1507 1069 1496 1041 1480 1016 C 1459 987 1470 961 1450 940 C 1434 918 1423 896 1410 876 L 1357 803 C 1338 781 1322 767 1302 766 Z'),
    ('Relaxed thumb nail','M 1047 939 C 1069 943 1090 936 1118 928 C 1114 947 1111 960 1098 968 C 1081 979 1060 978 1049 970 C 1042 964 1041 950 1047 939 Z')]
    for name,p in entries:
        ob=localize(base.path(name,p,'B5B1DB' if 'nail' not in name else 'A8A6D3',2.1,0))
        for f,sc in [(315,.001),(330,.001),(345,.001),(360,.001),(367,.001),(375,1)]:
            ob.scale.x=sc;ob.scale.y=sc;ob.keyframe_insert(data_path='scale',frame=f+1)
    line=localize(base.path('Relaxed index crease','M 1303 768 C 1312 800 1337 829 1364 858 C 1391 890 1403 910 1408 939 C 1412 979 1442 1010 1456 1042 C 1465 1063 1467 1082 1467 1100',None,2.5,4))
    for f,sc in [(315,.001),(330,.001),(345,.001),(360,.001),(367,.001),(375,1)]:line.scale.x=sc;line.scale.y=sc;line.keyframe_insert(data_path='scale',frame=f+1)

def opened_notch_lining():
    ob=localize(base.path('Opened cuff notch lining','M 1108 303 C 1128 290 1149 291 1160 309 L 1161 338 L 1145 316 Z','B2B49D',6.7),(1136,318))
    for f,xy,sc in [(315,(1345,495),.001),(330,(1345,495),.001),(345,(1290,490),.001),(360,(1250,495),.001),(375,(1136,318),1)]:
        ob.location.x=xy[0];ob.location.y=-xy[1];ob.scale.x=sc;ob.scale.y=sc;ob.keyframe_insert(data_path='location',frame=f+1);ob.keyframe_insert(data_path='scale',frame=f+1)

def particles():
    # Hand-authored impact drawing and chips observed at the360 and375 key poses.
    cloud=localize(base.path('Latch impact puff','M 655 636 C 650 622 664 624 673 633 C 679 626 691 628 695 640 C 708 635 726 646 728 659 C 736 671 728 687 715 686 C 706 695 694 686 688 682 C 675 684 664 671 663 658 Z','E3B598',18),(690,656))
    for f,sc in [(315,.001),(330,.001),(345,.001),(354,.001),(360,1),(365,.55),(375,.001)]:cloud.scale.x=sc;cloud.scale.y=sc;cloud.keyframe_insert(data_path='scale',frame=f+1)
    flash=localize(base.path('Cuff highlight flash','M 1206 176 L 1236 137 L 1220 183 L 1293 235 L 1215 212 L 1177 259 L 1191 210 L 1123 155 L 1198 180 Z','FFFFFF',18),(1206,196))
    for f,sc in [(315,.001),(330,.001),(345,.001),(357,.001),(360,1),(363,.001),(375,.001)]:flash.scale.x=sc;flash.scale.y=sc;flash.keyframe_insert(data_path='scale',frame=f+1)
    p330=(690,656)
    chips=[((656,624),(443,560)),((675,633),(570,518)),((722,623),(621,558)),((744,634),(719,553)),((711,698),(644,598)),((700,727),(637,688)),((720,740),(680,827)),((696,750),(639,876)),((680,690),(556,690)),((736,690),(746,643)),((670,676),(529,615)),((720,662),(606,614))]
    for i,(a,b) in enumerate(chips):
        size=5+(i%3)*2;ob=bpy.data.objects.new('Released chip motion %02d'%i,None);bpy.context.collection.objects.link(ob);base.path('Released oxide chip %02d'%i,f'M {-size} {-size} L {size} {-size+2} L {size-2} {size} L {-size-1} {size-2} Z','A46B47' if i%3 else '565A69',18,1.3,parent=ob)
        for f,pos,sc in [(315,p330,.001),(330,p330,.001),(345,p330,.001),(355,p330,.001),(360,a,1),(375,b,1)]:
            ob.location.x=pos[0];ob.location.y=-pos[1];ob.scale.x=sc;ob.scale.y=sc;ob.rotation_euler.z=(f-355)*(i%5-2)*.024;ob.keyframe_insert(data_path='location',frame=f+1);ob.keyframe_insert(data_path='scale',frame=f+1);ob.keyframe_insert(data_path='rotation_euler',frame=f+1)

def animate_background():
    m=bpy.data.materials['Procedural defocused outdoor background'];n=m.node_tree.nodes;l=m.node_tree.links
    sep=next(x for x in n if x.type=='SEPXYZ');geo=next(x for x in n if x.type=='NEW_GEOMETRY');em=next(x for x in n if x.type=='EMISSION');old=em.inputs[0].links[0].from_socket
    mul=next(x for x in n if x.type=='MATH' and x.operation=='MULTIPLY');band=next(x for x in n if x.type=='MAP_RANGE')
    for f,scale,lo,hi in [(315,.98,1000,1100),(330,.98,1000,1100),(345,.98,1000,1100),(360,.98,1000,1100),(375,1.176,500,620)]:
        mul.inputs[1].default_value=scale;mul.inputs[1].keyframe_insert(data_path='default_value',frame=f+1)
        for k,v in [('From Min',lo),('From Max',hi)]:band.inputs[k].default_value=v;band.inputs[k].keyframe_insert(data_path='default_value',frame=f+1)
    sx=n.new('ShaderNodeMath');sx.operation='MULTIPLY';sx.inputs[1].default_value=-.167;l.new(sep.outputs['X'],sx.inputs[0])
    sy=n.new('ShaderNodeMath');sy.operation='MULTIPLY';sy.inputs[1].default_value=-1;l.new(sep.outputs['Y'],sy.inputs[0]);add=n.new('ShaderNodeMath');add.operation='ADD';l.new(sx.outputs[0],add.inputs[0]);l.new(sy.outputs[0],add.inputs[1])
    cut=n.new('ShaderNodeMapRange');l.new(add.outputs[0],cut.inputs[0])
    for f,y in [(315,-1200),(330,-1200),(345,-1200),(360,-1200),(375,70)]:
        for k,v in [('From Min',y-35),('From Max',y+35)]:cut.inputs[k].default_value=v;cut.inputs[k].keyframe_insert(data_path='default_value',frame=f+1)
    grass=next(x for x in n if x.type=='VALTORGB' and tuple(round(c,3) for c in x.color_ramp.elements[0].color[:3])==tuple(round(c,3) for c in base.rgba('457A31')[:3]))
    mix=n.new('ShaderNodeMixRGB');l.new(cut.outputs[0],mix.inputs[0]);l.new(grass.outputs[0],mix.inputs[1]);l.new(old,mix.inputs[2]);l.new(mix.outputs[0],em.inputs[0])

def fcurves(action):
    try:return list(action.fcurves)
    except AttributeError:
        result=[]
        for layer in action.layers:
            for strip in layer.strips:
                for slot in action.slots:
                    try:bag=strip.channelbag(slot)
                    except Exception:continue
                    if bag:result.extend(bag.fcurves)
        return result

def build_scene(source_frame=330,output_path=None,resolution=(1920,1080),samples=8):
    if not 315<=int(source_frame)<=375:raise ValueError('Motion_v2 is bounded to zero-based source frames315–375.')
    scene=base.build_scene(330,output_path,resolution,samples)
    base.path('Near palm rear shadow','M 693 740 C 738 743 790 778 810 815 C 822 846 786 885 754 895 C 729 907 701 902 677 897 L 649 875 Z','shade',3.25)
    base.path('Near lower curled finger','M 552 771 C 565 776 580 787 593 783 L 620 761 L 607 785 C 590 798 573 798 552 782 Z','skin',6.9,5)
    base.path('Near lower finger shadow','M 556 781 L 594 790 L 610 776 L 605 788 L 589 796 L 570 792 Z','shade',7.1)

    obs=[o for o in list(bpy.data.objects) if o.type=='CURVE' and not o.name.startswith(('Defocused','Ambient'))]
    animate_palette(obs)
    for ob in obs:curve_morph(ob)
    additional_hand_regions();opened_notch_lining();particles();animate_background()
    for name in ['Cuff underside rim','Cuff underside rim · contour']:
        ob=bpy.data.objects[name];start=ob.location.z
        for f,z in [(315,start),(330,start),(345,start),(360,start),(375,.55 if 'contour' in name else .5)]:ob.location.z=z;ob.keyframe_insert(data_path='location',frame=f+1)
    for action in bpy.data.actions:
        for fc in fcurves(action):
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    scene.frame_start=316;scene.frame_end=376;scene.frame_set(source_frame+1)
    scene['scope']='Motion draft from directly inspected source315,330,345,360,375; manually drawn finger/latch/relaxed-hand poses with native shape-key interpolation.'
    scene['validated_source_frames']='330 still; motion not approved';scene['inspected_source_keyframes']='315,330,345,360,375';scene['source_range_half_open']='315,376';scene['missing_shot_ranges']='308,315;376,387'
    scene['motion_validation']='Five sparse key poses compared against raw reference; continuous contact and full interval have not been approved; no all-film QA.'
    scene['source_frame_zero_based']=int(source_frame)
    scene['authorship']='Independent cuff agent; frozen own still generator plus original directly observed motion poses.'
    return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frame',type=int,default=330);ap.add_argument('--output',default='motion_v2_00330.png');ap.add_argument('--blend',default='motion_v2.blend');ap.add_argument('--resolution',default='1920x1080');ap.add_argument('--samples',type=int,default=8);ap.add_argument('--no-render',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);scene=build_scene(a.frame,a.output,tuple(map(int,a.resolution.lower().split('x'))),a.samples)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    if not a.no_render:bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
