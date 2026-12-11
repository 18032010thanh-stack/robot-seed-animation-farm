"""Independent, hand-authored 2.5D reconstruction of reference.mp4 frame 975.

The scene contains only native Blender geometry and emission materials. It does
not load image or movie textures. Contours and coordinates were drawn by eye from
the permitted source. This is an orthographic, camera-specific illustration, not
a claim of a freely orbitable reconstruction. Source frames are zero based;
Blender's scene frame equals source frame + 1.

blender -b --python build_scene.py -- --frame 975 --output still.png \
    --blend scene.blend --resolution 1920x1080 --samples 8
"""
import argparse
import math
import os
import random
import sys
import bpy
from mathutils import Vector

W, H = 1920, 1080
RNG = random.Random(152975)
MATERIALS = {}
TRANSFORM = None
TINT = None
DEFAULT_PARENT = None
OUTLINE = '#252638'


def args():
    p = argparse.ArgumentParser()
    p.add_argument('--frame', type=int, default=975)
    p.add_argument('--output', default='stage_975.png')
    p.add_argument('--blend', default='')
    p.add_argument('--resolution', default='1920x1080')
    p.add_argument('--samples', type=int, default=8)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not 936 <= a.frame <= 1008:p.error('This independently authored shot supports source frames 936 through 1008 only.')
    return a


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i+2], 16) / 255 for i in (0,2,4))
    return tuple(c[:3])


def mix(a, b, q):
    a,b=rgb(a),rgb(b)
    return tuple(a[i]*(1-q)+b[i]*q for i in range(3))


def material(c):
    c=rgb(c)
    if TINT:
        c=mix(c,TINT[0],TINT[1])
    key=tuple(round(v,4) for v in c)
    if key in MATERIALS: return MATERIALS[key]
    m=bpy.data.materials.new('ink_'+'_'.join(str(round(v*255)) for v in c))
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    ns=m.node_tree.nodes;ns.clear()
    o=ns.new('ShaderNodeOutputMaterial'); e=ns.new('ShaderNodeEmission')
    e.inputs['Color'].default_value=(*(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c),1)
    e.inputs['Strength'].default_value=1
    m.node_tree.links.new(e.outputs['Emission'],o.inputs['Surface'])
    MATERIALS[key]=m
    return m


def point(p,z):
    x,y=p[:2]
    if TRANSFORM: x,y=TRANSFORM(x,y)
    return (x,H-y,z)


def parent_to(obj, parent=None):
    par=parent or DEFAULT_PARENT
    if par:
        obj.parent=par
        obj.matrix_parent_inverse=par.matrix_world.inverted()
    return obj


def smooth_points(pts, closed=True, subdivisions=7):
    if len(pts)<3:return pts
    out=[]; n=len(pts)
    for i in range(n if closed else n-1):
        p0=pts[(i-1)%n] if closed or i else pts[0]
        p1=pts[i];p2=pts[(i+1)%n]
        p3=pts[(i+2)%n] if closed or i+2<n else pts[-1]
        for j in range(subdivisions):
            t=j/subdivisions;t2=t*t;t3=t2*t
            out.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0,1)))
    if not closed:out.append(pts[-1])
    return out


def line(name,pts,c=OUTLINE,z=50,width=2,closed=False,smooth=False,parent=None):
    if smooth:pts=smooth_points(pts,closed)
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D'
    cu.resolution_u=1;cu.bevel_depth=width/2;cu.bevel_resolution=2
    s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts):q.co=(*point(p,0),1)
    s.use_cyclic_u=closed
    ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob)
    ob.location.z=z;ob.scale.z=.001
    cu.materials.append(material(c));return parent_to(ob,parent)


def poly(name,pts,c,z=10,stroke=None,sw=2,smooth=False,parent=None):
    if smooth:pts=smooth_points(pts,True)
    me=bpy.data.meshes.new(name);me.from_pydata([point(p,z) for p in pts],[],[list(range(len(pts)))]);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    me.materials.append(material(c));parent_to(ob,parent)
    if stroke:line(name+'_ink',pts,stroke,z+.025,sw,True,parent=parent)
    return ob


def ellipse(name,x,y,rx,ry,c,z=10,stroke=None,sw=2,parent=None):
    return poly(name,[(x+rx*math.cos(i*math.tau/48),y+ry*math.sin(i*math.tau/48)) for i in range(48)],c,z,stroke,sw,parent=parent)


def rect(name,x,y,w,h,c,z=10,stroke=None,sw=2,parent=None):
    return poly(name,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,z,stroke,sw,parent=parent)


def text_obj(name,txt,x,y,size,c,z=10,spacing=1.0):
    cu=bpy.data.curves.new(name,'FONT');cu.body=txt;cu.size=size;cu.space_character=spacing
    cu.align_x='LEFT';cu.align_y='TOP_BASELINE';cu.extrude=0
    ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob)
    xx,yy=TRANSFORM(x,y) if TRANSFORM else (x,y)
    ob.location=(xx,H-yy,z);cu.materials.append(material(c))
    if TRANSFORM:ob.scale.y=-.67
    return parent_to(ob)


def empty(name,x=0,y=H,parent=None):
    ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob)
    ob.location=(x,H-y,0)
    bpy.context.view_layer.update()
    return parent_to(ob,parent)


def batch_specks(name,specs,c,z):
    verts=[];faces=[]
    for x,y,rx,ry in specs:
        a=len(verts)
        verts.extend([point((x-rx,y),z),point((x,y-ry),z),point((x+rx,y),z),point((x,y+ry),z)])
        faces.append((a,a+1,a+2,a+3))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(material(c))
    return parent_to(ob)


def srgb_linear(c):
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb(c))


def gradient(name,x,y,w,h,top,bottom,z):
    ob=rect(name,x,y,w,h,top,z)
    m=bpy.data.materials.new(name+'_continuous_wash');m.use_nodes=True
    ns=m.node_tree.nodes;ns.clear();out=ns.new('ShaderNodeOutputMaterial');em=ns.new('ShaderNodeEmission')
    geo=ns.new('ShaderNodeNewGeometry');sep=ns.new('ShaderNodeSeparateXYZ');mapn=ns.new('ShaderNodeMapRange');ramp=ns.new('ShaderNodeValToRGB')
    mapn.inputs['From Min'].default_value=H-y-h;mapn.inputs['From Max'].default_value=H-y
    ramp.color_ramp.elements[0].color=(*srgb_linear(bottom),1);ramp.color_ramp.elements[1].color=(*srgb_linear(top),1)
    m.node_tree.links.new(geo.outputs['Position'],sep.inputs[0]);m.node_tree.links.new(sep.outputs['Y'],mapn.inputs['Value'])
    m.node_tree.links.new(mapn.outputs['Result'],ramp.inputs['Fac']);m.node_tree.links.new(ramp.outputs['Color'],em.inputs['Color']);m.node_tree.links.new(em.outputs[0],out.inputs[0])
    ob.data.materials.clear();ob.data.materials.append(m)
    return ob


def paper_variation(c,dark,light,scale):
    m=material(c);ns=m.node_tree.nodes
    em=next(n for n in ns if n.type=='EMISSION')
    geo=ns.new('ShaderNodeNewGeometry');noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.7
    ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*srgb_linear(dark),1);ramp.color_ramp.elements[1].color=(*srgb_linear(light),1)
    m.node_tree.links.new(geo.outputs['Position'],noise.inputs['Vector']);m.node_tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);m.node_tree.links.new(ramp.outputs['Color'],em.inputs['Color'])


def haze_patch(name,x,y,w,h,c,opacity,z):
    nx,ny=20,10;verts=[];faces=[];alphas=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny;verts.append(point((x+w*u,y+h*v),z))
            alphas.append(opacity*math.sin(math.pi*u)**.65*math.sin(math.pi*v)**.65)
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i;faces.append((k,k+1,k+nx+2,k+nx+1))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    attr=me.color_attributes.new(name='atmosphere',type='FLOAT_COLOR',domain='POINT')
    color=srgb_linear(c)
    for a,v in zip(attr.data,alphas):a.color=(*color,v)
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    m=bpy.data.materials.new(name+'_haze');m.use_nodes=True
    ns=m.node_tree.nodes;ns.clear();out=ns.new('ShaderNodeOutputMaterial');em=ns.new('ShaderNodeEmission');tr=ns.new('ShaderNodeBsdfTransparent');mixn=ns.new('ShaderNodeMixShader');attrn=ns.new('ShaderNodeAttribute');attrn.attribute_name='atmosphere'
    m.node_tree.links.new(attrn.outputs['Color'],em.inputs['Color']);m.node_tree.links.new(attrn.outputs['Alpha'],mixn.inputs[0]);m.node_tree.links.new(tr.outputs[0],mixn.inputs[1]);m.node_tree.links.new(em.outputs[0],mixn.inputs[2]);m.node_tree.links.new(mixn.outputs[0],out.inputs[0]);me.materials.append(m)


def sky():
    gradient('sky_wash',0,0,W,570,'#909eb7','#d0d2cf',-50)
    clouds=[([(0,33),(320,45),(540,18),(749,0),(1117,0),(1090,17),(1000,36),(956,57),(1085,64),(1120,86),(1300,87),(1518,53),(1690,39),(1818,21),(1868,0)],'#9ca7bd'),
    ([(1081,33),(1167,19),(1271,15),(1385,42),(1450,29),(1598,37),(1516,55),(1472,67),(1553,72),(1447,93),(1205,104),(1124,91),(1173,77),(1192,58)],'#959eb6'),
    ([(1728,17),(1806,6),(1890,0),(1892,23),(1820,33),(1756,31)],'#969fb6'),
    ([(702,197),(822,175),(961,197),(1035,209),(1084,222),(1124,233),(1102,257),(1047,260),(1010,285),(955,292),(921,283),(856,282),(792,260),(825,244),(750,225)],'#b1b9c7'),
    ([(47,153),(171,165),(280,156),(389,171),(449,181),(597,183),(568,198),(464,204),(366,192),(208,188),(80,174)],'#bbc3cd'),
    ([(430,260),(493,251),(570,268),(621,270),(590,282),(528,282),(489,275)],'#b5bfcc')]
    for p,c in clouds:
        avg=sum(v[1] for v in p)/len(p)
        skycol=mix('#909eb7','#d0d2cf',max(0,min(1,avg/570)))
        poly('cloud_shape',p,mix(c,skycol,.38),-48,smooth=True)
    for k in range(3):
        x=RNG.uniform(20,1800); y=RNG.uniform(38,226)
        poly('high_cloud_streak',[(x,y),(x+65,y-5),(x+110,y),(x+91,y+4),(x+17,y+5)],mix('#b8c1cf','#aeb9ca',RNG.random()),-47,smooth=True)
    # Hazy distant vegetation and athletic stands.
    poly('far_tree_band',[(350,389),(372,352),(416,332),(465,330),(512,350),(545,342),(588,371),(667,359),(747,388),(812,366),(903,371),(1018,386),(1110,386),(1123,521),(352,527)],'#a7bb94',-37,smooth=True)
    poly('bleacher_concrete',[(0,133),(49,157),(64,174),(101,173),(103,192),(132,191),(135,211),(165,211),(168,230),(201,229),(202,249),(235,248),(236,268),(266,268),(268,289),(302,289),(306,307),(342,307),(342,383),(0,340)],'#b29a89',-35)
    poly('bleacher_seating',[(0,143),(44,171),(44,182),(82,197),(83,210),(118,225),(119,238),(153,252),(154,265),(188,280),(190,291),(225,307),(227,319),(263,334),(266,344),(310,362),(0,285)],'#818ca9',-34)
    for i in range(6):
        line('seat_bench',[(0,169+i*22),(218,315+i*8)],'#b9bbc4',-33,2)


def trees():
    # Fine distant trunks, then broad crowns with individual cell clusters.
    for x,y,sc in [(704,356,.8),(749,355,.78),(800,354,.76),(951,358,1.0),(1012,355,1.1)]:
        poly('tree_trunk',[(x-5*sc,518),(x-7*sc,449),(x-28*sc,407),(x-51*sc,382),(x-45*sc,377),(x-11*sc,407),(x+1*sc,435),(x+21*sc,398),(x+46*sc,378),(x+52*sc,383),(x+28*sc,414),(x+9*sc,452),(x+9*sc,521)],'#9a9186',-28,smooth=True)
        crown=[(x+75*sc*math.cos(i*math.tau/20),y+58*sc*math.sin(i*math.tau/20)+RNG.uniform(-8,7)*sc) for i in range(20)]
        poly('tree_crown',crown,'#91ac79',-27,stroke='#92a27b',sw=1,smooth=True)
        for k in range(25):
            a=RNG.random()*math.tau;r=RNG.random()**.55
            xx=x+math.cos(a)*64*sc*r;yy=y+math.sin(a)*47*sc*r
            ellipse('leaf_cell',xx,yy,RNG.uniform(9,21)*sc,RNG.uniform(7,15)*sc,RNG.choice(['#a6bc88','#9bb47d','#adc48c','#94ad79']),-26+RNG.random()*.05)
        specs=[(x+RNG.uniform(-62,62)*sc,y+RNG.uniform(-42,42)*sc,RNG.uniform(1,3)*sc,RNG.uniform(1,2)*sc) for _ in range(105)]
        batch_specks('leaf_highlights',specs,'#bbca9b',-25)
    for x,y,s in [(1037,488,20),(977,473,17),(727,479,18),(798,475,13)]:
        ellipse('distant_sapling',x,y,s,s*1.1,'#b5c3a7',-24)
        line('sapling_stem',[(x,y+12),(x+1,520)],'#adb3a1',-23,2)


def flags(z=-19):
    for i,(x,y,bottom,scale) in enumerate([(42,20,252,1.0),(217,114,312,.72),(337,178,366,.58),(424,225,397,.48),(489,262,434,.37),(540,288,465,.30),(580,315,486,.23),(614,337,494,.19)]):
        line('banner_pole',[(x,y),(x-1,bottom)],'#626979',z,3*scale)
        ellipse('pole_cap',x,y,3.6*scale,3.6*scale,'#555d6e',z+.02)
        pts=[(x-43*scale,y-9*scale),(x-2*scale,y+8*scale),(x-1*scale,bottom-2),(x-38*scale,bottom-13)]
        col='#d9d0bd' if i!=3 else '#627c4b'
        poly('banner_cloth',pts,col,z+.04,'#888888',1.8*scale)
        line('banner_top_band',[(x-41*scale,y+26*scale),(x-2*scale,y+39*scale)],'#a6a4a7',z+.07,2*scale)
        line('banner_lower_band',[(x-40*scale,y+99*scale),(x-2*scale,y+111*scale)],'#7a86a5',z+.07,3*scale)
        if i in [0,1,2,4]:
            px=x-25*scale;py=y+50*scale
            ellipse('banner_runner_head',px-3*scale,py,3.6*scale,4*scale,'#6276a6',z+.1)
            line('banner_runner_body',[(px-4*scale,py+5*scale),(px+2*scale,py+19*scale),(px+12*scale,py+23*scale),(px+13*scale,py+35*scale)],'#6276a6',z+.1,4*scale)
            line('banner_runner_leg',[(px+2*scale,py+18*scale),(px-8*scale,py+26*scale),(px-4*scale,py+37*scale)],'#6276a6',z+.1,3*scale)
            line('banner_runner_arm',[(px-2*scale,py+11*scale),(px-9*scale,py+16*scale),(px-12*scale,py+12*scale)],'#6276a6',z+.1,3*scale)
        elif i==3:
            for j in range(4):line('green_banner_mark',[(x-24*scale,y+(36+j*22)*scale),(x-10*scale,y+(40+j*22)*scale)],'#c9d3b2',z+.1,3*scale)


def school(z=-18):
    # Side plane and main brick body; all points are source-screen coordinates.
    poly('school_west_wall',[(1097,256),(1124,210),(1143,213),(1144,518),(1099,518)],'#aa827a',z,'#c5b8a8',2)
    poly('school_main_wall',[(1133,212),(1927,211),(1927,517),(1133,518)],'#a87570',z+.1)
    # Sloping west roof and slate main roof.
    poly('school_roof',[(1111,202),(1218,151),(1548,151),(1670,126),(1746,111),(1928,197),(1928,216),(1115,217),(1095,261),(1088,254)],'#aaa99b',z+.2,'#c3c0b2',3)
    poly('school_main_roof_lit',[(1120,199),(1223,153),(1568,153),(1540,199)],'#a5a89f',z+.25)
    for x in [1175,1449,1837]:
        rect('chimney',x,118,28,60,'#ad8777',z+.35,'#d0c0af',2)
        rect('chimney_cap',x-3,113,34,6,'#dacebd',z+.4)
    # Cupola behind the pediment.
    poly('cupola_base',[(1608,137),(1640,121),(1641,74),(1705,74),(1705,121),(1735,141)],'#cdc2b0',z+.5,'#b7b2a6',2)
    for x in [1646,1668,1689]:rect('cupola_dark_opening',x,75,13,39,'#8d8582',z+.6)
    for x in [1640,1663,1684,1703]:rect('cupola_pier',x,71,5,48,'#d4c8b6',z+.7)
    poly('cupola_dome',[(1630,76),(1637,52),(1653,36),(1670,31),(1686,33),(1700,46),(1708,63),(1711,77)],'#96b3a4',z+.8,'#a7afa4',2,smooth=True)
    for xx in [1648,1660,1672,1685,1697]:
        line('copper_rib',[(1670+(xx-1670)*.26,34),(xx,53),(xx+(xx-1670)*.25,73)],'#879e96',z+.85,1.2,smooth=True)
    for yy,ww in [(43,21),(54,32),(66,38)]:line('copper_ring',[(1670-ww,yy),(1670,yy-3),(1670+ww,yy)],'#8ea49c',z+.85,1.2,smooth=True)
    line('cupola_spike',[(1671,31),(1671,-4)],'#a1a6a9',z+.9,1.5)
    line('cupola_eave',[(1629,77),(1670,68),(1711,77)],'#c8c4b4',z+1,5,smooth=True)
    # Front pediment.
    poly('academy_pediment',[(1531,201),(1744,109),(1950,204)],'#ac7c6b',z+1.1,'#e0d4c2',5)
    line('pediment_shadow_edge',[(1533,205),(1744,117),(1934,205)],'#c3a393',z+1.15,2)
    ellipse('pediment_roundel',1739,168,22,24,'#d8d3c4',z+1.3,'#e4dccd',3)
    ellipse('roundel_inner',1739,168,17,19,'#c9c7bf',z+1.4,'#d8d5ca',1.5)
    # Dormer windows.
    for x in [1254,1403]:
        poly('dormer',[(x,158),(x+21,145),(x+44,158),(x+38,161),(x+37,192),(x+5,192),(x+3,160)],'#d9cebb',z+1.4,'#bbb8ae',2)
        rect('dormer_glazing',x+10,163,22,25,'#727c86',z+1.5)
        line('dormer_frame',[(x+8,162),(x+34,162),(x+34,189),(x+8,189),(x+8,162)],'#ece5d4',z+1.6,3)
    # Cornices and horizontal courses.
    for y,h in [(208,8),(309,7),(411,7),(494,7)]:rect('school_string_course',1132,y,804,h,'#d8cbbb',z+1.8)
    line('cornice_lower_shadow',[(1131,221),(1929,221)],'#bd9a88',z+1.9,2)
    for x in range(1138,1920,19):rect('cornice_dentil',x,215,7,5,'#e7dcc7',z+2)
    for x,w in [(1125,22),(1527,25)]:
        rect('school_pilaster',x,226,w,270,'#dbcfba',z+2)
        rect('pilaster_shadow',x+w-5,229,5,264,'#b6a18f',z+2.1)
        rect('pilaster_capital',x-4,218,w+8,10,'#e6daca',z+2.2)
        rect('pilaster_base',x-3,486,w+7,15,'#dfd4c0',z+2.2)
    # Tall multi-pane Georgian windows. Lower front windows partly occluded by the scoreboard.
    def window(x,y,w,h,dark=False):
        rect('window_recess',x-3,y-3,w+6,h+6,'#beafa5',z+2.2)
        rect('window_stone_frame',x,y,w,h,'#d8d1bf',z+2.3)
        rect('window_glass',x+4,y+4,w-8,h-8,'#677d94' if not dark else '#64717c',z+2.4)
        rect('window_blue_reflection',x+6,y+6,(w-10)*.48,h*.44,'#849eb4',z+2.45)
        poly('window_cloud_reflection',[(x+8,y+8),(x+w-7,y+6),(x+w-8,y+h*.36),(x+8,y+h*.43)],'#90a8b8',z+2.46)
        line('window_central_mullion',[(x+w/2,y+3),(x+w/2,y+h-3)],'#c5cbcb',z+2.5,2)
        for yy in [.30,.53,.76]:line('window_crossbar',[(x+3,y+h*yy),(x+w-3,y+h*yy)],'#b4c1c6',z+2.5,1.5)
        line('window_right_shadow',[(x+w-4,y+4),(x+w-4,y+h-3)],'#979d9d',z+2.5,1.4)
        rect('window_sill',x-3,y+h,w+6,4,'#e3d9c9',z+2.55)
    for x in [1185,1261,1338,1416,1490]:
        window(x,233,35,55)
        window(x-2,322,37,64)
        window(x-3,424,38,58,dark=x in [1338,1416])
    for x in [1584,1649,1791,1854]:window(x,240,27,42)
    for x in [1574,1641,1710,1779,1846,1890]:window(x,427,34,58)
    for yy in [276,374,462]:
        poly('west_window',[(1106,yy),(1118,yy-12),(1118,yy+40),(1106,yy+47)],'#8594a1',z+2.3,'#d0c8b7',3)
        line('west_window_mullion',[(1112,yy-5),(1112,yy+44)],'#babfbd',z+2.5,1.5)
    rect('foundation_cream',1103,499,818,20,'#d3c6b0',z+2.7)
    rect('school_door_surround',1711,423,56,79,'#c3c4b5',z+2.8)
    rect('school_doors',1719,431,40,69,'#668d92',z+2.9)
    line('school_door_split',[(1739,432),(1739,499)],'#bdc9bb',z+3,2)
    rect('small_teal_plaque',1722,291,26,18,'#6d8f87',z+3,'#c4c2af',3)
    poly('front_steps',[(1693,502),(1781,502),(1792,520),(1684,520)],'#cec6b6',z+3)
    for yy in [508,514,520]:line('step_edge',[(1688,yy),(1785,yy)],'#b8b4a9',z+3.1,1)
    # Light mottling is made of geometry, never an image.
    specs=[]
    for _ in range(450):
        x=RNG.uniform(1147,1916);y=RNG.uniform(223,492)
        if not(306<y<319 or 406<y<421):specs.append((x,y,RNG.uniform(.4,1.9),RNG.uniform(.2,.8)))
    batch_specks('brick_paper_grain',specs,'#a3736e',z+.15)


def scoreboard(z=-8):
    for x in [1614,1851]:rect('scoreboard_support',x,411,8,116,'#9f9f8f',z)
    rect('scoreboard_frame',1597,308,280,117,'#b39d69',z+.1,'#d7c89b',3)
    rect('scoreboard_inner',1605,317,263,99,'#e2c27e',z+.2,'#9e8c64',2)
    for x in range(1607,1867,16):line('score_grid_vertical',[(x,319),(x,414)],'#baa16f',z+.3,1)
    for y in range(323,416,15):line('score_grid_horizontal',[(1607,y),(1866,y)],'#b69b66',z+.3,1)
    for label,y in [('SPRINTER',333),('THROWER',349),('TALL ONE',365),('GIANT',381)]:
        text_obj('score_label',label,1680,y,14,'#837157',z+.4,1.25)
        text_obj('score_marker','X',1650,y,13,'#8f7c5c',z+.4)
        text_obj('score_value','T',1810,y,13,'#8a7658',z+.4)
    line('scoreboard_top_shine',[(1593,310),(1879,310)],'#e2d5b8',z+.5,3)


def train(z=-10):
    # Freight cars converge toward the track's vanishing region.
    poly('railway_ballast',[(0,508),(804,515),(827,528),(0,552)],'#7c777c',z-.1)
    poly('train_long_dark_mass',[(0,229),(804,474),(804,523),(0,479)],'#52586b',z)
    # Cars in order, with genuine repeated corrugated panel geometry.
    bounds=[(0,248),(247,441),(440,564),(563,652),(651,710),(709,752),(751,782),(781,808)]
    def top(x):return 230+.304*x
    def bot(x):return 476+.056*x
    for k,(x1,x2) in enumerate(bounds):
        t1,t2=top(x1),top(x2);b1,b2=bot(x1),bot(x2)
        poly('freight_car_body',[(x1,t1),(x2,t2),(x2,b2),(x1,b1)],'#61685f' if k<2 else '#555e5e',z+.1,'#3e4354',4 if k<2 else 2)
        poly('freight_car_top_rail',[(x1,t1),(x2,t2),(x2,t2+9),(x1,t1+10)],'#676b66',z+.2,'#40485c',2)
        poly('freight_car_bottom_rail',[(x1,b1-17),(x2,b2-11),(x2,b2+2),(x1,b1+2)],'#444b61',z+.3,'#393e54',3)
        n=max(2,round((x2-x1)/31))
        for j in range(n+1):
            x=x1+(x2-x1)*j/n
            y1=top(x)+10;y2=bot(x)-16
            line('freight_vertical_rib',[(x,y1),(x,y2)],'#3e4356',z+.5,max(2,6-k*.65))
            line('freight_vertical_rib_lit',[(x+4,y1+2),(x+4,y2-2)],'#777b70',z+.6,max(.8,2-k*.2))
            if j<n:
                for yy in [.22,.49,.74]:
                    cy=y1+(y2-y1)*yy
                    line('freight_panel_seam',[(x+7,cy),(min(x2,x+(x2-x1)/n-5),cy+4)],'#5a625e',z+.6,.9)
        doorx=x1+(x2-x1)*.58
        y1=top(doorx)+14;y2=bot(doorx)-16
        line('freight_door_edge',[(doorx,y1),(doorx,y2)],'#363e54',z+.7,3)
        rect('freight_door_lock',doorx-7,y1+(y2-y1)*.64,16*(1-k*.08),27*(1-k*.08),'#343d54',z+.8)
        # Wheel assemblies below the wagon floor.
        for u in [.18,.79]:
            x=x1+(x2-x1)*u;ww=max(4,18*(1-k*.11));y=bot(x)+22*(1-k*.1)
            ellipse('wagon_wheel',x,y,ww,ww*1.35,'#363d53',z+.2,'#444b5d',2)
            ellipse('wagon_hub',x,y,ww*.37,ww*.56,'#52596a',z+.3)
            line('wagon_spring',[(x-ww*1.1,y-ww*.6),(x+ww*1.2,y-ww*.6)],'#42485b',z+.5,4)
        line('wagon_underframe',[(x1+7,b1+5),(x2-4,b2+5)],'#323c53',z+.9,max(2,7-k*.7))
    # Large insignia board on the third wagon.
    poly('train_white_badge',[(476,377),(525,392),(524,477),(476,462)],'#d6d9da',z+2,'#404b5d',3)
    poly('train_crest_outline',[(499,388),(512,405),(512,451),(499,471),(486,450),(486,405)],'#e0e2e1',z+2.1,'#344156',3)
    line('train_crest_M',[(491,416),(492,400),(499,410),(506,403),(506,421)],'#3a4657',z+2.2,3)
    line('train_crest_K',[(492,421),(492,442),(501,434),(507,448)],'#b87057',z+2.3,3)
    line('train_crest_N',[(503,423),(502,442),(508,432)],'#ba7259',z+2.3,2)
    ellipse('train_crest_O',499,455,4,7,'#dfe1df',z+2.3,'#465365',2)
    # Side rivets and rust spots.
    for k in range(70):
        x=RNG.uniform(2,440);y=RNG.uniform(top(x)+15,bot(x)-20)
        ellipse('wagon_rust',x,y,RNG.uniform(.7,2),RNG.uniform(1,4),RNG.choice(['#6b6657','#706354','#65705f']),z+.65)
    for x in [0,160,295,385,465,538,590,637]:
        y=bot(x)+11
        rect('wagon_red_reflector',x,y,5,12,'#8f5e54',z+1)
    line('near_track_rail',[(0,546),(800,521)],'#3a3e53',z+1,5)
    line('far_track_rail',[(0,536),(800,519)],'#8b8e8b',z+1.1,2)


LEFT_POOL=[(0,696),(119,674),(256,656),(401,641),(493,632),(586,637),(656,644),(650,667),(674,685),(704,702),(705,718),(675,742),(650,771),(635,823),(600,883),(548,936),(469,994),(408,1049),(365,1080),(0,1080)]
RIGHT_POOL=[(1002,583),(1071,581),(1136,593),(1224,600),(1309,601),(1400,615),(1513,607),(1633,611),(1718,605),(1866,611),(1873,637),(1815,663),(1772,683),(1778,706),(1810,740),(1833,783),(1833,809),(1795,829),(1690,839),(1581,831),(1479,819),(1413,782),(1361,746),(1309,719),(1262,696),(1204,662),(1144,638),(1098,625),(1070,611),(1017,605)]
MID_POOL=[(405,614),(464,594),(575,585),(652,582),(698,590),(769,587),(812,589),(840,595),(832,608),(763,618),(652,620),(570,613),(474,615)]
FAR_POOL=[(873,546),(931,539),(973,545),(1012,561),(1007,580),(974,589),(936,588),(922,573),(895,570)]


def floor_and_reflections():
    global TRANSFORM,TINT
    # Underlying reflected sky, visible only through the geometric water masks.
    rect('track_underpainting',0,515,W,565,'#a2433b',-40)
    gradient('water_sky_reflection',0,540,W,540,'#b9c5cd','#9daabd',-5.9)
    TRANSFORM=lambda x,y:(x,590+(530-y)*.99)
    TINT=('#a9b6ce',.17)
    flags(-5.85)
    train(-5.7)
    TRANSFORM=lambda x,y:(x+(520-y)*.20,565+(520-y)*.82)
    TINT=('#acb8cb',.30)
    school(-4.1)
    scoreboard(-.5)
    TRANSFORM=None;TINT=None
    # Mask the reflections with one native filled curve with four water holes.
    cu=bpy.data.curves.new('track_with_water_cutouts','CURVE');cu.dimensions='2D';cu.resolution_u=1;cu.fill_mode='BOTH'
    loops=[[(0,552),(820,523),(1100,522),(1920,553),(1920,1080),(0,1080)]]+[list(reversed(smooth_points(p,True,5))) for p in [LEFT_POOL,RIGHT_POOL,MID_POOL,FAR_POOL]]
    for pts in loops:
        s=cu.splines.new('POLY');s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts):q.co=(*point(p,0),1)
        s.use_cyclic_u=True
    ob=bpy.data.objects.new('track_with_water_cutouts',cu);bpy.context.collection.objects.link(ob);ob.location.z=4;cu.materials.append(material('#9e433b'))
    # Broad red track wash patches stop at puddle boundaries.
    for p,c in [([(0,616),(163,581),(400,574),(451,586),(247,617),(44,637)],'#aa4c40'), ([(412,1080),(665,827),(722,740),(899,733),(1125,800),(1281,1080)],'#a4463c'), ([(970,620),(1124,647),(1182,693),(1101,707),(978,680)],'#a74a3e'), ([(1189,944),(1320,923),(1490,1060),(1458,1080),(1213,1080)],'#9b403a')]:poly('track_wash',p,c,4.2,smooth=True)
    for p in [LEFT_POOL,RIGHT_POOL,MID_POOL,FAR_POOL]:line('water_edge',p,'#b8b9bd',4.7,2.4,True,True)
    # Red island dividing the large right-side reflection pool.
    poly('red_island_in_water',[(1357,673),(1393,668),(1457,674),(1529,677),(1596,687),(1640,702),(1674,717),(1646,725),(1587,731),(1534,729),(1488,715),(1451,707),(1404,698),(1374,685)],'#9a403c',4.8,'#b9b6bc',2,smooth=True)
    # Puddles outside the four major pools.
    for p,c in [([(0,579),(146,568),(208,570),(165,583),(74,591),(0,601)],'#5e6580'), ([(244,568),(349,556),(451,550),(435,559),(348,568),(267,575)],'#5e677a'), ([(1005,555),(1103,547),(1204,557),(1248,568),(1154,573),(1059,567)],'#9daeb9'), ([(1221,565),(1380,566),(1538,578),(1587,590),(1449,588),(1330,578)],'#aab7c2'), ([(1678,590),(1782,589),(1884,600),(1919,603),(1919,610),(1826,604)],'#b3bfca'), ([(851,594),(914,592),(948,598),(941,604),(895,604)],'#99b3ad'), ([(935,608),(964,604),(985,610),(977,615),(934,616)],'#a7c1b2')]:poly('secondary_puddle',p,c,5,stroke='#b8b8b8',sw=1,smooth=True)
    # Subtle synthetic granular track texture, generated independently.
    for c in ['#963e38','#ad4c40','#8e3b36','#a8483c']:
        specks=[]
        for _ in range(2100):
            x=RNG.random()*1920;y=RNG.uniform(620,1080)
            # Skip all major pools conservatively by a point-in-polygon test.
            if any(inside(x,y,p) for p in [LEFT_POOL,RIGHT_POOL,MID_POOL]):continue
            sc=(y-480)/600
            specks.append((x,y,RNG.uniform(.4,2.3)*sc,RNG.uniform(.3,.9)*sc))
        batch_specks('track_fine_grain',specks,c,5.2)
    # Shallow reflections/ripples on the left pool.
    for x,y,rx,ry in [(67,734,200,38),(27,836,106,30),(844,616,267,22),(921,590,147,12)]:
        pts=[(x+rx*math.cos(i*math.tau/80),y+ry*math.sin(i*math.tau/80)) for i in range(80)]
        line('puddle_ripple',pts,'#c4c7c6',6,2.2,True)
    # Perspective track markings. Width grows towards the camera.
    for pts in [[(926,522),(933,522),(364,1080),(274,1080)],[(960,522),(965,522),(1920,953),(1920,988)],[(898,524),(902,524),(0,739),(0,729)],[(867,527),(871,527),(0,638),(0,630)],[(1010,525),(1014,525),(1920,682),(1920,690)],[(1030,526),(1033,526),(1920,591),(1920,596)]]:
        poly('cream_lane_line',pts,'#eee4d5',7)
    for p in [[(0,650),(327,644),(676,623)],[(1090,576),(1463,593),(1919,621)],[(0,592),(187,589),(389,579)],[(787,545),(1041,545),(1287,553)]]:
        line('cross_track_mark',p,'#e7dfd1',7.1,2)


def inside(x,y,pts):
    b=False;j=len(pts)-1
    for i in range(len(pts)):
        xi,yi=pts[i];xj,yj=pts[j]
        if ((yi>y)!=(yj>y)) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:b=not b
        j=i
    return b


def field_equipment():
    poly('grass_verge',[(1094,523),(1920,525),(1920,588),(1126,538)],'#83a645',9)
    poly('grass_sunlit_strip',[(1147,524),(1920,527),(1920,546),(1213,534)],'#96b55b',9.1)
    line('grass_track_boundary',[(1110,535),(1437,549),(1920,585)],'#d8d4b4',9.2,3)
    line('field_black_border',[(1129,541),(1520,563),(1920,590)],'#526477',9.25,2)
    for x,y in [(1137,474),(1554,512),(1369,514),(1858,517)]:
        rect('track_notice',x-9,y,18,10 if x>1200 else 23,'#45698e',10,'#546582',1)
        line('track_notice_post',[(x,y+7),(x,548 if x>1800 else 531)],'#687a82',10.1,2)
    # Equipment crate with three colored faces.
    rect('equipment_crate',1264,509,69,25,'#343e58',10)
    for x,c in [(1267,'#b34a53'),(1284,'#4d9d9b'),(1301,'#4e8687')]:rect('crate_colored_panel',x,518,12,13,c,10.1)
    for x in [1281,1299,1315]:rect('crate_handle',x,496,6,14,'#484655',10)
    # Hurdles, each with a thin frame, dark navy crossbar and white markings.
    for x,y,w,h in [(1567,468,63,69),(1612,465,69,75),(1668,461,73,82),(1738,458,75,87),(1814,453,69,95)]:
        line('hurdle_left',[(x,y),(x,y+h),(x+22,y+h+1)],'#4c6082',10.3,3)
        line('hurdle_right',[(x+w,y-3),(x+w,y+h+2),(x+w+24,y+h+3)],'#4e6182',10.3,3)
        line('hurdle_bar',[(x-4,y),(x+w+4,y-4)],'#344b79',10.5,7)
        for j in [.12,.6]:
            line('hurdle_bar_white',[(x+w*j,y-4*j),(x+w*(j+.18),y-4*(j+.18))],'#d1d3cd',10.6,4)
    for x in [1576,1877]:
        line('field_lamp_post',[(x,434),(x,531)],'#707d7c',10.8,2)
        ellipse('field_lamp',x,430,5,6,'#e0e7dc',10.9)


def footprint(x,y,s,angle=0,wet=False):
    ca=math.cos(angle);sa=math.sin(angle)
    stretch=1.75 if angle>=.15 else 1
    squeeze=.60 if angle>=.15 else 1
    def p(pts):return [(x+s*(a*stretch*ca-b*squeeze*sa),y+s*(a*stretch*sa+b*squeeze*ca)) for a,b in pts]
    sole=[(-28,-9),(-19,-16),(0,-17),(20,-14),(30,-9),(27,-2),(23,5),(27,15),(17,18),(-19,18),(-25,13),(-21,3),(-27,-3)]
    poly('footprint_tread',p(sole),'#9c3f42',12,'#61354e',1.8,smooth=True)
    line('footprint_tread_inner',p([(-24,-5),(-13,-9),(1,-10),(17,-8),(24,-4)]),'#623650',12.1,1.5,smooth=True)
    for a,b in [((-19,-15),(-16,-8)),((-5,-17),(-4,-10)),((10,-16),(10,-9)),((24,-12),(20,-6)),((-22,6),(-18,14)),((23,6),(17,15))]:line('sole_groove',p([a,b]),'#65354f',12.2,1.2)
    if wet:
        poly('footprint_water',p([(-25,-4),(-12,-7),(10,-6),(24,-3),(21,2),(19,7),(23,11),(10,13),(-13,12),(-20,8),(-19,2)]),'#d0dce7',12.3,'#3d3c56',2,smooth=True)
        poly('footprint_sky_glint',p([(-21,-3),(-12,-5),(11,-5),(22,-2),(16,2),(-16,2)]),'#fff0c5',12.4,smooth=True)
        line('footprint_white_glint',p([(-15,7),(-1,9),(16,8)]),'#f2f4ef',12.5,2.3,smooth=True)


def footprints():
    for x,y,s,a,wet in [(932,548,.16,.3,True),(944,560,.19,.2,False),(976,570,.22,.15,False),(982,581,.29,.08,True),(1013,592,.33,.1,False),(1022,608,.38,0,False),(1048,622,.43,.1,False),(1044,639,.48,-.07,True),(1085,664,.61,0,True),(1125,653,.65,.1,True),(1174,682,.8,.18,True),(1109,701,.79,0,True),(1200,727,.96,.18,True),(1126,758,1.02,0,True),(1305,798,1.25,.30,False),(1248,856,1.55,.03,False),(1561,969,2.25,.36,False),(1420,1090,2.6,.09,False)]:footprint(x,y,s,a,wet)
    for x,y,r in [(1061,728,7),(1065,757,6),(1193,729,6),(1200,726,5)]:ellipse('trail_droplet',x,y,r,r*1.15,'#e4eef1',12.7,'#3c3d59',2)


def coach():
    global DEFAULT_PARENT
    root=empty('Coach_motion',629,588);DEFAULT_PARENT=root
    poly('coach_cast_shadow',[(595,568),(615,567),(647,577),(672,582),(660,590),(616,593),(569,609),(477,612),(540,591)],'#55586c',24,smooth=True)
    farleg=empty('Coach_far_leg_stride',614,405,parent=root)
    nearleg=empty('Coach_near_leg_stride',650,403,parent=root)
    DEFAULT_PARENT=farleg
    # Shoes and legs are elongated, tapered contours.
    poly('coach_far_leg',[(601,393),(633,401),(625,447),(613,513),(609,572),(593,575),(591,568),(596,501),(595,431)],'#2d436b',25,OUTLINE,2.7)
    poly('coach_far_leg_shadow',[(602,408),(617,410),(610,479),(605,550),(596,568),(596,502)],'#233656',25.1)
    line('coach_far_leg_stripe',[(631,418),(619,483),(610,570),(595,571)],'#e3ddcb',25.2,3)
    poly('coach_far_shoe',[(594,568),(609,568),(609,575),(590,576),(590,573)],'#d5cfbf',25.3,OUTLINE,1.5)
    DEFAULT_PARENT=nearleg
    poly('coach_near_leg',[(634,397),(672,395),(670,444),(672,497),(674,582),(658,585),(649,523),(644,471),(635,432)],'#2a416d',25.5,OUTLINE,2.7)
    poly('coach_near_leg_shadow',[(635,407),(646,417),(657,508),(661,579),(654,582),(645,514)],'#213457',25.6)
    line('coach_near_leg_stripe',[(670,406),(670,477),(672,560),(674,584)],'#e5ddc8',25.7,3)
    poly('coach_near_shoe',[(656,580),(674,580),(677,588),(653,589),(653,584)],'#d7d3c5',25.8,OUTLINE,1.5)
    DEFAULT_PARENT=root
    # Neck, ears and face.
    poly('coach_neck',[(626,271),(645,272),(644,293),(658,300),(621,309),(611,300),(627,290)],'#e5d4bf',26,OUTLINE,2)
    poly('coach_neck_shadow',[(628,274),(644,277),(639,290),(628,290)],'#b9a58f',26.1)
    ellipse('coach_left_ear',615,259,4,9,'#dac6b1',26.2,OUTLINE,1.5)
    ellipse('coach_right_ear',656,258,4,8,'#e5d2bc',26.2,OUTLINE,1.5)
    poly('coach_face',[(619,237),(631,230),(646,234),(654,243),(656,260),(651,273),(639,282),(626,279),(617,268),(616,252)],'#efe2cb',26.3,OUTLINE,2.2,smooth=True)
    poly('coach_hair',[(615,254),(615,239),(622,230),(634,228),(645,231),(652,236),(657,247),(654,253),(649,242),(631,241),(619,245),(619,261)],'#756451',26.4,OUTLINE,2,smooth=True)
    line('coach_hair_glint',[(619,240),(628,233),(643,234),(650,241)],'#c3af8b',26.5,2,smooth=True)
    line('coach_left_brow',[(622,253),(627,251),(632,252)],'#6d6155',26.6,1.3,smooth=True)
    line('coach_right_brow',[(642,252),(647,251),(651,253)],'#6b5c50',26.6,1.3,smooth=True)
    line('coach_left_eye',[(623,258),(627,256),(631,258)],'#3d3e43',26.7,1.4,smooth=True)
    line('coach_right_eye',[(641,258),(646,256),(650,258)],'#3d3e43',26.7,1.4,smooth=True)
    ellipse('coach_left_pupil',628,258,1.4,2,'#383940',26.8)
    ellipse('coach_right_pupil',646,258,1.4,2,'#383940',26.8)
    line('coach_nose',[(637,258),(635,264),(638,265)],'#b29e89',26.7,1,smooth=True)
    poly('coach_smile',[(631,270),(641,270),(638,274),(635,274)],'#6b554d',26.8,smooth=True)
    # Cream athletic shirt under open track jacket.
    poly('coach_under_shirt',[(625,293),(642,295),(661,301),(679,309),(671,346),(660,405),(595,403),(597,345),(585,309),(609,301)],'#e4dfc8',27,OUTLINE,2.5)
    poly('coach_jacket_left',[(586,306),(603,304),(620,327),(624,344),(620,402),(595,405),(596,373),(583,347),(568,352),(557,352)],'#345384',27.2,OUTLINE,2.5)
    poly('coach_jacket_left_shadow',[(586,311),(597,312),(586,341),(594,374),(592,400),(603,405),(594,405),(591,376),(574,354)],'#233d69',27.3)
    poly('coach_jacket_right',[(659,303),(680,309),(686,329),(688,351),(701,358),(704,367),(698,378),(676,385),(674,404),(639,404),(641,374),(644,343)],'#315082',27.2,OUTLINE,2.6)
    poly('coach_jacket_side_shade',[(659,311),(672,317),(676,352),(679,369),(669,381),(665,402),(674,402),(679,383),(697,377),(704,368),(696,357),(686,353),(681,315)],'#243d68',27.3)
    line('coach_shoulder_stripe',[(660,303),(680,310),(691,354),(700,362),(700,370),(679,381)],'#e4e0cb',27.4,3,smooth=True)
    line('coach_zipper_left',[(621,329),(621,403)],'#202e4e',27.6,1.7)
    line('coach_zipper_right',[(646,340),(640,404)],'#202e4e',27.6,1.5)
    poly('coach_jacket_inner_left',[(622,344),(631,349),(628,375),(628,403),(621,403)],'#335281',27.65)
    poly('coach_jacket_inner_right',[(646,343),(638,358),(637,376),(638,403),(641,403)],'#315082',27.65)
    rect('coach_waist_blue',628,376,10,28,'#2b436e',27.66)
    # Bent arms and expressive hands carrying a paper cup.
    poly('coach_left_arm',[(583,309),(590,315),(584,334),(572,348),(594,346),(614,336),(622,346),(618,355),(584,368),(562,374),(551,367),(550,359),(559,345)],'#3d5d90',28,OUTLINE,2.4,smooth=True)
    poly('coach_left_arm_shade',[(552,361),(561,364),(577,360),(612,345),(618,351),(585,365),(566,372),(557,372)],'#294679',28.1,smooth=True)
    line('coach_left_cuff',[(612,337),(618,354)],'#1b2d51',28.2,3)
    poly('coach_cup_hand',[(614,337),(622,336),(628,342),(628,349),(620,351),(615,348)],'#e8dbc4',28.3,OUTLINE,1.5)
    poly('coach_paper_cup',[(621,327),(640,328),(638,352),(624,351)],'#eee7d3',28.5,OUTLINE,1.8)
    poly('coach_cup_blue_band',[(623,337),(639,338),(638,347),(624,346)],'#7896af',28.6)
    line('coach_cup_rim',[(622,328),(640,329)],'#f5f1df',28.7,2)
    poly('coach_right_forearm',[(693,358),(703,362),(703,371),(692,382),(656,395),(645,390),(646,382),(671,370)],'#3b5b8a',28,OUTLINE,2.4,smooth=True)
    poly('coach_right_hand',[(642,382),(650,385),(651,393),(642,398),(633,395),(628,389),(633,384)],'#dfcfb7',28.4,OUTLINE,1.5,smooth=True)
    for x in [633,636,639]:line('coach_finger',[(x,387),(x+3,393)],'#ac9b87',28.5,.7)
    # Embroidered small shield.
    poly('coach_badge',[(658,321),(664,324),(663,331),(658,335),(653,331),(653,325)],'#d7d5be',28.7,'#233d66',1)
    line('coach_badge_center',[(658,324),(658,332)],'#a97d57',28.8,2)
    line('coach_badge_cross',[(654,328),(662,328)],'#6d90a5',28.8,1.5)
    DEFAULT_PARENT=None
    # Approach through perspective; keyed from observations at three source frames.
    for f,sc,dx,dy in [(936,.49,164,-42),(957,.70,97,-31),(975,1,0,0),(993,1.83,-260,57),(1008,2.1,-470,100)]:
        root.location=(629+dx,H-(588+dy),0);root.scale=(sc,sc,1)
        root.keyframe_insert('location',frame=f+1);root.keyframe_insert('scale',frame=f+1)
    for f,far,near in [(936,1,.84),(945,.85,1),(957,1.085,.803),(966,1.02,.94),(975,1,1),(984,.90,1),(993,.797,1),(1002,.92,.89),(1008,1,.86)]:
        farleg.scale.y=far;nearleg.scale.y=near
        farleg.keyframe_insert('scale',frame=f+1);nearleg.keyframe_insert('scale',frame=f+1)
    return root


def hero():
    global DEFAULT_PARENT
    root=empty('Hero_walk',866,613);DEFAULT_PARENT=root
    poly('hero_ground_shadow',[(813,596),(846,592),(891,595),(910,603),(891,614),(850,620),(806,617),(777,612)],'#68616b',38,smooth=True)
    ellipse('hero_left_contact_shadow',834,609,25,5,'#4a4e5d',38.1)
    ellipse('hero_right_contact_shadow',887,608,24,5,'#4a4e5d',38.1)
    # Occluded legs remain actual independently animated contour groups.
    left=empty('Hero_left_leg',839,479,parent=root)
    right=empty('Hero_right_leg',882,478,parent=root)
    DEFAULT_PARENT=left
    poly('hero_left_pants',[(821,468),(857,473),(855,501),(850,527),(852,563),(849,574),(832,578),(818,569),(818,537)],'#2d426b',40,OUTLINE,3,smooth=True)
    poly('left_pants_shadow',[(820,484),(830,486),(831,537),(834,572),(823,571),(819,555)],'#233655',40.1,smooth=True)
    line('left_knee_fold',[(823,525),(836,532),(847,528)],'#1d3154',40.2,1.6,smooth=True)
    line('left_pants_crease',[(837,493),(833,515),(839,524)],'#3e537b',40.2,1.3,smooth=True)
    poly('hero_left_sock',[(825,565),(848,565),(850,582),(839,589),(825,582)],'#d9d8e7',40.3,OUTLINE,2,smooth=True)
    poly('left_sock_shade',[(826,570),(832,572),(833,583),(825,580)],'#a3a2b9',40.4)
    poly('hero_left_weight_shoe',[(819,573),(826,570),(828,581),(844,582),(851,573),(859,582),(857,599),(850,610),(830,614),(815,606),(812,594),(813,581)],'#555762',41,OUTLINE,3,smooth=True)
    poly('left_weight_dark_band',[(815,585),(825,589),(839,591),(855,585),(856,597),(844,604),(825,605),(815,600)],'#303743',41.1,smooth=True)
    poly('left_weight_front_light',[(819,600),(827,606),(846,607),(851,603),(850,609),(832,613),(820,608)],'#7e7d81',41.2,smooth=True)
    line('left_weight_top_shine',[(816,579),(824,583),(829,585),(843,586),(852,579)],'#85858f',41.2,2,smooth=True)
    for x,y,w in [(820,590,5),(830,593,4),(842,591,5)]:rect('left_weight_metal_tab',x,y,w,6,'#9fa1ac',41.3)
    line('left_weight_tab_inset',[(823,591),(823,595),(826,595)],'#525969',41.4,1)
    DEFAULT_PARENT=right
    poly('hero_right_pants',[(857,474),(901,471),(900,501),(899,532),(901,563),(895,578),(878,578),(869,568),(868,534),(864,510)],'#2d426b',40,OUTLINE,3,smooth=True)
    poly('right_pants_shadow',[(887,478),(901,476),(898,528),(899,561),(893,574),(883,575),(886,537)],'#233654',40.1,smooth=True)
    line('right_knee_fold',[(872,519),(883,524),(896,521)],'#1c3052',40.2,1.6,smooth=True)
    line('right_pants_fold_light',[(870,534),(881,536),(891,532)],'#435882',40.25,1.3,smooth=True)
    poly('hero_right_sock',[(875,565),(897,565),(898,580),(887,589),(875,582)],'#dddce9',40.3,OUTLINE,2,smooth=True)
    poly('right_sock_shade',[(891,570),(897,568),(896,581),(888,585)],'#aaacc1',40.4)
    poly('hero_right_weight_shoe',[(871,572),(878,576),(879,583),(891,584),(898,574),(906,581),(908,595),(901,608),(885,611),(871,604),(866,592),(867,580)],'#555761',41,OUTLINE,3,smooth=True)
    poly('right_weight_dark_band',[(868,585),(879,591),(894,590),(905,585),(905,597),(894,603),(881,602),(870,597)],'#303642',41.1,smooth=True)
    poly('right_weight_sole_light',[(872,601),(883,607),(900,604),(898,609),(885,612),(875,607)],'#858184',41.2,smooth=True)
    line('right_weight_top_shine',[(870,579),(876,585),(886,587),(897,582),(901,578)],'#9c9aa6',41.2,2,smooth=True)
    for x,y,w in [(875,590,4),(885,593,5),(896,590,4)]:rect('right_weight_metal_tab',x,y,w,5,'#a9a9b1',41.3)
    DEFAULT_PARENT=root
    # Torso neckline and exposed shoulder anatomy.
    poly('hero_neck_shoulders',[(845,323),(888,323),(889,336),(915,343),(930,354),(913,388),(810,384),(795,357),(811,344),(842,338)],'#f3effc',42,OUTLINE,3,smooth=True)
    poly('hero_neck_shadow',[(844,329),(862,336),(881,331),(889,330),(888,339),(867,344),(845,339)],'#d6cbe7',42.1,smooth=True)
    line('hero_collar_left',[(838,353),(849,356),(861,361)],'#aaa3b9',42.2,1.7,smooth=True)
    line('hero_collar_right',[(873,361),(885,357),(895,356)],'#aaa3b9',42.2,1.7,smooth=True)
    # Arms use separate transform pivots for a modest forward walk.
    leftarm=empty('Hero_left_arm',807,353,parent=root);DEFAULT_PARENT=leftarm
    poly('hero_left_arm_skin',[(810,344),(798,347),(790,357),(786,378),(785,397),(779,420),(778,435),(772,451),(778,463),(793,463),(802,449),(802,430),(808,407),(813,382),(820,357)],'#f1edfa',43,OUTLINE,3,smooth=True)
    poly('hero_left_arm_shadow',[(798,350),(794,375),(793,401),(786,424),(784,447),(792,454),(801,445),(800,426),(807,403),(812,380),(815,358)],'#ddd6ee',43.1,smooth=True)
    poly('hero_left_arm_highlight',[(796,360),(792,379),(792,397),(787,421),(788,433),(792,427),(796,404),(799,387)],'#faf7ff',43.2,smooth=True)
    line('hero_left_deltoid',[(796,365),(802,373),(798,386)],'#b6afc4',43.3,1.3,smooth=True)
    line('hero_left_forearm_line',[(788,409),(784,429),(785,440)],'#aba4bb',43.3,1.3,smooth=True)
    poly('hero_left_fist',[(782,466),(795,465),(799,476),(797,489),(793,496),(784,496),(777,491),(777,482)],'#eee9f6',44,OUTLINE,2.7,smooth=True)
    poly('left_fist_shadow',[(789,479),(798,478),(796,491),(790,495),(785,491)],'#c7c0d8',44.1,smooth=True)
    line('left_finger_fold',[(778,481),(785,484),(785,490)],'#a8a1ba',44.2,1,smooth=True)
    poly('hero_left_wrist_weight',[(774,444),(784,448),(800,447),(806,450),(805,466),(801,473),(784,473),(769,468),(767,460),(768,449)],'#424754',45,OUTLINE,3,smooth=True)
    poly('left_wrist_weight_top',[(771,446),(782,449),(799,448),(804,451),(801,457),(784,457),(770,452)],'#777886',45.1,smooth=True)
    poly('left_wrist_weight_lower',[(770,458),(782,463),(802,460),(802,467),(787,471),(772,466)],'#282e3c',45.2,smooth=True)
    rect('left_cuff_metal_tab',775,454,6,7,'#9b9dab',45.3)
    line('left_cuff_metal_edge',[(778,455),(778,460),(781,460)],'#444a5c',45.4,1)
    rect('left_cuff_far_metal_tab',792,455,6,6,'#8b8e9d',45.3)
    DEFAULT_PARENT=root
    rightarm=empty('Hero_right_arm',924,355,parent=root);DEFAULT_PARENT=rightarm
    poly('hero_right_arm_skin',[(919,345),(934,349),(943,359),(948,379),(951,396),(955,415),(953,436),(943,450),(928,443),(929,425),(930,411),(921,391),(916,371)],'#f4effb',43,OUTLINE,3,smooth=True)
    poly('right_arm_shadow',[(936,359),(944,380),(945,398),(949,419),(945,436),(936,441),(931,435),(934,417),(931,402),(923,384),(922,367)],'#d5cee8',43.1,smooth=True)
    poly('right_arm_white',[(933,361),(941,379),(942,394),(939,401),(934,387),(928,369)],'#fbf8ff',43.2,smooth=True)
    line('right_deltoid',[(925,366),(932,377),(938,379)],'#b4adc3',43.3,1.3,smooth=True)
    line('right_forearm_line',[(942,402),(946,419),(942,430)],'#b3acc1',43.3,1.3,smooth=True)
    poly('hero_right_fist',[(928,453),(943,454),(944,466),(938,478),(929,480),(920,475),(920,469)],'#f1edf8',44,OUTLINE,2.7,smooth=True)
    poly('right_fist_shadow',[(937,457),(944,459),(941,469),(936,478),(928,478),(930,473)],'#c8c4d8',44.1,smooth=True)
    line('right_fingers',[(922,468),(929,470),(927,476)],'#9d99b0',44.2,1,smooth=True)
    poly('hero_right_wrist_weight',[(926,432),(937,431),(949,435),(955,442),(953,453),(946,462),(933,461),(920,453),(920,442)],'#414650',45,OUTLINE,3,smooth=True)
    poly('right_cuff_top_shine',[(925,434),(936,433),(946,437),(953,443),(949,448),(937,442),(923,443)],'#7c7c88',45.1,smooth=True)
    poly('right_cuff_dark_band',[(923,446),(935,446),(950,452),(946,460),(934,460),(922,452)],'#292f3c',45.2,smooth=True)
    poly('right_cuff_metal',[(927,444),(932,446),(930,452),(925,450)],'#9fa2af',45.3)
    DEFAULT_PARENT=root
    # Tank top overlaps arms cleanly, with deep golden cel shadows.
    poly('hero_yellow_tank',[(817,344),(824,344),(824,352),(832,363),(849,373),(865,378),(882,374),(898,364),(907,350),(910,344),(917,347),(914,373),(905,412),(902,446),(903,466),(894,475),(875,480),(844,477),(825,472),(821,464),(824,437),(825,408),(820,380)],'#e3aa32',46,OUTLINE,3,smooth=True)
    poly('tank_deep_upper_shadow',[(824,351),(835,365),(854,375),(869,378),(890,370),(905,354),(897,380),(886,395),(872,406),(858,404),(844,390),(834,372)],'#b98425',46.1,smooth=True)
    poly('tank_left_shadow',[(819,350),(825,359),(827,382),(835,409),(832,440),(831,457),(846,466),(870,468),(894,463),(901,452),(902,465),(893,474),(876,477),(848,475),(827,469),(823,462),(825,432),(826,405)],'#d69625',46.2,smooth=True)
    poly('tank_front_light',[(839,393),(854,409),(874,417),(896,401),(891,430),(894,451),(885,460),(856,463),(837,455),(839,431)],'#e7ae37',46.3,smooth=True)
    line('tank_fold_waist',[(840,457),(858,461),(878,459),(889,453)],'#cf942a',46.4,1.5,smooth=True)
    line('tank_left_fold',[(826,388),(832,404),(834,418)],'#bd8626',46.4,1.3,smooth=True)
    # Round head is a smooth authored contour with asymmetric cheeks.
    poly('hero_head',[(866,210),(886,214),(905,224),(919,243),(926,262),(926,281),(919,302),(906,317),(886,329),(866,333),(846,329),(828,320),(814,305),(807,286),(806,266),(811,245),(822,228),(841,215)],'#f5f1fc',48,OUTLINE,3.5,smooth=True)
    poly('hero_head_lower_shadow',[(809,283),(818,299),(834,311),(853,317),(874,317),(896,310),(914,296),(926,273),(925,289),(918,306),(901,323),(882,331),(860,332),(840,326),(824,316),(813,301)],'#d6cbe8',48.1,smooth=True)
    # Tiny curled hair tuft.
    line('hero_hair_tuft',[(862,211),(861,205),(865,199),(872,197),(880,201),(884,207),(879,212),(873,209),(873,204),(868,206),(869,216),(875,227)],OUTLINE,48.3,3.5,smooth=True)
    # Forehead perspiration and drooping brows.
    poly('hero_sweat_left',[(839,227),(836,234),(837,239),(841,239),(842,235)],'#e7effc',48.4,'#56556f',1.4,smooth=True)
    poly('hero_sweat_right1',[(905,238),(902,243),(902,248),(905,251),(908,248),(908,244)],'#d4e3f6',48.4,'#56556f',1.4,smooth=True)
    poly('hero_sweat_right2',[(914,237),(910,244),(910,249),(914,251),(918,247)],'#d5e7fa',48.4,'#56556f',1.4,smooth=True)
    poly('hero_sweat_cheek',[(917,275),(914,281),(915,285),(919,286),(921,283)],'#dce5f7',48.4,'#56556f',1.2,smooth=True)
    line('hero_left_brow',[(836,249),(846,247),(858,248)],OUTLINE,49,3,smooth=True)
    line('hero_right_brow',[(879,248),(889,247),(901,250)],OUTLINE,49,3,smooth=True)
    # Half-lidded, tired eyes.
    poly('hero_left_eye',[(839,260),(856,260),(852,268),(847,271),(843,267)],'#191b2b',49.1,smooth=True)
    line('hero_left_lid',[(838,260),(856,260)],'#292739',49.2,2)
    poly('hero_right_eye',[(882,261),(899,261),(894,269),(889,270),(885,266)],'#191b2b',49.1,smooth=True)
    line('hero_right_lid',[(881,261),(900,261)],'#292739',49.2,2)
    ellipse('hero_left_blush',837,281,10,5.2,'#efa7c5',49.3)
    ellipse('hero_right_blush',900,282,10,5.2,'#efa7c5',49.3)
    ellipse('hero_open_mouth',868,288,8,8.8,'#422133',49.4,'#292333',2)
    ellipse('hero_mouth_tongue',868,291,4.6,3.1,'#df8baa',49.5)
    ellipse('hero_mouth_inner_glint',865,284,1.4,1,'#f3c5d4',49.6)
    # Source-observed expression states are native keyed contour overlays.
    grit=empty('Hero_expression_clenched_teeth',866,270,parent=root);grit['pose_switch']=True;DEFAULT_PARENT=grit
    ellipse('grit_mouth_skin_patch',868,288,12,12,'#f5f1fc',49.7)
    poly('grit_teeth',[(856,283),(868,282),(880,283),(880,291),(867,292),(856,291)],'#f1f0ed',49.8,OUTLINE,1.8,smooth=True)
    line('grit_teeth_middle',[(857,287),(879,287)],'#686576',49.9,1)
    for x in [862,868,874]:line('grit_tooth_divider',[(x,283),(x,291)],'#686576',49.9,.9)
    ellipse('grit_left_brow_patch',847,248,16,5,'#f5f1fc',49.7)
    ellipse('grit_right_brow_patch',890,248,15,5,'#f5f1fc',49.7)
    line('grit_left_brow',[(836,245),(848,247),(858,250)],OUTLINE,49.9,3,smooth=True)
    line('grit_right_brow',[(879,250),(890,247),(901,245)],OUTLINE,49.9,3,smooth=True)
    for f,v in [(936,1),(965,1),(966,0),(1008,0)]:
        grit.scale=(v,v,1);grit.keyframe_insert('scale',frame=f+1)
    closed=empty('Hero_expression_closed_eyes',866,270,parent=root);closed['pose_switch']=True;DEFAULT_PARENT=closed
    for x in [847,891]:ellipse('closed_eye_skin_patch',x,263,12,9,'#f5f1fc',49.7)
    line('hero_closed_left_eye',[(837,260),(843,264),(850,264),(856,261)],OUTLINE,49.9,2.4,smooth=True)
    line('hero_closed_right_eye',[(881,261),(887,265),(894,265),(900,261)],OUTLINE,49.9,2.4,smooth=True)
    for f,v in [(936,0),(980,0),(981,1),(1008,1)]:
        closed.scale=(v,v,1);closed.keyframe_insert('scale',frame=f+1)
    DEFAULT_PARENT=None
    # Walking deformation is skeletal in screen space. Feet have planted phases.
    for f,sc,dx,dy in [(936,.79,0,-17),(957,.85,1,-15),(975,1,0,0),(993,1.18,-6,24),(1008,1.28,-8,38)]:
        root.location=(866+dx,H-(613+dy),0);root.scale=(sc,sc,1)
        root.keyframe_insert('location',frame=f+1);root.keyframe_insert('scale',frame=f+1)
    for part,phase,amp in [(left,0,6),(right,math.pi,6),(leftarm,math.pi,5),(rightarm,0,5)]:
        baseloc=part.location.copy()
        for f in range(936,1010,3):
            p=(f-975)*math.tau/24+phase
            # At frame 975 the authored observed contour is unchanged.
            lift=max(0,math.sin(p))*amp-max(0,math.sin(phase))*amp
            part.location=baseloc+Vector((math.sin(p)*1.8, lift,0))
            part.rotation_euler.z=math.sin(p)*(.025 if part in [left,right] else .045)
            part.keyframe_insert('location',frame=f+1);part.keyframe_insert('rotation_euler',frame=f+1)
    # Add the exact target pose to avoid interpolation offsets at the reference frame.
    for part in [left,right,leftarm,rightarm]:
        part.rotation_euler.z=0;part.keyframe_insert('rotation_euler',frame=976)
    # Match observed endpoints of the small hero's stride and arm extension.
    for part,frames in [(left,[(957,5),(975,0),(993,6)]),(right,[(957,0),(975,0),(993,0)])]:
        baseline=Vector((839,H-479,0)) if part==left else Vector((882,H-478,0))
        for f,lift in frames:
            part.location=baseline+Vector((0,lift,0));part.rotation_euler.z=0
            part.keyframe_insert('location',frame=f+1);part.keyframe_insert('rotation_euler',frame=f+1)
    for part,frames in [(leftarm,[(936,1),(957,1.05),(975,1),(993,1.0),(1008,1.0)]),(rightarm,[(936,1.2),(957,1.25),(975,1),(993,.80),(1008,1.3)])]:
        for f,sc in frames:
            part.scale.y=sc;part.keyframe_insert('scale',frame=f+1)
    return root


def splashes(hero_root):
    root=empty('Foot_contact_splashes',866,613,parent=hero_root)
    for i,(x,y,s,a) in enumerate([(929,517,5,.2),(925,533,3,.5),(914,547,4,.7),(943,582,4,-.5),(956,601,3,-.7),(947,598,3,-.4),(994,577,4,.5),(978,590,3,.4),(811,553,3,.3)]):
        pp=[(x-s,y),(x-s*.2,y-s*.5),(x+s*.9,y-s*.2),(x+s,y+s*.5),(x,y+s*.7)]
        poly('water_contact_drop',pp,'#e4ece6',52,'#717f80',1.2,smooth=True,parent=root)
    for x,y,rx,ry in [(932,597,25,4),(961,610,26,4),(889,605,38,5)]:
        line('foot_contact_ring',[(x+rx*math.cos(i*math.tau/48),y+ry*math.sin(i*math.tau/48)) for i in range(48)],'#bfd0c4',51,1.6,True,parent=root)
    # Splashes pulse on alternate contacts. Their timing is visible in native playback.
    for f,sc in [(952,.1),(958,1),(964,.25),(970,.1),(976,1),(982,.3),(988,.1),(994,1),(1000,.2)]:
        root.scale=(sc,sc,1);root.keyframe_insert('scale',frame=f)


def configure(a):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=a.samples
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=1
    scene.cycles.transparent_max_bounces=8
    scene.render.resolution_x,scene.render.resolution_y=map(int,a.resolution.lower().split('x'))
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.render.dither_intensity=.55
    scene.cycles.filter_width=1.35
    scene.world.color=(.4,.4,.4)
    camdata=bpy.data.cameras.new('Source_matched_orthographic_camera');cam=bpy.data.objects.new('Source_matched_orthographic_camera',camdata)
    bpy.context.collection.objects.link(cam);cam.location=(960,540,2000);cam.rotation_euler=(0,0,0)
    camdata.type='ORTHO';camdata.ortho_scale=1920;camdata.clip_start=.1;camdata.clip_end=5000
    scene.camera=cam
    scene.render.fps=30;scene.frame_start=937;scene.frame_end=1009
    scene['reference_source']='reference.mp4, independently inspected source frames 957, 975, 993'
    scene['reconstruction_scope']='Hand-authored orthographic layered contour geometry; no input images or movies embedded.'
    scene['frame_convention']='Source video frame N is Blender frame N+1.'
    scene['limitations']='Camera-specific 2.5D reconstruction. Walk keys approximate source foot contacts; the anatomy and reflected contours are illustrated geometry.'
    return scene


def main():
    a=args();scene=configure(a)
    sky();trees();flags();school();train();scoreboard()
    floor_and_reflections();field_equipment();footprints();coach();hero_root=hero()
    # Attach splash keys in the authored reference pose, then evaluate requested time.
    scene.frame_set(976);bpy.context.view_layer.update();splashes(hero_root)
    haze_patch('Distance_at_track_center',647,398,473,142,'#d4d8d7',.43,20)
    paper_variation('#9e433b','#943d38','#ac4b40',.025)
    paper_variation('#a4463c','#9c4039','#ad4b40',.028)
    paper_variation('#a87570','#a16f6b','#b07d76',.035)
    paper_variation('#61685f','#58635c','#696f64',.045)
    # Smooth approach, linear articulated gait keys. Preserve all data natively.
    for ob in bpy.data.objects:
        if ob.animation_data and ob.animation_data.action:
            action=ob.animation_data.action
            if hasattr(action,'fcurves'):
                fcurves=action.fcurves
            else:
                fcurves=[fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
            for fc in fcurves:
                for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if ob.get('pose_switch') else 'LINEAR'
    scene.frame_set(a.frame+1)
    scene.render.filepath=os.path.abspath(a.output)
    os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    if a.blend:
        out=os.path.abspath(a.blend);os.makedirs(os.path.dirname(out),exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
    bpy.ops.render.render(write_still=True)
    print('INDEPENDENT_STAGE_COMPLETE',a.frame,scene.render.filepath,len(bpy.data.objects))


if __name__=='__main__':main()
