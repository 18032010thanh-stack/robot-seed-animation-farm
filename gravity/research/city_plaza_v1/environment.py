"""Reusable native plaza support for the actual final shot, source33894–34014.

Every visible surface is editable Blender geometry and every contour is an
owned native cylindrical edge. The final view is manually reconstructed as
finite facade solids, crater chunks, foliage lobes, and an aircraft light.
There is no raster input, generated picture, image plane, or whole-film filler.

This is an ENVIRONMENT DIAGNOSTIC. The protagonist's climb/contact/occlusion,
the preceding portrait broadcast and Daybreak scene are explicit missing work.
"""
from __future__ import annotations
import json, math, random
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from research.office_r15.runtime_candidate import illustrated_office_candidate as native
from volumetric.materials import linear_rgba

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
VERSION='GRAVITY_V1_CITY_PLAZA_FINAL_ENVIRONMENT_1'
FRAME_SCOPE=(33894,34014)
REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
PREFIX='PLAZA '

def contract():
    c=json.loads((HERE/'camera_contract.json').read_text())
    if c['frames_inclusive']!=list(FRAME_SCOPE) or c['source_reference_sha256']!=REFERENCE_SHA256:
        raise ValueError('Unrecognized final-shot source')
    return c

def point(x,y,depth=36.):
    # A ray/finite-depth reconstruction guide in a common camera-calibrated
    # native world. All resulting coordinates are stored in meshes, not a
    # render-time view shader. Moving the camera produces real parallax.
    return Vector(((x-960.)*depth/1600.,depth,(540.-y)*depth/1600.))

def paint(name,color,ao=0.):
    mat=native._paint('plaza '+name,color,far=False,ao=ao)
    mat.name=PREFIX+name;mat['gravity_material_version']=VERSION
    return mat

def _materials():
    colors=[('deep contour','151725'),('slab cool face','3d4650'),('slab edge','505a60'),
            ('slab dark facet','2f3440'),('slab warm facet','49464b'),('slab cold facet','39434e'),
            ('soil void','0e1018'),('soil fracture interior','665f45'),
            ('facade blue black','242d45'),('facade beams','3a405a'),('facade fine blue','2d3c5d'),
            ('dark glazing','18243b'),('warm window','d5b98d'),('pale window','f2d6a0'),
            ('blue window','a2c9ef'),('window shade','bda890'),('window occupant','626068'),
            ('foliage warm','d8bf92'),('foliage light','e7cf9e'),('foliage shadow','a58f73'),
            ('foliage middle','c5aa83'),('bark','24262b'),('bark edge','3d3839'),
            ('sun gold','bb8534'),('sun ray light','d4a044'),('sun face','f7e3ae'),
            ('sun mouth','552c30'),('sun teeth','fff6d7'),('sun cheek','d58d70'),
            ('roof green strip','273e48'),('aircraft body','657184'),('aircraft dark','3d4d62')]
    return [paint(n,c) for n,c in colors]

def _object(builder,state,name,role):
    obj=builder.object(state['collection'],PREFIX+name)
    obj['gravity_asset_role']=role;obj['gravity_source_shot']='PART16_048'
    obj['gravity_diagnostic_only']=True
    state['objects'].append(obj)
    return obj

def _poly(builder,coords,depth,mat,outline=None,width=1.2):
    pts=[point(*p,depth) for p in coords]
    builder.face(pts,mat)
    if outline is not None:builder.polyline(pts,width*depth/1600.,outline,True)

def _solid(builder,coords,depth,thickness=.8,front=1,side=3,edge=0,width=1.15,facets=False):
    # Closed irregular solids with front/back caps and all side walls. This is
    # also used for native authored tree crown lobes; no facing image surface.
    pts=[point(*p,depth) for p in coords]
    back=[p+Vector((0,thickness,0)) for p in pts]
    builder.face(list(reversed(back)),side)
    if facets:
        center=sum(pts,Vector())/len(pts);center.y-=.08
        for i in range(len(pts)):
            j=(i+1)%len(pts)
            builder.face([pts[i],pts[j],center],front if i%5 else 5)
    else:builder.face(pts,front)
    for i in range(len(pts)):
        j=(i+1)%len(pts);builder.face([pts[i],back[i],back[j],pts[j]],side)
    if edge is not None:
        builder.polyline(pts,width*depth/1600.,edge,True)
        # A small number of side edges describes thickness, not every internal
        # triangle. Strong projected contours remain subordinate to actors.
        for i in range(0,len(pts),max(1,len(pts)//4)):
            builder.line(pts[i],back[i],width*.55*depth/1600.,edge)
    return pts

def _bilerp(corners,u,v):
    a,b,c,d=corners
    return a.lerp(b,u).lerp(d.lerp(c,u),v)

def _facade(state,name,coords,depth,columns,floors,*,lit=None,seed=0,figure_cells=(),dark=False):
    mats=state['mats'];b=native._Mesh(mats)
    corners=[point(*p,depth) for p in coords]
    back=[p+Vector((0,2.4,0)) for p in corners]
    b.face(corners,8);b.face(list(reversed(back)),8)
    for i in range(4):j=(i+1)%4;b.face([corners[i],back[i],back[j],corners[j]],9)
    rng=random.Random(seed)
    for col in range(columns):
        for row in range(floors):
            u0=(col+.105)/columns;u1=(col+.91)/columns
            v0=(row+.44)/floors;v1=(row+.87)/floors
            material=11
            if lit is None:
                q=rng.random();material=(14 if q<.12 else 12 if q<(.35 if not dark else .17) else 11)
            else:material=lit.get((col,row),11)
            pts=[_bilerp(corners,u,v)+Vector((0,-.035,0)) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
            b.face(pts,material)
            # Recess depth and sill are real geometry, with fine frame width.
            for i in (1,2):j=(i+1)%4;b.face([pts[i],pts[j],pts[j]+Vector((0,.045,0)),pts[i]+Vector((0,.045,0))],10)
            if (col,row) in figure_cells:
                l,r,t,bt=.14,.25,.34,1.
                top=pts[0].lerp(pts[1],l).lerp(pts[3].lerp(pts[2],l),t)
                bottom=pts[0].lerp(pts[1],r).lerp(pts[3].lerp(pts[2],r),bt)
                width=(pts[1]-pts[0]).length*(r-l)
                center=(top+bottom)*.5+Vector((0,-.023,0))
                b.box(center,(width,.027,(bottom-top).length),16)
                head=top+Vector((width*.1,-.03,width*.6))
                ring=[head+Vector((math.cos(k*math.tau/16)*width*.30,0,math.sin(k*math.tau/16)*width*.30)) for k in range(16)]
                b.face(ring,16)
    # The front office has broad drawn beams, tall towers a finer joint rhythm.
    for c in range(columns+1):
        u=c/columns
        p=_bilerp(corners,u,0);q=_bilerp(corners,u,1)
        rad=depth/1600.*(2.25 if name=='broad office facade' else .78)
        b.line(p+Vector((0,-.06,0)),q+Vector((0,-.06,0)),rad,9)
    for r in range(floors+1):
        v=r/floors
        for delta,material,w in ((-.02,9,1.25),(.018,10,.65)):
            a=_bilerp(corners,0,max(0,min(1,v+delta/floors)))+Vector((0,-.06,0))
            c=_bilerp(corners,1,max(0,min(1,v+delta/floors)))+Vector((0,-.06,0))
            b.line(a,c,depth/1600.*w,material)
    obj=_object(b,state,name,'finite native building facade shell')
    obj['gravity_window_columns']=columns;obj['gravity_window_floors']=floors
    return corners

def _build_city(state):
    # Visible layout, not a seeded generic skyline: one broad front facade,
    # a short upper block, a folded high tower and a dense cropped right tower.
    main={
     (0,0):12,(1,0):12,(2,1):14,(0,2):13,(1,2):12,
     (0,3):12,(1,3):12,(3,3):12,(4,3):15,(5,3):13,(8,3):15,
     (0,4):12,(1,4):12,(7,4):12,(9,4):12,
     (0,5):12,(1,5):12,(3,5):15,(4,5):12,(5,5):12,(6,5):14,(7,5):12,
     (6,1):13,(8,1):12,(9,2):12,(3,6):12,(8,6):12}
    corners=_facade(state,'broad office facade',[(560,487),(1308,607),(1430,940),(520,817)],38.,10,7,
                    lit=main,figure_cells=((3,3),(4,3),(5,3),(8,3),(9,4)))
    roof=native._Mesh(state['mats'])
    roof.face([corners[0]+Vector((0,-.07,.14)),corners[1]+Vector((0,-.07,.14)),
               corners[1]+Vector((0,-.07,-.04)),corners[0]+Vector((0,-.07,-.04))],29)
    _object(roof,state,'long green rooftop strip','roof coping')
    _facade(state,'small upper tower',[(980,454),(1174,484),(1205,593),(947,554)],98.,13,6,seed=136)
    _facade(state,'right illuminated tower west',[(1233,360),(1368,208),(1483,810),(1368,827)],64.,7,22,seed=62)
    _facade(state,'right illuminated tower east',[(1368,208),(1447,228),(1611,805),(1483,810)],64.,4,22,seed=73)
    _facade(state,'tall cropped grid tower',[(1330,-250),(2110,-230),(2160,810),(1670,810)],86.,25,41,seed=92,dark=True)
    _facade(state,'left edge tower', [(-265,-100),(-118,-50),(73,316),(-65,580)],78.,8,19,seed=78,dark=True)
    cracks=native._Mesh([paint('distant damaged facade seam','756677')])
    for path in [[(1674,73),(1686,98),(1678,111),(1703,129),(1694,142),(1719,168),(1704,180),(1708,203)],
                 [(1658,176),(1649,191),(1667,211),(1653,230),(1668,252)]]:
        cracks.polyline([point(x,y,85.95) for x,y in path],.023,0)
    _object(cracks,state,'distant thin facade damage','native world facade seam')

def _build_crater(state):
    mats=state['mats'];earth=native._Mesh(mats)
    crest=[(-160,600),(80,683),(260,746),(430,772),(600,824),(760,868),(920,912),
           (1070,926),(1260,882),(1420,862),(1590,853),(1770,805),(2100,700),(2150,1350),(-160,1350)]
    _solid(earth,crest,37.5,2.7,front=6,side=6,edge=None)
    fracture_paths=[
      [(-70,827),(100,856),(181,906),(311,862),(423,911),(584,928),(653,993),(774,973),(888,1016)],
      [(100,856),(133,795),(166,760)],[(181,906),(174,970),(259,1037),(241,1110)],
      [(311,862),(315,798)],[(423,911),(419,1003),(353,1052)],
      [(584,928),(585,861)],[(653,993),(620,1109)],[(774,973),(760,900)],
      [(888,1016),(984,1066),(1063,1019),(1199,1048),(1270,974),(1385,1000),(1484,941),(1640,986),(1811,924),(1964,968)],
      [(1199,1048),(1202,1130)],[(1270,974),(1265,914)],[(1385,1000),(1400,1110)],
      [(1484,941),(1495,873)],[(1640,986),(1650,1080)],[(1811,924),(1800,846)],
      [(198,1170),(363,1143),(461,1211),(613,1158),(738,1219),(855,1176),(1016,1223)],
    ]
    for path in fracture_paths:
        earth.polyline([point(x,y,37.39) for x,y in path],.135,7)
    _object(earth,state,'fractured dark crater bank','closed crater earth with branching fracture walls')
    slabs=[
     ('left broken lip',[(-130,583),(6,617),(122,692),(145,760),(123,801),(-40,841),(-150,796)],35.8),
     ('left rim under tree',[(4,637),(129,687),(291,717),(276,771),(144,759),(48,728)],36.9),
     ('left rim lit return',[(300,744),(390,743),(456,775),(466,824),(376,838),(293,803)],36.7),
     ('left rear rim',[(447,771),(534,791),(547,782),(601,812),(653,814),(642,869),(566,874),(461,840)],37.),
     ('center upper rim',[(740,808),(855,833),(906,819),(925,847),(923,881),(869,906),(752,873)],36.7),
     ('central left thrust slab',[(642,858),(687,816),(756,893),(858,939),(861,979),(760,989),(682,958),(637,928)],35.7),
     ('central right slab',[(895,929),(944,908),(977,895),(1007,843),(1098,833),(1112,855),(1110,902),(1132,978),(1087,1007),(1007,986),(940,987),(899,969)],36.),
     ('sun support',[(924,858),(943,846),(972,863),(982,888),(946,909),(924,894)],34.6),
     ('right small rim',[(1124,867),(1172,864),(1219,846),(1235,887),(1228,915),(1132,921)],36.7),
     ('right raised rim chunk',[(1216,835),(1266,819),(1318,850),(1328,879),(1281,905),(1236,886)],36.9),
     ('right rear rim',[(1327,847),(1398,831),(1475,816),(1496,828),(1452,871),(1419,884),(1336,880)],37.2),
     ('right broad rim',[(1337,890),(1420,886),(1450,864),(1511,868),(1516,918),(1447,945),(1342,935)],35.9),
     ('right large thrust slab',[(1453,867),(1547,788),(1596,845),(1660,856),(1677,945),(1631,999),(1589,1042),(1530,981)],35.6),
     ('far right rim',[(1599,855),(1712,812),(1760,821),(1839,779),(1988,750),(1988,810),(1868,855),(1753,884),(1659,898)],36.7),
     ('far right foreground slab',[(1746,873),(1854,850),(1970,862),(2059,920),(2012,997),(1868,988),(1732,959)],35.4),
     ('lower left huge fragment',[(-95,1112),(49,980),(193,928),(271,1038),(311,1138)],31.8),
     ('lower center rim',[(357,989),(464,1011),(621,1043),(625,1116),(510,1123),(390,1080)],33.3),
     ('lower central shard',[(861,970),(897,992),(919,1043),(875,1072),(837,1053)],31.5),
     ('lower right rim',[(868,1025),(963,1012),(1097,1048),(1188,1093),(1093,1135),(952,1101),(864,1073)],32.8),
    ]
    for index,(name,path,depth) in enumerate(slabs):
        b=native._Mesh(mats)
        front=_solid(b,path,depth,.9,front=1,side=3,facets='thrust' in name or name=='central right slab')
        # A beveled crest and sparse cracks, all on the owning piece.
        for i in range(min(len(front)-1,3)):
            p,q=front[i],front[i+1];b.line(p+Vector((0,-.015,0)),q+Vector((0,-.015,0)),.018,2)
        if 'rim' in name:
            p,q=front[0],front[1]
            for t in (.22,.50,.78):
                a=p.lerp(q,t)+Vector((0,-.024,0));b.line(a,a+Vector((.02,.002,-.80)),.012,0)
        if name=='central right slab':
            _poly(b,[(1008,855),(1099,847),(1061,908),(954,970),(929,963)],depth-.035,4)
            for path2 in [[(902,968),(1007,948),(1087,1004)],[(1007,948),(1019,987)],[(1007,948),(940,983)]]:
                b.polyline([point(x,y,depth-.055) for x,y in path2],.018,0)
        obj=_object(b,state,name,'closed fractured concrete slab')
        obj['gravity_native_solid_thickness_m']=.9

def _build_tree(state):
    b=native._Mesh(state['mats'])
    # Distinct forked visible trunk, leaning below the tan crown.
    branches=[([(235,756),(264,681),(298,611),(316,544)],.24),
              ([(249,701),(211,630),(194,556),(164,504)],.17),
              ([(251,717),(322,670),(389,624),(420,564)],.19),
              ([(280,747),(357,701),(408,662)],.14)]
    for path,width in branches:b.polyline([point(x,y,39.3) for x,y in path],width,21)
    _object(b,state,'forked dark tree trunk','articulated native branch geometry')
    crowns=[
      ('back lower',[(218,529),(301,502),(382,511),(432,543),(486,584),(532,638),(541,688),(509,738),(449,772),(379,751),(316,734),(250,686),(207,619)],40.2),
      ('left', [(-90,463),(-22,449),(12,424),(61,433),(95,410),(144,431),(181,455),(199,505),(185,545),(194,580),(151,609),(100,624),(69,609),(13,617),(-35,590),(-79,552)],39.5),
      ('upper',[(133,388),(155,345),(188,323),(225,332),(261,315),(309,323),(345,315),(374,343),(394,374),(377,412),(344,435),(307,451),(261,446),(224,467),(183,449),(152,419)],40.),
      ('right rear',[(344,423),(390,416),(423,432),(455,430),(483,456),(517,467),(535,501),(519,539),(538,572),(518,607),(473,622),(436,613),(405,591),(377,561),(353,514)],40.),
      ('right near',[(409,500),(452,487),(498,501),(526,522),(548,549),(543,578),(568,602),(556,637),(538,661),(501,681),(461,690),(424,671),(395,649),(383,609),(392,568)],39.1),
      ('center',[(218,398),(260,385),(292,381),(330,393),(364,395),(394,416),(419,440),(439,471),(445,505),(464,530),(447,558),(441,584),(408,605),(369,604),(335,594),(304,603),(276,584),(243,580),(222,551),(200,526),(196,489),(207,457),(195,432)],38.8),
    ]
    rng=random.Random(2210)
    for name,raw,depth in crowns:
        # Authored lobes own their jagged silhouettes; small deterministic
        # contour chips break a geometric oval without a generic sphere tree.
        path=[]
        for i,p in enumerate(raw):
            q=raw[(i+1)%len(raw)];path.append(p)
            if i%3!=1:path.append(((p[0]+q[0])*.5+rng.uniform(-8,8),(p[1]+q[1])*.5+rng.uniform(-5,5)))
        t=native._Mesh(state['mats']);pts=_solid(t,path,depth,1.2,front=17,side=19,width=1.45)
        cx=sum(x for x,y in path)/len(path);cy=sum(y for x,y in path)/len(path)
        # Connected underside shade patches reflect the actual clustered tan
        # masses; varied native facets share the crown surface depth.
        low=[p for p in path if p[1]>cy]
        if len(low)>4:
            patch=low+[(cx+15,cy+20),(cx-30,cy+35)]
            _poly(t,patch,depth-.035,19)
        highlight=[(cx+(x-cx)*.67,cy+(y-cy)*.67-12) for x,y in path]
        _poly(t,highlight,depth-.055,18)
        # Surface-confined leaf scratches, small pointed polygons and open
        # contours. They are decorative native art, never a source texture.
        def inside(x,y):
            odd=False
            for (ax,ay),(bx,by) in zip(path,path[1:]+path[:1]):
                if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:odd=not odd
            return odd
        minx,maxx=min(p[0] for p in path),max(p[0] for p in path)
        miny,maxy=min(p[1] for p in path),max(p[1] for p in path)
        for i in range(22):
            for _ in range(100):
                x,y=rng.uniform(minx,maxx),rng.uniform(miny,maxy)
                if inside(x,y):break
            else:raise RuntimeError('Authored crown surface has no interior')
            center=point(x,y,depth-.08)
            length=rng.uniform(.12,.31);height=rng.uniform(.035,.09);ang=rng.uniform(-.8,.8)
            u=Vector((math.cos(ang),0,math.sin(ang)));v=Vector((-math.sin(ang),0,math.cos(ang)))
            leaf=[center-u*length,center+v*height,center+u*length,center-v*height*.55]
            if i%5==0:t.face(leaf,19)
            t.polyline(leaf,.012,0,True)
        # Unequal black branch-fracture strokes around selected lobe corners.
        for i in range(1,len(pts)-1,9):
            p=pts[i]+Vector((0,-.07,0));q=p.lerp(point(cx,cy,depth-.07),.23)
            t.face([p,q,q+Vector((.09,0,-.035))],0)
        _object(t,state,'tan crown '+name,'closed authored foliage lobe with native surface marks')

def _build_sky(state):
    # OFFICE's material/geometry vocabulary is reused, with source final-shot
    # colors and cloud layout. Clouds have thickness and fixed world placement.
    sky=paint('night sky','23364f');t=sky.node_tree;emit=t.nodes['Illustrated camera pigment']
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    geom=t.nodes['World surface geometry'];sep=native._node(t,'ShaderNodeSeparateXYZ','Plaza sky height')
    t.links.new(geom.outputs['Position'],sep.inputs[0]);mix=native._node(t,'ShaderNodeMixRGB','Night height gradient')
    ramp=native._node(t,'ShaderNodeMapRange','High sky falloff');ramp.clamp=True
    ramp.inputs['From Min'].default_value=-60;ramp.inputs['From Max'].default_value=100
    mix.inputs[1].default_value=linear_rgba('2b405b');mix.inputs[2].default_value=linear_rgba('15243b')
    t.links.new(sep.outputs['Z'],ramp.inputs['Value']);t.links.new(ramp.outputs['Result'],mix.inputs[0]);t.links.new(mix.outputs[0],emit.inputs['Color'])
    b=native._Mesh([sky]);b.box((0,300,0),(1400,10,1100));_object(b,state,'finite night sky shell','native world sky volume')
    cloud_mats=[paint('cloud deep','142238'),paint('cloud middle','1a2b43'),paint('cloud rim','223750')]
    cloud_paths=[
      [(-700,-270),(1810,-260),(1740,-40),(1450,80),(1400,154),(1226,235),(1102,265),(971,315),(785,310),(655,287),(546,228),(415,190),(228,157),(41,64),(-190,35)],
      [(-400,17),(-161,72),(-39,128),(119,157),(218,216),(335,268),(421,332),(377,372),(241,360),(81,328),(-58,350),(-244,271)],
      [(1350,259),(1533,181),(1724,216),(1900,196),(2210,195),(2280,559),(1887,510),(1697,496),(1543,397)],
      [(527,359),(573,361),(614,385),(591,402),(556,396),(536,381)],
    ]
    for i,path in enumerate(cloud_paths):
        b=native._Mesh(cloud_mats);_solid(b,path,230+i*4,7.,front=i%2,side=i%2,edge=None)
        _object(b,state,'night cloud mass '+str(i),'closed native dark cloud mass')

def _build_sun(state):
    b=native._Mesh(state['mats']);cx,cy,dep=959,865,34.
    rays=[]
    for i in range(24):
        a=math.tau*i/24;r=10.5 if i%2==0 else 6.8
        rays.append((cx+math.cos(a)*r,cy+math.sin(a)*r))
    _solid(b,rays,dep,.07,front=24,side=23,width=.65)
    face=[(cx+math.cos(i*math.tau/32)*5.7,cy+math.sin(i*math.tau/32)*5.7) for i in range(32)]
    _poly(b,face,dep-.03,25,outline=0,width=.38)
    for sign in (-1,1):
        b.polyline([point(cx+sign*2.1+dx,cy-1.4+dy,dep-.055) for dx,dy in [(-1.25,.6),(0,0),(1.1,.6)]],.007,0)
        _poly(b,[(cx+sign*3.8-.7,cy+.4),(cx+sign*3.8+.7,cy+.4),(cx+sign*3.8+.8,cy+1.15),(cx+sign*3.8-.7,cy+1.15)],dep-.055,28)
    _poly(b,[(cx-3.4,cy+.6),(cx+3.4,cy+.6),(cx+2.3,cy+3.65),(cx+.5,cy+4.15),(cx-1.8,cy+3.4)],dep-.06,26,outline=0,width=.3)
    _poly(b,[(cx-2.9,cy+.8),(cx+2.9,cy+.8),(cx+2.25,cy+1.8),(cx-2.3,cy+1.8)],dep-.075,27)
    _object(b,state,'discarded laughing sun emblem','closed native branded sun object')

def _build_aircraft(state):
    b=native._Mesh(state['mats']);depth=68.
    _solid(b,[(817,476),(833,470),(850,470),(858,475),(905,477),(923,481),(907,486),(849,484),(831,484)],depth,.6,front=30,side=31,width=.7)
    for path in [[(849,473),(850,465),(869,465)],[(816,477),(813,484),(831,487)],[(838,488),(843,492),(895,493)]]:
        b.polyline([point(x,y,depth-.15) for x,y in path],.045,31)
    _object(b,state,'small airborne camera craft','source-specific native aircraft silhouette')
    for name,coords,color,radius,strength in [('white spotlight',(874,496), 'ffffff',1.05,10.),
                                             ('red indicator',(852,476),'db5563',.22,5.),
                                             ('small running light',(831,486),'d9e5ff',.13,5.)]:
        mat=paint(name,color);mat.node_tree.nodes['Illustrated camera pigment'].inputs['Strength'].default_value=strength
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=radius,location=point(*coords,depth-.7))
        obj=bpy.context.object;obj.name=PREFIX+name
        for coll in list(obj.users_collection):coll.objects.unlink(obj)
        state['collection'].objects.link(obj);obj.data.materials.append(mat)
        obj['gravity_native_geometry']=True;obj['gravity_reference_pixels']=0;obj['gravity_diagnostic_only']=True
        state['objects'].append(obj)

def _build_rain(state):
    mat=native._soft_alpha_paint('plaza sparse rain','a9b8cc',.20);mat.name=PREFIX+'sparse rain'
    rng=random.Random(9924)
    for i in range(42):
        depth=rng.uniform(24,92);x=rng.uniform(-300,2220);y=rng.uniform(-400,1450)
        p=point(x,y,depth);length=rng.uniform(.18,.65)
        b=native._Mesh([mat]);b.line((0,0,0),(.012,.004,-length),rng.uniform(.002,.007),0,4)
        obj=_object(b,state,'rain streak '+str(i),'native world rain segment')
        state['rain'].append((obj,p,rng.uniform(.04,.10),rng.uniform(15,30)))

def build(scene):
    c=contract();collection=bpy.data.collections.new(PREFIX+'FINAL environment diagnostic')
    scene.collection.children.link(collection)
    state={'scene':scene,'collection':collection,'contract':c,'mats':_materials(),'objects':[],'rain':[]}
    data=bpy.data.cameras.new(PREFIX+'physical camera');data.sensor_width=36.;data.sensor_fit='HORIZONTAL';data.clip_start=.03;data.clip_end=1600
    cam=bpy.data.objects.new(PREFIX+'physical camera',data);collection.objects.link(cam);scene.camera=cam;state['camera']=cam
    for factory in (_build_sky,_build_city,_build_crater,_build_tree,_build_sun,_build_aircraft,_build_rain):factory(state)
    # Owned construction anchors are native Empty objects, never rendered
    # substitutes for the missing protagonist or for a complete scene.
    for name,(x,y,depth) in c['authored_anchors'].items():
        obj=bpy.data.objects.new(PREFIX+'anchor '+name,None);collection.objects.link(obj);obj.location=point(x,y,depth)
        obj.hide_render=True;obj['gravity_manual_source_landmark']=True
    for frame in range(FRAME_SCOPE[0],FRAME_SCOPE[1]+1):set_frame(state,frame,keyframe=True)
    for action in bpy.data.actions:
        for fcurve in action.fcurves:
            for p in fcurve.keyframe_points:p.interpolation='LINEAR'
    return state

def set_frame(state,frame,keyframe=False):
    if not FRAME_SCOPE[0]<=frame<=FRAME_SCOPE[1]:raise ValueError('Only PART16_048 final pullback exists here')
    values=native._camera_values(state['contract'],frame);right,up,forward=native._camera_basis(values)
    cam=state['camera'];cam.location=values['position'];cam.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler();cam.data.lens=values['lens_mm']
    if keyframe:
        cam.keyframe_insert(data_path='location',frame=frame);cam.keyframe_insert(data_path='rotation_euler',frame=frame);cam.data.keyframe_insert(data_path='lens',frame=frame)
    for obj,origin,speed,period in state['rain']:
        z=origin.z-((frame-FRAME_SCOPE[0])*speed)%period
        obj.location=(origin.x,origin.y,z)
        if keyframe:obj.keyframe_insert(data_path='location',frame=frame)
    return {'frame':frame,'source_shot':'PART16_048','scope':'ENVIRONMENT_DIAGNOSTIC_ONLY','primary_actor_present':False}

def validate(state):
    meshes=[o.data for o in state['objects'] if o.type=='MESH'];unique={m.name:m for m in meshes}
    external=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    texture_nodes=[n.name for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    if external or texture_nodes:raise RuntimeError('Unexpected image input in native plaza')
    return {'status':'ENVIRONMENT_BUILD_ONLY_NOT_SCENE_APPROVAL','native_mesh_objects':len(meshes),
            'unique_meshes':len(unique),'unique_vertices':sum(len(m.vertices) for m in unique.values()),
            'unique_polygons':sum(len(m.polygons) for m in unique.values()),'source_image_inputs':len(external),
            'image_texture_nodes':len(texture_nodes),'existing_office_geometry_material_primitives_reused':True,
            'native_ground_crater_and_building_solids':True,'primary_protagonist_present':False,
            'source_shot':'PART16_048','implemented_environment_frames':list(FRAME_SCOPE),
            'fountain_or_broadcast_substituted':False,'rendered_local_frames':0}
