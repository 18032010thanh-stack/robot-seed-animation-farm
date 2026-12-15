"""Examination-room and counter views from shared cabinet/prop primitives."""
import math
import bpy
from common import E,P,R,INK,group,pose,show,soft

ROOM_RANGES=[(9009,9080),(9189,9227),(9265,9302)]
WOMAN_RANGES=[(9081,9188),(9228,9264),(9303,9387)]

def flat_room_source_retained():
    before=set(bpy.data.objects)
    d=E.Draw('EXAM_MEDICAL_ROOM_BASE')
    d.poly([(-300,-300),(1300,-300),(1300,800),(-300,800)],'#253d57',-220)
    d.poly([(-100,-100),(740,-50),(740,300),(-100,350)],'#314a63',-215)
    d.poly([(740,-50),(1160,-200),(1160,650),(740,300)],'#344f66',-214)
    R.tiles(d,[(-100,137),(740,138),(740,300),(-100,350)],26,11,-212)
    R.tiles(d,[(740,138),(1160,58),(1160,650),(740,300)],17,15,-211)
    d.poly([(-200,350),(740,300),(1220,650),(-200,740)],'#718694',-210)
    vanish=(560,259)
    for x in range(-1000,1800,132):d.stroke([vanish,(x,800)],'#3b5263',1.4,-209.9)
    for y in [329,353,386,430,489,567,674]:d.stroke([(-300,y),(1300,y-36)],'#506675',1.1,-209.8)
    R.cabinets(d,[(-80,112),(696,90),(696,206),(-80,225)],-205)
    R.countertop(d,[(-66,272),(695,240),(695,378),(-66,402)],-203)
    R.panel(d,[(195,-40),(542,-36),(542,82),(195,92)],'#77513d',-202,4)
    for u in [310,425]:d.stroke([(u,-37),(u,85)],'#26394a',4,-201.8)
    d.poly([(215,-20),(232,-20),(353,81),(330,82)],'#a8bbc6',-201.6,.45)
    # Labeled small drawer boxes remain geometry, with simple latch slots.
    for i in range(3):
        x=478+28*i
        R.panel(d,[(x,212),(x+25,211),(x+25,232),(x,233)],'#8d889b',-199,1)
        R.panel(d,[(x+8,216),(x+18,216),(x+18,223),(x+8,223)],'#343245',-198.9,.5)
    R.panel(d,[(-35,249),(40,251),(42,397),(-36,400)],'#287b98',-196,2)
    for y in [273,298,324,351,378]:d.stroke([(-31,y),(36,y)],'#19394e',2,-195.9)
    R.panel(d,[(3,222),(25,222),(26,250),(3,250)],'#bd9139',-195.8,1)
    # Shared examination step and metal bin, tied to room rather than actors.
    for x in [116,175]:d.stroke([(x,354),(x-6,409)],'#243c55',4,-195)
    R.panel(d,[(109,355),(176,351),(190,365),(121,371)],'#5a7186',-194.9,2)
    for x,y in [(687,316),(276,512)]:
        d.shape([(x-18,y-29),(x+18,y-29),(x+15,y+26),(x-14,y+26)],'#a6afb0',-194,INK,1.5)
        for dx in range(-12,15,5):d.stroke([(x+dx,y-25),(x+dx*.8,y+23)],'#637b89',.8,-193.9)
        d.ellipse(x,y-29,19,6,'#c6a457',-193.8,n=64)
        d.ring(x,y-29,19,6,INK,1.5,-193.7,n=64)
    d.flush()
    soft('EXAM_WARM_TABLE_LIGHT',490,438,445,167,'#f3cb8a',.36,-191)
    soft('EXAM_ROOM_COOL_FLOOR',206,470,370,145,'#3b5574',.30,-190)
    objects=set(bpy.data.objects)-before;root=group('EXAM_MEDICAL_ROOM_CAMERA',objects)
    pose(root,[(9009,478,269,1.0),(9080,452,263,1.20),
               (9189,601,244,1.13),(9197,497,264,1.02),(9227,463,269,1.08),
               (9265,510,282,1.05),(9302,372,250,1.50)],cut_after=[9080,9227])
    show(objects,ROOM_RANGES)
    return root,objects

def examination_room():
    from spatial import make_room
    return make_room()

def counter_view():
    before=set(bpy.data.objects)
    d=E.Draw('EXAM_WOMAN_COUNTER_ROOM')
    d.poly([(-300,-300),(1400,-300),(1400,1000),(-300,1000)],'#2b425a',-190)
    R.cabinets(d,[(-100,-180),(1120,-142),(1120,215),(-100,184)],-180)
    R.tiles(d,[(-100,184),(1120,215),(1120,510),(-100,580)],22,8,-177)
    R.countertop(d,[(-100,485),(1120,342),(1120,684),(-100,786)],-172)
    for i in range(3):
        x=648+47*i
        R.panel(d,[(x,256),(x+44,254),(x+44,289),(x,292)],'#7e7890',-169,1.4)
        R.panel(d,[(x+13,264),(x+31,263),(x+31,275),(x+13,277)],'#29273c',-168.9,.6)
    d.stroke([(644,295),(804,289)],'#66728b',3,-168.8)
    for x in [845,909]:d.stroke([(x,397),(x,302)],'#628084',3,-167)
    d.stroke([(845,302),(848,293),(904,292),(909,302)],'#9bb4b8',3,-166.9)
    d.flush();objects=set(bpy.data.objects)-before
    root=group('EXAM_COUNTER_CUT_CAMERA',objects)
    pose(root,[(9081,480,270,1),(9108,479,269,1.03),
               (9109,365,25,2.3),(9134,361,27,2.4),
               (9135,480,270,1.05),(9188,478,264,1.13),
               (9228,450,316,1.45),(9264,447,315,1.52),
               (9303,418,373,1.9),(9387,411,379,2.02)],cut_after=[9108,9134,9188,9264])
    show(objects,WOMAN_RANGES)
    return root,objects

def overhead_lamp():
    before=set(bpy.data.objects);d=E.Draw('EXAM_CIRCULAR_OVERHEAD_LAMP')
    d.stroke([(750,-100),(744,42)],'#606b76',7,-80)
    d.ellipse(744,43,129,20,'#717b86',-79,n=120)
    d.ring(744,43,129,20,INK,3,-78.9,n=120)
    d.ring(744,45,108,13,'#cfcebd',4,-78.8,n=120)
    for i in range(12):
        a=i*math.tau/12
        d.ellipse(744+83*math.cos(a),45+9*math.sin(a),8,3,'#e0d7b8',-78.7,n=40)
    d.flush();show(set(bpy.data.objects)-before,[(9009,9080)])
