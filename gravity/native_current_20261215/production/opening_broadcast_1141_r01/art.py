"""Native semantic broadcast assets; no external raster or reference media inputs."""
import importlib.util, math, random, re
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=module('frozen_beam_assets',ROOT/'opening_beam_r01'/'entry.py')
A=module('frozen_monument_actor',ROOT/'opening_monument_r01'/'art.py')
D=B.D;T=B.T;N=B.N;P=T.P;LINE='#242031';WHITE='#e8e5ef';SHADE='#a69ebc';GOLD='#b78d35';SKIN='#dcb797'


def line(name,p,c=LINE,w=2,**kw):
    if isinstance(p,str) and len(re.findall('[Mm]',p))>1:
        return [D.line(name,s,c,w,**kw) for s in re.findall('[Mm][^Mm]*',p)]
    return D.line(name,p,c,w,**kw)

def group(name,obs,pivot=(0,0)):
    return B.parent_objects(name,obs,D.xyz(pivot,0)[:2] if pivot!=(0,0) else (0,0))

def pose(ob,keys):T.pose_parent(ob,keys);return ob

def visible(obs,a,b):
    if not isinstance(obs,(list,set,tuple)):obs=[obs]
    for ob in obs:
        for f,v in [(a-1,True),(a,False),(b,False),(b+1,True)]:ob.hide_render=v;ob.keyframe_insert('hide_render',frame=f)

def text(name,body,x,y,size,col,z=None,bold=False):
    before=set(bpy.data.objects);D.text_obj(name,body,x,y,size,col,D.layer() if z is None else z,bold)
    return next(iter(set(bpy.data.objects)-before))

def roundrect(x,y,w,h,r=20):
    return P(f'M{x+r} {y} L{x+w-r} {y} Q{x+w} {y} {x+w} {y+r} L{x+w} {y+h-r} Q{x+w} {y+h} {x+w-r} {y+h} L{x+r} {y+h} Q{x} {y+h} {x} {y+h-r} L{x} {y+r} Q{x} {y} {x+r} {y} Z')

def clip_materials(objects,q,name='native_screen_crop'):
    """Native shader clip in a movable authored coordinate system, no image mask."""
    space=bpy.data.objects.new(name+'_space',None);bpy.context.collection.objects.link(space)
    cache={}
    for ob in objects:
        if ob.type not in ('MESH','CURVE','FONT'):continue
        for slot in ob.material_slots:
            old=slot.material
            if old is None:continue
            if old.name in cache:slot.material=cache[old.name];continue
            ma=old.copy();ma.name=name+'_'+old.name;nt=ma.node_tree;n=nt.nodes;l=nt.links
            out=next(x for x in n if x.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
            tc=n.new('ShaderNodeTexCoord');tc.object=space;sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
            def mathnode(op,a,b=None):
                nd=n.new('ShaderNodeMath');nd.operation=op
                if isinstance(a,(float,int)):nd.inputs[0].default_value=a
                else:l.new(a,nd.inputs[0])
                if b is not None:
                    if isinstance(b,(float,int)):nd.inputs[1].default_value=b
                    else:l.new(b,nd.inputs[1])
                return nd.outputs[0]
            x=mathnode('ADD',sep.outputs['X'],960);y=mathnode('ADD',mathnode('MULTIPLY',sep.outputs['Y'],-1),540);inside=None
            for aa,bb in zip(q,q[1:]+q[:1]):
                dx=bb[0]-aa[0];dy=bb[1]-aa[1]
                cross=mathnode('SUBTRACT',mathnode('MULTIPLY',mathnode('SUBTRACT',y,aa[1]),dx),mathnode('MULTIPLY',mathnode('SUBTRACT',x,aa[0]),dy))
                edge=mathnode('GREATER_THAN',cross,-.001);inside=edge if inside is None else mathnode('MULTIPLY',inside,edge)
            tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(inside,mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(original,mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0]);cache[old.name]=ma;slot.material=ma
    return space


def freeze_geometry(objects,frame):
    bpy.context.scene.frame_set(frame)
    for ob in objects:
        if ob.animation_data:ob.animation_data_clear()
        if ob.data and ob.data.animation_data:ob.data.animation_data_clear()


def hero(first,last,raise_arm=False):
    """Frontal full-body broadcaster with authored continuous limbs and face."""
    start=set(bpy.data.objects);D.Z=2
    T.halo(960,265,101,107)
    D.draw('broadcast_cape','M1003 383 Q1114 416 1125 600 L1135 758 Q1109 778 1060 747 L1015 592 Z','#c59431',LINE,3)
    D.draw('broadcast_cape_shadow','M1036 401 Q1088 436 1090 568 L1122 747 L1085 724 L1046 578 Z','#936520',None)
    line('broadcast_cape_fold','M1068 462 Q1070 600 1115 737','#6d491b',2)
    for side,pts,shade in [
      ('left','M876 696 L959 710 L947 815 L910 959 L906 1012 L855 1013 L856 963 L871 835 Z','M890 727 L918 747 L903 847 L878 988 L858 991 L857 960 L871 837 Z'),
      ('right','M958 709 L1032 693 L1032 828 L1054 982 L1051 1013 L1002 1015 L992 977 L967 837 Z','M1016 711 L1031 706 L1033 831 L1053 981 L1050 1008 L1034 1004 L1018 856 Z')]:
        D.draw('broadcast_'+side+'_leg',pts,WHITE,LINE,3);D.draw('broadcast_'+side+'_leg_shadow',shade,SHADE,None)
    D.draw('broadcast_left_boot','M855 980 L908 985 L907 1010 L916 1026 Q913 1038 892 1039 L849 1034 L848 1018 Z',WHITE,LINE,2.4)
    D.draw('broadcast_right_boot','M1000 982 L1051 980 L1055 1005 L1081 1021 Q1084 1032 1066 1034 L1010 1034 L1000 1021 Z',WHITE,LINE,2.4)
    line('broadcast_boot_gold','M857 964 L908 970 M997 966 L1050 963',GOLD,5)
    line('broadcast_boot_soles','M850 1028 Q878 1037 912 1031 M1005 1028 L1075 1028','#706b85',2)
    D.draw('broadcast_torso','M912 364 Q958 353 1004 367 L1059 394 Q1082 411 1071 463 L1032 550 L1032 696 Q967 717 877 695 L875 552 L835 456 Q828 413 862 390 Z',WHITE,LINE,3.6)
    D.draw('broadcast_torso_side','M1030 383 L1059 394 Q1083 412 1071 463 L1031 550 L1031 695 L999 702 L1009 551 L1025 472 Z',SHADE,None)
    D.draw('broadcast_left_pec_shade','M853 407 L885 393 Q916 415 903 457 L877 502 L875 550 L843 474 Q830 439 839 416 Z','#bab4ca',None)
    D.draw('broadcast_collar','M920 341 L1003 341 L1023 375 L973 390 L893 373 Z',WHITE,LINE,2.8)
    line('broadcast_collar_trim','M919 347 L950 347 M973 346 L976 377',GOLD,3)
    line('broadcast_gold_torso','M896 377 Q942 410 934 457 L934 693 M1022 377 Q995 417 1004 458 L1000 696',GOLD,5)
    line('broadcast_pectoral_seams','M883 493 Q907 511 936 503 M949 505 Q983 517 1011 498','#8b8199',1.7)
    T.sun(971,475,27)
    D.draw('broadcast_belt','M877 682 Q952 697 1033 685 L1035 717 Q951 730 876 713 Z',GOLD,LINE,3)
    D.draw('broadcast_buckle',D.ellipse(964,706,13,12),'#e2bb61','#806020',1.5)
    # Left sleeve and hanging hand.
    left_down='M866 386 Q831 382 815 411 L782 486 Q765 527 769 568 L773 629 L815 629 L823 566 L850 514 Q875 474 888 427 Z'
    left_chest='M866 386 Q831 382 815 411 L786 465 Q770 489 786 508 L808 527 Q833 542 862 525 L933 477 L917 444 L853 478 L840 470 L858 448 L888 427 Z'
    chest=first==1172
    N.morph('broadcast_left_sleeve',{first:left_down,1195:left_down,1199:left_chest,last:left_chest} if chest else {first:left_down,last:left_down},WHITE,LINE,3.4)
    left_shade='M841 390 Q832 422 820 458 L799 515 Q790 547 792 584 L791 628 L773 629 L769 568 Q764 528 782 486 L815 413 Q822 392 841 390 Z'
    chest_shade='M840 393 L824 429 L802 468 Q787 486 806 504 Q819 521 844 508 L922 457 L933 477 L861 525 Q833 542 808 527 L787 508 Q768 487 785 466 L814 413 Z'
    N.morph('broadcast_left_shadow',{first:left_shade,1195:left_shade,1199:chest_shade,last:chest_shade} if chest else {first:left_shade,last:left_shade},SHADE,None,0)
    pipe='M822 405 L792 492 Q778 530 782 558 L786 618';pipe_ch='M822 405 L792 470 Q781 489 803 508 Q822 527 846 513 L918 464'
    N.morph('broadcast_sleeve_gold',{first:pipe,1195:pipe,1199:pipe_ch,last:pipe_ch} if chest else {first:pipe,last:pipe},None,GOLD,3.7,70,False)
    cuff='M771 617 Q795 610 818 617 L817 632 L774 634 Z';cuffch='M912 444 L922 437 L943 471 L933 479 Z'
    N.morph('broadcast_left_cuff',{first:cuff,1195:cuff,1199:cuffch,last:cuffch} if chest else {first:cuff,last:cuff},GOLD,LINE,2)
    hl=set(bpy.data.objects);B.hanging_hand('broadcast_left_hand',794,644,.46,-2);hl=set(bpy.data.objects)-hl
    if chest:
        hg=group('chest_hand_follow',hl,(794,644));pose(hg,[(first,794,644,1,0),(1195,794,644,1,0),(1199,935,455,.783,-73),(last,935,455,.783,-73)]);visible(hl,first,1198);nh=set(bpy.data.objects);B.hanging_hand('broadcast_chest_hand',935,455,.36,-75);visible(set(bpy.data.objects)-nh,1199,last)
    down='M1053 391 Q1081 388 1100 429 L1127 502 Q1134 533 1132 570 L1138 628 L1096 637 L1088 575 L1067 527 L1046 488 L1032 431 Z'
    up='M1053 392 Q1087 405 1111 432 L1152 450 Q1165 412 1180 371 L1217 382 Q1201 458 1175 495 Q1159 510 1131 500 L1075 484 L1044 453 Z'
    poses={first:down,last:down}
    held=raise_arm and first>=1259
    if raise_arm:poses={first:up,last:up} if held else {first:down,first+2:up,last:up}
    N.morph('broadcast_right_sleeve',poses,WHITE,LINE,3.4,100)
    shade_down='M1083 410 Q1103 441 1119 493 Q1134 531 1132 570 L1138 627 L1119 631 L1112 575 Q1110 544 1098 523 L1077 486 Z'
    shade_up='M1080 415 Q1102 439 1143 456 L1161 466 L1198 382 L1217 384 Q1202 457 1175 495 Q1159 510 1131 500 L1080 487 Z'
    N.morph('broadcast_right_shadow',({first:shade_up,last:shade_up} if held else {first:shade_down,first+2:shade_up,last:shade_up}) if raise_arm else {first:shade_down,last:shade_down},SHADE,None,0)
    down_c='M1093 620 L1135 612 L1140 630 L1096 639 Z';up_c='M1176 372 L1216 383 L1221 367 L1182 354 Z'
    N.morph('broadcast_right_cuff',({first:up_c,last:up_c} if held else {first:down_c,first+2:up_c,last:up_c}) if raise_arm else {first:down_c,last:down_c},GOLD,LINE,2)
    hstart=set(bpy.data.objects);B.hanging_hand('broadcast_right_hand',1118,647,.46,-6);hs=set(bpy.data.objects)-hstart
    if raise_arm:
        hg=group('raised_hand_wrist_follow',hs,(1118,647));pose(hg,[(first,1118,647,1,0),(first+2,1200,350,1,180),(last,1200,350,1,180)])
        visible(hs,first,first+1)
        if held:
            for o in hs:o.animation_data_clear();o.hide_render=True
        uphand='M1185 359 L1192 332 L1192 309 Q1194 300 1199 306 L1205 328 L1210 299 Q1214 290 1218 298 L1215 331 L1224 305 Q1228 300 1231 305 L1226 334 L1234 320 Q1239 317 1241 323 L1235 347 L1226 364 L1220 373 Z'
        hs2=set(bpy.data.objects);D.draw('broadcast_open_hand',uphand,SKIN,LINE,2.3);line('broadcast_open_palm','M1199 339 Q1211 334 1225 341 M1213 344 L1212 355','#98715c',1.3);visible(set(bpy.data.objects)-hs2,first if held else first+2,last)
    face_before=set(bpy.data.objects);T.wave_face();face=set(bpy.data.objects)-face_before;freeze_geometry(face,460)
    fr=group('broadcaster_native_face',face,(1045,300));pose(fr,[(first,960,270,1.0,0),(last,960,270,1.0,0)])
    # Talking mouth is a native local scale on authored facial anatomy.
    mouths=[o for o in face if o.name.startswith(('wave_smile','wave_teeth'))]
    for ob in mouths:
        # Point-coordinate mouth keys keep its anchor fixed, unlike object scaling.
        for sp in ob.data.splines:
            for pt in sp.points:
                base=pt.co.copy();center=540-350
                for f,k in [(first,1),(first+4,.58),(first+8,1),(first+13,.72),(last,1)]:
                    pt.co.y=center+(base.y-center)*k;pt.keyframe_insert('co',frame=min(f,last))
                pt.co=base
    objs=set(bpy.data.objects)-start;root=group('broadcast_complete_hero',objs,(960,270));return root,objs


def protag_head(first,last,cx=960,cy=500,r=212,smile=True):
    D.Z=40;before=set(bpy.data.objects)
    D.draw('city_head_disc',D.ellipse(cx,cy,r,r),'#d8d3df',LINE,12)
    D.draw('city_head_shade',[(cx+r*math.cos(a),cy+r*math.sin(a)) for a in [(-.80+3.10*i/75) for i in range(76)]]+P(f'M{cx-r*.66} {cy+r*.75} Q{cx+r*.36} {cy+r*.97} {cx+r*.70} {cy+r*.09} Q{cx+r*.86} {cy-r*.40} {cx+r*.697} {cy-r*.717} Z'),'#9f98b4',None)
    line('city_warm_head_rim',[(cx+r*.97*math.cos(a),cy+r*.97*math.sin(a)) for a in [2.5+2.2*i/80 for i in range(81)]],'#edb86d',4)
    line('city_curl',[(cx+(x-910),cy+(y-500)) for x,y in P('M910 288 Q930 240 897 219 Q870 203 853 222 Q836 246 859 255 Q878 259 880 245')],LINE,13)
    for nm,x in [('left',cx-119),('right',cx+19)]:
        N.morph('city_brow_'+nm,{first:P(f'M{x-28} {cy-63} Q{x} {cy-74} {x+29} {cy-64}'),last:P(f'M{x-28} {cy-70} Q{x} {cy-72} {x+29} {cy-75}')},None,LINE,9,40,False)
        eye0=D.ellipse(x,cy-11,18,29);eye1=P(f'M{x-21} {cy-26} L{x+21} {cy-27} Q{x+15} {cy+9} {x} {cy+9} Q{x-17} {cy+7} {x-21} {cy-26} Z')
        eye1=D.resample(eye1,60,True);phase=min(range(60),key=lambda i:(eye1[i][0]-(x+18))**2+(eye1[i][1]-(cy-11))**2);eye1=eye1[phase:]+eye1[:phase]
        N.morph('city_eye_'+nm,{first:eye0,first+12:eye0,first+16:eye1,last:eye1},LINE,None,0,60)
        gl=D.draw('city_eye_glint',D.ellipse(x+5,cy-20,6,6),'#f8f0e6',None);visible(gl,first,last if smile else first+12)
    mouth=f'M{cx-78} {cy+74} Q{cx-45} {cy+102} {cx-12} {cy+71}' if smile else f'M{cx-55} {cy+73} L{cx-20} {cy+75}'
    line('city_mouth',mouth,LINE,8)
    return set(bpy.data.objects)-before


def pocket_actor(first,last,head=(930,500),scale=1.20,smile=True):
    before=set(bpy.data.objects);root=A.protagonist(blink=None)
    # Explicit bridge from the helper's positive 1920x1080 plane to D's centered plane.
    bridge=bpy.data.objects.new('native_actor_coordinate_bridge',None);bpy.context.collection.objects.link(bridge);bridge.location=(-960,-540,0);root.parent=bridge
    A.pose(root,[(first,head[0]/1.5,head[1]/1.5,scale,0),(last,head[0]/1.5,head[1]/1.5,scale,0)])
    body=set(bpy.data.objects)-before
    clip_materials(body,[(-300,head[1]+177),(2200,head[1]+177),(2200,1800),(-300,1800)],'native_body_below_head')
    protag_head(first,last,*head,178.5*scale,smile)
    return set(bpy.data.objects)-before


def feed_bg(q,z=-5):
    T.gradient('native_feed_background',q,['#182537','#34485d'],z=z)
    D.draw('native_diagonal_searchlight',[q[0],(q[0][0]+75,q[0][1]),(q[2][0]-160,q[2][1]),(q[2][0]-350,q[2][1])],'#9daabc',None,z=z+.1,alpha=.26)

def logo(x,y,size=1):
    z=120;D.draw('panora_circle',D.ellipse(x,y,14*size,14*size),'#223346','#deeeee',1.7*size,z=z)
    D.draw('panora_water',[(x-12*size,y+2*size),(x+12*size,y+2*size),(x+9*size,y+11*size),(x,y+14*size),(x-10*size,y+10*size)],'#69b6b9',None,z=z+.03)
    D.draw('panora_dot',D.ellipse(x+4*size,y-5*size,2.4*size,2.4*size),'#eaf4f5',None,z=z+.04)
    text('panora','PANORA',x+22*size,y+6*size,15*size,'#dce3ed',z+.04,True)

def live(x,y,size=1):
    D.draw('live_badge',roundrect(x-6*size,y-16*size,71*size,22*size,6*size),'#30212e',None,z=120,alpha=.8)
    D.draw('live_red_dot',D.ellipse(x+3*size,y-5*size,4*size,4*size),'#fd4f42',None,z=121);text('live_label','LIVE',x+14*size,y,14*size,'#fa5147',122,True)

def hero_tag(x,y,w,h,first,last):
    before=set(bpy.data.objects);D.draw('native_hero_banner',[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'#248e99',None,z=140);D.draw('native_hero_banner_edge',[(x+8,y+4),(x+14,y+4),(x+14,y+h-5),(x+8,y+h-5)],'#eef4ed',None,z=141);text('hero_label','HERO',x+25,y+h*.78,h*.79,'#f3f7ee',142,True)
    objs=set(bpy.data.objects)-before;visible(objs,first,last);return objs


def night_city(mode='portrait'):
    start=set(bpy.data.objects);T.gradient('distant_city_night',[(-400,-500),(2400,-500),(2400,1600),(-400,1600)],['#34303b','#111d2a'],z=-40)
    if mode=='portrait':
        for q,c,cols,rows,se in [([(-300,-400),(625,-220),(660,1110),(-230,1300)],'#56504f',9,11,1141), ([(680,-350),(1160,-270),(1170,1080),(700,1150)],'#625a50',8,13,1142), ([(1210,550),(2200,440),(2200,1200),(1200,1250)],'#484744',27,16,1143)]:D.facade('private_city_native_facade',q,cols,rows,c,-35,se)
        for q in [[(110,205),(315,265),(316,980),(139,1020)],[(392,386),(594,428),(601,1000),(415,1030)],[(970,207),(1053,219),(1059,787),(969,760)]]:D.draw('damaged_dark_window',q,'#1a2029',None,z=-34)
        rng=random.Random(1441)
        for j in range(23):
            x=rng.uniform(0,1170);y=rng.uniform(-100,450);r=rng.uniform(15,55);D.draw('native_broken_facade_gap',[(x,y),(x+r,y+r*.2),(x+r*.3,y+r*2),(x-r*.3,y+r*.8)],'#25282c',None,z=-33)
        line('distant_cloud','M1200 473 Q1330 443 1360 469 Q1410 427 1468 455 Q1522 473 1561 418 Q1643 382 1695 404 Q1769 390 1861 435','#4d5c67',9,z=-33,alpha=.35)
        for j in range(15):
            x=j*151-120;y=1000+(j%4)*30;D.draw('low_native_rubble',[(x-100,y+140),(x-30,y-20),(x+70,y),(x+145,y+150)],['#494547','#55504d','#332f35'][j%3],None,z=-31)
    D.flush_batches()
    for ob in set(bpy.data.objects)-start:
        ob.pass_index=1
        if ob.type in ('MESH','CURVE'):
            for slot in ob.material_slots:
                ma=slot.material.copy();slot.material=ma
                em=next((n for n in ma.node_tree.nodes if n.type=='EMISSION'),None)
                if em:em.inputs['Strength'].default_value=.32
    D.Z=0;return set(bpy.data.objects)-start


def portrait_actor():
    """Source-observed shoulder brush at1143..1153, with separate native arm rig.

    Torso/arm semantics are adapted from the independently authored lamp actor,
    with a distinct camera and shoulder-brushing pose. No reference pixels.
    """
    start=set(bpy.data.objects);D.Z=5
    D.draw('portrait_torso','M904 556 Q913 591 889 607 L825 621 Q801 622 786 649 L819 762 L836 888 Q948 915 1055 892 L1074 757 L1122 646 Q1102 622 1054 614 Q1010 604 1012 558 Z','#ded8e3',LINE,5)
    D.draw('portrait_torso_shadow','M1011 562 Q1008 602 1058 615 L1106 632 L1080 698 L1060 770 L1054 891 L1007 901 L1009 776 L1030 663 L1005 628 Z','#aaa3ba',None)
    D.draw('portrait_neck_shadow','M907 562 L1010 560 L1016 596 L937 585 L913 586 Z','#b9b1c5',None)
    line('portrait_collarbone','M866 624 Q899 624 920 637 M949 638 Q981 627 1011 634','#9690a5',3)
    line('portrait_pectoral','M829 695 Q861 740 911 726 M936 728 Q989 746 1026 711 M924 684 L921 746','#aaa2b7',2.6)
    line('portrait_abdomen','M847 770 L866 782 M846 788 L865 798 M1004 775 L983 786 M1003 792 L984 802 M909 849 L915 859 L924 849','#a69eaf',2)
    D.draw('portrait_far_pocket_arm','M1084 627 Q1126 631 1143 675 L1175 797 Q1184 827 1166 845 L1058 933 L1030 906 L1117 816 L1096 758 L1068 712 Z','#d6d1df',LINE,5)
    D.draw('portrait_far_arm_shade','M1134 671 L1152 703 L1175 795 Q1188 824 1166 846 L1060 932 L1045 917 L1128 833 L1141 811 L1120 739 Z','#aaa3bc',None)
    line('portrait_far_warm_rim','M1088 631 Q1131 648 1140 681 L1166 797 Q1174 817 1153 842 L1059 923','#eec38b',3)
    D.draw('portrait_armband','M1090 703 Q1131 719 1160 698 L1168 727 Q1132 748 1098 731 Z','#a19a9f',LINE,4)
    for x in range(1103,1154,10):line('portrait_band_marks',[(x,716),(x+3,730)],'#635c6a',3)
    D.draw('portrait_band_ribbon','M1158 712 L1172 710 L1211 740 L1202 755 L1186 744 L1170 723 L1164 728 Z',LINE,None)
    D.draw('portrait_band_rivet',D.ellipse(1166,716,6,4),'#d0b990',None)
    down='M815 622 Q789 625 779 654 L675 788 Q666 811 683 838 L803 904 L835 883 L722 807 L771 740 L828 690 Z'
    cross='M815 622 Q788 618 780 644 Q776 670 813 684 L903 697 Q942 697 980 674 L1112 645 L1104 614 L1074 609 L970 637 L911 646 L846 632 Z'
    low='M815 622 Q788 622 778 651 L746 744 Q736 780 768 806 L833 841 L954 808 L966 775 L941 757 L840 788 L791 762 L819 688 Z'
    relaxed='M815 622 Q790 629 783 661 L766 742 L748 861 L745 950 L786 957 L790 867 L810 765 L831 690 Z'
    N.morph('portrait_shoulder_brush_arm',{1141:down,1142:down,1145:cross,1151:cross,1153:low,1154:down,1156:relaxed,1171:relaxed},'#e1dbe4',LINE,5,140)
    down_sh='M782 660 L711 756 L684 798 Q675 814 695 836 L811 899 L828 886 L722 810 L764 737 L815 673 Z'
    cross_sh='M784 645 Q778 667 812 678 L905 689 Q946 685 979 663 L1107 634 L1112 645 L981 675 Q941 698 904 698 L815 684 Q785 677 780 658 Z'
    low_sh='M780 661 L755 745 Q742 777 775 799 L834 828 L955 795 L954 808 L834 842 L768 808 Q734 782 746 745 Z'
    relaxed_sh='M784 660 L777 745 L759 863 L757 947 L745 950 L748 861 L766 742 L783 661 Z'
    N.morph('portrait_brush_arm_shade',{1141:down_sh,1142:down_sh,1145:cross_sh,1151:cross_sh,1153:low_sh,1154:down_sh,1156:relaxed_sh,1171:relaxed_sh},'#b5adc2',None,0)
    wp='M779 668 L676 790 Q665 810 686 839 L804 903';wc='M786 637 Q780 621 814 622 L845 633 L910 646 L971 638 L1080 610'
    wr='M783 664 L766 744 L750 862 L747 943'
    N.morph('portrait_brush_warm_rim',{1141:wp,1142:wp,1145:wc,1151:wc,1154:wp,1156:wr,1171:wr},None,'#f2c48b',3,80,False)
    hs=set(bpy.data.objects)
    D.draw('portrait_brushing_hand','M1098 634 L1115 612 Q1122 605 1140 609 L1151 613 L1158 603 Q1166 601 1170 610 Q1172 619 1163 625 L1145 628 L1156 638 Q1163 644 1159 650 Q1153 655 1144 651 L1124 641 L1103 648 Z','#e0d7df',LINE,3)
    D.draw('portrait_brushing_hand_shade','M1103 640 L1124 634 L1147 642 L1159 644 L1158 651 L1145 652 L1124 642 L1103 648 Z','#a7a0b7',None)
    line('portrait_brushing_fingers','M1129 614 L1147 620 M1124 623 L1142 628 M1138 635 L1151 643','#8a8297',1.8)
    h=group('portrait_brush_hand_follow',set(bpy.data.objects)-hs,(1130,620))
    pose(h,[(1141,850,897,1,-85),(1142,850,897,1,-85),(1145,1130,620,1,0),(1151,1130,620,1,0),(1153,980,783,1,-36),(1154,850,897,1,-85),(1156,767,1000,1,-85),(1171,767,1000,1,-85)])
    body=group('portrait_independent_body',set(bpy.data.objects)-start,(960,410));pose(body,[(1141,930,500,1.29,0),(1171,930,500,1.29,0)])
    protag_head(1141,1171,930,500,214,True)
