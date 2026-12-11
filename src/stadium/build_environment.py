"""Native environment for reference source frames [92, 160), authored at 122.

Independent source-only reconstruction. Reference images are analysis evidence,
never inputs to this module or the Blender scene. All art is native curve/mesh
geometry and procedural emission material. This is camera-specific 2.5D art.

API: build_environment() adds objects to the existing scene and leaves its
camera, render settings, and other objects untouched. It returns the named root
empty. Optional apply_source_motion(root) adds approximate, separately measured
plane motion. Endpoints and airborne cloth deformation still need composite QA.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy

SRC = Path(__file__).resolve().parents[1]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
from lifter_closeup import path, line, ellipse, empty, rgba, material

W, H = 960, 540
PREFIX = "ENV_WIDE_092_160"
INK = '#26283b'


def _group(name, parent):
    obj = empty(PREFIX + '_' + name)
    obj.parent = parent
    return obj


def _poly(name, points, z, col, parent, stroke=None, width=.6):
    return path(PREFIX + '_' + name, points, z, col, stroke, width,
                smooth=False, parent=parent)


def _line(name, points, z, col, width, parent, smooth=False):
    return line(PREFIX + '_' + name, points, z, col, width,
                smooth=smooth, parent=parent)


def _batch(name, faces, palette, z, parent):
    """faces is a list of (image-coordinate polygon, palette index)."""
    vertices, indices, face_mats = [], [], []
    for pts, col in faces:
        start = len(vertices)
        vertices.extend((x, H-y, 0) for x, y in pts)
        indices.append(tuple(range(start, start+len(pts))))
        face_mats.append(col)
    mesh = bpy.data.meshes.new(PREFIX + '_' + name)
    mesh.from_pydata(vertices, [], indices)
    mesh.update()
    obj = bpy.data.objects.new(PREFIX + '_' + name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location.z = z*10
    for col in palette:
        mesh.materials.append(material(col))
    for face, col in zip(mesh.polygons, face_mats):
        face.material_index = col
    return obj


def _math(nodes, operation, a=None, b=None):
    node = nodes.new('ShaderNodeMath')
    node.operation = operation
    if a is not None: node.inputs[0].default_value = a
    if b is not None: node.inputs[1].default_value = b
    return node


def _procedural_material(name, colors, scale, detail=3, stretch=(1, 1, 1)):
    mat = bpy.data.materials.new(PREFIX + '_' + name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    geo = nodes.new('ShaderNodeNewGeometry')
    vec = nodes.new('ShaderNodeVectorMath'); vec.operation = 'MULTIPLY'
    vec.inputs[1].default_value = stretch
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = detail
    noise.inputs['Roughness'].default_value = .72
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = rgba(colors[0])
    ramp.color_ramp.elements[1].color = rgba(colors[1])
    emission = nodes.new('ShaderNodeEmission')
    out = nodes.new('ShaderNodeOutputMaterial')
    links.new(geo.outputs['Position'], vec.inputs[0])
    links.new(vec.outputs['Vector'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs[0])
    links.new(ramp.outputs['Color'], emission.inputs[0])
    links.new(emission.outputs[0], out.inputs[0])
    return mat


def _sky(parent):
    obj = _poly('Sky', [(-150,-180),(1200,-180),(1200,680),(-150,680)],
                -2, '#257fbe', parent)
    mat = bpy.data.materials.new(PREFIX + '_SkyAtmosphereMaterial')
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    geo = nodes.new('ShaderNodeNewGeometry')
    norm = nodes.new('ShaderNodeVectorMath'); norm.operation = 'MULTIPLY'
    norm.inputs[1].default_value = (1/960, 1/540, 0)
    links.new(geo.outputs['Position'], norm.inputs[0])
    sep = nodes.new('ShaderNodeSeparateXYZ'); links.new(norm.outputs[0], sep.inputs[0])
    blue = nodes.new('ShaderNodeValToRGB')
    blue.color_ramp.elements[0].color = rgba('#7baee0')
    blue.color_ramp.elements[1].color = rgba('#1272c1')
    blue.color_ramp.elements.new(.45).color = rgba('#4c98d8')
    blue.color_ramp.elements.new(.72).color = rgba('#1d7dc8')
    links.new(sep.outputs['Y'], blue.inputs[0])
    elongated = nodes.new('ShaderNodeVectorMath'); elongated.operation = 'MULTIPLY'
    elongated.inputs[1].default_value = (1.3,.55,0)
    links.new(norm.outputs[0], elongated.inputs[0])
    dist = nodes.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
    dist.inputs[1].default_value = (.97*1.3, 1.12*.55, 0)
    links.new(elongated.outputs[0], dist.inputs[0])
    haze = nodes.new('ShaderNodeMapRange')
    haze.inputs['From Min'].default_value = .05
    haze.inputs['From Max'].default_value = .60
    haze.inputs['To Min'].default_value = 1.05
    haze.inputs['To Max'].default_value = 0
    links.new(dist.outputs['Value'], haze.inputs['Value'])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5
    noise.inputs['Detail'].default_value = 4
    links.new(norm.outputs[0], noise.inputs['Vector'])
    nr = nodes.new('ShaderNodeMapRange')
    nr.inputs['To Min'].default_value = .62
    nr.inputs['To Max'].default_value = 1.06
    links.new(noise.outputs['Fac'], nr.inputs['Value'])
    multiply = _math(nodes, 'MULTIPLY')
    links.new(haze.outputs[0], multiply.inputs[0]); links.new(nr.outputs[0], multiply.inputs[1])
    mix = nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MIX'
    mix.inputs[2].default_value = rgba('#e0e9ed')
    links.new(multiply.outputs[0], mix.inputs[0]); links.new(blue.outputs[0], mix.inputs[1])
    # Diffuse diagonal daylight band, independently procedural rather than an image.
    xs = _math(nodes, 'MULTIPLY', b=.889); links.new(sep.outputs['X'], xs.inputs[0])
    band = _math(nodes, 'SUBTRACT'); links.new(sep.outputs['Y'], band.inputs[0]); links.new(xs.outputs[0], band.inputs[1])
    center = _math(nodes, 'SUBTRACT', b=.407); links.new(band.outputs[0], center.inputs[0])
    absolute = _math(nodes, 'ABSOLUTE'); links.new(center.outputs[0], absolute.inputs[0])
    bandrange = nodes.new('ShaderNodeMapRange')
    bandrange.inputs['From Min'].default_value = .01
    bandrange.inputs['From Max'].default_value = .18
    bandrange.inputs['To Min'].default_value = .19
    bandrange.inputs['To Max'].default_value = 0
    links.new(absolute.outputs[0], bandrange.inputs['Value'])
    mix2 = nodes.new('ShaderNodeMixRGB')
    mix2.inputs[2].default_value = rgba('#accee6')
    links.new(bandrange.outputs[0], mix2.inputs[0]); links.new(mix.outputs[0], mix2.inputs[1])
    emit = nodes.new('ShaderNodeEmission'); out = nodes.new('ShaderNodeOutputMaterial')
    links.new(mix2.outputs[0], emit.inputs[0]); links.new(emit.outputs[0], out.inputs[0])
    obj.data.materials.clear(); obj.data.materials.append(mat)


def _distant_arena(parent, rnd):
    # White cumulus lobes occur behind the upper stand rail at source122.
    for i, (x,y,rx,ry,col) in enumerate([
        (562,292,15,13,'#f0f4f6'),(581,286,18,17,'#ffffff'),
        (600,282,12,20,'#ffffff'),(615,282,23,12,'#ffffff'),
        (641,287,21,13,'#f9faf6'),(660,291,15,11,'#eef3f4')]):
        ellipse(PREFIX+'_CloudLobe'+str(i),x,y,rx,ry,-1.3,col,parent=parent)
    _poly('CloudShadow1',[(575,295),(580,284),(585,280),(584,296)],-1.25,'#b7c9d6',parent)
    _poly('CloudShadow2',[(598,281),(596,265),(602,265),(605,283)],-1.25,'#d7e1e6',parent)
    # Tree line visible in the notch between wall, athlete and stands.
    tree = [(324,350),(337,341),(352,337),(369,332),(385,332),(400,337),
            (415,338),(434,347),(453,350),(475,355),(489,369),(490,399),(320,399)]
    _poly('DistantTrees',tree,-.8,'#638a70',parent,stroke='#536f72',width=.8)
    treefaces=[]
    for i in range(140):
        x=rnd.uniform(329,485); y=rnd.uniform(343,385)
        if y<340+(x-365)*.09: continue
        r=rnd.uniform(2,8)
        pts=[(x+math.cos(t)*r,y+math.sin(t)*r*.6) for t in [j*math.tau/7 for j in range(7)]]
        treefaces.append((pts,rnd.randrange(5)))
    _batch('TreeLeafClusters',treefaces,['#6c9170','#8ca778','#476b68','#9eb682','#748f7b'],-.77,parent)
    _poly('RemoteStadiumStructures',[(326,373),(335,373),(338,363),(344,373),
          (354,373),(354,369),(363,369),(364,375),(374,375),(376,359),
          (384,358),(390,375),(405,376),(410,363),(416,363),(417,376),
          (481,376),(480,398),(324,398)],-.7,'#d7d5d2',parent)
    for j in range(15):
        x=329+j*10
        _poly('RemoteStructureSlot'+str(j),[(x,380),(x+5,380),(x+5,396),(x,396)],-.65,'#6b6c83',parent)
    standpoly=[(461,374),(510,305),(1030,236),(1030,374)]
    _poly('GrandstandStructure',standpoly,-.45,'#aba9b5',parent,stroke='#626779',width=.9)
    for j in range(23):
        y=374-j*3
        x=461+(374-y)*49/69
        _line('CrowdRow'+str(j),[(x,y),(1020,y-29)],-.40,'#969aa6',.65,parent)
    # Native tiny people, heads and shirts; intentionally dense and irregular.
    shirts=['#d9d4c5','#aac7cb','#527c98','#6e6c99','#ba536b','#bb7c77',
            '#dcc475','#477997','#878093','#dcb3b1','#629474','#bec39f',
            '#4a91b0','#ad4f68','#a9cace','#e9cbb1','#415f8c','#ddd7d9']
    skin=['#dbc0a6','#be9f8a','#d9b7ab','#9e8f8b','#e3cfb5']
    faces=[]; heads=[]
    for row in range(58):
        y=263+row*1.94
        for col in range(238):
            x=460+col*2.25+rnd.uniform(-.75,.75)
            yy=y+rnd.uniform(-.6,.6)
            top=305-(x-510)*69/520
            left=461+(374-yy)*49/69
            if x<left or yy<top+1 or yy>371.5: continue
            w=rnd.uniform(.63,1.03); h=rnd.uniform(.95,1.8)
            faces.append(([(x-w,yy),(x+w,yy),(x+w*.75,yy-h),(x-w*.7,yy-h)],rnd.randrange(len(shirts))))
            rr=rnd.uniform(.23,.43)
            heads.append(([(x-rr,yy-h),(x,yy-h-rr*1.4),(x+rr,yy-h),(x,yy-h+rr*.7)],rnd.randrange(len(skin))))
    _batch('CrowdShirts',faces,shirts,-.35,parent)
    _batch('CrowdHeads',heads,skin,-.34,parent)
    # Diagonal pale stair aisles, top safety rail and sparse floodlight poles.
    for j,(a,b) in enumerate([((511,305),(462,374)),((592,294),(563,372)),
                             ((678,283),(654,370)),((774,270),(766,368)),
                             ((881,256),(879,367))]):
        _line('StairAisle'+str(j),[a,b],-.30,'#c8c5c5',1.65,parent)
        _line('StairAisleDark'+str(j),[(a[0]+2,a[1]),(b[0]+2,b[1])],-.29,'#a7a6b2',.55,parent)
    _line('StandTopRail',[(510,305),(1029,236)],-.27,'#e0dbd0',1.4,parent)
    for j,(x,y) in enumerate([(540,282),(599,269),(673,260),(751,247),(832,235)]):
        _line('RoofPole'+str(j),[(x,y+16),(x-1,y-4)],-.26,'#b9bec0',.45,parent)
        if j==0: _poly('DistantBluePennant',[(540,282),(549,279),(549,284),(540,286)],-.24,'#263d75',parent)
        else:
            _poly('FloodLamp'+str(j),[(x-6,y-4),(x+6,y-6),(x+6,y-2),(x-6,y)],-.24,'#c4c4c6',parent,stroke='#858a99',width=.32)
            for k in range(4): _line('LampGrid%d_%d'%(j,k),[(x-4+k*3,y-4),(x-4+k*3,y-1)],-.23,'#858c9f',.25,parent)
    # Dark lower concourse, parapet and rail pillars.
    _poly('Concourse',[(321,372),(1030,362),(1030,401),(321,400)],-.1,'#373347',parent)
    _poly('ConcourseTop',[(321,372),(1030,362),(1030,369),(321,379)],-.08,'#514252',parent)
    _line('BottomRail',[(321,398),(1030,397)],-.05,'#242c45',1.1,parent)
    for i in range(63):
        x=326+i*11
        _poly('ConcourseSlat'+str(i),[(x,379),(x+6,379),(x+6,393),(x,393)],-.03,
              rnd.choice(['#424453','#34394b','#393c4d','#4a4354','#303c49']),parent)
    for i,(x,y,w,h) in enumerate([(490,393,14,5),(505,392,10,6),(535,392,10,7),
                                  (550,391,18,7),(584,390,10,7),(622,390,18,5),
                                  (654,389,8,8),(681,391,22,5),(730,391,13,5)]):
        _poly('ConcourseOpening'+str(i),[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],0,
              ['#2860a4','#3f6192','#c1c2c5','#cfc6bc'][i%4],parent)
    for i,(x,y) in enumerate([(496,351),(540,335),(585,333),(642,324),(702,309),(778,297),(865,284)]):
        _poly('StandUpright'+str(i),[(x,y),(x+6,y-1),(x+11,392),(x+3,392)],.05,'#1c3975',parent,stroke='#32334c',width=.6)
        _poly('UprightEdge'+str(i),[(x+1,y),(x+3,y),(x+7,390),(x+5,390)],.06,'#3963a0',parent)
        for k in range(5):
            _poly('UprightMark%d_%d'%(i,k),[(x+2,y+6+k*7),(x+5,y+5+k*7),(x+6,y+9+k*7),(x+3,y+10+k*7)],.07,
                  '#88626e' if k%2 else '#7693ae',parent)


def _scoreboard(parent):
    _poly('ScoreboardFrame',[(-53,172),(64,197),(37,297),(-58,281)],.12,'#414963',parent,stroke='#b8b8bb',width=1.4)
    _poly('ScoreboardGlass',[(-50,178),(56,200),(32,290),(-55,276)],.14,'#192e50',parent,stroke='#7283a2',width=.6)
    led=[]
    for row in range(24):
        for col in range(25):
            x=-46+col*3.7-row*.8; y=184+row*4.0+col*.76
            if x<-50 or x>52: continue
            led.append(([(x,y),(x+1.1,y+.2),(x+.9,y+1.3),(x-.2,y+1.1)],(row+col)%3))
    _batch('UnlitScoreboardLEDs',led,['#2e4465','#314c70','#263e60'],.17,parent)
    _line('ScoreboardTopGlint',[(-51,173),(64,197)],.18,'#c6b3a8',.65,parent)
    _line('ScoreboardTopDark',[(-51,176),(62,200)],.19,'#6e6a7c',.8,parent)
    _poly('ScoreboardSupport',[(51,236),(74,234),(58,293),(38,294)],.15,'#354761',parent,stroke='#69718b',width=.8)
    for i in range(4):
        _poly('BoardSupportPanel'+str(i),[(53-i*3.4,239+i*13),(69-i*3.4,238+i*13),
              (66-i*3.4,249+i*13),(50-i*3.4,250+i*13)],.19,'#686978',parent)
    _line('SupportStem',[(55,234),(57,229)],.18,'#373d56',1,parent)
    _line('LeftTallPole',[(0,116),(21,62)],.20,'#766b72',1.3,parent)
    _line('LeftTallPoleLight',[(0,116),(20,62)],.22,'#b3b3b1',.4,parent)
    _line('BlueBannerPole',[(97,302),(120,199)],.2,'#a7a3a8',.65,parent)
    _poly('BlueRectangleBanner',[(76,194),(120,201),(116,219),(71,212)],.22,'#28519a',parent,stroke='#43638e',width=.4)
    for i in range(4):
        _line('BlueBannerSeam'+str(i),[(81+i*9,196+i*1.2),(77+i*9,213+i*1.2)],.23,'#1e386f',.7,parent)


def _wall_and_rack(parent, rnd):
    wall = _poly('CreamPerimeterWall',[(-80,279),(334,335),(333,400),(-80,400)],.30,'#ddd0b4',parent,stroke='#646174',width=1.25)
    wall.data.materials.clear()
    wall.data.materials.append(_procedural_material('WallStoneNoise',['#d3c6ad','#efe0c4'],.075,3,(1,1,1)))
    tiles=[]
    for row in range(5):
        for col in range(16):
            x=-55+col*28.7+(14 if row%2 else 0)
            if x>=333:continue
            x2=min(x+28.4,333)
            top=289+x*.135
            y=top+row*24
            if y>=399: continue
            yy=min(399,y+23.7)
            skew=(x2-x)*.135
            pts=[(x,y),(x2,y+skew),(x2,min(399,yy+skew)),(x,yy)]
            if pts[2][1]<=pts[1][1]:continue
            tiles.append((pts,rnd.randrange(7)))
    _batch('StonePanelTones',tiles,['#ddd0b5','#ded1b7','#e4d7bd','#d9cbb1','#e7d9bf','#d8cdb6','#e1d5bc'],.32,parent)
    for j in range(6):
        y=290+j*24
        end=min(334,(399-y)/.134)
        if end>0:_line('WallCourse'+str(j),[(0,y),(end,y+end*.134)],.34,'#c0b6a5',.26,parent)
    _line('WallTopCap',[(-80,279),(334,335)],.35,'#5d5d6d',1.1,parent)
    _line('WallBottomEdge',[(-80,399),(334,400)],.35,'#8c877b',1.2,parent)
    for j in range(75):
        x=rnd.uniform(0,330);top=291+x*.135
        y=rnd.uniform(top,398);length=min(rnd.uniform(1,6),399-y)
        _line('WallFineWeathering'+str(j),[(x,y),(x-rnd.uniform(.1,.8),y+length)],.36,
              rnd.choice(['#cbbda8','#eaddc7','#d3c4ad']),rnd.uniform(.10,.24),parent)
    # Upright blue bar support, independent of the moving bodybuilder.
    _poly('RackVertical',[(308,255),(317,254),(309,374),(302,375)],.65,'#1a3b8a',parent,stroke='#293655',width=.8)
    _poly('RackUprightLight',[(312,256),(315,255),(307,373),(304,374)],.67,'#315aa0',parent)
    for i in range(12):
        x=310-i*.55;y=270+i*8
        _poly('RackSlot'+str(i),[(x,y),(x+3,y),(x+3,y+3),(x,y+3)],.69,'#76a4b1' if i%3 else '#864f82',parent)
    _poly('RackWhiteHook',[(316,277),(322,276),(322,286),(315,286)],.69,'#d8d8d3',parent,stroke='#727381',width=.45)
    _poly('RackLowerA',[(300,352),(306,353),(288,396),(313,396),(312,351),(316,350),(321,397),(329,397),(329,401),(274,401),(274,397)],.68,'#1b397c',parent,stroke='#25344d',width=.7)
    _line('RackAHighlight',[(301,362),(285,397)],.70,'#5f85ac',1,parent)
    _line('RackRightLegHighlight',[(314,368),(318,398)],.70,'#4a639a',.8,parent)
    _poly('RackBaseCrosspiece',[(295,371),(349,373),(349,378),(293,376)],.68,'#35416d',parent)
    for i in range(3):
        x=328+i*7
        _line('RackRearHoop'+str(i),[(x,394),(x-1,385),(x+2,383),(x+4,387),(x+3,396)],.67,'#747f92',.6,parent,True)


def _platform(parent):
    _poly('LiftingPlatformShadow',[(197,404),(606,402),(604,410),(202,412)],1.15,'#33313b',parent)
    _poly('LiftingPlatformTop',[(204,402),(605,401),(604,405),(202,407)],1.17,'#775661',parent)
    _line('LiftingPlatformSunEdge',[(205,402),(605,402)],1.18,'#a28c75',.7,parent)
    _line('LiftingPlatformDarkFront',[(202,409),(603,407)],1.19,'#2c3040',1,parent)


def _field(parent, track_parent, rnd):
    turf = _poly('TurfBase',[(-180,398),(1160,398),(1160,760),(-180,760)],1.0,'#679c37',parent)
    turf.data.materials.clear()
    turf.data.materials.append(_procedural_material('TurfNoise',['#3c7535','#88b547'],.045,4,(.42,2.8,1)))
    _line('FarGrassBoundary',[(-50,400),(1030,401)],1.01,'#5e8941',1.3,parent)
    # The left red track and receding pale lane edges have separate parallax.
    _poly('RedRunningTrack',[(-180,406),(148,437),(-180,446)],1.06,'#933c29',track_parent)
    _poly('TrackLitEdge',[(-180,407),(147,437),(-180,439)],1.07,'#ac4c31',track_parent)
    _line('TrackFarWhite',[(-160,405),(148,437)],1.08,'#e5ddbb',1.25,track_parent)
    _line('TrackNearWhite',[(-160,445),(149,437)],1.09,'#ede9cc',1.35,track_parent)
    _line('AcrossGrassLane',[(-100,434),(1030,465)],1.1,'#e8e6c8',1.1,track_parent)
    _line('AcrossGrassLaneShadow',[(-100,437),(1030,468)],1.11,'#759f43',.45,track_parent)
    # Hundreds of native grass clumps; projected blade size grows toward camera.
    faces=[]; leaflights=[]
    palette=['#75b03c','#82b843','#629d34','#74a73b','#8bbd4b','#568a35',
             '#497f35','#6b9f36','#93bd4c','#5f9432','#a0c658','#75b640']
    for i in range(5800):
        y=rnd.uniform(402,591)
        depth=max(0,min(1,(y-401)/139))
        x=rnd.uniform(-95,1060)
        tall=(2+depth*48)*rnd.uniform(.22,1.23)
        width=(.16+depth*2.6)*rnd.uniform(.45,1.2)
        bend=rnd.uniform(-.35,.55)*tall
        points=[(x-width,y),(x+width,y),(x+bend*.50+width*.3,y-tall*.58),(x+bend,y-tall)]
        faces.append((points,rnd.randrange(len(palette))))
        if i%7==0:
            leaflights.append(([(x,y),(x+width*.35,y),(x+bend,y-tall)],rnd.randrange(3)))
    _batch('NativeGrassBlades',faces,palette,1.75,parent)
    _batch('GrassBladeSunEdges',leaflights,['#a9cd60','#8eb94d','#b1cb65'],1.76,parent)
    broad=[]; broadlight=[]
    for i in range(500):
        x=rnd.uniform(-70,1030);y=rnd.uniform(489,610)
        height=rnd.uniform(32,84);w=rnd.uniform(2.1,5.0)
        bend=rnd.uniform(-.5,.55)*height
        midx=x+bend*.22
        broad.append(([(x-w,y),(x+w,y),(midx+w*.65,y-height*.48),
                       (x+bend,y-height),(midx-w*.35,y-height*.44)],rnd.randrange(6)))
        broadlight.append(([(x,y),(x+w*.32,y),(midx+w*.25,y-height*.48),
                            (x+bend,y-height),(midx,y-height*.45)],rnd.randrange(3)))
    _batch('LargeForegroundBlades',broad,['#7bad3e','#8abb45','#568832','#477a30','#95be4b','#5c8a31'],1.80,parent)
    _batch('LargeForegroundLeafFacets',broadlight,['#a1c251','#91b947','#77aa3b'],1.81,parent)
    # Dark sweeping foreground tufts and ground scribbles provide depth variation.
    shadows=[]
    for i in range(950):
        x=rnd.uniform(-40,1020); y=rnd.uniform(426,560)
        length=rnd.uniform(2,14)*(y-400)/100
        shadows.append(([(x,y),(x+length,y-1),(x+length+5,y-2),(x+2,y-1)],rnd.randrange(4)))
    _batch('GrassGroundStrokes',shadows,['#5a8b35','#497a32','#719c3d','#89aa43'],1.77,parent)


def _airborne_cloth(parent):
    """Observed source122 cloth shapes; static art, excluded from motion approval."""
    blue=[(677,252),(703,244),(713,262),(719,281),(718,307),(720,322),
          (713,319),(710,324),(704,320),(699,323),(697,311),(697,297),
          (694,281),(685,269)]
    _poly('BlueAirborneCloth122',blue,2.0,'#28579f',parent,stroke='#27334b',width=.85)
    _poly('BlueClothFold',[(696,263),(707,259),(713,272),(713,291),(710,309),(704,313),(706,292)],2.02,'#204782',parent)
    _poly('BlueClothWhiteStripe',[(682,258),(707,250),(710,257),(686,265)],2.04,'#dce4e7',parent,stroke='#415877',width=.45)
    _line('BlueClothTieLeft',[(677,252),(671,249),(671,240)],2.03,'#e1e9db',.55,parent)
    _line('BlueClothTieRight',[(703,244),(704,236)],2.03,'#e1e9db',.55,parent)
    yellow=[(570,312),(581,303),(588,314),(599,323),(609,326),(610,339),
            (605,336),(600,335),(591,331),(584,327),(576,320)]
    _poly('YellowAirborneCloth122',yellow,2.0,'#edbc47',parent,stroke='#494044',width=.8)
    _poly('YellowClothFold',[(575,308),(582,308),(589,319),(603,328),(600,334),(586,326)],2.02,'#f8ce5b',parent)
    _poly('YellowClothShadow',[(588,320),(600,325),(607,327),(608,335),(600,332)],2.03,'#bb8228',parent)
    _line('YellowClothTie',[(573,308),(568,302),(569,296)],2.03,'#e8e5ca',.5,parent)
    parent['scope'] = 'Static source122 airborne cloth; flight and folds unapproved.'


def build_environment(include_airborne_flags=False):
    """Add the source122 environment, return ENV_WIDE_092_160_ROOT.

    Coordinates: image(x,y) -> world(x,540-y,z*10); intended orthographic
    camera (480,270,1300), ortho scale960. Environment art depths are -2..2.04.
    No external textures, source plates, actors, or camera are created here.
    Flying cloth is OFF by default: the wide actor module owns those props.
    """
    root = empty(PREFIX+'_ROOT')
    root['source_frame'] = 122
    root['source_range_inclusive_exclusive'] = '92,160'
    root['scope'] = 'Native 2.5D environment only; no bodybuilder, foreground hero, or flying cloth by default.'
    root['reference_use'] = 'Direct visual inspection only; no source-image datablocks.'
    root['art_status'] = 'First environment reconstruction; composite QA pending.'
    root['endpoint_status'] = '92/159 parallax anchored approximately; not pixel verified.'
    groups={name:_group(name,root) for name in ['SKY','DISTANT_ARENA','SCOREBOARD',
             'WALL_RACK','PLATFORM','FIELD','TRACK','AIRBORNE_CLOTH_STATIC122']}
    rnd=random.Random(92122152)
    _sky(groups['SKY'])
    _distant_arena(groups['DISTANT_ARENA'],rnd)
    _scoreboard(groups['SCOREBOARD'])
    _wall_and_rack(groups['WALL_RACK'],rnd)
    _field(groups['FIELD'],groups['TRACK'],rnd)
    _platform(groups['PLATFORM'])
    if include_airborne_flags:_airborne_cloth(groups['AIRBORNE_CLOTH_STATIC122'])
    root['grass_front_occlusion'] = 'Grass z=1.75..1.81; actors at higher depth need local shoe/grass overlap pass.'
    return root


def apply_source_motion(root):
    """Approximate independently observed image-plane parallax, fixed camera.

    No single generic camera pan is applied. Different planes have different
    source-relative translations. These keys are first-pass measured landmarks,
    not a claim that deformation, all pixels, or transient cloth match the clip.
    """
    observations={
      'DISTANT_ARENA':[(92,0,20),(105,0,11),(112,0,6),(122,0,0),(140,13,-3),(152,41,-1),(159,53,-1)],
      'SCOREBOARD':[(92,0,20),(105,0,11),(112,0,6),(122,0,0),(140,15,-6),(152,50,-3),(159,63,-2)],
      'WALL_RACK':[(92,-3,21),(105,-3,12),(112,-2,6),(122,0,0),(140,14,-5),(152,35,-4),(159,45,-4)],
      'PLATFORM':[(92,-6,20),(105,-4,12),(112,-3,6),(122,0,0),(140,28,-1),(152,76,-1),(159,93,-1)],
      'FIELD':[(92,0,21),(105,0,12),(112,0,6),(122,0,0),(140,8,-4),(152,19,-4),(159,25,-4)],
      'TRACK':[(92,-15,20),(105,-10,12),(112,-5,6),(122,0,0),(140,19,-6),(152,53,-7),(159,63,-7)],
    }
    for name,keys in observations.items():
        obj=next(o for o in root.children if o.name==PREFIX+'_'+name)
        for source,x,y in keys:
            obj.location=(x,-y,0)
            obj.keyframe_insert(data_path='location',frame=source)
        obj['motion_status']='Approximate per-plane landmark interpolation; composite endpoints unverified.'
    # Curves are intentionally linear; a later motion pass may replace them.
    for obj in root.children:
        if not obj.animation_data or not obj.animation_data.action:continue
        action=obj.animation_data.action
        if hasattr(action,'fcurves'):curves=list(action.fcurves)
        else:curves=[f for la in action.layers for st in la.strips for bag in st.channelbags for f in bag.fcurves]
        for fc in curves:
            for key in fc.keyframe_points:key.interpolation='LINEAR'
    root['motion_status']='Approximate separate plane parallax installed; default flying cloth is omitted and actor-owned.'
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)


def _standalone(args):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=1
    scene.render.threads_mode='FIXED';scene.render.threads=1
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.world.color=(0,0,0)
    camera=bpy.data.objects.new(PREFIX+'_EnvironmentReviewCamera',bpy.data.cameras.new(PREFIX+'_EnvironmentReviewCamera'))
    bpy.context.collection.objects.link(camera)
    camera.location=(480,270,1300);camera.data.type='ORTHO';camera.data.ortho_scale=960
    camera.data.clip_end=2400;scene.camera=camera
    root=build_environment(args.include_airborne_flags)
    if args.motion:apply_source_motion(root)
    scene.frame_start=92;scene.frame_end=159;scene.frame_set(args.frame)
    if args.blend:
        Path(args.blend).parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.blend).resolve()))
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(Path(args.output).resolve())
    bpy.ops.render.render(write_still=True)
    print('ENVIRONMENT_ONLY_RENDER='+scene.render.filepath)
    print('SCOPE=environment only; no actors; flying cloth omitted by default; endpoints unapproved')


if __name__=='__main__':
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parser=argparse.ArgumentParser()
    parser.add_argument('--frame',type=int,default=122)
    parser.add_argument('--output',required=True)
    parser.add_argument('--blend')
    parser.add_argument('--motion',action='store_true')
    parser.add_argument('--include-airborne-flags',action='store_true')
    _standalone(parser.parse_args(argv))
