#!/usr/bin/env python3
"""Native Blender rooftop impact and broadcast views, global source F71:78/F89:112.

All paths below are authored geometry. No external raster, video, source-frame
texture, traced contours, or reference media are loaded by the production scene.
The camera-plane drawings retain depth ordering; the environment is batched
native polygon geometry and the moving figures use native curve-point animation.
"""
import argparse
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import time

import bpy
from mathutils import Vector

W,H=1920,1080
MATS={}
BATCH={}
Z=0.0
LINE='#292334'

def rgb(hexval):
    s=hexval.lstrip('#')
    v=[int(s[i:i+2],16)/255.0 for i in (0,2,4)]
    return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in v)

def mat(color,alpha=1.0,strength=1.0):
    key=(color,round(alpha,4),strength)
    if key in MATS:return MATS[key]
    m=bpy.data.materials.new(f'paint_{color}_{alpha:.3f}')
    m.use_nodes=True
    n=m.node_tree.nodes;n.clear()
    o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission')
    e.inputs['Color'].default_value=(*rgb(color),1)
    e.inputs['Strength'].default_value=strength
    if alpha<.999:
        t=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=alpha
        m.node_tree.links.new(t.outputs[0],mix.inputs[1]);m.node_tree.links.new(e.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],o.inputs['Surface'])
    else:m.node_tree.links.new(e.outputs[0],o.inputs['Surface'])
    m.diffuse_color=(*rgb(color),alpha)
    MATS[key]=m
    return m

def painted_material(base):
    key=('painted',base.name)
    if key in MATS:return MATS[key]
    m=base.copy();m.name=base.name+'_native_brush_grain'
    n=m.node_tree.nodes;links=m.node_tree.links
    e=next(q for q in n if q.type=='EMISSION')
    co=tuple(e.inputs['Color'].default_value)
    geo=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.045,.23,.045)
    links.new(geo.outputs['Position'],scale.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.67;links.new(scale.outputs[0],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.78,.78,.78,1);ramp.color_ramp.elements[1].color=(1.10,1.10,1.10,1);links.new(noise.outputs['Fac'],ramp.inputs[0])
    mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[1].default_value=co
    links.new(ramp.outputs[0],mul.inputs[2]);links.new(mul.outputs[0],e.inputs['Color'])
    MATS[key]=m
    return m

def xyz(p,z):return (p[0]-960,540-p[1],z)

def layer():
    global Z
    Z+=.08
    return Z

def resample(points,n=64,closed=True):
    p=list(points)
    if closed:p=p+[p[0]]
    ds=[0.0]
    for a,b in zip(p,p[1:]):ds.append(ds[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
    if ds[-1]<1e-6:return [p[0]]*n
    out=[];j=0
    for i in range(n):
        x=ds[-1]*i/(n if closed else n-1)
        while j<len(ds)-2 and ds[j+1]<x:j+=1
        f=(x-ds[j])/max(ds[j+1]-ds[j],1e-8)
        out.append((p[j][0]*(1-f)+p[j+1][0]*f,p[j][1]*(1-f)+p[j+1][1]*f))
    return out

def path(s):
    toks=re.findall(r'[MLQCZmlqcz]|[-+]?(?:\d*\.\d+|\d+)',s)
    out=[];i=0;cmd='M';cur=(0,0)
    while i<len(toks):
        if toks[i].isalpha():cmd=toks[i].upper();i+=1
        if cmd=='Z':break
        n={'M':2,'L':2,'Q':4,'C':6}[cmd]
        vals=list(map(float,toks[i:i+n]));i+=n
        if cmd in ('M','L'):
            cur=(vals[0],vals[1]);out.append(cur)
            if cmd=='M':cmd='L'
        elif cmd=='Q':
            a=cur;b=vals[:2];c=vals[2:]
            for k in range(1,13):
                t=k/12;u=1-t;out.append((u*u*a[0]+2*u*t*b[0]+t*t*c[0],u*u*a[1]+2*u*t*b[1]+t*t*c[1]))
            cur=tuple(c)
        else:
            a=cur;b=vals[:2];c=vals[2:4];d=vals[4:]
            for k in range(1,17):
                t=k/16;u=1-t;out.append((u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0],u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1]))
            cur=tuple(d)
    return out

def curve(name,points,color,z,width=0,closed=False,alpha=1.0,strength=1):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D' if width else '2D';c.resolution_u=1
    if width:c.bevel_depth=width/2;c.bevel_resolution=2;c.resolution_u=2
    else:c.fill_mode='BOTH'
    s=c.splines.new('POLY');s.points.add(len(points)-1);s.use_cyclic_u=closed
    for p,q in zip(s.points,points):p.co=(*xyz(q,0),1)
    obj=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(obj);obj.location.z=z
    # Screen-plane strokes must not protrude through subsequent fill layers.
    # Their XY contour is unchanged; only tube thickness along depth is reduced.
    if width:obj.scale.z=.001
    obj.data.materials.append(mat(color,alpha,strength))
    return obj

def draw(name,points,color,stroke=LINE,width=2.3,z=None,alpha=1):
    if isinstance(points,str):points=path(points)
    z=layer() if z is None else z
    o=curve(name,points,color,z,closed=True,alpha=alpha)
    if stroke and width:curve(name+'_ink',points,stroke,z+.015,width=width,closed=True,alpha=alpha)
    return o

def line(name,points,color=LINE,width=2,z=None,alpha=1,strength=1):
    if isinstance(points,str):points=path(points)
    return curve(name,points,color,layer() if z is None else z,width=width,alpha=alpha,strength=strength)

def ellipse(cx,cy,rx,ry,rot=0,n=72):
    a=math.radians(rot)
    return [(cx+rx*math.cos(t)*math.cos(a)-ry*math.sin(t)*math.sin(a),cy+rx*math.cos(t)*math.sin(a)+ry*math.sin(t)*math.cos(a)) for t in [2*math.pi*i/n for i in range(n)]]

def animated(name,p0,p1,color,stroke=LINE,width=2.4,first=71,last=78,transform=None,n=72):
    if isinstance(p0,str):p0=path(p0)
    if isinstance(p1,str):p1=path(p1)
    a=resample(p0,n);b=resample(p1,n)
    if transform:a=[transform(p) for p in a];b=[transform(p) for p in b]
    z=layer();objs=[curve(name,a,color,z,closed=True)]
    if stroke and width:objs.append(curve(name+'_ink',a,stroke,z+.015,width=width,closed=True))
    for obj in objs:
        for sp in obj.data.splines:
            for pt,pa,pb in zip(sp.points,a,b):
                pt.co=(*xyz(pa,0),1);pt.keyframe_insert('co',frame=first)
                pt.co=(*xyz(pb,0),1);pt.keyframe_insert('co',frame=last)
    return objs[0]

def keyed_line(name,p0,p1,color=LINE,width=1.5,first=71,last=78,transform=None):
    if isinstance(p0,str):p0=path(p0)
    if isinstance(p1,str):p1=path(p1)
    a=resample(p0,32,False);b=resample(p1,32,False)
    if transform:a=[transform(p) for p in a];b=[transform(p) for p in b]
    o=line(name,a,color,width)
    for pt,pa,pb in zip(o.data.splines[0].points,a,b):
        pt.co=(*xyz(pa,0),1);pt.keyframe_insert('co',frame=first)
        pt.co=(*xyz(pb,0),1);pt.keyframe_insert('co',frame=last)
    return o

def batch_poly(points,color,z,alpha=1):
    key=(color,z,alpha)
    d=BATCH.setdefault(key,{'v':[],'f':[]})
    j=len(d['v']);d['v'] += [xyz(p,z) for p in points];d['f'].append(tuple(range(j,j+len(points))))

def flush_batches():
    for i,((co,z,a),d) in enumerate(BATCH.items()):
        mesh=bpy.data.meshes.new('native_panels');mesh.from_pydata(d['v'],[],d['f']);mesh.materials.append(mat(co,a))
        obj=bpy.data.objects.new(f'batched_panels_{i:03}',mesh);bpy.context.collection.objects.link(obj)
    BATCH.clear()

def qlerp(q,u,v):
    a,b,c,d=q
    return (a[0]*(1-u)*(1-v)+b[0]*u*(1-v)+c[0]*u*v+d[0]*(1-u)*v,a[1]*(1-u)*(1-v)+b[1]*u*(1-v)+c[1]*u*v+d[1]*(1-u)*v)

def facade(name,q,cols,rows,color,z,seed=0):
    rng=random.Random(seed)
    batch_poly(q,color,z)
    for r in range(rows):
        for c in range(cols):
            u0=(c+.16)/cols;u1=(c+.72)/cols;v0=(r+.16)/rows;v1=(r+.83)/rows
            tint=rng.choices(['#d6b583','#bba487','#9aafb9','#687987','#33445a','#283b53'],[12,13,9,12,35,19])[0]
            pts=[qlerp(q,u0,v0),qlerp(q,u1,v0),qlerp(q,u1,v1),qlerp(q,u0,v1)]
            batch_poly(pts,tint,z+.02)
            if rng.random()<.20 and tint in ['#d6b583','#bba487']:
                ps=[qlerp(q,u0+.03/cols,v0),qlerp(q,u0+.11/cols,v0),qlerp(q,u0+.11/cols,v1),qlerp(q,u0+.03/cols,v1)]
                batch_poly(ps,'#edcf96',z+.025)
    for c in range(cols+1):
        u=c/cols
        a=qlerp(q,u,0);b=qlerp(q,u,1)
        batch_poly([(a[0],a[1]),(a[0]+1.3,a[1]),(b[0]+1.3,b[1]),b],'#2b3a50',z+.03)

def city():
    global Z
    draw('night_haze',[(-10,-10),(1930,-10),(1930,1090),(-10,1090)],'#415666',None,z=-10)
    rng=random.Random(6004)
    for i in range(9):
        x=i*185+400;y=rng.randrange(-230,160);w=rng.randrange(110,250);h=rng.randrange(330,800)
        q=[(x,y),(x+w,y-12),(x+w,1090),(x,1090)]
        facade('distant_tower',q,max(5,w//17),max(18,h//18),'#3e536b',-9+min(i,7)*.008,i+30)
    facade('left_tower',[(-125,200),(170,145),(145,1100),(-130,1100)],14,40,'#39485f',-8,100)
    facade('main_city_tower_side',[(288,-170),(400,-130),(400,745),(340,720)],4,17,'#2b3d53',-7.05,605)
    facade('main_city_tower',[(400,60),(891,40),(906,745),(400,745)],10,9,'#2b3d53',-7,604)
    facade('far_center',[(1010,-160),(1215,-120),(1230,530),(996,530)],11,24,'#3a4f64',-7.1,26)
    facade('right_tower',[(1500,-100),(1930,-155),(1930,730),(1530,605)],14,23,'#3b3b4d',-6.9,34)
    facade('small_center',[(897,98),(1001,84),(1001,410),(906,420)],9,16,'#3a4d65',-6.8,39)
    facade('mid_top',[(1216,85),(1540,48),(1537,419),(1213,460)],17,20,'#38485b',-6.8,31)
    batch_poly([(405,54),(886,35),(886,47),(405,67)],'#b9dbe3',-6.5)
    batch_poly([(405,66),(886,47),(886,51),(405,70)],'#59778a',-6.49)
    # Far street, pools of sodium-vapour light, and cyan architectural neon.
    draw('street_valley',[(-20,590),(248,540),(385,1080),(-20,1080)],'#304459',None,z=-6.3)
    for i in range(9):
        cy=632+i*59
        draw('street_light_pool',ellipse(104+18*math.sin(i),cy,81+7*i,10+i), '#ca9765',None,z=-6.25,alpha=.27)
        draw('street_light_core',ellipse(102+18*math.sin(i),cy,34+3*i,5), '#e2b582',None,z=-6.24,alpha=.30)
    batch_poly([(280,731),(295,727),(297,790),(282,792)],'#5cc8d2',-6.20)
    batch_poly([(19,748),(34,753),(33,808),(18,803)],'#b9508f',-6.20)
    # Atmospheric veil remains generated native transparent geometry.
    draw('city_atmosphere',[(-10,-10),(1930,-10),(1930,1090),(-10,1090)],'#82969d',None,z=-6,alpha=.15)
    Z=0

def screen_roof(broadcast=False):
    rng=random.Random(8199)
    if broadcast:
        draw('roof_left',[(-10,-10),(1113,-10),(852,1090),(-10,1090)],'#44566d',None)
        draw('roof_right',[(1186,-10),(1930,-10),(1930,1090),(980,1090)],'#3e4f61',None)
        # Parallel seams and warm bands of reflected city light.
        for i in range(90):
            x=rng.uniform(-200,1920);y=rng.uniform(0,1080);w=rng.uniform(50,430);h=rng.uniform(2,10)
            col=rng.choice(['#37475b','#4b5f73','#303e52','#425064'])
            draw('roof_paint',[(x,y),(x+w,y-9),(x+w*.88,y+h),(x-w*.1,y+h+3)],col,None,width=0)
        for y in [11,488,572,928,1035]:
            draw('sodium_reflection',[(-10,y),(850,y+7),(935,y+45),(320,y+77),(-10,y+35)],'#efac77',None,alpha=.82)
            for k in range(8):
                x=rng.uniform(-20,900);yy=y+rng.uniform(8,60)
                draw('broken_reflection',[(x,yy),(x+140,yy-7),(x+197,yy+9),(x+43,yy+14)],'#41516a',None)
        for xx in [220,450,830]:
            line('roof_long_seam',[(xx+160,-10),(xx-210,1090)],'#728394',3,alpha=.5)
        draw('high_parapet_cap',[(1015,-10),(1089,-10),(931,1090),(852,1090)],'#768293',LINE,2.6)
        draw('cap_amber_edge',[(1089,-10),(1100,-10),(946,1090),(931,1090)],'#a8947d',LINE,2)
        draw('cap_far_side',[(1100,-10),(1180,-10),(1027,1090),(946,1090)],'#36475d',None)
        line('cap_highlight',[(1089,-10),(931,1090)],'#d1b496',2,alpha=.65)
        return
    # Left facade and the massive edge cap carry the visible height of the roof.
    draw('foreground_facade',[(401,306),(1076,1080),(423,1080)],'#514e64',LINE,2.5)
    for i in range(42):
        u=(i+1)/43;x=405+u*630;y=306+u*724
        line('facade_groove',[(x,y),(x+15,1090)],'#2e3048',1.6)
        line('facade_rim',[(x+3,y),(x+18,1090)],'#6c6277',.8)
    draw('rooftop_surface',[(469,273),(1930,169),(2060,1160),(1120,1160)],'#445267',LINE,2.6)
    # Perspective-warped native painted streaks, no source textures.
    q=[(469,273),(1930,169),(2060,1160),(1120,1160)]
    for i in range(1150):
        u=rng.random();v=rng.random();du=rng.uniform(.008,.12);dv=rng.uniform(.0002,.002)
        du=min(du,1-u)
        pts=[qlerp(q,u,v),qlerp(q,u+du,v-.004),qlerp(q,u+du*.83,v+dv),qlerp(q,u-.008,v+dv+.002)]
        batch_poly(pts,rng.choice(['#3b4b61','#4b5b6a','#33435a','#6a686b','#525c6a']),Z+.05)
    for v in [.10,.24,.40,.57,.74,.93]:line('slab_cross_joint',[qlerp(q,0,v),qlerp(q,1,v)],'#34384e',1.2)
    # Warm, irregular reflections in the painted metal.
    for pts in [ [(713,453),(1241,385),(1490,407),(1010,454)],[(980,516),(1370,439),(1670,453),(1205,517)],[(1260,313),(1870,254),(1930,286),(1356,336)]]:
        draw('warm_roof_reflection',pts,'#9f8a75',None,alpha=.30)
    draw('roof_edge_cap',[(422,304),(469,273),(1162,1080),(1091,1080)],'#778397',LINE,3)
    draw('roof_edge_seam',[(455,299),(475,284),(1171,1080),(1144,1080)],'#485469',LINE,1.8)
    line('roof_warm_edge',[(477,288),(1165,1078)],'#c9a782',2.3,alpha=.6)
    draw('rear_parapet',[(469,273),(1930,169),(1930,199),(492,302)],'#59657a',LINE,2.5)
    line('rear_top_rim',[(469,273),(1930,169)],'#84909c',2.5)
    for x,y in [(1174,254),(1698,212)]:
        draw('rail_stanchion',[(x-8,y),(x+12,y-1),(x+12,y+70),(x-7,y+73)],'#6e7080',LINE,2)
        line('stanchion_highlight',[(x+3,y+3),(x+3,y+67)],'#a29aa0',1.5)
    draw('far_roof_hatch',[(1615,275),(1908,245),(1972,261),(1684,293)],'#434b60',LINE,3)
    line('hatch_edge',[(1615,283),(1684,301),(1930,278)],'#746071',2)

def damage(broadcast=False):
    rng=random.Random(129)
    cx,cy=(1097,752) if broadcast else (980,852)
    # Branching wedges are the slab breaks, with displaced warm inner edges.
    for i in range(6):
        a=(-1.05+i*.39) if broadcast else (-1.10+i*.40)
        length=rng.uniform(320,820);pts=[(cx,cy)]
        for j in range(1,6):
            s=j/5;xx=cx+math.cos(a)*length*s;yy=cy+math.sin(a)*length*s*.35
            pts.append((xx+rng.uniform(-25,25),yy+rng.uniform(-17,17)))
        end=pts[-1]
        dark=pts+[(x+5+(5-j)*2,y+8) for j,(x,y) in enumerate(reversed(pts))]
        draw('fractured_roof_gap',dark,'#232136',None)
        line('fractured_slab_lip',[(x,y-2) for x,y in pts],'#776b71',2)
    # Bent reinforcement rods punctuate the exposed edge.
    if not broadcast:
        for k,(x,y) in enumerate([(548,365),(590,411),(649,464),(719,548),(785,628),(1090,922),(1191,1040)]):
            line('bent_rebar',[(x-10,y+16),(x+20,y-10),(x+40,y+4)],'#28283b',4)
            line('bent_rebar_b',[(x-19,y),(x+18,y+12),(x+34,y-8)],'#29283a',3.3)
    else:
        for x,y in [(600,454),(608,477),(703,548),(757,652),(684,105),(914,22)]:
            line('far_bent_rebar',[(x-26,y-7),(x+1,y+16),(x+29,y-6)],'#272a3d',4)

def cloud_piece(name,cx,cy,rx,ry,seed,depth,move=(0,0),end_scale=1.0,first=71,last=78):
    rng=random.Random(seed)
    # Angular, scalloped native smoke contour; shaded crown and torn underside.
    contour=[(-1,.15),(-.94,-.13),(-.84,-.18),(-.80,-.45),(-.66,-.51),(-.59,-.38),(-.5,-.70),(-.3,-.77),(-.24,-.60),(-.12,-.85),(.07,-.82),(.11,-.65),(.35,-.85),(.51,-.72),(.45,-.5),(.72,-.62),(.86,-.4),(.84,-.18),(1,-.02),(.95,.3),(.76,.4),(.67,.68),(.45,.7),(.30,.54),(.1,.79),(-.1,.66),(-.3,.84),(-.53,.58),(-.77,.6),(-.9,.34)]
    pts=[(x*rx*rng.uniform(.92,1.08),y*ry*rng.uniform(.85,1.12)) for x,y in contour]
    bases=[]
    for suffix,poly,co in [
        ('base',pts,'#68647e'),
        ('body',[(x*.99,y*.84-ry*.13) for x,y in pts],'#858198'),
        ('crown',[(-rx*.98,-ry*.04),(-rx*.79,-ry*.45),(-rx*.58,-ry*.35),(-rx*.45,-ry*.69),(-rx*.23,-ry*.56),(-rx*.09,-ry*.86),(rx*.11,-ry*.77),(rx*.30,-ry*.90),(rx*.54,-ry*.68),(rx*.75,-ry*.62),(rx*.9,-ry*.30),(rx*.53,-ry*.29),(rx*.30,-ry*.42),(rx*.14,-ry*.20),(-rx*.13,-ry*.47),(-rx*.35,-ry*.20),(-rx*.60,-ry*.32),(-rx*.74,-ry*.08)],'#ddd9e1'),
        ('edge',[(-rx*.80,-ry*.20),(-rx*.45,-ry*.64),(-rx*.25,-ry*.59),(-rx*.37,-ry*.27),(-rx*.08,-ry*.43),(rx*.12,-ry*.76),(rx*.28,-ry*.68),(rx*.20,-ry*.27),(-rx*.07,-ry*.31),(-rx*.41,-ry*.15)],'#eeebe7')]:
        if suffix in ('crown','edge'):
            poly=[(x*rng.uniform(.87,1.13),y*rng.uniform(.65,1.38)) for x,y in poly]
        p0=[(cx+x,cy+y) for x,y in poly]
        p1=[(cx+move[0]+x*end_scale,cy+move[1]+y*end_scale) for x,y in poly]
        o=animated(name+suffix,p0,p1,co,None,0,first,last,n=max(30,len(poly)*2))
        o.location.z=depth+len(bases)*.015;bases.append(o)
    return bases

def shock_ring(broadcast=False):
    rng=random.Random(900)
    first,last=(89,112) if broadcast else (71,78)
    cx,cy=(1190,658) if broadcast else (1080,760)
    rx,ry=(495,285) if broadcast else (590,250)
    basez=layer()
    # Back arc, then front arc. Empty middle preserves the source ring silhouette.
    angles=[-92+i*8.2 for i in range(21)]
    if broadcast:angles=[-92+i*9.2 for i in range(22)]
    for i,deg in enumerate(angles):
        a=math.radians(deg);x=cx+rx*math.cos(a)+rng.uniform(-32,32);y=cy+ry*math.sin(a)+rng.uniform(-23,23)
        scale=.72+.48*(math.sin(a)+1)/2
        prx=rng.uniform(125,203)*scale;pry=rng.uniform(77,133)*scale
        if broadcast:mv=(math.cos(a)*40,math.sin(a)*15)
        else:
            ae=math.radians(-110+i*8.5)
            mv=(cx+800*math.cos(ae)-x,cy+325*math.sin(ae)-y)
        cloud_piece(f'dust_{i:02}_',x,y,prx,pry,700+i,basez+.01*i,mv,1.14,first,last)
        if i%2==0:
            cloud_piece(f'dust_lobe_{i:02}_',x-prx*.13,y-pry*.48,prx*.57,pry*.57,1700+i,basez+.01*i+.04,mv,1.14,first,last)
    # A broad inner pressure smear is visibly different from the outer cloud crown.
    sheets=[[(10,-180),(140,-174),(280,-152),(336,-121),(260,-111),(193,-133),(83,-132),(-10,-144)],[(40,-80),(120,-86),(240,-45),(270,25),(170,35),(146,-9),(70,-27)],[(145,82),(250,54),(315,98),(325,169),(225,194),(197,150)]]
    for poly in sheets:
        points=[(cx+x,cy+y) for x,y in poly]
        draw('inner_pressure_shear',points,'#d3d1dc',None,z=basez+.30,alpha=.8)

def debris(broadcast=False):
    rng=random.Random(888)
    first,last=(89,112) if broadcast else (71,78)
    for i in range(30):
        previous=set(bpy.data.objects)
        x=rng.uniform(970,1900) if broadcast else rng.uniform(1003,1870)
        y=rng.uniform(570,1030)
        r=rng.uniform(9,32)
        pts=[(x+math.cos(t)*r*(.8+rng.random()*.3),y+math.sin(t)*r) for t in [j*2*math.pi/6 for j in range(6)]]
        d0=layer();draw('slab_debris',pts,rng.choice(['#77727e','#857d7c','#625b70']),LINE,1.7,z=d0)
        line('debris_facet',[pts[0],pts[2],pts[4],pts[0]],'#383449',1.1,z=d0+.02)
        line('debris_facet_b',[pts[1],pts[4],pts[3]],'#383449',1.1,z=d0+.02)
        group=bpy.data.objects.new('debris_motion',None);bpy.context.collection.objects.link(group)
        for ob in set(bpy.data.objects)-previous:
            if ob!=group:ob.parent=group
        group.location=(0,0,0);group.keyframe_insert('location',frame=first)
        group.location=(rng.uniform(8,40),-rng.uniform(18,45),0);group.keyframe_insert('location',frame=last)
    # Fine pale fragments fall beyond the ledge and remain visible against facade.
    for i in range(45):
        x=rng.uniform(790,1135) if broadcast else rng.uniform(588,1110)
        y=rng.uniform(680,1060);r=rng.uniform(3,7)
        p0=[(x-r,y-r),(x+r,y-r*.5),(x+r*.7,y+r),(x-r*.7,y+r*.7)]
        p1=[(a+10,b+42) for a,b in p0]
        animated('light_fragment',p0,p1,'#c7bfa9',LINE,.7,first,last,n=8)

def protagonist(broadcast=False):
    # This shape is redrawn as native contours, preserving the reference's narrow
    # shoulders, tall slender legs and large round head; it is not a generic rig.
    sc=.79 if broadcast else 1
    ox,oy=(1075,493) if broadcast else (966,536)
    def tr(p):return (ox+p[0]*sc,oy+p[1]*sc)
    def d(name,p,c,stroke=LINE,w=2.6):
        if isinstance(p,str):p=path(p)
        return draw('receiver_'+name,[tr(v) for v in p],c,stroke,w*sc)
    def l(name,p,c=LINE,w=1.5):
        if isinstance(p,str):p=path(p)
        return line('receiver_'+name,[tr(v) for v in p],c,w*sc)
    # Grounded silhouette shadows.
    d('shadow',[(0,322),(24,322),(165,289),(205,282),(141,301),(46,334)],'#28283b',None,0)
    d('far_leg','M 5 171 L 31 174 L 31 287 Q 35 302 29 310 L 7 311 L 2 291 Z','#858073')
    d('far_leg_shadow','M 23 181 L 31 180 L 30 302 L 19 304 Z','#6c6870',None)
    d('near_leg','M -20 171 L 8 172 L 12 289 Q 13 303 8 310 L -17 310 Q -24 297 -23 281 Z','#969182')
    d('near_pants_shade','M -18 177 L -9 180 L -9 296 L -18 303 L -23 282 Z','#77757b',None)
    l('knee','M -21 244 Q -9 249 5 249','#4c4856',1.6)
    l('knee_b','M -19 250 L -3 257','#4c4856',1.3)
    l('knee_c','M 14 248 L 29 248','#4c4856',1.3)
    l('cuff_a',[(-20,302),(7,302)],'#504b56',2)
    l('cuff_b',[(12,302),(30,302)],'#504b56',2)
    d('far_foot','M 9 307 L 29 308 L 30 322 Q 21 325 -14 326 L -19 322 Q -6 318 8 316 Z','#e7e4df')
    d('near_foot','M -18 307 L 8 308 L 9 320 Q -5 325 -30 325 L -38 322 L -36 318 L -20 314 Z','#e9e5df')
    d('near_foot_shadow','M -17 308 L -10 309 L -11 318 L -31 322 L 5 320 L 4 324 L -34 325 L -38 322 Z','#aaa4bd',None)
    l('toe_marks',[(-32,320),(-30,322)],'#8d8295',.9)
    l('toe_marks_b',[(-26,318),(-24,321)],'#8d8295',.9)
    d('torso','M -14 47 Q -13 58 -22 63 Q -28 71 -25 93 L -22 139 L -22 176 Q -5 181 28 175 Q 32 162 32 143 L 33 99 Q 36 80 24 67 Q 12 60 13 48 Z','#eee7da')
    d('torso_side','M 15 54 Q 15 65 28 73 L 31 104 L 26 134 L 29 175 L 12 176 L 12 140 Q 15 118 12 103 Z','#b9b4cb',None)
    l('clavicle','M -13 71 Q -6 67 2 71','#afa498',1)
    l('pectoral','M -14 84 Q -8 90 0 86','#b9afa6',.9)
    l('abs','M -16 111 L -17 127 M -13 145 L -12 151','#b8afa9',.8)
    d('far_arm','M -23 74 Q -31 76 -30 94 L -28 125 L -23 137 L -21 126 L -22 100 Z','#d0c7b8',LINE,1.7)
    d('near_arm','M 29 75 Q 42 79 44 91 L 43 128 Q 43 138 34 146 L 8 166 Q 3 168 -2 163 L -8 157 L 14 136 L 23 122 L 24 96 Z','#ece9e1')
    d('near_arm_shadow','M 35 83 L 43 91 L 40 125 L 33 135 L 12 155 L 5 156 L 24 132 L 28 112 L 28 90 Z','#b2aec3',None)
    d('armband','M 23 88 L 44 86 L 45 99 L 23 101 Z','#7c7775',LINE,1.5)
    l('armband_slots',[(27,91),(27,97)],'#ada291',1.3)
    l('armband_slots_b',[(34,90),(34,97)],'#ada291',1.3)
    l('armband_tie',[(44,94),(54,101),(47,104)],'#3b3645',2.7)
    d('waistband','M -23 168 Q -4 174 29 168 L 28 181 Q 8 185 -21 181 Z','#6e6b66',LINE,1.7)
    l('pocket','M -10 174 L -8 181 M 12 176 L 25 178','#3e3b48',1)
    d('head',ellipse(0,0,54,55),'#f1e9da',LINE,3.1)
    d('head_shadow','M 31 -43 Q 56 -21 53 8 Q 49 42 19 53 Q -13 60 -39 35 Q 7 43 25 13 Q 40 -9 31 -43 Z','#bcb6d0',None)
    # Tiny warm patch and left-facing facial spacing retain dimensionality.
    d('head_warm','M -45 -21 Q -32 -49 3 -54 Q 24 -54 36 -41 Q -16 -45 -45 -21 Z','#f8ead0',None)
    l('curl','M -9 -53 C -1 -63 -4 -76 -15 -75 C -28 -73 -22 -62 -16 -63 C -11 -63 -9 -69 -13 -70',LINE,3.6)
    d('far_eye',ellipse(-47,-7,2.6,5.6),'#292432',None)
    d('near_eye',ellipse(-26,-6,5.3,8),'#292432',None)
    d('eye_glint',ellipse(-25,-8,1.2,1.8),'#f5efde',None)
    l('near_brow','M -34 -22 Q -25 -24 -16 -21',LINE,2.7)
    l('far_brow','M -49 -20 L -44 -20',LINE,1.7)
    l('smile','M -42 16 Q -35 23 -29 16',LINE,2.1)

HERO_PARTS=[
 ('cape', 'M 813 524 Q 769 524 721 560 L 678 620 Q 679 634 693 635 L 754 610 L 826 544 Z', 'M 799 533 Q 771 537 756 568 L 691 675 Q 681 690 699 690 L 760 634 L 810 552 Z','#b18b3a'),
 ('cape_shadow','M 807 534 L 766 552 L 698 625 L 729 615 L 816 546 Z','M 795 541 L 771 555 L 704 678 L 756 625 L 807 551 Z','#705221'),
 ('far_leg','M 708 621 Q 704 671 682 704 L 620 724 L 595 748 L 614 764 L 652 744 L 713 725 Q 733 688 742 650 Z','M 788 649 Q 785 691 817 727 L 844 755 L 806 812 L 783 822 L 796 843 L 825 832 Q 850 796 864 761 Q 838 708 824 663 Z','#efedf1'),
 ('far_leg_shadow','M 708 635 Q 710 676 691 709 L 636 729 L 618 744 L 637 744 L 713 726 Q 732 690 733 650 Z','M 791 665 Q 790 697 826 733 L 852 762 L 813 820 L 802 827 L 817 829 Q 847 792 860 761 Q 836 710 815 671 Z','#b5aecb'),
 ('far_boot','M 597 732 L 619 749 L 605 775 L 590 782 L 548 757 L 562 737 L 579 748 Z','M 784 807 L 807 822 L 799 839 L 814 850 L 806 867 L 770 844 L 764 817 Z','#e9e6ed'),
 ('far_boot_sole','M 550 751 L 590 775 L 599 774 L 591 784 L 545 758 Z','M 767 830 L 804 859 L 813 853 L 807 869 L 769 844 Z','#b3adbf'),
 ('near_leg','M 743 634 Q 749 672 717 716 L 695 744 Q 668 757 625 758 L 613 776 L 588 762 L 606 744 L 670 726 L 685 677 Q 689 639 711 622 Z','M 824 655 Q 859 692 884 745 Q 891 761 873 789 L 849 833 L 847 852 L 820 850 L 821 824 L 848 766 Q 817 737 800 712 Q 786 685 793 664 Z','#f1eff0'),
 ('near_leg_shadow','M 715 640 Q 700 672 699 701 L 682 737 L 628 750 L 618 759 L 693 748 L 720 714 Q 746 674 735 651 Z','M 800 667 Q 796 692 822 727 L 856 765 L 830 825 L 831 847 L 844 848 L 846 830 L 872 777 Q 885 758 875 743 L 841 690 Z','#b4afc9'),
 ('near_boot','M 609 744 L 629 759 L 617 779 L 604 789 L 575 767 L 588 749 Z','M 822 829 L 849 834 L 844 853 L 857 866 L 844 883 L 812 866 L 801 845 Z','#e8e5ec'),
 ('near_boot_sole','M 581 763 L 606 782 L 617 776 L 609 791 L 575 768 Z','M 809 853 L 846 875 L 855 866 L 846 885 L 812 868 Z','#a9a3ba'),
 ('torso','M 817 518 Q 839 522 850 538 Q 871 562 849 585 L 754 648 Q 730 653 710 627 Q 701 610 707 585 Q 723 553 776 535 Z','M 800 532 Q 824 532 843 543 Q 857 558 858 582 L 852 652 Q 825 670 784 656 Q 774 632 761 611 L 773 566 Z','#eeedf0'),
 ('back_shadow','M 811 532 Q 801 557 782 567 L 719 608 L 738 639 L 790 601 Q 839 578 839 550 Z','M 801 540 Q 788 564 792 589 L 814 650 L 789 655 Q 775 630 768 610 L 779 568 Z','#b7b2cf'),
 ('near_arm','M 843 536 Q 864 534 883 557 L 918 600 L 935 617 L 945 630 L 935 644 Q 923 640 912 627 L 875 608 Q 845 594 828 567 Z','M 840 544 Q 860 542 873 567 L 899 604 Q 913 616 935 624 L 943 636 L 935 645 Q 911 647 894 634 L 868 611 Q 847 602 837 578 Z','#f1eff0'),
 ('arm_shadow','M 837 552 Q 851 583 881 598 L 915 619 L 937 635 L 935 642 L 913 628 L 876 611 Q 847 598 830 571 Z','M 840 560 Q 850 585 878 611 L 903 634 L 932 640 L 936 646 Q 912 648 892 634 L 868 615 Q 845 603 838 580 Z','#b9b3ce'),
 ('cuff','M 925 613 L 944 625 L 939 637 L 927 629 Z','M 925 621 L 939 625 L 940 638 L 930 640 Z','#d4a543'),
 ('contact_hand','M 940 626 Q 946 627 951 632 L 955 637 L 951 641 L 947 638 L 944 644 L 938 641 L 938 634 Z','M 938 628 Q 947 627 952 632 L 955 637 L 952 643 L 948 641 L 947 647 L 941 645 L 938 639 Z','#d9bfa0'),
 ('belt','M 706 598 L 752 632 L 763 646 L 749 653 L 701 617 Z','M 781 649 Q 812 658 851 650 L 851 665 Q 814 672 781 662 Z','#d6aa49'),
 ('far_arm','M 740 554 Q 717 556 704 579 L 686 605 Q 681 614 692 621 L 710 608 L 726 585 L 753 572 Z','M 774 558 Q 753 581 746 608 Q 743 622 755 641 L 764 654 L 777 649 Q 769 630 764 615 L 784 582 Z','#ebe8ee'),
 ('far_hand','M 687 612 Q 681 620 688 629 L 701 636 L 709 630 L 710 622 L 701 613 Z','M 762 648 Q 755 654 758 664 L 767 678 L 777 682 L 782 672 L 774 661 L 774 649 Z','#c7aa8d'),
 ('neck','M 842 517 L 852 532 L 837 547 L 818 534 L 826 512 Z','M 817 516 L 840 515 L 843 541 Q 830 550 809 535 Z','#cfb590'),
 ('head','M 850 479 Q 873 476 886 493 L 881 504 L 883 516 L 876 521 L 874 535 L 863 537 L 851 530 Q 840 518 838 508 Q 832 489 850 479 Z','M 812 458 Q 832 451 847 466 L 847 480 L 854 490 L 849 497 L 850 507 L 843 518 L 832 522 L 819 515 Q 809 508 804 492 L 803 474 Z','#d9c2a0'),
 ('head_shadow','M 850 483 Q 840 495 848 509 L 857 525 L 870 534 L 862 537 L 850 530 L 839 512 Q 832 496 843 485 Z','M 811 463 Q 809 482 815 497 L 824 512 L 838 519 L 832 522 L 820 517 Q 804 506 803 487 L 804 474 Z','#9e856f'),
 ('hair','M 847 480 Q 860 474 872 480 L 884 490 L 877 495 L 873 488 L 864 488 L 852 504 L 845 508 L 837 500 Q 833 486 847 480 Z','M 808 458 Q 828 451 844 461 L 851 469 L 841 475 L 830 469 L 817 482 L 811 492 L 803 489 Q 800 471 808 458 Z','#d8cba9'),
]

def hero(broadcast=False):
    first,last=(89,112) if broadcast else (71,78)
    if broadcast:
        def tr(p):return (958+(p[0]-824)*.75,463+(p[1]-488)*.75)
    else:tr=None
    # Halo is a proper luminous native curve behind all anatomy.
    h0=ellipse(853,499,29,60,25)
    h1=ellipse(810,481,32,49,16)
    if broadcast:h0=h1
    h0=[tr(p) for p in h0] if tr else h0;h1=[tr(p) for p in h1] if tr else h1
    z=layer()
    for w,co,a,st in [(20,'#edbd4e',.03,1),(10,'#f4cb5b',.08,1),(4.2,'#f1d36f',.42,1),(1.8,'#fff4b3',1,2)]:
        o=curve('hero_luminous_halo',h0,co,z,width=w,closed=True,alpha=a,strength=st)
        for pt,p0,p1 in zip(o.data.splines[0].points,h0,h1):
            pt.co=(*xyz(p0,0),1);pt.keyframe_insert('co',frame=first)
            pt.co=(*xyz(p1,0),1);pt.keyframe_insert('co',frame=last)
        z+=.02
    for name,p0,p1,col in HERO_PARTS:
        no_ink=('shadow' in name or name in ['back_shadow','arm_shadow'])
        if broadcast:p0=p1
        animated('hero_'+name,p0,p1,col,None if no_ink else LINE,0 if no_ink else 2.2,first,last,tr)
    # Anatomical detail strokes are distinct from heavy silhouettes.
    def templ(p):return [tr(a) for a in p] if tr else p
    if broadcast:
        line('hero_eye',templ([(841,484),(846,485)]),LINE,1.6)
        line('hero_brow',templ([(838,479),(847,480)]),LINE,1.5)
        line('hero_mouth',templ([(842,507),(849,507)]),LINE,1.5)
        line('hero_hair_a',templ(path('M 813 462 Q 818 468 817 475')),'#9b947a',1)
        line('hero_hair_b',templ(path('M 825 458 Q 829 467 829 469')),'#9b947a',1)
    # Gold seam lengths have keyed geometry just like the body panels.
    stripes=[('M 808 535 L 735 591 L 742 604 L 821 552 Z','M 803 543 L 805 642 L 810 650 L 810 552 Z'),('M 720 650 L 707 705 L 697 720 L 700 712 L 714 646 Z','M 827 675 L 862 738 L 862 752 L 851 740 L 822 680 Z'),('M 606 740 L 620 748 L 615 754 L 602 746 Z','M 825 821 L 849 831 L 847 837 L 821 829 Z')]
    for i,(p0,p1) in enumerate(stripes):animated('hero_gold_seam',p1 if broadcast else p0,p1,'#c6a047',None,0,first,last,tr,n=20)
    details=[
      ('back_fold','M 792 545 Q 783 560 767 568','M 782 548 Q 777 570 783 593','#88819e',1),
      ('back_fold_b','M 755 570 Q 733 586 736 610','M 796 555 Q 807 582 806 610','#a7a2bb',1),
      ('tricep','M 857 563 Q 863 574 871 579','M 853 566 Q 860 580 866 588','#a6a0b4',1),
      ('elbow','M 900 607 L 909 611','M 886 617 L 895 620','#8e879e',.9),
      ('heel_a','M 550 748 L 589 774','M 773 831 L 798 852','#5b546d',1.4),
      ('heel_b','M 583 763 L 606 778','M 819 857 L 841 870','#5b546d',1.4),
      ('eye','M 875 504 L 879 505','M 841 484 L 846 485',LINE,1.4),
      ('brow','M 871 500 Q 877 498 880 501','M 838 479 Q 843 477 847 480',LINE,1.3),
      ('mouth','M 874 522 L 880 522','M 842 507 L 849 507',LINE,1.3),
      ('ear','M 847 507 Q 843 502 842 510 L 847 516','M 813 494 Q 807 486 807 495 L 812 502','#6e5a4f',1),
      ('hair_a','M 850 483 Q 846 492 850 497','M 813 462 Q 818 468 817 475','#999079',1),
      ('hair_b','M 858 479 Q 854 489 856 494','M 825 458 Q 829 467 829 469','#999079',1),
      ('fingers','M 947 635 L 950 639','M 947 636 L 950 640','#8e745e',.8),
    ]
    for name,p0,p1,c,w in details:keyed_line('hero_detail_'+name,p1 if broadcast else p0,p1,c,w,first,last,tr)

def broadcast_overlay():
    z=layer()+3
    for p in [[(70,134),(70,64),(140,64)],[(1780,64),(1850,64),(1850,134)],[(70,946),(70,1016),(140,1016)],[(1780,1016),(1850,1016),(1850,946)]]:
        line('viewfinder_corner',p,'#d3d7dd',3.7,z=z)
    draw('live_back',[(115,94),(252,94),(265,103),(265,149),(115,149)],'#302c43',None,z=z+.05,alpha=.68)
    draw('live_dot',ellipse(142,124,12,14),'#ef5147','#1c2132',2,z=z+.08)
    draw('live_dot_glint',ellipse(138,119,3,3),'#ffc8a4',None,z=z+.09)
    text_obj('LIVE','LIVE',169,139,41,'#f44840',z+.09,bold=True)
    draw('panora_disc',ellipse(1590,124,29,29),'#29384f','#dbe1e5',3,z=z+.08)
    draw('panora_teal',path('M 1562 126 L 1618 126 Q 1612 154 1590 153 Q 1567 151 1562 126 Z'),'#6ac0be',None,z=z+.09)
    draw('panora_star',ellipse(1600,113,5,5),'#e5e8ee',None,z=z+.10)
    text_obj('PANORA','PANORA',1635,136,34,'#e3e5eb',z+.09,bold=True)

def warm_roof_light():
    # The impact light rises across this short shot; a native shader gradient
    # controls the illumination over authored surfaces without external pixels.
    o=draw('rising_warm_impact_light',[(-10,-10),(1930,-10),(1930,1090),(-10,1090)],'#ebbc7e',None)
    m=bpy.data.materials.new('native_warm_impact_gradient');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*rgb('#ebbc7e'),1)
    tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');geo=n.new('ShaderNodeNewGeometry')
    sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(900,450,0);l.new(geo.outputs['Position'],sub.inputs[0])
    scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.00065,.0010,0);l.new(sub.outputs[0],scale.inputs[0])
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(scale.outputs[0],length.inputs[0])
    ramp=n.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=0;ramp.inputs['From Max'].default_value=1.25;ramp.inputs['To Min'].default_value=1;ramp.inputs['To Max'].default_value=0;ramp.clamp=True;l.new(length.outputs['Value'],ramp.inputs[0])
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(ramp.outputs[0],mul.inputs[0]);mul.inputs[1].default_value=.01;mul.inputs[1].keyframe_insert('default_value',frame=71);mul.inputs[1].default_value=.48;mul.inputs[1].keyframe_insert('default_value',frame=78)
    l.new(mul.outputs[0],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface']);o.data.materials.clear();o.data.materials.append(m)

def text_obj(name,text,x,y,size,color,z,bold=False):
    c=bpy.data.curves.new(name,'FONT');c.body=text;c.size=size;c.align_y='BOTTOM_BASELINE';c.space_character=1.12;c.extrude=0
    if bold:
        # Blender's bundled Bfont is a runtime-owned native font, no external binary.
        c.offset=.6
    obj=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(obj);obj.location=xyz((x,y),z);obj.data.materials.append(mat(color))

def configure(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=args.samples
    scene.cycles.use_denoising=not getattr(args,'no_denoise',False);scene.cycles.max_bounces=2;scene.cycles.transparent_max_bounces=16
    scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=False
    scene.render.fps=30;scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world=bpy.data.worlds.new('Slate_world');scene.world.color=(.03,.04,.05)
    camd=bpy.data.cameras.new('Native_screen_camera');cam=bpy.data.objects.new('Native_screen_camera',camd);scene.collection.objects.link(cam)
    cam.location=(0,0,2500);cam.rotation_euler=(0,0,0);camd.type='ORTHO';camd.ortho_scale=1920;camd.clip_end=6000;scene.camera=cam
    scene.render.use_compositing=True;scene.use_nodes=True
    nt=scene.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=1.5;g.size=6
    scene.view_layers[0].use_pass_object_index=True
    # Lens softness and dust motion softness are calculated by native compositor
    # passes from rendered geometry; this graph has no image input nodes.
    citymask=nt.nodes.new('CompositorNodeIDMask');citymask.index=1;citymask.use_antialiasing=True
    dustmask=nt.nodes.new('CompositorNodeIDMask');dustmask.index=2;dustmask.use_antialiasing=True
    nt.links.new(rl.outputs['IndexOB'],citymask.inputs[0]);nt.links.new(rl.outputs['IndexOB'],dustmask.inputs[0])
    cb=nt.nodes.new('CompositorNodeBlur');cb.filter_type='GAUSS';cb.size_x=max(2,round(6*args.width/1920));cb.size_y=cb.size_x
    db=nt.nodes.new('CompositorNodeBlur');db.name='NativeDustSoftness';db.filter_type='GAUSS';db.size_x=max(1,round(3*args.width/1920));db.size_y=db.size_x
    nt.links.new(rl.outputs['Image'],cb.inputs[0]);nt.links.new(rl.outputs['Image'],db.inputs[0])
    mix=nt.nodes.new('CompositorNodeMixRGB');nt.links.new(citymask.outputs[0],mix.inputs[0]);nt.links.new(rl.outputs['Image'],mix.inputs[1]);nt.links.new(cb.outputs[0],mix.inputs[2])
    mix2=nt.nodes.new('CompositorNodeMixRGB');nt.links.new(dustmask.outputs[0],mix2.inputs[0]);nt.links.new(mix.outputs[0],mix2.inputs[1]);nt.links.new(db.outputs[0],mix2.inputs[2])
    out=nt.nodes.new('CompositorNodeComposite');nt.links.new(mix2.outputs[0],g.inputs['Image']);nt.links.new(g.outputs['Image'],out.inputs['Image'])
    return scene

def build(args,broadcast):
    global MATS,BATCH,Z
    MATS={};BATCH={};Z=0
    scene=configure(args)
    if not broadcast:
        # The source's fast expanding cloud has predominantly horizontal motion
        # smear. Blur only the rendered cloud pass, keeping character ink sharp.
        dustsoft=scene.node_tree.nodes.get('NativeDustSoftness')
        dustsoft.size_x=max(3,round(24*args.width/1920));dustsoft.size_y=max(1,round(4*args.width/1920))
    city();screen_roof(broadcast)
    if not broadcast:warm_roof_light()
    damage(broadcast);shock_ring(broadcast);debris(broadcast)
    hero(broadcast);protagonist(broadcast)
    # Pressure glints establish the precise fist-to-body contact point.
    cx,cy=(1068,586) if broadcast else (948,637)
    for dx,dy in [(-7,-10),(4,-13),(-6,10),(5,11)]:line('contact_glint',[(cx+dx,cy+dy),(cx+dx*1.6,cy+dy*1.8)],'#efd6a8',1.2,alpha=.6)
    if broadcast:broadcast_overlay()
    flush_batches()
    for obj in scene.objects:
        if obj.name.startswith(('dust_','inner_pressure')):obj.pass_index=2
        elif obj.location.z < -3 or (obj.type=='MESH' and obj.data.vertices and max(v.co.z for v in obj.data.vertices)<-3):obj.pass_index=1
        painted=obj.name.startswith(('rooftop_surface','roof_left','roof_right','sodium_reflection','slate_brush','foreground_facade')) or (obj.type=='MESH' and obj.data.vertices and min(v.co.z for v in obj.data.vertices)>=0)
        if painted and getattr(obj.data,'materials',None):
            for mi in range(len(obj.data.materials)):obj.data.materials[mi]=painted_material(obj.data.materials[mi])
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    scene.frame_start=89 if broadcast else 71;scene.frame_end=112 if broadcast else 78
    return scene

def parse_frames(s):
    if ':' in s:
        a,b=map(int,s.split(':'));return list(range(a,b+1))
    return sorted(set(map(int,s.split(','))))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=parse_frames(args.frames)
    if any(not(71<=f<=78 or 89<=f<=112) for f in frames):raise ValueError('This route only implements source frames71..78 and89..112')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for broadcast in [False,True]:
        fs=[f for f in frames if (f>=89)==broadcast]
        if not fs:continue
        t0=time.monotonic();scene=build(args,broadcast);build_s=time.monotonic()-t0
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':f,'output':scene.render.filepath,'render_seconds':time.monotonic()-t,'build_seconds':build_s,'view':'broadcast' if broadcast else 'impact_wide','native_objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native and not args.no_save_native:
            scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/('OPEN006_BROADCAST_NATIVE.blend' if broadcast else 'OPEN004_ROOFTOP_NATIVE.blend')))
    backend='native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud'
    (args.out/'ROOFTOP_EXECUTION.json').write_text(json.dumps({'schema':'gravity-opening-rooftop/1','backend':backend,'engine':'CYCLES','size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'fps':30,'frames':receipts,'quality_status':'DIAGNOSTIC_PENDING_VISUAL_QA'},indent=2))
    print('ROOFTOP_COMPLETE '+json.dumps({'frames':frames,'outputs':str(args.out)}))

if __name__=='__main__':main()
