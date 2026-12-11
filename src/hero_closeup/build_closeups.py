"""Source-inspected hero closeups, frames160–191 and283–307.

Uses only this author's previous native contour helpers from ../stage. No images
or movies are loaded. Camera-specific 2.5D geometry, with native camera and pose
keys. Source N is Blender N+1. Each invocation builds one bounded shot.
"""
import argparse
import importlib.util
import math
import os
from pathlib import Path
import random
import sys
from types import SimpleNamespace
import bpy
from mathutils import Vector

_helper=Path(__file__).resolve().parent.parent/'stage'/'build_scene.py'
_spec=importlib.util.spec_from_file_location('own_stage_contours',_helper)
B=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(B)
INK='#141126'
U=1.0
RNG=random.Random(180300)


def parse_args():
    p=argparse.ArgumentParser()
    p.add_argument('--frame',type=int,default=180)
    p.add_argument('--output',default='closeup.png')
    p.add_argument('--blend',default='')
    p.add_argument('--resolution',default='1920x1080')
    p.add_argument('--samples',type=int,default=24)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not(160<=a.frame<=191 or 283<=a.frame<=307):p.error('Supported source ranges are160–191 and283–307 only.')
    return a


def P(name,pts,c,z,stroke=None,sw=2,smooth=False):
    return B.poly(name,pts,c,z,stroke,sw*U,smooth)


def L(name,pts,c,z,width=2,smooth=False,closed=False,round_caps=False):
    ob=B.line(name,pts,c,z,width*U,closed,smooth)
    if round_caps:
        for x,y in [pts[0],pts[-1]]:
            sx=sy=1
            if B.TRANSFORM:
                xx,yy=B.TRANSFORM(x,y);sx=abs(B.TRANSFORM(x+1,y)[0]-xx);sy=abs(B.TRANSFORM(x,y+1)[1]-yy)
            B.ellipse(name+'_cap',x,y,width*U/2/sx,width*U/2/sy,c,z+.002)
    return ob


def E(name,x,y,rx,ry,c,z,stroke=None,sw=2):
    return B.ellipse(name,x,y,rx,ry,c,z,stroke,sw*U)


def R(name,x,y,w,h,c,z,stroke=None,sw=2):
    return B.rect(name,x,y,w,h,c,z,stroke,sw*U)


def T(name,txt,x,y,size,c,z,spacing=1):
    trans=B.TRANSFORM;B.TRANSFORM=None
    ob=B.text_obj(name,txt,x,y,size,c,z,spacing);B.TRANSFORM=trans
    if trans:
        xx,yy=trans(x,y);sx=trans(x+1,y)[0]-xx;sy=trans(x,y+1)[1]-yy
        ob.location=(xx,1080-yy,z);ob.scale=(sx,sy,1)
    return ob


def G(name,x,y,w,h,top,bottom,z):
    ob=R(name,x,y,w,h,top,z)
    attr=ob.data.color_attributes.new(name='gradient',type='FLOAT_COLOR',domain='POINT')
    for i in range(4):attr.data[i].color=(*B.srgb_linear(top if i<2 else bottom),1)
    m=bpy.data.materials.new(name+'_vertex_wash');m.use_nodes=True
    ns=m.node_tree.nodes;ns.clear();out=ns.new('ShaderNodeOutputMaterial');em=ns.new('ShaderNodeEmission');at=ns.new('ShaderNodeAttribute');at.attribute_name='gradient'
    m.node_tree.links.new(at.outputs['Color'],em.inputs['Color']);m.node_tree.links.new(em.outputs[0],out.inputs[0]);ob.data.materials.clear();ob.data.materials.append(m)
    return ob


def collection(name):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[name]
    return c


def school():
    z=-40
    R('Academy_brick_wall',302,324,1034,256,'#885e69',z)
    P('Academy_slate_roof',[(296,317),(434,263),(768,263),(818,245),(868,263),(1195,263),(1343,317),(1340,329),(297,329)],'#59687e',z+.1,'#a6b8ca',3)
    P('Academy_roof_lit',[(303,315),(439,265),(767,265),(645,314)],'#69788b',z+.2)
    for x,y,w in [(392,231,34),(632,233,31),(970,240,27),(1197,235,30)]:
        R('Academy_chimney',x,y,w,42,'#8d747c',z+.3,'#c9cbd0',2)
        R('Academy_chimney_cap',x-3,y-3,w+6,5,'#d3d5d5',z+.4)
    P('Academy_dome_base',[(775,252),(789,241),(791,202),(844,202),(846,239),(861,250)],'#b3bfd0',z+.5,'#9daabd',2)
    for x in [799,814,830]:R('Academy_cupola_opening',x,207,9,31,'#5a6684',z+.6)
    for x in [791,809,826,842]:R('Academy_cupola_pier',x,204,4,38,'#bec9d5',z+.7)
    P('Academy_copper_dome',[(785,204),(789,186),(801,173),(817,168),(832,173),(843,185),(848,204)],'#7eaaa8',z+.8,'#adbfcd',2,smooth=True)
    L('Academy_dome_rib_left',[(817,170),(805,187),(803,202)],'#739795',z+.9,1.1,smooth=True)
    L('Academy_dome_rib_right',[(819,170),(831,187),(833,202)],'#739795',z+.9,1.1,smooth=True)
    L('Academy_dome_ring',[(787,194),(817,190),(846,194)],'#94b7b7',z+.9,1.1,smooth=True)
    L('Academy_flagpole',[(817,170),(819,62)],'#8d9fb7',z+1,2)
    R('Academy_top_blue_flag',815,62,8,39,'#486fa4',z+1.1)
    P('Academy_front_pediment',[(641,317),(818,246),(996,317)],'#895b68',z+1.3,'#c5c7d1',4)
    L('Academy_pediment_inner',[(647,316),(818,254),(989,316)],'#a898a6',z+1.4,2)
    E('Academy_roundel',819,294,20,20,'#a7b7d2',z+1.5,'#bec8d7',3)
    E('Academy_roundel_inside',819,294,15,15,'#aab8d0',z+1.6)
    for x in [425,552,1051,1167]:
        P('Academy_dormer',[(x,278),(x+17,267),(x+37,278),(x+32,281),(x+31,309),(x+4,309),(x+3,281)],'#b1bdcf',z+1.6,'#8fa0b8',1.5)
        R('Academy_dormer_glass',x+10,282,15,21,'#586783',z+1.7)
    for y,h in [(322,9),(402,7),(491,7),(563,7)]:R('Academy_stone_course',302,y,1034,h,'#a6b3c8',z+2)
    for x in range(307,1338,15):R('Academy_dentil',x,330,6,5,'#c0cad6',z+2.1)
    for x,w in [(303,19),(644,18),(982,18),(1318,18)]:
        R('Academy_pilaster',x,335,w,229,'#aab7ca',z+2.2)
        R('Academy_pilaster_side',x+w-4,335,4,229,'#8595ae',z+2.3)
        R('Academy_pilaster_capital',x-3,329,w+6,7,'#cad0d7',z+2.4)
    def window(x,y,w,h):
        R('Academy_window_recess',x-2,y-2,w+4,h+4,'#a99cae',z+2.5)
        R('Academy_window_frame',x,y,w,h,'#b6c4d8',z+2.6)
        R('Academy_blue_glazing',x+4,y+4,w-8,h-8,'#49648c',z+2.7)
        P('Academy_window_sky',[(x+5,y+5),(x+w-5,y+5),(x+w-5,y+h*.42),(x+5,y+h*.52)],'#688bb0',z+2.8)
        L('Academy_window_mullion',[(x+w/2,y+3),(x+w/2,y+h-3)],'#96aecb',z+2.9,1.6)
        for q in [.29,.52,.76]:L('Academy_window_crossbar',[(x+3,y+h*q),(x+w-3,y+h*q)],'#8fa9c7',z+2.9,1.2)
        R('Academy_window_sill',x-2,y+h,w+4,3,'#c2cbd7',z+3)
    for x in [354,419,484,549,614,1003,1062,1120,1179,1238,1296]:
        window(x,343,31,48);window(x-1,419,33,54);window(x-1,505,34,49)
    for x in [692,746,868,922]:window(x,349,25,42)
    for x in [681,733,869,923,972]:window(x,507,30,47)
    R('Academy_front_foundation',298,570,1043,14,'#bdc7d2',z+3.1)
    R('Academy_entry_frame',788,505,66,64,'#9cadbf',z+3.2)
    R('Academy_entry_glass',798,512,45,53,'#4c7e98',z+3.3)
    L('Academy_door_split',[(820,514),(820,564)],'#97b0c4',z+3.4,2)
    R('Academy_plaque',809,392,20,14,'#779caa',z+3.5,'#b6c2ce',2)
    P('Academy_entry_steps',[(777,569),(863,569),(873,583),(768,583)],'#a7b7c9',z+3.6)
    for y in [573,578,582]:L('Academy_step_edge',[(774,y),(868,y)],'#889fb7',z+3.7,1)
    R('Academy_score_frame',704,411,230,93,'#a3874d',z+4,'#c3ad76',3)
    R('Academy_score_face',711,418,216,80,'#b2995d',z+4.1)
    for x in range(712,926,14):L('Academy_score_grid_v',[(x,419),(x,497)],'#967f53',z+4.2,.8)
    for y in range(420,498,13):L('Academy_score_grid_h',[(712,y),(926,y)],'#967d50',z+4.2,.8)
    for row,txt in enumerate(['THROW 3 WAGONS','GIANT X GIANT','GIANT X GIANT','GIANT X GIANT','GIANT X GIANT']):
        T('Academy_score_text',txt,721,431+row*13,10,'#776e55',z+4.3,1.15)
    # Goalposts stand in front of the scoreboard.
    for x in [773,904]:
        L('Rugby_goal_upright',[(x,365),(x,589)],'#536582',z+5,4)
        R('Rugby_goal_pad',x-5,550,10,41,'#354c79',z+5.1)
        L('Rugby_goal_highlight',[(x-1,370),(x-1,548)],'#98abc6',z+5.2,1)
    L('Rugby_crossbar',[(775,522),(903,522)],'#526681',z+5.1,4)
    # Tiny surface variation is hand-placed procedural geometry.
    grain=[(RNG.uniform(310,1325),RNG.uniform(337,565),RNG.uniform(.4,1.7),RNG.uniform(.2,.6)) for _ in range(500)]
    B.batch_specks('Academy_brick_grain',grain,'#865e69',z+.05)


def trees_and_stands(shot):
    P('Far_mountain',[(914,419),(1086,140),(1195,355),(1284,401),(1461,279),(1586,398),(1694,393),(1828,447)],'#729eaf',-47)
    P('Mountain_left_lit',[(1014,265),(1086,140),(1088,190),(1062,219),(1060,267),(1029,307),(1029,345),(995,363)],'#b9cfc7',-46.9)
    P('Mountain_right_lit',[(1381,365),(1461,279),(1475,320),(1465,343),(1510,388),(1454,390)],'#afc8bd',-46.9)
    for x,y,rx,ry in [(36,445,85,62),(159,442,94,65),(251,445,85,59),(1496,453,95,63),(1594,446,105,65),(1712,438,91,62),(1822,421,87,59)]:
        if shot=='B' and x>1400:y+=24;ry*=.8
        P('Field_tree_trunk',[(x-8,583),(x-6,515),(x-24,488),(x-43,470),(x-39,466),(x-8,490),(x+2,509),(x+22,481),(x+43,466),(x+48,470),(x+18,499),(x+9,524),(x+9,583)],'#777e8b',-45,'#647589',1,smooth=True)
        crown=[(x+rx*math.cos(i*math.tau/22),y+ry*math.sin(i*math.tau/22)+RNG.uniform(-6,6)) for i in range(22)]
        P('Field_tree_crown',crown,'#5f8f75',-44,'#658881',1,smooth=True)
        for k in range(30):
            a=RNG.random()*math.tau;r=RNG.random()**.55
            E('Field_leaf_cluster',x+rx*.86*math.cos(a)*r,y+ry*.8*math.sin(a)*r,RNG.uniform(8,21),RNG.uniform(6,15),RNG.choice(['#719d7c','#7aa882','#90b58a','#608e75','#86ad83']),-43.9+RNG.random()*.02)
        B.batch_specks('Field_leaf_speckles',[(x+RNG.uniform(-rx*.75,rx*.75),y+RNG.uniform(-ry*.7,ry*.7),RNG.uniform(.8,2.5),RNG.uniform(.5,1.6)) for _ in range(85)],'#a2bf8e',-43.8)
    for x in [1484,1560]:
        P('Small_campus_building',[(x,491),(x+35,475),(x+70,493),(x+70,580),(x,580)],'#aa6a5f',-42)
        for wx in [x+11,x+31,x+51]:R('Small_building_window',wx,532,8,19,'#5e798f',-41.9)
    # Stadium seating is a perspective bank with thousands of colored spectators.
    stand=[(1570,550),(1680,474),(1920,388),(2080,325),(2080,587),(1570,587)]
    P('Stadium_concrete_bank',stand,'#b5b8b5',-41)
    for yy in [0,19,38,57,76,95,114]:
        L('Stadium_seat_row',[(1580,557+yy*.18),(1750,485+yy*.65),(2080,362+yy)],'#9d7773',-40.8,4)
    for x in [1630,1735,1836,1940,2044]:L('Stadium_stair_aisle',[(x,585),(x+51,555-(x-1630)*.37)],'#c6c4b3',-40.7,10)
    for c in ['#dde0d3','#7d8ea8','#aa8e7d','#8eac9f','#c8af93','#6e809e','#c2c8bd']:
        specs=[]
        for _ in range(1250):
            x=RNG.uniform(1570,2080);y=RNG.uniform(345,580)
            if B.inside(x,y,stand):specs.append((x,y,RNG.uniform(1.3,2.8),RNG.uniform(1.5,3.7)))
        B.batch_specks('Stadium_spectator_cells',specs,c,-40.5)
    R('Stadium_lower_wall',1556,567,525,21,'#d5d0b8',-39)
    for x in range(1557,2081,32):
        R('Stadium_lower_wall_pier',x,565,4,24,'#657f9f',-38.9)
        L('Stadium_wall_panel',[(x+5,571),(x+29,571),(x+29,583),(x+5,583)],'#afa58e',-38.8,1,closed=True)
    for i,(x,y) in enumerate([(1640,446),(1696,435),(1753,422),(1814,410),(1904,389),(1996,357)]):
        L('Stadium_banner_pole',[(x,y),(x,588)],'#6d819c',-38,3)
        P('Stadium_banner',[(x-8,y+3),(x+5,y+1),(x+5,y+116),(x-8,y+118)],'#d8d8c4' if i%2==0 else '#386aa6',-37.9,'#7c93ae',1)
        if i%2==0:
            for q in [24,48,72]:L('Stadium_banner_mark',[(x-5,y+q),(x+2,y+q+3)],'#a4b49a',-37.8,2)


def field(shot):
    turf=G('Field_green_wash',-1300,580,4700,2500,'#608f3d','#75a641',-48)
    P('Field_distant_cast_shadow',[(-1300,587),(2100,587),(2220,691),(1380,659),(810,646),(238,633),(-1300,678)],'#316b51',-47.9,smooth=True)
    P('Field_second_shadow',[(1460,631),(2010,660),(2160,726),(1539,682)],'#3f7554',-47.8,smooth=True)
    for y,h,c in [(674,33,'#69983c'),(735,38,'#719f41'),(808,53,'#66943a'),(904,65,'#739e40'),(1037,90,'#6a963b')]:
        P('Field_mown_stripe',[(-1000,y),(2900,y+13),(2900,y+h+13),(-1000,y+h)],c,-47.7)
    L('Center_field_ellipse',[(930+572*math.cos(i*math.tau/100),643+30*math.sin(i*math.tau/100)) for i in range(100)],'#b4c9a3',-47.5,2.6,closed=True)
    lane=P('Pitch_left_touchline',[(279,582),(289,582),(869,2400),(790,2400)],'#d7d7b9',-47.4)
    if shot=='A':
        lane.shape_key_add(name='Basis')
        sk=lane.shape_key_add(name='Wide_view_pitch_perspective')
        sk.data[2].co.x=3280;sk.data[3].co.x=3200
        for f,v in [(160,1),(180,0),(191,0)]:sk.value=v;sk.keyframe_insert('value',frame=f+1)
        sk2=lane.shape_key_add(name='Close_pitch_perspective')
        sk2.data[2].co.x=700;sk2.data[3].co.x=621
        for f,v in [(160,0),(180,0),(191,1)]:sk2.value=v;sk2.keyframe_insert('value',frame=f+1)
    P('Pitch_right_touchline',[(1444,628),(1454,627),(2690,1009),(2683,1019)],'#a9c59f',-47.4)
    # Triangular blades give the grass a visible direction and scale.
    for c in ['#7eac49','#8ab951','#67903b','#91b653','#548d3c']:
        specks=[]
        for _ in range(5000):
            x=RNG.uniform(-400,2380);y=RNG.uniform(659,1420);s=(y-550)/650
            specks.append((x,y,RNG.uniform(.4,1.5)*s,RNG.uniform(1.5,6)*s))
        B.batch_specks('Grass_blades',specks,c,-47.3)
    if shot=='A':
        P('Opponent_cast_shadow',[(-70,825),(68,842),(621,959),(646,992),(556,993),(220,923),(-70,907)],'#356b56',-47.2,smooth=True)
    # Fine anisotropic shader grain supplements the modeled grass blades.
    for mat in [turf.data.materials[0]]+[B.material(c) for c in ['#69983c','#719f41','#66943a','#739e40','#6a963b']]:
        ns=mat.node_tree.nodes;links=mat.node_tree.links;em=next(n for n in ns if n.type=='EMISSION')
        tex=ns.new('ShaderNodeTexCoord');scale=ns.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.22,.055,.1)
        noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.5;noise.inputs['Roughness'].default_value=.7
        ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.52,.52,.52,1);ramp.color_ramp.elements[1].color=(1.32,1.32,1.32,1)
        mul=ns.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.8
        old_links=list(em.inputs['Color'].links)
        if old_links:links.new(old_links[0].from_socket,mul.inputs[1])
        else:mul.inputs[1].default_value=em.inputs['Color'].default_value
        links.new(tex.outputs['Object'],scale.inputs[0]);links.new(scale.outputs['Vector'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],ramp.inputs['Fac']);links.new(ramp.outputs['Color'],mul.inputs[2]);links.new(mul.outputs[0],em.inputs['Color'])
    for x,y in [(256,595),(263,589),(270,583),(1499,605)]:
        R('Field_small_notice',x-11,y,22,15,'#345b92',-33,'#567897',1.2)
        L('Field_notice_foot',[(x-9,y+15),(x-9,y+21),(x+12,y+21)],'#3d5981',-32.9,2)


def background(shot):
    collection('Closeup_Background')
    anchor=(816,583) if shot=='A' else (337,530)
    root=B.empty('Background_parallax',*anchor);B.DEFAULT_PARENT=root
    if shot=='B':B.TRANSFORM=lambda x,y:(337+(x-818)*1.35,50+(y-245)*1.42)
    R('Blue_sky_upper_overscan',-1500,-1800,5000,1701,'#2674bd' if shot=='A' else '#438fce',-60)
    G('Blue_sky',-1500,-100,5000,800,'#2674bd' if shot=='A' else '#438fce','#80b8da',-60)
    B.haze_patch('Left_sky_haze',-500,-330,1250,1050,'#b0bedb',.35,-59)
    field(shot);trees_and_stands(shot);school()
    B.haze_patch('Campus_distance_haze',-70,365,1630,230,'#a9b9ca',.15,-31)
    B.TRANSFORM=None;B.DEFAULT_PARENT=None
    return root,anchor


def weight_cuff(name,x,y,w,h,z,slant=0):
    P(name,[(x,y+4),(x+w*.34,y),(x+w,y+slant),(x+w+3,y+h-7),(x+w*.66,y+h),(x,y+h-2)],'#383c53',z,INK,7,smooth=True)
    P(name+'_top',[(x+4,y+4),(x+w*.34,y+1),(x+w-1,y+slant+2),(x+w-2,y+18),(x+w*.3,y+19),(x+2,y+16)],'#5b617e',z+.1,smooth=True)
    L(name+'_bottom_edge',[(x+6,y+h-9),(x+w*.4,y+h-5),(x+w-5,y+h-11)],'#68718b',z+.2,3,smooth=True)
    T(name+'_emboss','1000 LB',x+13,y+h*.68,w*.20,'#8f9bb7',z+.3,.9)
    for j in range(14):
        xx=x+RNG.uniform(7,w-7);yy=y+RNG.uniform(17,h-8)
        P(name+'_rust',[(xx,yy),(xx+2,yy-1),(xx+4,yy+2),(xx+1,yy+3)],'#745c58',z+.4)


def body(pal):
    # Full figure continues below the closeup, so the opening camera view is native.
    P('Hero_left_trouser',[(1183,1237),(1335,1246),(1324,1400),(1296,1598),(1280,1743),(1259,1773),(1200,1772),(1180,1742),(1192,1524),(1180,1364)],'#283458',10,INK,12,smooth=True)
    P('Hero_left_trouser_shadow',[(1184,1251),(1220,1262),(1220,1480),(1207,1718),(1220,1760),(1197,1763),(1183,1737),(1196,1492)],'#1c2747',10.1,smooth=True)
    P('Hero_right_trouser',[(1333,1245),(1489,1243),(1489,1440),(1497,1656),(1490,1745),(1468,1770),(1419,1764),(1399,1732),(1378,1542),(1351,1380)],'#29385d',10,INK,12,smooth=True)
    P('Hero_right_trouser_shade',[(1446,1264),(1488,1254),(1484,1466),(1496,1693),(1488,1749),(1463,1760),(1439,1754),(1443,1527)],'#202b4c',10.1,smooth=True)
    P('Hero_knee_patch',[(1196,1458),(1261,1465),(1252,1566),(1192,1559)],'#4c638d',10.2)
    L('Hero_knee_patch_seam',[(1196,1458),(1261,1465),(1252,1566),(1192,1559)],'#7b8da9',10.3,3,closed=True)
    P('Hero_left_ankle',[(1202,1754),(1278,1755),(1276,1814),(1200,1824)],pal['skin'],10.4,INK,9,smooth=True)
    P('Hero_right_ankle',[(1418,1756),(1490,1754),(1501,1819),(1419,1823)],pal['skin'],10.4,INK,9,smooth=True)
    P('Hero_left_trouser_sunrim',[(1184,1265),(1203,1266),(1206,1457),(1194,1650),(1206,1757),(1187,1739),(1188,1589),(1196,1436)],pal['rim'],10.3,smooth=True)
    P('Hero_right_trouser_sunrim',[(1340,1274),(1360,1283),(1393,1525),(1421,1754),(1402,1730),(1381,1560),(1360,1370)],pal['rim'],10.3,smooth=True)
    weight_cuff('Hero_left_ankle_weight',1165,1797,164,163,11)
    weight_cuff('Hero_right_ankle_weight',1395,1803,170,158,11)
    P('Hero_left_toes',[(1190,1945),(1240,1938),(1279,1953),(1287,1970),(1274,1988),(1244,1995),(1201,1985),(1174,1968)],pal['skin'],11.5,INK,8,smooth=True)
    P('Hero_right_toes',[(1415,1950),(1460,1945),(1503,1959),(1519,1978),(1495,1993),(1453,1994),(1417,1983),(1407,1968)],pal['skin'],11.5,INK,8,smooth=True)
    # Shoulders and chest continue behind the tank top.
    neck=B.empty('Hero_neck_strain',1333,681);old=B.DEFAULT_PARENT;B.DEFAULT_PARENT=neck;B.parent_to(neck,old)
    P('Hero_neck_chest',[(1243,581),(1434,581),(1436,636),(1475,664),(1536,704),(1550,747),(1486,779),(1374,794),(1254,792),(1156,768),(1128,733),(1152,696),(1234,650)],pal['skin'],15,INK,14,smooth=True)
    P('Hero_neck_top_shadow',[(1246,590),(1304,612),(1376,616),(1432,592),(1430,630),(1378,643),(1307,636),(1253,621)],pal['shade'],15.1,smooth=True)
    P('Hero_left_neck_tendon_shadow',[(1255,610),(1274,645),(1276,680),(1299,717),(1288,727),(1263,704),(1259,677),(1266,650)],pal['muscle'],15.2,smooth=True)
    L('Hero_left_neck_tendon_lit',[(1263,610),(1284,650),(1287,681),(1301,703)],pal['neckline'],15.3,5,smooth=True)
    P('Hero_right_neck_tendon_shadow',[(1402,605),(1389,644),(1386,682),(1375,705),(1351,724),(1345,718),(1365,694),(1374,668),(1377,634)],pal['muscle'],15.2,smooth=True)
    L('Hero_right_neck_tendon_lit',[(1392,610),(1376,647),(1367,684),(1351,704)],pal['neckline'],15.3,5,smooth=True)
    L('Hero_left_collarbone',[(1200,719),(1247,712),(1296,722)],pal['muscle'],15.4,7,smooth=True,round_caps=True)
    L('Hero_right_collarbone',[(1350,724),(1403,716),(1452,725)],pal['muscle'],15.4,7,smooth=True,round_caps=True)
    P('Hero_neck_sunrim',[(1246,594),(1260,610),(1257,646),(1228,674),(1184,701),(1145,729),(1145,744),(1129,734),(1145,704),(1227,651)],pal['rim'],15.5,smooth=True)
    B.DEFAULT_PARENT=old
    # Arms: all contours remain modeled when the camera reveals them at frame160.
    P('Hero_left_arm',[(1127,706),(1068,727),(1025,754),(1002,799),(985,864),(987,934),(981,1004),(962,1080),(947,1162),(939,1232),(960,1271),(1011,1278),(1040,1255),(1043,1190),(1052,1124),(1073,1041),(1097,956),(1115,883),(1121,813),(1142,752)],pal['skin'],16,INK,15,smooth=True)
    P('Hero_left_arm_shadow',[(1092,755),(1109,808),(1108,881),(1091,942),(1081,1006),(1064,1080),(1045,1181),(1040,1249),(1018,1270),(995,1254),(1010,1184),(1031,1108),(1052,1033),(1072,944),(1097,865)],pal['shade'],16.1,smooth=True)
    L('Hero_left_deltoid',[(1054,833),(1033,873),(1008,900)],pal['muscle'],16.2,7,smooth=True,round_caps=True)
    L('Hero_left_forearm',[(1063,913),(1069,955),(1057,1004)],pal['muscle'],16.2,7,smooth=True,round_caps=True)
    L('Hero_left_lower_muscle',[(1016,1068),(1001,1129),(994,1189)],pal['muscle'],16.2,6,smooth=True)
    P('Hero_left_arm_sunrim',[(1115,720),(1076,738),(1033,769),(1011,817),(998,879),(999,953),(991,1027),(971,1112),(960,1193),(958,1224),(977,1224),(982,1145),(1001,1061),(1021,976),(1024,892),(1038,824),(1064,785),(1119,750)],pal['rim'],16.3,smooth=True)
    P('Hero_right_arm',[(1538,708),(1598,723),(1652,751),(1685,801),(1698,865),(1695,937),(1691,995),(1710,1064),(1729,1151),(1739,1223),(1725,1264),(1688,1280),(1640,1266),(1617,1230),(1617,1177),(1599,1101),(1575,1025),(1556,944),(1542,872),(1543,810),(1514,759)],pal['skin'],16,INK,15,smooth=True)
    P('Hero_right_arm_shadow',[(1659,786),(1688,835),(1691,909),(1682,990),(1704,1079),(1723,1167),(1728,1227),(1712,1262),(1689,1273),(1677,1246),(1683,1193),(1668,1111),(1651,1045),(1648,976),(1657,899)],pal['shade'],16.1,smooth=True)
    L('Hero_right_deltoid',[(1633,833),(1651,870),(1678,902)],pal['muscle'],16.2,7,smooth=True,round_caps=True)
    L('Hero_right_forearm',[(1623,913),(1619,955),(1630,1007)],pal['muscle'],16.2,7,smooth=True)
    P('Hero_right_arm_sunrim',[(1542,740),(1560,790),(1570,876),(1583,953),(1602,1028),(1627,1117),(1637,1191),(1638,1227),(1657,1230),(1651,1150),(1630,1065),(1612,992),(1599,918),(1591,840),(1570,772)],pal['rim'],16.3,smooth=True)
    P('Hero_left_fingers',[(960,1282),(1013,1281),(1030,1314),(1036,1416),(1024,1459),(1004,1456),(990,1391),(986,1472),(966,1483),(946,1454),(930,1375),(937,1308)],pal['skin'],17,INK,11,smooth=True)
    L('Hero_left_finger_division',[(977,1317),(985,1380),(986,1442)],pal['muscle'],17.1,4,smooth=True)
    P('Hero_right_fingers',[(1650,1284),(1712,1279),(1734,1312),(1740,1389),(1718,1453),(1696,1476),(1681,1468),(1680,1399),(1664,1447),(1646,1436),(1640,1368)],pal['skin'],17,INK,11,smooth=True)
    L('Hero_right_finger_division',[(1699,1318),(1689,1375),(1690,1443)],pal['muscle'],17.1,4,smooth=True)
    weight_cuff('Hero_left_wrist_weight',922,1219,138,97,18,2)
    weight_cuff('Hero_right_wrist_weight',1615,1225,154,95,18,-5)
    # A worn ochre tank with patches and a fabric sash.
    P('Hero_ochre_tank',[(1122,722),(1146,713),(1143,738),(1173,761),(1241,782),(1326,794),(1408,785),(1494,760),(1525,736),(1536,714),(1550,733),(1542,797),(1524,872),(1512,980),(1499,1094),(1497,1203),(1489,1260),(1419,1271),(1312,1276),(1210,1270),(1184,1248),(1177,1161),(1171,1040),(1160,947),(1134,868),(1118,791)],pal['shirt'],20,INK,13,smooth=True)
    P('Tank_left_deep_fold',[(1121,740),(1137,797),(1158,850),(1178,894),(1209,926),(1176,909),(1150,878),(1134,837)],pal['shirtshade'],20.1,smooth=True)
    P('Tank_right_deep_fold',[(1518,791),(1529,784),(1524,869),(1506,915),(1473,937),(1498,902),(1507,849)],pal['shirtshade'],20.1,smooth=True)
    P('Tank_center_highlight',[(1187,829),(1284,837),(1406,827),(1469,814),(1436,889),(1415,939),(1343,963),(1277,951),(1221,923),(1191,884)],pal['shirtlit'],20.2,smooth=True)
    L('Tank_collar_seam',[(1145,745),(1224,784),(1325,799),(1442,783),(1522,748)],'#6b4d31',20.3,5,smooth=True)
    P('Tank_front_patch',[(1340,1025),(1451,1008),(1454,1166),(1345,1176)],pal['patch'],20.4)
    for j in range(7):
        x=1342+j*16;L('Tank_patch_top_stitch',[(x,1024-j*2.3),(x+9,1022-j*2.3)],'#735334',20.5,4)
        L('Tank_patch_bottom_stitch',[(1348+j*15,1175-j*1.5),(1357+j*15,1174-j*1.5)],'#735334',20.5,4)
    for y in range(1037,1160,20):L('Tank_patch_side_stitch',[(1342+(y-1037)*.027,y),(1342+(y-1037)*.027,y+10)],'#735334',20.5,4)
    P('Tank_small_side_patch',[(1188,1180),(1237,1177),(1238,1238),(1195,1242)],pal['patch'],20.4)
    # Plum belt and hanging tails are visible in the opening wide pose.
    P('Hero_sash_wrap',[(1182,1123),(1303,1133),(1458,1121),(1499,1127),(1498,1167),(1334,1182),(1187,1167)],'#75445f',22,INK,7,smooth=True)
    for y in [1137,1148,1159]:L('Hero_sash_ridge',[(1190,y),(1316,y+10),(1494,y-2)],'#a06b83',22.1,4,smooth=True)
    P('Hero_long_sash_tail',[(1458,1156),(1493,1158),(1523,1395),(1525,1635),(1452,1644),(1453,1428),(1445,1295)],'#75445f',22.2,INK,8)
    P('Hero_second_sash_tail',[(1435,1155),(1470,1158),(1458,1355),(1449,1557),(1402,1553),(1414,1320)],'#8b4d69',22.3,INK,7)
    L('Hero_sash_tail_light',[(1486,1180),(1501,1377),(1510,1619)],'#a4718a',22.4,5)
    for y in [1616,1628]:L('Hero_sash_tail_hem',[(1458,y),(1514,y-5)],'#ba8194',22.5,4)
    P('Hero_sash_knot',[(1431,1124),(1464,1113),(1493,1129),(1491,1166),(1462,1191),(1439,1162)],'#92516e',23,INK,7,smooth=True)
    L('Hero_sash_knot_fold',[(1439,1126),(1460,1151),(1462,1182),(1479,1134)],'#482944',23.1,4,smooth=True)
    return neck


HEAD_A=[(1340,64),(1427,78),(1506,119),(1570,185),(1607,264),(1616,347),(1596,432),(1550,508),(1485,565),(1402,597),(1322,601),(1240,583),(1165,546),(1105,481),(1074,407),(1063,325),(1081,242),(1123,168),(1187,110),(1263,76)]


def head_A(pal):
    P('Hero_round_head',HEAD_A,pal['skin'],30,INK,18,smooth=True)
    P('Hero_head_crescent',[(1570,185),(1607,264),(1616,347),(1596,432),(1550,508),(1485,565),(1402,597),(1322,601),(1240,583),(1165,546),(1105,481),(1074,407),(1109,446),(1158,489),(1226,524),(1301,539),(1383,526),(1461,489),(1523,429),(1561,356),(1577,272)],pal['shade'],30.1,smooth=True)
    P('Hero_left_sun_rim',[(1270,76),(1189,111),(1126,173),(1086,245),(1070,328),(1082,411),(1123,487),(1187,545),(1252,580),(1193,528),(1146,452),(1120,371),(1125,282),(1156,199),(1203,137),(1284,81)],pal['rim'],30.2,smooth=True)
    L('Hero_head_final_ink',HEAD_A,INK,30.35,18,smooth=True,closed=True)
    L('Hero_curled_hair',[(1304,76),(1296,44),(1298,17),(1308,-3),(1328,-15),(1363,-18),(1390,-6),(1398,15),(1385,37),(1365,42),(1342,28)],INK,30.3,27,smooth=True,round_caps=True)
    face=B.empty('Hero_angry_eyes',1320,306);old=B.DEFAULT_PARENT;B.DEFAULT_PARENT=face;B.parent_to(face,old)
    L('Hero_left_angry_brow',[(1176,226),(1223,254),(1270,282)],INK,31,17,smooth=True,round_caps=True)
    L('Hero_right_angry_brow',[(1354,282),(1402,254),(1453,226)],INK,31,17,smooth=True,round_caps=True)
    P('Hero_left_eye',[(1198,289),(1221,292),(1249,301),(1246,328),(1237,347),(1223,352),(1208,343),(1198,325)],INK,31.1,smooth=True)
    P('Hero_right_eye',[(1372,301),(1398,293),(1426,290),(1431,313),(1425,335),(1413,350),(1397,352),(1383,340)],INK,31.1,smooth=True)
    L('Hero_left_eyelid',[(1192,284),(1253,301)],INK,31.2,16,round_caps=True)
    L('Hero_right_eyelid',[(1371,301),(1437,284)],INK,31.2,16,round_caps=True)
    P('Hero_left_eye_glint',[(1223,299),(1236,302),(1233,306),(1228,305)],'#e4dfed',31.3,smooth=True)
    P('Hero_right_eye_glint',[(1405,300),(1421,296),(1417,304),(1411,305)],'#e4dfed',31.3,smooth=True)
    B.DEFAULT_PARENT=old
    L('Hero_flat_mouth',[(1280,424),(1347,424)],INK,31.4,14,round_caps=True)
    return face


def head_B(pal):
    pts=[(982,-112),(1165,-75),(1325,33),(1429,191),(1473,359),(1456,548),(1362,718),(1202,834),(1019,895),(835,885),(670,810),(550,679),(494,511),(492,335),(560,167),(685,26),(832,-73)]
    P('Hero_round_head_close',pts,pal['skin'],30,INK,26,smooth=True)
    P('Hero_close_head_crescent',[(1191,-60),(1276,55),(1327,197),(1357,340),(1344,510),(1280,662),(1173,784),(1023,854),(857,870),(718,832),(835,885),(1019,895),(1202,834),(1362,718),(1456,548),(1473,359),(1429,191),(1325,33)],pal['shade'],30.1,smooth=True)
    P('Hero_close_warm_rim',[(781,-69),(653,44),(554,185),(505,354),(515,521),(564,676),(658,796),(811,868),(741,807),(642,674),(581,513),(569,353),(600,195),(680,66),(831,-83)],pal['rim'],30.2,smooth=True)
    L('Hero_close_head_final_ink',pts,INK,30.35,26,smooth=True,closed=True)
    L('Hero_close_hair_curl',[(944,-55),(940,-113),(954,-155),(986,-173),(1026,-158),(1051,-122),(1036,-93),(1005,-87),(981,-103)],INK,30.3,34,smooth=True,round_caps=True)
    face=B.empty('Hero_angry_eyes',935,378);old=B.DEFAULT_PARENT;B.DEFAULT_PARENT=face;B.parent_to(face,old)
    L('Hero_close_left_brow',[(678,221),(840,321)],INK,31,30,round_caps=True)
    L('Hero_close_right_brow',[(997,322),(1178,220)],INK,31,30,round_caps=True)
    P('Hero_close_left_eye',[(719,335),(759,344),(805,355),(807,390),(793,427),(776,443),(752,448),(731,434),(717,402),(713,369)],INK,31.1,smooth=True)
    P('Hero_close_right_eye',[(1034,352),(1073,343),(1128,331),(1138,365),(1134,399),(1119,432),(1096,445),(1072,444),(1049,424),(1036,393)],INK,31.1,smooth=True)
    L('Hero_close_left_lid',[(706,324),(814,354)],INK,31.2,28,round_caps=True)
    L('Hero_close_right_lid',[(1028,355),(1145,324)],INK,31.2,28,round_caps=True)
    P('Hero_close_left_glint',[(759,353),(784,360),(777,366),(767,362)],'#e9e5f0',31.3,smooth=True)
    P('Hero_close_right_glint',[(1086,351),(1118,344),(1112,360),(1100,364)],'#e9e5f0',31.3,smooth=True)
    B.DEFAULT_PARENT=old
    L('Hero_close_flat_mouth',[(867,577),(982,577)],INK,31.4,26,round_caps=True)
    # The struck neck is a chipped gray band, with tiny debris and an intact face.
    P('Hero_neck_chip_upper',[(817,931),(844,946),(859,944),(874,931),(885,948),(907,956),(923,951),(943,966),(967,961),(988,973),(1026,976),(1036,992),(1013,1010),(990,1011),(972,1024),(950,1015),(929,1021),(912,1009),(889,1011),(863,1004),(839,998),(818,987)],'#7c8297',32)
    P('Hero_neck_chip_dark',[(817,947),(845,959),(871,958),(891,966),(913,964),(936,977),(957,972),(977,984),(1005,978),(1026,984),(1014,1000),(990,1003),(971,1014),(950,1007),(931,1011),(913,1001),(889,1003),(860,995),(817,983)],'#60677e',32.1)
    P('Hero_neck_chip_upper_edge',[(817,932),(844,946),(859,944),(874,931),(886,949),(909,955),(923,951),(943,965),(967,960),(988,973),(1026,976),(1027,981),(985,979),(966,969),(943,972),(919,958),(903,963),(882,954),(872,943),(861,951),(842,951),(817,939)],'#b0aec4',32.2)
    for x,y,r in [(851,913,2.1),(881,944,2),(944,939,2.5),(970,930,2.4),(966,948,1.9),(917,912,1.8),(974,912,2.4),(948,1035,2),(981,1064,1.8),(853,1008,1.4)]:E('Hero_neck_fleck',x,y,r,r*.7,'#747084',32.3)
    return face


def hero(shot):
    global U
    collection('Closeup_Hero')
    if shot=='A':
        pal=dict(skin='#aaa5cf',shade='#8780b0',muscle='#7b719f',neckline='#9288b7',rim='#f4dda0',shirt='#987640',shirtshade='#805c2c',shirtlit='#a0804c',patch='#ad8a58')
        root=B.empty('Hero_pose',1340,335);B.DEFAULT_PARENT=root
        neck=body(pal);face=head_A(pal)
    else:
        pal=dict(skin='#cecae2',shade='#a9a2c6',muscle='#958bb5',neckline='#b2aacb',rim='#f4dfae',shirt='#b38636',shirtshade='#8a5f28',shirtlit='#c19545',patch='#c3a56c')
        root=B.empty('Hero_pose',980,400);B.DEFAULT_PARENT=root
        B.TRANSFORM=lambda x,y:(980+(x-1340)*1.82,400+(y-335)*1.82)
        U=1.5;neck=body(pal);U=1.0;B.TRANSFORM=None
        face=head_B(pal)
    B.DEFAULT_PARENT=None
    return root,neck,face,pal


def foreground(shot):
    global U
    collection('Closeup_Foreground')
    if shot=='A':
        # Keep the authored bar geometry, but project its late pose into screen
        # space so the source189–191 entry grows from the left edge. A translating
        # wedge exposed a thin, premature tip at188 in R04.
        root=B.empty('Incoming_bar_sweep',0,0);B.DEFAULT_PARENT=root
        def bar_projection(x,y):
            px=1340+(x-1340)*1.19
            py=272+(y-335)*1.19
            return px,py+(644-625.43)*px/1206.72
        B.TRANSFORM=bar_projection;U=1.19
        P('Bar_dark_face',[(-1500,243),(1228,632),(-1500,1120)],'#2d2b47',70,'#1a192f',8)
        P('Bar_top_metal_edge',[(-1500,243),(1228,632),(1200,650),(-1500,393)],'#aeb5cf',70.1)
        L('Bar_lower_glint',[(-1300,807),(1202,649)],'#494a6c',70.2,7)
        B.TRANSFORM=None;U=1.0
        for ob in root.children:
            for f,hidden in [(160,True),(188,True),(189,False),(191,False)]:
                ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f+1)
        # The source's thin advance streaks first appear at182, seven frames
        # before the solid bar. Keep them behind the hero, with the background
        # focus layer; they are native polygons and contain no source imagery.
        collection('Closeup_Background')
        B.DEFAULT_PARENT=None
        streaks=B.empty('Bar_approach_streaks',0,0);B.DEFAULT_PARENT=streaks
        P('Bar_approach_white',[(-500,610),(0,612),(1150,617),(740,619),(-500,616)],'#eff2d9',-29)
        P('Bar_approach_lower',[(-500,642),(0,644),(1040,645),(560,646),(-500,645)],'#cdd8ad',-29.1)
        P('Bar_approach_lowest',[(-500,670),(0,671),(840,672),(410,673),(-500,672)],'#bccf9e',-29.1)
        for ob in streaks.children:
            for f,hidden in [(160,True),(181,True),(182,False),(191,False)]:
                ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f+1)
        collection('Closeup_Foreground');B.DEFAULT_PARENT=root
    else:
        root=B.empty('Near_hand_and_pole',150,900);B.DEFAULT_PARENT=root
        P('Held_metal_pole',[(51,-250),(184,-250),(216,877),(91,913)],'#4f547d',70,INK,10)
        P('Pole_left_highlight',[(59,-250),(78,-250),(111,878),(94,897)],'#a6adc4',70.1)
        P('Pole_right_shadow',[(169,-250),(184,-250),(213,866),(200,875)],'#313651',70.1)
        P('Pole_narrow_light',[(79,-250),(86,-250),(117,873),(110,878)],'#7684a6',70.2)
        P('Foreground_gold_wrist',[(388,986),(443,1017),(490,1051),(537,1102),(453,1130),(401,1088)],'#c19333',71,INK,6,smooth=True)
        P('Foreground_gold_wrist_glint',[(416,1009),(446,1025),(477,1055),(492,1080),(465,1067),(442,1044)],'#f2cd6d',71.1,smooth=True)
        P('Gripping_hand_back',[(2,917),(33,889),(82,872),(131,862),(175,870),(202,899),(200,934),(174,968),(123,987),(90,1019),(55,1040),(17,1040),(-13,1019)],'#cbb8ac',72,INK,9,smooth=True)
        P('Gripping_hand_back_shadow',[(3,948),(39,924),(74,914),(111,916),(157,937),(159,967),(122,985),(89,1018),(52,1035),(14,1037),(-10,1015)],'#897d94',72.1,smooth=True)
        P('Gripping_lower_fingers',[(97,984),(138,982),(178,1002),(205,1032),(214,1088),(85,1119),(64,1087),(77,1045)],'#c7b2a8',72.2,INK,8,smooth=True)
        P('Gripping_fingers_shadow',[(99,1005),(137,1007),(161,1029),(167,1068),(139,1103),(88,1111),(80,1081),(96,1048)],'#89798f',72.3,smooth=True)
        L('Gripping_finger_divider',[(87,1035),(123,1018),(153,1028)],'#4e425b',72.4,5,smooth=True)
        P('Gripping_thumb',[(138,873),(169,848),(211,838),(246,844),(278,864),(312,900),(346,929),(374,963),(400,1018),(463,1089),(359,1110),(316,1071),(280,1035),(235,1012),(195,1000),(154,979),(126,947),(119,913)],'#d3beb0',73,INK,10,smooth=True)
        P('Gripping_thumb_shadow',[(157,902),(195,891),(237,897),(278,914),(331,941),(311,977),(298,1027),(276,1033),(240,1012),(197,997),(156,974),(133,942)],'#8e7c91',73.1,smooth=True)
        L('Gripping_thumb_crease',[(147,881),(187,873),(223,884)],'#ae969b',73.2,4,smooth=True)
        P('Gripping_thumb_light_edge',[(246,845),(277,865),(310,901),(346,931),(370,966),(386,999),(368,984),(344,951),(303,925),(281,897)],'#e7d0b5',73.3,smooth=True)
    B.DEFAULT_PARENT=None
    return root


def flecks(shot):
    if shot!='B':return
    collection('Closeup_Hero')
    for i,(x,y,r) in enumerate([(480,391,4),(685,433,4),(642,474,3),(764,261,4),(725,371,3),(448,844,5),(464,864,4),(690,764,2),(1463,866,15),(828,852,14)]):
        par=B.empty('Drifting_fragment_%02d'%i,x,y);B.DEFAULT_PARENT=par
        if r>10:P('Gray_neck_fragment',[(x-r,y+1),(x-r*.45,y-r*.8),(x+r*.25,y-r),(x+r,y+r*.5),(x,y+r*.7)],'#62617d',25 if i==9 else 45,'#aaa6bf',1.5,smooth=True)
        else:E('Sunlit_dust',x,y,r,r,'#e5dfce',45)
        for f,dx,dy in [(283,-12-i*1.5,-20+i),(300,0,0),(307,5+i*.5,13+i*.4)]:
            par.location=(x+dx,1080-y-dy,0);par.keyframe_insert('location',frame=f+1)
        B.DEFAULT_PARENT=None


def animated_color(c,keys):
    mat=B.material(c);node=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
    for f,new in keys:
        node.inputs['Color'].default_value=(*B.srgb_linear(new),1)
        node.inputs['Color'].keyframe_insert('default_value',frame=f+1)


def animated_opacity(c,keys):
    mat=B.material(c);ns=mat.node_tree.nodes;links=mat.node_tree.links
    em=next(n for n in ns if n.type=='EMISSION');out=next(n for n in ns if n.type=='OUTPUT_MATERIAL')
    tr=ns.new('ShaderNodeBsdfTransparent');mx=ns.new('ShaderNodeMixShader')
    links.new(tr.outputs[0],mx.inputs[1]);links.new(em.outputs[0],mx.inputs[2]);links.new(mx.outputs[0],out.inputs[0])
    for f,value in keys:mx.inputs[0].default_value=value;mx.inputs[0].keyframe_insert('default_value',frame=f+1)


def hero_approach_states():
    # All32 source frames were measured independently from the raw video.
    # These numeric keys fit face-fill height/center to the existing native
    # drawing. They retain the slow beginning, small vertical bob, rapid
    #176–182 approach and settled ending; no reference image is loaded.
    measured=[
        (160,.402761,1339.8766,388.2205),
        (161,.402761,1339.8766,388.2205),
        (162,.403636,1339.7045,387.7711),
        (163,.408699,1339.7758,386.2095),
        (164,.415128,1339.7675,383.9117),
        (165,.425376,1339.8712,381.6510),
        (166,.437815,1339.8204,379.3073),
        (167,.452648,1339.8201,377.8367),
        (168,.471300,1339.9999,378.3427),
        (169,.492974,1339.9479,379.9975),
        (170,.518270,1339.9994,382.5958),
        (171,.547733,1339.9454,385.4423),
        (172,.579034,1340.0475,387.7093),
        (173,.618053,1340.0459,389.4317),
        (174,.661239,1340.0935,389.5488),
        (175,.709252,1340.2190,387.4794),
        (176,.763334,1340.1978,383.0709),
        (177,.819342,1340.3647,375.5231),
        (178,.881905,1340.7542,365.3312),
        (179,.945379,1340.1941,352.4610),
        (180,1.007148,1340.2647,337.6475),
        (181,1.066350,1340.4709,322.8828),
        (182,1.115489,1340.6092,309.5846),
        (183,1.145747,1340.6142,300.2297),
        (184,1.159161,1340.6249,296.8103),
        (185,1.162299,1340.5981,296.2765),
        (186,1.168692,1340.6995,294.6932),
        (187,1.174815,1340.6164,292.3186),
        (188,1.184200,1340.8050,289.8172),
        (189,1.192320,1340.7054,287.3110),
        (190,1.198599,1340.7398,285.5435),
        (191,1.201149,1340.7650,284.9485),
    ]
    # Keep the existing background layout independent of the repaired hero
    # approach. Geometry, sceneB and its camera-specific drawing are untouched.
    back=[(160,.97,816,553),(170,.99,816,575),(180,1,816,583),(191,1.01,816,554)]
    states=[]
    for f,zoom,hx,hy in measured:
        left,right=next((a,b) for a,b in zip(back,back[1:]) if a[0]<=f<=b[0])
        t=(f-left[0])/(right[0]-left[0])
        bzoom,bx,by=[left[i]+(right[i]-left[i])*t for i in range(1,4)]
        states.append((f,zoom,hx,hy,bzoom,bx,by))
    return states


def keys(scene,shot,bg,bg_anchor,hero_root,neck,eyes,near,pal):
    cam=scene.camera
    if shot=='A':
        center=(1340,335)
        states=hero_approach_states()
    else:
        center=(980,400)
        states=[(283,.795,1013,433,1,371,530),(300,1,980,400,1,337,530),(307,1.14,970,398,1,323,530)]
    for f,zoom,hx,hy,bzoom,bx,by in states:
        cx=center[0]-(hx-960)/zoom;cy=1080-center[1]-(540-hy)/zoom
        cam.location=(cx,cy,2000);cam.data.ortho_scale=1920/zoom
        cam.keyframe_insert('location',frame=f+1);cam.data.keyframe_insert('ortho_scale',frame=f+1)
        bg.location=(cx+(bx-960)/zoom,cy+(540-by)/zoom,0);bg.scale=(bzoom/zoom,bzoom/zoom,1)
        bg.keyframe_insert('location',frame=f+1);bg.keyframe_insert('scale',frame=f+1)
        if shot=='B':
            dx=35 if f==283 else (-14 if f==307 else 0)
            near.location=(cx+(150+dx-960)/zoom,cy+(540-900)/zoom,0);near.scale=(1/zoom,1/zoom,1)
            near.keyframe_insert('location',frame=f+1);near.keyframe_insert('scale',frame=f+1)
        else:
            # Frame-exact solid-bar entry: source188 is streaks only;189 is
            # already a broad blurred wedge. Tip anchors are full-HD pixels.
            tip_x={189:570,190:960,191:1220}.get(f,0)
            near.location=(cx-960/zoom,cy+540/zoom,0)
            near.scale=(max(tip_x,1)/1206.72/zoom,1/zoom,1)
            near.keyframe_insert('location',frame=f+1);near.keyframe_insert('scale',frame=f+1)
            streaks=bpy.data.objects['Bar_approach_streaks']
            extent={182:355,183:580,184:790,185:960,186:1080,187:1130,188:1150,189:1150,190:1150,191:1150}.get(f,1)
            streaks.location=(cx-960/zoom,cy+540/zoom,0)
            streaks.scale=(extent/1150/zoom,1/zoom,1)
            streaks.keyframe_insert('location',frame=f+1);streaks.keyframe_insert('scale',frame=f+1)
        # The source holds the angry expression; explicit pose keys preserve it.
        neck.keyframe_insert('location',frame=f+1);eyes.keyframe_insert('location',frame=f+1)
        neck.keyframe_insert('rotation_euler',frame=f+1);eyes.keyframe_insert('rotation_euler',frame=f+1)
    if shot=='A':
        animated_color(pal['skin'],[(160,'#d7d2e8'),(176,'#d7d2e8'),(179,'#b2aacf'),(180,pal['skin']),(191,pal['skin'])])
        animated_color(pal['shade'],[(160,'#aea6c9'),(176,'#aea6c9'),(179,'#958bb8'),(180,pal['shade']),(191,pal['shade'])])
        animated_color(pal['rim'],[(160,'#f4dda0'),(177,'#f4dda0'),(178,'#e0ca9b'),(179,'#bbb0cc'),(180,pal['skin']),(191,pal['skin'])])
        animated_opacity(pal['rim'],[(160,1),(177,1),(178,.75),(179,.15),(180,0),(191,0)])
        animated_opacity('#356b56',[(160,.85),(168,.6),(176,0),(191,0)])
        animated_color(pal['shirt'],[(160,'#cda04b'),(176,'#cda04b'),(179,'#ac884a'),(180,pal['shirt']),(191,pal['shirt'])])
        animated_color(pal['shirtlit'],[(160,'#d7af5d'),(176,'#d7af5d'),(179,'#b69559'),(180,pal['shirtlit']),(191,pal['shirtlit'])])
    return states


def setup_compositor(scene,shot):
    # Geometry is rendered in three native layers to match the source's focus.
    main=scene.view_layers[0];main.name='Background'
    for nm in ['Closeup_Hero','Closeup_Foreground']:main.layer_collection.children[nm].exclude=True
    hero=scene.view_layers.new('Hero');hero.layer_collection.children['Closeup_Background'].exclude=True;hero.layer_collection.children['Closeup_Foreground'].exclude=True
    near=scene.view_layers.new('Foreground');near.layer_collection.children['Closeup_Background'].exclude=True;near.layer_collection.children['Closeup_Hero'].exclude=True
    modern=hasattr(scene,'compositing_node_group')
    if modern:
        tree=bpy.data.node_groups.new('Independent_Closeup_Composite','CompositorNodeTree');scene.compositing_node_group=tree
        tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    else:
        scene.use_nodes=True;tree=scene.node_tree
    ns=tree.nodes;ns.clear();links=tree.links
    back=ns.new('CompositorNodeRLayers');back.layer='Background'
    h=ns.new('CompositorNodeRLayers');h.layer='Hero'
    n=ns.new('CompositorNodeRLayers');n.layer='Foreground'
    def blur_node(radius):
        node=ns.new('CompositorNodeBlur')
        if hasattr(node,'filter_type'):node.filter_type='GAUSS'
        elif node.inputs.get('Type'):
            for option in ['GAUSS','Gaussian','GAUSSIAN']:
                try:node.inputs['Type'].default_value=option;break
                except (ValueError,TypeError):pass
        if hasattr(node,'size_x'):node.size_x=radius;node.size_y=radius
        else:
            size=node.inputs['Size'];value=size.default_value
            size.default_value=tuple(radius for _ in value) if hasattr(value,'__len__') else radius
        return node
    blur=blur_node(3 if shot=='A' else 5);nearblur=blur_node(3)
    over1=ns.new('CompositorNodeAlphaOver');over2=ns.new('CompositorNodeAlphaOver')
    for node in [over1,over2]:
        fac=node.inputs.get('Factor') or node.inputs.get('Fac') or node.inputs[0];fac.default_value=1
    out=ns.new('NodeGroupOutput' if modern else 'CompositorNodeComposite')
    bg1=over1.inputs.get('Background') or over1.inputs[1];fg1=over1.inputs.get('Foreground') or over1.inputs[2]
    bg2=over2.inputs.get('Background') or over2.inputs[1];fg2=over2.inputs.get('Foreground') or over2.inputs[2]
    links.new(back.outputs['Image'],blur.inputs['Image']);links.new(blur.outputs['Image'],bg1);links.new(h.outputs['Image'],fg1)
    links.new(n.outputs['Image'],nearblur.inputs['Image']);links.new(over1.outputs['Image'],bg2);links.new(nearblur.outputs['Image'],fg2);links.new(over2.outputs['Image'],out.inputs['Image'])


def all_fcurves(action):
    if hasattr(action,'fcurves'):return action.fcurves
    return [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def main():
    a=parse_args();shot='A' if a.frame<200 else 'B'
    B.MATERIALS.clear();B.TRANSFORM=None;B.TINT=None;B.DEFAULT_PARENT=None
    scene=B.configure(a);scene.render.film_transparent=True;scene.render.use_compositing=True
    scene.frame_start=161 if shot=='A' else 284;scene.frame_end=192 if shot=='A' else 308
    # Ensure all collections exist before excluding them from render layers.
    for name in ['Closeup_Background','Closeup_Hero','Closeup_Foreground']:collection(name)
    bg,bg_anchor=background(shot);hr,neck,eyes,pal=hero(shot);near=foreground(shot);flecks(shot)
    keys(scene,shot,bg,bg_anchor,hr,neck,eyes,near,pal)
    setup_compositor(scene,shot)
    for action in bpy.data.actions:
        for fc in all_fcurves(action):
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene['reference_source']=('Direct source160–191: all32 face-height/center measurements; warm-rim transition177–180; streak182, solid bar189.' if shot=='A' else 'Direct inspection of reference.mp4:160,180,191,283,300,307; boundaries159,192,282,308.')
    scene['reconstruction_scope']='Independent hand-authored orthographic contour geometry. Native layered camera push; no image or movie source embedded.'
    scene['supported_source_range']='160–191' if shot=='A' else '283–307'
    scene['limitations']='Camera-specific2.5D; background and crowd simplified; interpolated push/shading/held expression, not motion-approved.'
    scene.frame_set(a.frame+1);scene.render.filepath=os.path.abspath(a.output);os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    if a.blend:
        out=os.path.abspath(a.blend);os.makedirs(os.path.dirname(out),exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
    bpy.ops.render.render(write_still=True)
    print('INDEPENDENT_CLOSEUP_COMPLETE',shot,a.frame,len(bpy.data.objects),'external_images',sum(i.source in {'FILE','MOVIE'} for i in bpy.data.images))


if __name__=='__main__':main()
