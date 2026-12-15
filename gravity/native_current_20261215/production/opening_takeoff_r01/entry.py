"""Authored native takeoff and facade approach, global source frames 231--308.

The only imported project code is the frozen native primitive implementation
from rooftop R04. Reference media is reviewed privately and never opened here.
All figures, roofs, windows, clouds, trails and reflections are Blender geometry
or procedural shader/compositor effects. This is a visual-HOLD candidate.
"""
from __future__ import annotations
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

ROOT = Path(__file__).resolve().parents[2]
PRIMITIVES = ROOT / 'production/opening_rooftop_r01/entry.py'
PRIMITIVE_SHA = 'bb75524fa4b1a32b84deca5dc08776abb58460c15933fae8249f735cc05e831e'
if hashlib.sha256(PRIMITIVES.read_bytes()).hexdigest() != PRIMITIVE_SHA:
    raise RuntimeError('Frozen rooftop native primitive dependency changed')
spec = importlib.util.spec_from_file_location('takeoff_frozen_native_primitives', PRIMITIVES)
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
INK = '#262333'
WHITE = '#eeedf2'
SHADE = '#b7b4cd'
GOLD = '#e6b651'


def interpolate(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(interpolate(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def control(frame, keys):
    if frame <= keys[0][0]:
        return keys[0][1]
    for (fa, a), (fb, b) in zip(keys, keys[1:]):
        if frame <= fb:
            return interpolate(a, b, (frame-fa)/(fb-fa))
    return keys[-1][1]


class Painter:
    def __init__(self, name, x, y, scale=1, angle=0):
        self.name, self.x, self.y, self.scale = name, x, y, scale
        self.c = math.cos(math.radians(angle)); self.s = math.sin(math.radians(angle))

    def xy(self, p):
        return (self.x+self.scale*(p[0]*self.c-p[1]*self.s),
                self.y+self.scale*(p[0]*self.s+p[1]*self.c))

    def inverse(self, p):
        x, y = (p[0]-self.x)/self.scale, (p[1]-self.y)/self.scale
        return (x*self.c+y*self.s, -x*self.s+y*self.c)

    def points(self, points):
        if isinstance(points, str): points = D.path(points)
        return [self.xy(p) for p in points]

    def poly(self, name, points, color, stroke=INK, width=2.5, alpha=1):
        return D.draw(self.name+'_'+name, self.points(points), color, stroke,
                      width*max(self.scale,.22), alpha=alpha)

    def line(self, name, points, color=INK, width=1.3, alpha=1, strength=1):
        return D.line(self.name+'_'+name, self.points(points), color,
                      width*max(self.scale,.22), alpha=alpha, strength=strength)

    def ellipse(self, name, x, y, rx, ry, color, stroke=INK, width=2.5, angle=0):
        return self.poly(name, D.ellipse(x,y,rx,ry,angle), color, stroke, width)


def sky(frame, flight=False):
    plane=D.draw('native_slate_sky',[(-30,-30),(1950,-30),(1950,1110),(-30,1110)],
                 '#1d2b40',None,z=-20)
    material=D.mat('#263a50').copy(); material.name='Procedural_night_cloud_haze'
    n=material.node_tree.nodes; links=material.node_tree.links
    emission=next(x for x in n if x.type=='EMISSION')
    geo=n.new('ShaderNodeNewGeometry'); noise=n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=.0022; noise.inputs['Detail'].default_value=2
    links.new(geo.outputs['Position'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.26; ramp.color_ramp.elements[0].color=(*D.rgb('#182237'),1)
    ramp.color_ramp.elements[1].position=.77; ramp.color_ramp.elements[1].color=(*D.rgb('#2d465a'),1)
    links.new(noise.outputs['Fac'],ramp.inputs[0]); links.new(ramp.outputs[0],emission.inputs['Color'])
    plane.data.materials.clear(); plane.data.materials.append(material); plane.pass_index=1
    if flight: return
    shift=control(frame,[(231,0),(242,0),(250,90),(260,420),(268,850)])
    cloud_shapes=[
        ('left',(-70,260),1.0,'M 0 20 Q 65 -12 120 30 Q 195 -2 240 12 Q 330 -25 370 50 Q 430 80 440 140 L 470 340 L -50 350 Z'),
        ('middle',(450,500),.67,'M 0 40 Q 40 -5 90 18 Q 135 -25 174 20 Q 225 -6 255 35 Q 300 26 330 80 L 350 220 L -40 220 Z'),
        ('right',(1240,190),1.35,'M 0 30 Q 12 -20 60 0 Q 105 -15 145 6 Q 190 -27 245 20 Q 300 14 330 75 Q 370 50 405 95 L 470 340 L -35 300 Z')]
    for name,(x,y),s,path in cloud_shapes:
        pts=[(x+a*s,y+b*s+shift) for a,b in D.path(path)]
        o=D.draw('distant_cloud_'+name,pts,'#2c3a52',None,z=-18); o.pass_index=1
        rim=D.line('cloud_top_rim_'+name,pts[:-2],'#94a7c0',3,z=-17.95);rim.pass_index=1
        for j in range(4):
            xx=x+(50+j*90)*s; yy=y+(128+(j%2)*44)*s+shift
            points=[(xx+a*s,yy+b*s) for a,b in D.path('M -55 -5 Q -43 -26 -14 -18 Q 11 -25 45 -10 Q 57 5 37 15 Q 16 20 1 9 Q -31 17 -55 -5 Z')]
            o=D.draw('warm_cloud_edge',points,'#9a7d76',None,z=-17.9);o.pass_index=1


def roof(frame):
    shift=control(frame,[(231,0),(243,0),(250,180),(256,780),(268,1600)])
    def p(points): return [(x,y+shift) for x,y in points]
    if shift<1200:
        floor=D.draw('roof_surface',p([(-150,815),(1930,770),(1980,1240),(-150,1030)]),'#3f4657',INK,2,z=-3)
        floor.data.materials[0]=D.painted_material(floor.data.materials[0])
        D.draw('roof_front_edge',p([(-80,830),(1940,1200),(1930,1270),(-80,891)]),'#484c64',INK,4,z=-2.9)
        for i in range(10):
            y=810+i*23
            D.line('roof_seam',p([(-100,y),(1920,y-40+i*10)]),'#252b40',1.4,z=-2.8)
        for i in range(12):
            x=i*200-100
            D.line('roof_radial_seam',p([(x,817),(x+330,1140)]),'#6a7481',1.2,z=-2.7,alpha=.65)
        main=[(740,620),(1195,550),(1430,615),(1430,795),(740,825)]
        D.draw('penthouse_dark_mass',p(main),'#45495f',INK,3,z=-8)
        D.draw('penthouse_cap',p([(725,614),(1195,544),(1440,607),(1445,638),(1195,573),(730,646)]),'#55596f',INK,2,z=-7.9)
        D.draw('penthouse_luminous_cornice',p([(738,650),(1197,615),(1422,642),(1422,658),(1197,634),(738,666)]),'#e4ddaa',None,z=-7.7)
        for i in range(17):
            x=750+i*28; y=673-(x-750)*.05
            D.batch_poly(p([(x,y),(x+12,y-1),(x+12,y+63),(x,y+65)]),['#e8c68e','#c4a476','#ecce96'][i%3],-7.5)
            D.batch_poly(p([(x+15,y-12),(x+22,y-12),(x+22,810),(x+15,810)]),'#292b42',-7.4)
        D.draw('right_roof_service_block',p([(1325,650),(1570,639),(1580,790),(1325,795)]),'#40485a',INK,2,z=-7.3)
        D.draw('service_lamp',p([(1385,700),(1416,699),(1416,730),(1385,730)]),'#efc894',None,z=-7.2)
        D.line('flag_pole',p([(1338,371),(1366,847)]),'#bac2ce',5,z=-2.3)
        D.line('flag_pole_ink',p([(1340,371),(1369,847)]),INK,2,z=-2.2)
        wave=math.sin((frame-231)*.24)*6
        flag=[(1188,383),(1207,388),(1244,373+wave),(1280,380),(1338,368),(1345,467),(1311,470),(1271,465+wave),(1220,487),(1192,474)]
        D.draw('blue_flag',p(flag),'#263468',INK,3,z=-2)
        stripe=[(1190,417),(1206,424),(1246,409+wave),(1282,418),(1341,408),(1342,429),(1280,438),(1246,431+wave),(1211,449),(1190,438)]
        D.draw('flag_gold_wave',p(stripe),'#dcaf43',None,z=-1.9)
        rng=random.Random(231)
        for i in range(27):
            x=rng.randrange(600,1890);y=rng.randrange(875,1050);w=rng.randrange(8,36)
            D.draw('roof_rubble',p([(x-w,y+5),(x-w*.65,y-w*.6),(x+w*.4,y-w),(x+w,y+7)]),'#716d7e',INK,1.6,z=-1.7)
            D.line('rubble_edge',p([(x-w*.65,y-w*.6),(x,y+3),(x+w*.4,y-w)]),'#323047',1,z=-1.6)
        for i in range(9):
            x=790+i*120; y=920+i*12
            D.line('roof_crack',p([(x-35,y),(x,y-11),(x+34,y+3),(x+57,y-5)]),'#252535',2,z=-1.5)
    if frame>=254 and frame<=264:
        amount=max(0,1-abs(frame-260)/7)
        D.draw('leaving_roof_corner',[(-80,420),(680,520),(820,1140),(-50,1140)],'#4d5667',INK,2,z=-15,alpha=amount)


def facade(frame):
    top=control(frame,[(269,1020),(280,790),(292,490),(300,225),(308,-230)])
    half=control(frame,[(269,770),(280,900),(300,1100),(308,2800)])
    height=control(frame,[(269,1770),(280,1900),(300,1850),(308,4400)])
    q=[(960-half,top),(960+half,top-85),(1060+half,top+height),(770-half,top+height+70)]
    D.batch_poly(q,'#30374b',-11)
    rng=random.Random(269)
    for c in range(45):
        u0=(c+.05)/45;u1=(c+.92)/45
        D.batch_poly([D.qlerp(q,u0,0),D.qlerp(q,u1,0),D.qlerp(q,u1,.115),D.qlerp(q,u0,.115)],
                     ['#31374d','#353c52','#3e455b','#273146'][c%4],-10.9)
        D.batch_poly([D.qlerp(q,u0,.12),D.qlerp(q,u1,.12),D.qlerp(q,u1,.175),D.qlerp(q,u0,.175)],
                     ['#8b9bae','#697e93','#acb7c7','#7f90a5'][c%4],-10.8)
    for row in range(35):
        v0=.19+(row+.12)*.81/35;v1=.19+(row+.88)*.81/35
        for col in range(56):
            u0=(col+.15)/56;u1=(col+.86)/56
            lit=(col>35 and row<15) or (frame>302 and 13<col<42 and 2<row<18)
            color=rng.choice(['#e8bf72','#d7ac61','#b89b62','#f1cc87']) if lit else rng.choice(['#262f43','#394358','#444a58','#333d50'])
            D.batch_poly([D.qlerp(q,u0,v0),D.qlerp(q,u1,v0),D.qlerp(q,u1,v1),D.qlerp(q,u0,v1)],color,-10.5)
    for v in [0,.115,.18,.19,.46,.73,1]:
        D.line('facade_transom',[D.qlerp(q,0,v),D.qlerp(q,1,v)],'#1e283c',7,z=-10)
    for u in [0,.25,.5,.75,1]:
        D.line('facade_structural_mullion',[D.qlerp(q,u,0),D.qlerp(q,u,1)],'#566274',8,z=-9.9)
        D.line('facade_structural_shadow',[D.qlerp(q,u+.003,0),D.qlerp(q,u+.003,1)],'#252c42',3,z=-9.8)
    D.line('facade_roof_luminous_edge',[q[0],q[1]],'#dce5ef',12,z=-9.5,strength=1.2)


def receiver(a, front=True):
    a.poly('far_trouser','M -43 -209 L -1 -203 L 1 -99 L -22 -14 L -58 -13 L -53 -107 Z','#777782')
    a.poly('near_trouser','M -4 -205 L 42 -204 L 39 -103 L 28 -15 L -8 -18 L -11 -113 Z','#83838c')
    a.poly('far_pant_shade','M -43 -205 L -26 -200 L -24 -111 L -40 -17 L -58 -13 L -53 -107 Z','#666776',None)
    a.poly('near_pant_shade','M 29 -200 L 42 -204 L 39 -103 L 28 -15 L 16 -19 L 23 -108 Z','#636471',None)
    a.line('left_knee',[(-51,-108),(-27,-99),(-39,-89)],'#555565',1)
    a.line('right_knee',[(0,-104),(28,-97),(14,-90)],'#555565',1)
    a.poly('left_foot','M -55 -20 L -21 -16 L -21 -4 Q -36 5 -68 5 Q -81 3 -77 -4 Z',WHITE)
    a.poly('right_foot','M -5 -20 L 28 -18 L 32 -5 Q 41 5 28 9 L -6 3 L -12 -4 Z',WHITE)
    for x in [-68,-62,-56]: a.line('left_toe',[(x,0),(x+1,-5)],'#8c889d',.8)
    for x in [12,19,26]: a.line('right_toe',[(x,5),(x,-1)],'#8c889d',.8)
    a.poly('body','M -15 -361 Q -38 -355 -54 -341 L -52 -277 L -42 -218 Q -2 -202 43 -218 L 52 -284 L 54 -338 Q 28 -351 11 -360 Z','#cacbd5')
    a.poly('body_side','M -48 -344 L -35 -329 L -31 -254 L -21 -213 L -43 -218 L -53 -286 Z','#9698ab',None)
    a.line('sternum',[(0,-345),(4,-305),(0,-266),(5,-226)],'#9d9cab',1.2)
    a.line('pectoral_left',[(-36,-326),(-13,-319),(-3,-324)],'#a8a7b5',1)
    a.line('pectoral_right',[(11,-324),(30,-321),(40,-329)],'#a8a7b5',1)
    for yy in [-291,-267]:a.line('ribs',[(-27,yy),(-10,yy+4)],'#aaa9b7',1)
    a.poly('left_arm','M -51 -341 Q -70 -328 -69 -292 L -65 -229 Q -60 -219 -47 -223 L -49 -282 L -38 -329 Z','#c7c8d5')
    a.poly('right_arm','M 47 -340 Q 68 -333 68 -311 L 66 -276 L 42 -225 L 23 -216 L 12 -226 L 40 -254 L 46 -281 L 43 -319 Z','#d0d0dc')
    a.line('elbow',[(53,-282),(60,-273),(48,-259)],'#9998a8',1)
    a.poly('arm_band',[(44,-322),(68,-315),(67,-294),(43,-302)],'#8e8d99',INK,1.5)
    a.line('band_seam',[(47,-310),(64,-304)],'#373545',2)
    a.line('band_knot',[(67,-308),(89,-289),(74,-292),(67,-304)],'#252333',4)
    a.poly('waist_band',[(-43,-221),(43,-220),(40,-205),(-42,-205)],'#5b5c6a',INK,1.5)
    a.ellipse('belt_button',7,-211,8,7,'#8d8d98',INK,1)
    a.ellipse('head',0,-428,85,81,'#e8e7ef',INK,3.1)
    a.poly('head_lower_tone','M -76 -400 Q -58 -357 -12 -348 Q 38 -343 70 -384 Q 40 -356 2 -369 Q -40 -380 -76 -400 Z','#cecddd',None)
    a.line('curl','M -26 -507 Q -38 -539 -17 -541 Q 6 -541 5 -521 Q -1 -514 -8 -520 Q -3 -531 -12 -530',INK,5)
    if front:
        a.line('brow_left',[(-50,-445),(-21,-438)],INK,4)
        a.line('brow_right',[(11,-435),(39,-421)],INK,4)
        a.poly('eye_left',[(-45,-425),(-20,-422),(-29,-406),(-39,-410)],'#161826',None)
        a.poly('eye_right',[(12,-415),(34,-411),(26,-397),(16,-399)],'#161826',None)
        a.line('mouth',[(-16,-388),(7,-386)],INK,1.4)
    else:
        # The visible profile eye sits on the exposed side of the gripping arm.
        a.line('brow',[(0,-449),(23,-447)],INK,3)
        a.poly('eye',[(2,-435),(23,-435),(20,-423),(10,-423)],'#151927',None)
        a.line('mouth',[(4,-405),(21,-404)],INK,1.2)


def hero(a, flight, grip, cape_back=False):
    # The flight pose shortens the visible legs and exposes the boot soles.
    left_boot=interpolate((-36,-4),(-80,-130),flight)
    right_boot=interpolate((40,-1),(15,-150),flight)
    a.poly('far_arm','M -48 -465 Q -81 -449 -78 -415 L -89 -316 L -74 -255 L -55 -260 L -64 -317 L -52 -392 Z',WHITE)
    a.poly('hanging_fist','M -75 -261 L -56 -264 L -50 -251 L -52 -236 L -62 -229 L -77 -236 L -84 -246 Z','#d2ba97',INK,2)
    for x in [-75,-69,-62]:a.line('knuckle',[(x,-244),(x+2,-235)],'#795f50',.8)
    if not cape_back:
        a.poly('cape','M -49 -471 L 20 -461 Q 6 -382 -20 -333 L -100 -242 Q -132 -231 -146 -254 Q -114 -318 -104 -376 Z','#a8782d')
        a.poly('cape_inner','M -51 -456 L -87 -369 L -130 -255 Q -114 -247 -101 -258 L -28 -342 L 5 -452 Z',GOLD,None)
        for yy in [0,1]:a.line('cape_fold',[(-72+yy*14,-413),(-96+yy*13,-331),(-121+yy*11,-264)],'#745122',1.3)
    a.poly('back_torso','M -45 -478 Q -72 -450 -62 -409 L -43 -318 Q -4 -302 43 -320 L 60 -410 Q 72 -450 43 -478 Q 0 -494 -45 -478 Z',WHITE)
    a.poly('back_shadow','M -42 -469 Q -58 -433 -49 -403 L -25 -317 L -6 -313 L -18 -412 Q -10 -444 -13 -475 Z',SHADE,None)
    a.line('scapula_left','M -44 -442 Q -37 -411 -23 -401','#77708d',1)
    a.line('scapula_right','M 43 -443 Q 30 -413 21 -403','#aaa2bc',1)
    a.line('spine',[(3,-473),(8,-429),(5,-385),(8,-319)],'#c7c2d6',.8)
    a.line('left_gold_seam',[(-42,-470),(-56,-427),(-38,-359),(-30,-319)],'#c09132',3)
    a.line('right_gold_seam',[(39,-473),(52,-424),(36,-359),(33,-321)],'#d2a13a',3)
    a.poly('belt','M -44 -323 Q -2 -335 43 -323 L 42 -306 Q 0 -314 -42 -305 Z',GOLD,INK,2)
    a.poly('hips','M -41 -305 Q 4 -315 42 -306 L 48 -255 L 9 -248 L -43 -259 Z',WHITE)
    for side,(bx,by),hip in [('left',left_boot,-29),('right',right_boot,25)]:
        knee=(hip+(-8 if side=='left' else 17),-157+flight*22)
        a.poly(side+'_leg',[(hip-20,-276),(hip+22,-279),(knee[0]+21,knee[1]-12),(bx+19,by-48),(bx+17,by-10),(bx-20,by-14),(knee[0]-18,knee[1]+8)],WHITE)
        a.poly(side+'_leg_shadow',[(hip-19,-275),(hip-3,-267),(knee[0]-3,knee[1]),(bx-5,by-17),(bx-20,by-14),(knee[0]-18,knee[1]+8)],SHADE,None)
        a.line(side+'_gold_seam',[(hip+15,-270),(knee[0]+10,knee[1]-4),(bx+12,by-53)],'#d6a73e',2.5)
        a.poly(side+'_boot',[(bx-22,by-52),(bx+22,by-51),(bx+25,by-15),(bx+50*(1-flight),by-5),(bx+49*(1-flight),by+5),(bx-24,by+5)],WHITE,INK,2.5)
        a.line(side+'_gold_boot_band',[(bx-23,by-54),(bx+22,by-51)],GOLD,6)
        if flight>.2:
            sole=[(bx-20,by-42),(bx+17,by-39),(bx+23,by-4),(bx+10,by+9),(bx-21,by+4)]
            a.poly(side+'_boot_sole',sole,'#b6b2cc',INK,1.5,alpha=min(1,flight*2))
    if cape_back:
        a.poly('back_flight_cape','M -46 -481 Q -12 -474 17 -480 Q 26 -423 30 -379 L 42 -251 Q 21 -239 -8 -262 Q -33 -334 -38 -398 Z',GOLD,INK,2.4)
        a.poly('back_flight_cape_shadow','M -44 -476 L -25 -465 Q -17 -405 -8 -371 L 20 -250 Q 1 -255 -8 -266 Q -31 -339 -38 -401 Z','#bd8a33',None)
        a.line('back_flight_cape_fold','M -17 -472 Q -12 -421 -4 -380 L 25 -252','#8e6125',1.1)
    # A native arm polygon lands at the receiver's independently controlled neck.
    hx,hy=a.inverse(grip); sx,sy=45,-462
    ex,ey=(sx+hx)/2+25,(sy+hy)/2-10
    arm=f'M {sx-10} {sy-8} Q {sx+33} {sy-15} {ex+15} {ey-14} L {hx+8} {hy-17} L {hx-10} {hy+3} L {ex-14} {ey+10} Q {sx-10} {sy+26} {sx-10} {sy-8} Z'
    a.poly('gripping_arm',arm,WHITE,INK,2.7)
    a.line('gripping_elbow',[(ex-12,ey+7),(ex+8,ey+9),(ex+13,ey-5)],'#a8a3bb',1)
    a.line('gold_cuff',[(hx-13,hy-10),(hx+7,hy-25)],GOLD,8)
    a.poly('grip_hand',[(hx-9,hy-10),(hx+6,hy-22),(hx+20,hy-11),(hx+27,hy-6),(hx+24,hy+1),(hx+10,hy+3),(hx-1,hy+1)],'#d6bc98',INK,1.7)
    for dx in [7,13,19]:a.line('grip_finger',[(hx+dx,hy-7),(hx+dx+3,hy+1)],'#806455',.9)
    a.poly('neck','M -21 -508 L 22 -509 L 29 -480 Q 0 -468 -29 -481 Z','#dbbd8e',INK,1.7)
    a.poly('head_back','M -26 -511 Q -34 -535 -32 -558 Q -29 -587 -4 -591 Q 28 -592 33 -568 L 28 -531 L 20 -509 Z','#dbbf78',INK,2.2)
    a.poly('hair_bright','M -4 -589 Q 21 -593 30 -571 L 23 -538 L 10 -517 L 2 -548 Z','#f0d486',None)
    a.poly('hair_shadow','M -26 -579 Q -38 -553 -26 -524 L -10 -516 L -15 -548 L -11 -588 Z','#8d7c5f',None)
    a.line('neck_hairline',[(-24,-515),(-9,-519),(11,-516),(23,-523)],'#8c7056',1)
    a.line('collar',[(-30,-480),(0,-491),(30,-480)],INK,1.5)
    halo=D.ellipse(-14,-556,36,57,-12,n=84)
    a.line('halo_glow',halo,'#efd072',10,alpha=.10,strength=2)
    a.line('halo_core',halo,'#ffe290',2.1,strength=3.5)
    return a.xy((-14,-556))


def poses(frame):
    if frame<=268:
        grey=control(frame,[(231,(975,980,1,0)),(243,(975,980,1,0)),(250,(805,755,1.03,2)),(256,(1045,550,.43,0)),(260,(1068,406,.29,0)),(268,(1122,225,.29,0))])
        gold=control(frame,[(231,(845,940,1,0,0)),(243,(845,940,1,0,0)),(250,(645,695,1.02,3,0)),(256,(1080,650,.43,-7,.5)),(260,(1110,498,.31,-15,.8)),(268,(1140,225,.31,16,.75))])
    else:
        grey=control(frame,[(269,(420,970,1.55,25)),(280,(470,985,1.5,15)),(292,(600,890,1.0,4)),(300,(680,825,.78,0)),(308,(645,930,.9,0))])
        gold=control(frame,[(269,(280,835,1.15,25,1)),(280,(310,765,1.12,17,.55)),(292,(490,790,.94,4,.25)),(300,(610,750,.83,0,.10)),(308,(520,890,.95,0,.05))])
    return grey,gold


def speed_lines(frame, flight):
    if frame<245:return
    rng=random.Random(731)
    for i in range(24):
        x=rng.randrange(-100,2000);y=(rng.randrange(-300,1200)+(frame-245)*(6+i%8))%1300-100
        dx=rng.randrange(50,190);dy=(28 if flight else 90)*(1 if i%2 else -1)
        D.line('air_velocity_ink',[(x,y),(x+dx,y+dy)],'#bdcad9',.9,z=31,alpha=.30)
    if 278<=frame<=282:
        D.line('distant_lightning',[(1550,15),(1521,73),(1570,121),(1500,172),(1480,205),(1460,244)],'#b8cee8',2,z=-14,alpha=.5)


def trails(frame, head, flight):
    if frame<244:return
    if not flight:
        tail=(head[0]+620+(frame-250)*12,1080)
        curve=D.path(f'M {tail[0]} {tail[1]} C {head[0]+500} {head[1]+400} {head[0]+230} {head[1]+50} {head[0]} {head[1]}')
    else:
        curve=[(-180,head[1]+150),(head[0]*.3,head[1]+90),(head[0]*.70,head[1]+40),head]
    opacity=.85 if frame<291 or frame>=305 else .15
    D.line('gold_speed_aura',curve,'#dfb65b',62,z=32,alpha=.10*opacity,strength=1.4)
    D.line('gold_speed_middle',curve,'#f6d27a',26,z=32.1,alpha=.35*opacity,strength=1.8)
    D.line('gold_speed_core',curve,'#ffedb4',10,z=32.2,alpha=.75*opacity,strength=2.1)
    for i in range(3):
        points=[(x-65-i*35,y+90+i*24) for x,y in curve]
        D.line('white_wake',points,'#c1d5e8',16-i*5,z=31.8,alpha=.10+i*.035)
    if 293<=frame<=304:
        radius=220+(frame-293)*45
        ring=D.ellipse(660,520,radius,radius*.67,12,n=144)
        D.line('expanding_air_ring',ring,'#c8d9e7',13,z=33,alpha=.08)
        D.line('expanding_air_ring_core',ring,'#d4e2ef',3,z=33.1,alpha=.22)


def build(frame,args):
    D.MATS={};D.BATCH={};D.Z=0
    scene=D.configure(args)
    scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    scene.cycles.seed=231;scene.cycles.use_animated_seed=False
    scene.frame_start=231;scene.frame_end=308;scene.frame_set(frame)
    sky(frame,frame>=269)
    if frame<=268:roof(frame)
    else:facade(frame)
    D.flush_batches();D.Z=8
    grey,gold=poses(frame)
    ga=Painter('receiver',*grey);ha=Painter('golden_hero',*gold[:4])
    receiver(ga,frame>=254)
    head=hero(ha,gold[4],ga.xy((0,-351)),frame>=255)
    trails(frame,head,frame>=269);speed_lines(frame,frame>=269)
    if frame<=244:
        o=D.draw('foreground_antenna',[(1515,-40),(1540,-40),(1650,1120),(1625,1120)],'#151d30',None,z=40);o.pass_index=1
        D.line('foreground_antenna_glint',[(1525,-20),(1634,1100)],'#405069',4,z=40.1)
    for image in bpy.data.images:
        if image.source in {'FILE','MOVIE','SEQUENCE'}:
            raise RuntimeError('External image input is forbidden')
    scene['source_global_frame']=frame;scene['source_pixels_loaded']=False
    scene['native_primitive_dependency_sha256']=PRIMITIVE_SHA
    scene['visual_status']='HOLD'
    return scene


def parse_frames(value):
    if ':' in value:
        a,b=map(int,value.split(':'));frames=list(range(a,b+1))
    else:frames=sorted(set(map(int,value.split(','))))
    if not frames or min(frames)<231 or max(frames)>308:raise ValueError('Takeoff scope is exactly 231..308')
    return frames


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true',default=True)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=parse_frames(args.frames);args.out.mkdir(parents=True,exist_ok=True)
    receipt={'schema':'gravity-opening-takeoff-native/1','backend':'github' if os.environ.get('GITHUB_ACTIONS')=='true' else 'cloud','size':[args.width,args.height],'samples':args.samples,'threads':args.threads,'engine':'CYCLES','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'native_dependency_sha256':PRIMITIVE_SHA,'source_pixels_loaded':False,'visual_status':'HOLD','frames':[]}
    for i,frame in enumerate(frames):
        begin=time.monotonic();scene=build(frame,args);built=time.monotonic()
        path=args.out/f'F{frame:06d}.png';scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True);finished=time.monotonic()
        if i==0 or args.save_native:
            bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'TAKEOFF_F{frame:06d}_NATIVE.blend'),compress=True)
        receipt['frames'].append({'frame':frame,'png':path.name,'png_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'build_seconds':built-begin,'render_seconds':finished-built,'native_objects':len(scene.objects),'source_pixels_loaded':False})
        (args.out/'TAKEOFF_EXECUTION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('TAKEOFF_FRAME '+json.dumps(receipt['frames'][-1]),flush=True)


if __name__=='__main__':main()
