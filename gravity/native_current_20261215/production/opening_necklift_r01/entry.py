#!/usr/bin/env python3
"""Authored native neck-grip opening, global F179..230. No raster inputs."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import sys
import time
import bpy

SOURCE=Path(__file__).resolve().parent.parent/'opening_rooftop_r01'/'entry.py'
spec=importlib.util.spec_from_file_location('native_rooftop_semantics',SOURCE)
D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
LINE='#211a31'

def poly(value):return D.path(value) if isinstance(value,str) else value

def morph(name,poses,color,stroke=LINE,width=3,n=100,closed=True):
    if 179 in poses and 196 in poses and 184 not in poses:poses={**poses,184:poses[179]}
    frames=sorted(poses);ps={f:D.resample(poly(poses[f]),n,closed) for f in frames}
    z=D.layer();objects=[]
    if color:objects.append(D.curve(name,ps[frames[0]],color,z,closed=closed))
    if stroke and width:objects.append(D.curve(name+'_ink',ps[frames[0]],stroke,z+.015,width=width,closed=closed))
    for obj in objects:
        for p,i in zip(obj.data.splines[0].points,range(n)):
            for frame in frames:
                p.co=(*D.xyz(ps[frame][i],0),1);p.keyframe_insert('co',frame=frame)
    return objects[0]

def transformed(points,fun):return [fun(p) for p in poly(points)]

def group_objects(name,objects,pivot=(0,0)):
    group=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(group)
    for ob in objects:
        if ob.type=='CURVE':
            for sp in ob.data.splines:
                for pt in sp.points:pt.co.x-=pivot[0];pt.co.y-=pivot[1]
        elif ob.type=='MESH':
            for pt in ob.data.vertices:pt.co.x-=pivot[0];pt.co.y-=pivot[1]
        ob.parent=group
    return group

def sky():
    ob=D.draw('native_dusk_gradient',[(-200,-150),(2150,-150),(2150,1300),(-200,1300)],'#30475b',None,z=-30)
    m=bpy.data.materials.new('procedural_dusk_gradient');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');mapping=n.new('ShaderNodeMapRange');r=n.new('ShaderNodeValToRGB')
    mapping.inputs['From Min'].default_value=-540;mapping.inputs['From Max'].default_value=540
    r.color_ramp.elements[0].color=(*D.rgb('#708995'),1);r.color_ramp.elements[1].color=(*D.rgb('#1c2b42'),1)
    l.new(geo.outputs['Position'],sep.inputs[0]);l.new(sep.outputs['Y'],mapping.inputs[0]);l.new(mapping.outputs[0],r.inputs[0]);l.new(r.outputs[0],em.inputs[0]);l.new(em.outputs[0],out.inputs['Surface']);ob.data.materials.clear();ob.data.materials.append(m)
    # The large cloud silhouette and its reflected underside are native curves.
    cloud='M 120 353 Q 128 307 153 272 Q 145 230 182 208 Q 170 170 215 155 Q 249 140 271 154 Q 275 109 312 91 Q 355 72 392 89 Q 411 56 447 57 Q 496 55 509 88 Q 553 40 606 54 Q 646 51 674 87 Q 724 16 776 23 Q 800 -25 847 -18 Q 878 5 914 -3 Q 951 -46 1004 -15 Q 1074 -17 1091 52 Q 1130 78 1131 115 Q 1162 115 1195 145 Q 1222 114 1271 115 Q 1309 83 1353 104 Q 1401 90 1435 126 Q 1477 124 1487 164 Q 1495 196 1481 219 Q 1510 265 1493 310 Q 1502 343 1471 382 L 1255 375 L 1063 364 L 854 351 L 640 363 L 440 351 Z'
    D.draw('storm_cloud',cloud,'#29374f',None,z=-28)
    D.line('cloud_silver_rim','M 177 167 Q 225 141 270 155 Q 275 109 312 91 Q 355 72 392 89 Q 411 56 447 57 Q 496 55 509 88 Q 553 40 606 54 Q 646 51 674 87 Q 724 16 776 23 Q 800 -25 847 -18 Q 878 5 914 -3 Q 951 -46 1004 -15 Q 1074 -17 1091 52 Q 1130 78 1131 115 Q 1162 115 1195 145 Q 1222 114 1271 115 Q 1309 83 1353 104 Q 1401 90 1435 126 Q 1477 124 1487 164','#acb9d0',5.5,z=-27.9)
    patches=[
      'M 182 319 Q 219 270 257 297 Q 268 260 331 263 Q 346 241 380 254 Q 412 211 457 222 Q 445 247 479 255 Q 498 219 475 192 Q 531 182 554 220 Q 563 267 504 280 Q 469 320 423 314 Q 402 346 353 344 L 193 344 Z',
      'M 595 301 Q 611 242 661 222 Q 668 181 721 174 Q 763 128 867 122 Q 859 149 800 166 Q 807 206 771 226 Q 734 223 718 253 Q 705 280 667 281 Q 639 317 595 301 Z',
      'M 733 346 Q 788 316 834 298 Q 848 252 893 242 Q 917 217 980 225 Q 1014 233 1020 265 Q 1013 290 1049 310 L 1064 359 Z',
      'M 1076 266 Q 1060 234 1074 205 L 1128 197 Q 1136 225 1110 251 L 1126 295 L 1093 322 Z',
      'M 1208 338 Q 1221 291 1270 289 Q 1300 266 1334 280 Q 1351 250 1403 257 Q 1455 272 1452 309 Q 1482 332 1456 354 L 1350 369 L 1234 362 Z',
      'M 1210 226 Q 1194 209 1233 194 Q 1292 172 1335 196 L 1341 219 Q 1300 227 1271 216 Z',
    ]
    for i,p in enumerate(patches):
        D.draw('cloud_cool_underlight',p,'#4c6579',None,z=-27.8+i*.01)
        pts=poly(p);cx=sum(x for x,y in pts)/len(pts);cy=sum(y for x,y in pts)/len(pts)
        pts=[(cx+(x-cx)*.77,cy+12+(y-cy)*.65) for x,y in pts]
        D.draw('cloud_peach_reflection',pts,'#b8907e',None,z=-27.6+i*.01,alpha=.85)
    for scale,dx,dy in [(.20,1490,280),(.11,1615,294)]:
        pts=[(x*scale+dx,y*scale+dy) for x,y in poly(cloud)]
        D.draw('small_horizon_cloud',pts,'#2b3b50','#9eacc2',3,z=-27.4)
    D.Z=-20

def skyline():
    rng=random.Random(9814)
    # Left cylindrical tower: narrow native facets with a receding window grid.
    for k in range(9):
        x=-65+k*31;top=-100+math.sin(k/8*math.pi)*45
        q=[(x,top),(x+33,top+4),(x+29,951),(x-6,944)]
        D.facade('round_tower_facet',q,3,48,['#34566e','#365b72','#3d6176'][k%3],-18+k*.001,k+200)
    D.facade('low_cool_block',[(204,525),(412,531),(422,982),(199,974)],18,26,'#50677d',-17,73)
    D.facade('low_cool_side',[(412,531),(480,560),(477,990),(422,982)],6,25,'#3b516b',-17.01,75)
    D.facade('middle_tower',[(485,500),(774,496),(810,1050),(484,1050)],24,31,'#3e5b72',-16.9,76)
    D.facade('middle_tower_upper',[(511,384),(752,384),(774,500),(485,500)],21,8,'#3c5970',-16.8,77)
    D.facade('far_tower',[(1000,441),(1192,435),(1208,613),(998,615)],16,14,'#4a657b',-18,81)
    D.facade('distant_glass',[(1028,545),(1297,544),(1297,612),(1028,612)],20,5,'#33495e',-17.8,82)
    D.batch_poly([(1028,544),(1297,543),(1297,550),(1028,551)],'#d1d5d0',-17.75)
    D.facade('right_far_box',[(1365,552),(1490,552),(1490,619),(1365,619)],13,6,'#53677b',-18,83)
    D.facade('right_far_sliver',[(1660,520),(1748,520),(1748,615),(1660,615)],8,8,'#4a6376',-18,85)
    D.facade('right_cornice_tower',[(1767,397),(1980,361),(1980,664),(1767,634)],12,17,'#534e61',-17.6,86)
    D.batch_poly([(1767,447),(1980,410),(1980,424),(1767,463)],'#ece3ac',-17.4)
    # Stepped brick building, with visible pale window frames and rooftop plant.
    for j,(x,y,w,h) in enumerate([(278,880,385,220),(318,766,341,120),(357,665,302,106)]):
        q=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
        D.batch_poly(q,'#704f58',-15+j*.08)
        cols=max(8,int(w/30));rows=max(3,int(h/48))
        for r in range(rows):
            for c in range(cols):
                xx=x+10+c*(w-20)/cols;yy=y+11+r*(h-16)/rows
                D.batch_poly([(xx,yy),(xx+16,yy),(xx+16,yy+28),(xx,yy+28)],'#9d9aa2',-14.98+j*.08)
                co=rng.choice(['#344256','#344256','#6b6667','#d8bc95'])
                D.batch_poly([(xx+2,yy+2),(xx+14,yy+2),(xx+14,yy+26),(xx+2,yy+26)],co,-14.96+j*.08)
        D.batch_poly([(x-10,y),(x+w+12,y-4),(x+w+12,y+8),(x-10,y+8)],'#7d7987',-14.94+j*.08)
        qside=[(x+w,y),(x+w+80,y-40),(x+w+80,y+h-40),(x+w,y+h)]
        D.facade('brick_return',qside,5,rows,'#654b56',-15.02+j*.08,90+j)
    D.draw('brick_top_roof',[(357,665),(655,665),(729,623),(448,625)],'#5b515f',None,z=-14.5)
    D.draw('rooftop_service',[(540,644),(648,644),(648,681),(540,681)],'#71758a',None,z=-14.4)
    D.draw('rooftop_service_side',[(648,644),(675,637),(675,669),(648,681)],'#51566d',None,z=-14.35)
    D.Z=0

def floor_roof():
    rng=random.Random(18029)
    q=[(1000,600),(2050,593),(2050,1220),(952,1220)]
    D.draw('near_rooftop',q,'#42556a',None)
    for i in range(650):
        u=rng.random();v=rng.random();du=min(rng.uniform(.012,.12),1-u)
        pp=[D.qlerp(q,u,v),D.qlerp(q,u+du,v-.001),D.qlerp(q,u+du*.88,v+.004),D.qlerp(q,u-.005,v+.003)]
        D.batch_poly(pp,rng.choice(['#34485e','#3d4f65','#526779','#3c4c62']),D.Z+.04)
    D.draw('roof_edge_top',[(1000,602),(982,600),(711,1150),(950,1150)],'#7a8496',LINE,2.8)
    D.draw('roof_front_depth',[(1000,602),(1007,615),(975,1150),(950,1150)],'#3e465e',LINE,2)
    D.line('warm_cap_reflection',[(1004,616),(968,1140)],'#d5b394',4,alpha=.72)
    D.draw('rear_parapet',[(1000,592),(2000,582),(2000,610),(999,619)],'#536177',LINE,3)
    for x in [1460,1895]:
        D.draw('rear_rail_post',[(x-12,575),(x+9,576),(x+9,631),(x-12,630)],'#4d526a',LINE,3)
        D.line('rear_rail_lip',[(x,580),(x,627)],'#8d90a0',2)
    D.draw('edge_box',[(1015,644),(1090,645),(1095,766),(1024,763)],'#47536b',LINE,2)
    D.draw('edge_box_top',[(998,624),(1090,623),(1090,646),(1015,645)],'#58627c',LINE,2)
    # Displaced slab plates and forked cracks preserve the impact aftermath.
    cracks=[[(1112,963),(1220,931),(1291,966),(1420,951),(1491,1000),(1680,973),(1830,1006)],[(1202,880),(1271,844),(1391,874),(1440,835),(1585,851),(1680,823)],[(1240,758),(1260,732),(1250,719),(1310,704)],[(1534,1078),(1571,1019),(1740,1043),(1775,1022),(1919,1002)],[(1380,931),(1473,900),(1500,876),(1599,892)],[(1710,790),(1760,770),(1900,766)]]
    for p in cracks:
        expanded=p+[(x+10,y+19) for x,y in reversed(p)]
        D.draw('fracture_void',expanded,'#211b36',None)
        D.line('fracture_edge',p,'#9b8b88',2)
    for i in range(29):
        x=rng.uniform(1180,1970);y=rng.uniform(744,1130);r=rng.uniform(9,32)
        pp=[(x+math.cos(k*math.tau/5)*r,y+math.sin(k*math.tau/5)*r*.72) for k in range(5)]
        z=D.layer();D.draw('roof_stone',pp,rng.choice(['#7f7b83','#817d82','#716e81']),LINE,2,z=z)
        D.line('stone_facets',[pp[0],pp[2],pp[4],pp[1],pp[3]],'#39364c',1.2,z=z+.03)

def receiver(first,last,close=False):
    before=set(bpy.data.objects);D.protagonist(False);objects=set(bpy.data.objects)-before
    for ob in objects:
        if ob.name.startswith(('receiver_far_eye','receiver_far_brow')):ob.hide_render=True
    pivot=D.xyz((966,536),0)[:2]
    group=group_objects('native_receiver_pose',objects,pivot)
    poses=[(first,1220,570,2.80),(last,1225,565,2.82)] if close else [(179,1130,481,1.5),(184,1130,481,1.5),(196,1175,487,2.16)]
    for f,x,y,s in poses:
        group.location=D.xyz((x,y),0);group.scale=(s,s,1);group.keyframe_insert('location',frame=f);group.keyframe_insert('scale',frame=f)
    return group

def hero_transform(p,close=False,end=False):
    if close:
        return (874+(p[0]-824)*2.45,389+(p[1]-488)*2.45)
    scale=2.10 if end else 1.50;cx=943 if end else 913;cy=350 if end else 418
    dy=p[1]-488
    if p[1]>666:dy=178+(p[1]-666)*.79
    return (cx+(p[0]-824)*scale,cy+dy*scale)

def detailed_face(first,last,close=False):
    # A semantic head drawing with jaw shadow, quiff, ear, brow and changing grin.
    s0=1.2 if not close else 2.0;s1=1.7 if not close else 2.0
    c0=(914,416) if not close else (875,378);c1=(944,349) if not close else (875,378)
    def t0(p):return(c0[0]+p[0]*s0,c0[1]+p[1]*s0)
    def t1(p):return(c1[0]+p[0]*s1,c1[1]+p[1]*s1)
    def shape(name,p,col,outline=LINE,w=2.5,p1=None):
        return morph('hero_face_'+name,{first:transformed(p,t0),last:transformed(p if p1 is None else p1,t1)},col,outline,w)
    shape('neck','M -17 22 L -26 38 L 5 42 L 17 28 L 13 9 Z','#b99a83')
    shape('profile','M -22 -25 Q -6 -39 18 -27 L 25 -13 L 25 -3 L 31 8 L 28 13 L 24 13 L 24 26 Q 19 39 5 38 L -12 30 L -22 17 Q -32 6 -29 -9 Z','#d8b59a')
    shape('jaw_shadow','M -24 9 Q -20 22 -9 25 L 6 32 L 22 28 L 18 37 L 4 40 L -13 31 L -23 19 Z','#6a5262',None)
    shape('hair','M -29 -7 Q -34 -24 -20 -35 Q -4 -42 13 -37 Q 33 -35 30 -18 L 26 -8 L 19 -20 L 16 -15 L 11 -22 L 8 -15 L 2 -21 L -5 -12 L -18 -10 L -23 0 Z','#e5ddbd')
    shape('hair_shadow','M -30 -14 Q -25 -25 -16 -22 L 1 -18 L -5 -12 L -18 -10 L -23 0 L -29 -7 Z','#a4a38e',None)
    shape('ear','M -22 -3 Q -17 -7 -16 0 L -18 11 Q -24 10 -25 3 Z','#d8b59a',LINE,1.6)
    for name,p,w in [('ear_inner','M -21 0 Q -18 -2 -20 7',1.1),('brow','M 9 -9 Q 17 -14 23 -8',2.5),('eye','M 10 -5 Q 16 -10 22 -5 Q 17 -3 11 -5',2.3),('eye_fold','M 8 -2 Q 13 1 19 -1',.8),('nose','M 23 -4 L 24 7 L 28 9',1.2),('cheek','M 6 10 Q 11 15 18 12',1.3),('smile_fold','M 3 15 Q 9 19 16 17',1.2),('hair_a','M -13 -33 Q -9 -24 -4 -18',1.1),('hair_b','M -1 -36 Q 5 -27 6 -19',1.1),('hair_c','M 12 -35 Q 16 -27 16 -20',1.2),('hair_d','M 22 -32 Q 25 -25 22 -18',1.1)]:
        morph('face_line_'+name,{first:transformed(p,t0),last:transformed(p,t1)},None,LINE,w,36,False)
    shape('eye_dark','M 10 -5 Q 15 -9 21 -5 L 18 -2 L 13 -2 Z',LINE,None)
    shape('eye_reflection',D.ellipse(18,-4,1.0,.8),'#f3dfc5',None)
    if close:
        shape('mouth','M 12 18 Q 21 19 25 22 Q 24 28 21 29 Q 16 27 12 23 Z','#422738',LINE,1.8,p1='M 10 16 Q 17 18 25 22 L 24 29 Q 18 32 13 26 Z')
        shape('teeth','M 13 19 L 24 22 L 23 25 L 16 23 Z','#f5e7d6',None,p1='M 12 18 L 24 22 L 24 26 L 15 22 Z')
    else:
        shape('smile','M 13 19 Q 19 22 25 20 L 22 24 L 18 24 Z','#4d3140',None)

def hero(first,last,close=False):
    # Reuse costume semantics, then redraw the shoulder/elbow reach in world
    # coordinates instead of stretching the preceding shot's whole silhouette.
    h0=lambda p:hero_transform(p,close,False);h1=lambda p:hero_transform(p,close,not close)
    for name,p0,p1,col in D.HERO_PARTS:
        if name in ('head','head_shadow','hair','neck','near_arm','arm_shadow','contact_hand','cuff'):continue
        no_ink=('shadow' in name)
        morph('hero_'+name,{first:transformed(p1,h0),last:transformed(p1,h1)},col,None if no_ink else LINE,0 if no_ink else 3.2)
    collar0='M 879 449 L 928 455 L 951 481 L 863 484 Z' if not close else 'M 802 449 L 891 458 L 927 510 L 746 520 Z'
    collar1='M 894 395 L 969 405 L 996 438 L 861 444 Z' if not close else collar0
    morph('hero_high_collar',{first:collar0,last:collar1},'#f2efea',LINE,3.2)
    for i,p in enumerate(['M 779 551 L 782 642 L 787 654 L 787 548 Z','M 840 567 L 823 647 L 819 650 L 835 565 Z','M 827 675 L 862 738 L 862 752 L 851 740 L 822 680 Z','M 825 821 L 849 831 L 847 837 L 821 829 Z']):
        morph('hero_gold_piping_'+str(i),{first:transformed(p,h0),last:transformed(p,h1)},'#cba245',None,0)
    for i,p in enumerate(['M 789 559 Q 792 577 785 592','M 781 596 L 787 614','M 839 571 Q 837 592 829 601','M 848 764 Q 855 761 859 758']):
        morph('hero_cloth_fold_'+str(i),{first:transformed(p,h0),last:transformed(p,h1)},None,'#8f88a5',1.1,40,False)
    # Native halo with the same keyed pose coordinates as the head.
    for w,col,a,st in [(28,'#efbf4e',.03,1),(14,'#f1c455',.08,1),(5.0,'#edca64',.45,1),(2.4,'#fff1a5',1,2)]:
        p0=transformed(D.ellipse(810,481,32,49,16),h0);p1=transformed(D.ellipse(810,481,32,49,16),h1)
        ob=D.curve('native_halo',p0,col,D.layer(),width=w,closed=True,alpha=a,strength=st)
        for pt,pa,pb in zip(ob.data.splines[0].points,p0,p1):
            pt.co=(*D.xyz(pa,0),1);pt.keyframe_insert('co',frame=first)
            if first==179:pt.keyframe_insert('co',frame=184)
            pt.co=(*D.xyz(pb,0),1);pt.keyframe_insert('co',frame=last)
    if close:
        arm0='M 928 502 Q 968 497 994 554 L 1060 667 Q 1111 684 1165 716 L 1168 756 Q 1136 788 1073 763 Q 1025 737 990 690 L 926 609 Q 903 578 914 532 Z'
        arm1=arm0
        shadow0='M 921 540 Q 941 602 988 654 Q 1010 706 1066 738 Q 1127 768 1168 745 L 1168 758 Q 1135 789 1073 764 Q 1024 735 991 693 L 926 609 Q 907 585 914 547 Z';shadow1=shadow0
        cuff0='M 1160 712 L 1174 719 L 1175 759 L 1166 762 Z';cuff1=cuff0
    else:
        arm0='M 936 480 Q 966 476 988 516 L 1022 577 Q 1041 602 1069 611 L 1074 633 Q 1048 645 1015 622 Q 982 603 960 574 L 929 535 Q 915 513 924 491 Z'
        arm1='M 957 427 Q 1001 424 1028 476 L 1077 554 Q 1100 559 1138 591 L 1145 624 Q 1100 656 1052 616 Q 1007 584 981 546 L 949 492 Q 937 457 957 427 Z'
        shadow0='M 928 500 Q 938 543 978 577 L 1013 614 Q 1049 637 1073 627 L 1074 635 Q 1048 648 1014 625 L 962 576 L 931 539 Q 916 515 928 500 Z'
        shadow1='M 949 460 Q 971 522 1011 554 Q 1049 603 1094 622 L 1139 613 L 1145 627 Q 1104 655 1051 618 Q 1010 585 981 547 L 949 493 Z'
        cuff0='M 1061 610 L 1075 614 L 1077 633 L 1068 638 Z';cuff1='M 1131 591 L 1145 596 L 1147 626 L 1138 632 Z'
    morph('hero_reaching_sleeve',{first:arm0,last:arm1},'#f2efea',LINE,3.8)
    morph('hero_sleeve_shadow',{first:shadow0,last:shadow1},'#b7b0ca',None,0)
    morph('hero_wrist_cuff',{first:cuff0,last:cuff1},'#d7ac45',LINE,2.4)
    detailed_face(first,last,close)
    return

def grip_small(first,last,close=False):
    if close:
        a='M 1166 718 Q 1190 717 1200 721 L 1260 720 Q 1279 720 1278 729 Q 1278 735 1263 735 L 1275 738 Q 1282 745 1274 750 L 1275 757 Q 1271 762 1256 760 L 1273 764 Q 1276 773 1266 773 L 1198 769 L 1167 759 Z'
        b=a
    else:
        a='M 1074 614 Q 1086 613 1091 621 L 1099 628 L 1096 636 L 1091 633 L 1087 642 L 1080 639 L 1076 631 Z'
        b='M 1142 598 Q 1161 595 1170 599 L 1209 598 Q 1221 600 1217 607 L 1214 611 Q 1222 614 1217 620 L 1214 622 Q 1220 626 1213 631 L 1180 632 L 1144 625 Z'
    morph('hero_gripping_hand',{first:a,last:b},'#e2bd96',LINE,2.5)
    if close:
        for p in ['M 1238 732 Q 1258 738 1275 733','M 1239 744 Q 1260 750 1274 745','M 1237 755 Q 1257 762 1274 757']:
            D.line('grip_finger_detail',p,'#6c4f48',1.8)
    else:
        for p0,p1 in [('M 1087 626 L 1093 630','M 1187 608 Q 1206 613 1215 608'),('M 1084 632 L 1089 637','M 1188 619 L 1217 620')]:morph('grip_finger_detail',{first:p0,last:p1},None,'#6c4f48',1.5,36,False)

def close_finger(bx,by,length,angle,thick):
    a=math.radians(angle)
    def tr(p):return (bx+p[0]*math.cos(a)-p[1]*math.sin(a),by+p[0]*math.sin(a)+p[1]*math.cos(a))
    p=f'M 0 {-thick*.42} Q {length*.06} {-thick*.69} {length*.17} {-thick*.45} L {length*.33} {-thick*.43} Q {length*.40} {-thick*.54} {length*.48} {-thick*.41} L {length*.71} {-thick*.37} Q {length*.80} {-thick*.42} {length*.92} {-thick*.30} Q {length*1.04} {-thick*.20} {length*1.02} {thick*.19} Q {length*.99} {thick*.44} {length*.90} {thick*.45} L {length*.73} {thick*.45} Q {length*.64} {thick*.38} {length*.56} {thick*.48} L {length*.35} {thick*.43} Q {length*.27} {thick*.53} {length*.19} {thick*.45} Q {length*.05} {thick*.43} 0 {thick*.14}'
    base=transformed(p,tr)
    shade=transformed([(0,thick*.03),(length*.11,thick*.22),(length*.25,thick*.25),(length*.32,thick*.13),(length*.40,thick*.21),(length*.52,thick*.17),(length*.62,thick*.30),(length*.71,thick*.21),(length*.83,thick*.32),(length*.97,thick*.32),(length*.90,thick*.45),(length*.73,thick*.45),(length*.56,thick*.48),(length*.35,thick*.43),(length*.19,thick*.45),(0,thick*.14)],tr)
    nx=length*.91;ny=-thick*.025;rx=thick*.28;ry=thick*.27
    nail=transformed(f'M {nx-rx} {ny-ry*.7} Q {nx-rx} {ny-ry} {nx-rx*.55} {ny-ry} L {nx+rx*.5} {ny-ry} Q {nx+rx} {ny-ry} {nx+rx} {ny-ry*.4} L {nx+rx} {ny+ry*.5} Q {nx+rx} {ny+ry} {nx+rx*.5} {ny+ry} L {nx-rx*.5} {ny+ry} Q {nx-rx} {ny+ry} {nx-rx} {ny+ry*.5} Z',tr)
    return base,shade,nail

def close_grip():
    # Soft background is a native city and cloud field behind the huge hand.
    sky()
    D.facade('close_far_left',[( -90,850),(360,935),(360,1200),(-90,1200)],17,13,'#263849',-18,701)
    D.facade('close_far_right',[(1475,902),(2010,823),(2010,1200),(1475,1200)],18,14,'#2c3042',-18,702)
    D.batch_poly([(1475,890),(2010,811),(2010,828),(1475,908)],'#8b8974',-17.9)
    D.draw('close_atmosphere',[(-100,-100),(2020,-100),(2020,1200),(-100,1200)],'#101724',None,z=-17,alpha=.45)
    D.flush_batches()
    for ob in bpy.context.scene.objects:
        if ob.type in ('CURVE','MESH'):ob.pass_index=1
    D.Z=0
    D.draw('close_neck','M 766 477 L 1142 479 L 1143 1170 L 742 1170 Z','#f4dcb4',LINE,9)
    D.draw('close_neck_shadow','M 766 477 L 1142 479 L 1142 589 Q 1090 584 1080 655 L 1093 935 Q 1040 1049 947 1029 Q 840 1049 790 1154 L 744 1170 Z','#8e88b0',None)
    D.draw('close_head',D.ellipse(950,32,493,518),'#8a85ad',LINE,10)
    D.draw('warm_head_plane','M 496 -90 L 1448 -90 L 1453 104 Q 1410 383 1130 376 Q 788 355 600 135 Q 533 50 496 -90 Z','#f7ddb0',None)
    D.draw('cropped_profile','M 1364 -13 Q 1421 -5 1435 51 Q 1451 77 1426 104 L 1396 116 L 1404 131 Q 1387 143 1375 119 L 1365 90 Q 1388 96 1405 105 Q 1429 104 1427 80 Z','#f7ddb0',None)
    D.line('cropped_profile_boundary','M 1364 -13 Q 1421 -5 1435 51 Q 1451 77 1426 104 L 1396 116',LINE,8)
    first,last=197,211
    sleeve={197:'M -100 394 Q 101 410 213 435 L 238 746 Q 147 808 -100 864 Z',200:'M -100 446 Q 84 418 203 438 L 339 460 L 351 796 Q 180 888 -100 894 Z',205:'M -100 444 Q 88 418 207 439 L 326 460 L 344 795 Q 179 886 -100 895 Z',211:'M -100 450 Q 80 416 206 439 L 323 458 L 346 794 Q 167 884 -100 903 Z'}
    morph('close_sleeve',sleeve,'#f4ddb0',LINE,8,144)
    morph('sleeve_shadow',{197:'M -100 738 Q 30 746 103 737 Q 162 754 235 699 L 239 747 Q 142 811 -100 865 Z',200:'M -100 757 Q 53 737 105 763 Q 190 786 322 732 L 350 795 Q 180 888 -100 894 Z',205:'M -100 757 Q 53 737 105 763 Q 190 786 322 732 L 344 795 Q 179 886 -100 895 Z',211:'M -100 767 Q 49 746 105 768 Q 185 788 315 730 L 346 794 Q 167 884 -100 903 Z'},'#8e88b1',None)
    cuff={197:'M 215 434 Q 310 406 418 448 L 407 740 Q 331 792 231 784 Q 188 744 196 607 Q 185 487 215 434 Z',200:'M 340 453 Q 448 423 539 469 L 557 766 Q 478 817 356 812 Q 316 773 316 644 Q 303 510 340 453 Z',205:'M 326 452 Q 445 423 531 467 L 547 767 Q 469 817 343 814 Q 304 773 305 646 Q 293 508 326 452 Z',211:'M 322 449 Q 436 422 527 464 L 540 769 Q 460 818 340 814 Q 300 772 301 645 Q 288 509 322 449 Z'}
    morph('close_gold_cuff',cuff,'#e6a828',LINE,8,128)
    morph('cuff_shadow',{197:'M 344 420 Q 406 430 418 448 L 407 740 Q 331 792 231 784 L 216 685 Q 237 709 281 705 L 395 720 Q 418 560 344 420 Z',200:'M 337 461 Q 447 423 539 469 L 557 766 Q 478 817 356 812 L 327 709 Q 352 732 392 722 L 480 739 Q 519 602 337 461 Z',205:'M 325 460 Q 445 423 531 467 L 547 767 Q 469 817 343 814 L 315 709 Q 343 731 385 722 L 473 740 Q 515 600 325 460 Z',211:'M 320 458 Q 436 422 527 464 L 540 769 Q 460 818 340 814 L 311 709 Q 339 731 383 723 L 469 740 Q 508 599 320 458 Z'},'#79602d',None)
    palms={197:'M 420 450 Q 489 422 546 375 Q 567 368 614 415 L 663 470 L 661 733 Q 609 825 559 832 Q 519 802 496 777 L 418 744 Q 391 709 399 576 Q 398 488 420 450 Z',200:'M 539 474 Q 574 469 609 447 L 718 493 L 756 561 L 738 833 Q 691 862 658 804 L 552 764 Q 515 729 524 596 Q 520 512 539 474 Z',205:'M 531 469 Q 571 465 607 449 L 710 490 L 751 563 L 730 833 Q 688 864 654 804 L 544 768 Q 508 728 516 595 Q 514 507 531 469 Z',211:'M 526 466 Q 571 457 609 437 L 711 487 L 749 561 L 731 835 Q 688 865 652 804 L 539 769 Q 505 727 511 595 Q 508 506 526 466 Z'}
    morph('close_hand_palm',palms,'#94787a',LINE,7,144)
    morph('palm_warm_plane',{197:'M 410 512 Q 488 508 578 466 L 557 598 L 457 589 L 405 635 Z',200:'M 538 578 L 698 536 L 667 613 L 614 620 Z',205:'M 530 578 L 695 537 L 664 613 L 607 621 Z',211:'M 513 626 L 696 535 L 662 615 L 609 623 Z'},'#efbe8b',None)
    finger_cfg={
      197:[(603,485,388,2,119),(588,597,423,9,116),(576,699,406,17,107),(557,771,317,28,103)],
      200:[(725,518,471,5,119),(716,620,493,9,116),(706,723,468,11,107),(699,810,356,12,99)],
      205:[(720,519,430,6,116),(714,623,440,7,114),(705,725,445,7,105),(697,815,366,9,99)],
      211:[(719,521,407,7,115),(711,626,445,6,114),(702,729,425,6,104),(692,817,373,8,99)],
    }
    for fi in reversed(range(4)):
        poses={f:close_finger(*cfg[fi]) for f,cfg in finger_cfg.items()}
        morph('finger_'+str(fi),{f:p[0] for f,p in poses.items()},'#edb982',None,0,128)
        morph('finger_shadow_'+str(fi),{f:p[1] for f,p in poses.items()},'#8a7179',None,0,96)
        morph('finger_outline_'+str(fi),{f:p[0] for f,p in poses.items()},None,LINE,6,128,False)
        morph('nail_'+str(fi),{f:p[2] for f,p in poses.items()},'#efc48e','#8b6762',3.4,72)
    for p in ['M 566 571 L 679 535','M 561 612 L 673 612','M 561 648 L 666 697','M 560 685 Q 635 748 656 783']:
        D.line('palm_tendon',p,'#b09391',2.0)
    D.line('sleeve_gold_seam',[(-20,630),(306,613)],'#d29b37',3)
    # Source timing: five marks begin207; the outer four and bead begin210.
    for i,(x,y,dx,dy) in enumerate([(653,500,-13,-21),(703,484,-16,-42),(765,473,0,-51),(824,482,18,-48),(870,498,22,-36),(925,456,-30,-43),(949,446,-14,-52),(1006,443,12,-53),(1036,454,22,-46)]):
        ob=D.line('grip_pressure_ink',[(x,y),(x+dx,y+dy)],LINE,10)
        light=D.line('grip_pressure_light',[(x,y),(x+dx,y+dy)],'#fff6dc',5.2)
        onset=207 if i<5 else 210
        for q in [ob,light]:
            q.hide_render=True;q.keyframe_insert('hide_render',frame=onset-1);q.hide_render=False;q.keyframe_insert('hide_render',frame=onset)
    before=set(bpy.data.objects)
    D.draw('compression_drop',D.ellipse(735,510,12,11),'#dce8f2',LINE,3)
    for bead in set(bpy.data.objects)-before:
        bead.hide_render=True;bead.keyframe_insert('hide_render',frame=209);bead.hide_render=False;bead.keyframe_insert('hide_render',frame=210)

def configure(args):
    D.MATS={};D.BATCH={};D.Z=0
    scene=D.configure(args)
    # No indirect lighting exists in this emission-only illustration. Denoising
    # remains identical to the preceding frozen candidate for comparable QA.
    if args.no_denoise:scene.cycles.use_denoising=False
    return scene

def build(args,segment):
    scene=configure(args)
    if segment==9:
        close_grip();first,last=197,211
        # Broader lens softness for the distant city in this extreme close-up.
        for node in scene.node_tree.nodes:
            if node.type=='BLUR':node.size_x=max(3,round(14*args.width/1920));node.size_y=node.size_x
    else:
        close=(segment==10);first,last=(212,230) if close else (179,196)
        sky();skyline();floor_roof()
        # Background only: put it in a native parent for the gentle dolly push.
        D.flush_batches();bg=[o for o in scene.objects if o.type in ('CURVE','MESH')]
        for ob in bg:ob.pass_index=1
        hero(first,last,close);receiver(first,last,close);grip_small(first,last,close)
        if not close:
            bgparent=group_objects('dolly_background',bg,(0,0))
            for f,s,x in [(179,1,0),(184,1,0),(196,1.12,-28)]:
                bgparent.scale=(s,s,1);bgparent.location=(x,0,0);bgparent.keyframe_insert('scale',frame=f);bgparent.keyframe_insert('location',frame=f)
        # Sparse light debris drifts below the encounter, independently of pose.
        rng=random.Random(442)
        for i in range(23):
            x=rng.uniform(1010,1260);y=rng.uniform(730,1160);r=rng.uniform(4,11)
            p=[(x-r,y-r),(x+r,y-r*.4),(x+r*.6,y+r),(x-r*.8,y+r*.3)]
            morph('falling_chip',{first:p,last:[(a+10,b+44) for a,b in p]},'#cbbd9c',LINE,1.2,16)
    D.flush_batches()
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR' if 'hide_render' not in fc.data_path else 'CONSTANT'
    scene.frame_start=first;scene.frame_end=last
    return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    fs=D.parse_frames(args.frames)
    if any(not 179<=f<=230 for f in fs):raise ValueError('Necklift route covers global frames179..230')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for segment,a,b in [(8,179,196),(9,197,211),(10,212,230)]:
        frames=[f for f in fs if a<=f<=b]
        if not frames:continue
        start=time.monotonic();scene=build(args,segment);builds=time.monotonic()-start
        for f in frames:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':f,'output':scene.render.filepath,'segment':segment,'render_seconds':time.monotonic()-start,'build_seconds':builds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:
            scene.frame_set(frames[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{segment:03d}_NATIVE.blend'))
    backend='native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud'
    (args.out/'NECKLIFT_EXECUTION.json').write_text(json.dumps({'schema':'gravity-opening-necklift/1','backend':backend,'frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'semantic_dependency_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'quality_status':'DIAGNOSTIC_PENDING_VISUAL_QA'},indent=2))
    print('NECKLIFT_COMPLETE '+json.dumps({'frames':fs,'out':str(args.out)}))

if __name__=='__main__':main()
