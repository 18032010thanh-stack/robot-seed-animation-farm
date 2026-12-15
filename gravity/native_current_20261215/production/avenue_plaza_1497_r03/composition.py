"""Reused city kit: tall left corner, low civic block and open right plaza.

This shot establishes the route of the receding pressure wave. Architecture is
arranged as depth groups around that route; it is not a narrow symmetric alley.
"""
import math
import random
import bpy

def build(A):
    D,T,B,C=A.D,A.T,A.B,A.C
    all_start=set(bpy.data.objects)
    A.sky(1497,1543)
    # Retain the authored cloud kit, with the cool nighttime palette of this cut.
    for ob in list(set(bpy.data.objects)-all_start):
        if ob.name.startswith(('warm_cloud_opening','cloud_lit_upper_edge','cloud_far_upper_edge')):
            if hasattr(ob.data,'materials'):
                ob.data.materials.clear();ob.data.materials.append(D.mat('#294153'))
    sky=set(bpy.data.objects)-all_start
    A.shape('avenue_ground_plane',[(-400,1500),(970,586),(2310,1500)],'#293747',None,z=-91)
    # A distant skyline remains subordinate to the open central vanishing point.
    for j,(q,cols,rows) in enumerate([
        ([(775,304),(839,325),(870,720),(786,842)],7,25),
        ([(846,386),(894,402),(915,694),(869,740)],5,18),
        ([(905,462),(938,470),(947,658),(916,692)],4,14),
        ([(1005,453),(1048,428),(1051,710),(1009,670)],5,17),
        ([(1053,340),(1138,320),(1142,784),(1061,725)],8,25),
        ([(1135,260),(1248,245),(1257,809),(1147,781)],9,29),
        ([(1260,139),(1537,130),(1600,487),(1240,485)],18,25),
        ([(1662,-70),(2030,-163),(2080,528),(1660,506)],22,31)]):
        A.facade('avenue_depth_tower_%02d'%j,q,cols,rows,-89+j*.025,1700+j,False)
    # Ground is visibly split into the long avenue and the civic forecourt.
    plaza=[(1120,822),(2060,841),(2250,1330),(1072,1260)]
    A.shape('civic_open_plaza',plaza,'#334b5e',None,z=-80)
    for j in range(12):
        x=1040+j*115
        A.line('plaza_radial_paving',[(1100+(x-1100)*.12,818),(x,1330)],'#1e2d40',3,z=-79.9)
    for y in [851,881,926,994,1096,1240]:
        A.line('plaza_cross_paving',[(1103,y),(2140,y+18)],'#53667a',2.2,z=-79.85)
    rng=random.Random(1497)
    for j in range(26):
        x=rng.uniform(1180,1980);y=rng.uniform(855,1195);w=rng.uniform(18,80)
        A.shape('plaza_cool_reflection',[(x,y),(x+w,y),(x+w+22,y+15),(x+10,y+15)],'#738b9a',None,z=-79.8,alpha=.27)
    # The road and its two tree rows recede by depth, not by uniformly spaced rows.
    for j in range(12,-1,-1):
        depth=.80**j;y=600+565*depth;half=215*depth
        A.line('avenue_lane_center',[(970,y-29*depth),(970,y-9*depth)],'#c7aa7d',2.4*depth,z=-78+j*.002)
        for side in (-1,1):
            x=970+side*half
            A.line('avenue_walk_edge',[(x,y),(970+side*half*.80,600+(y-600)*.80)],'#7f817c',3*depth,z=-77.9)
            # Light pools lie on the road; lamp heads remain a separate asset.
            
            for ring in range(7):
                k=1-ring*.10
                A.shape('avenue_lamp_pool_soft',D.ellipse(x-side*42*depth,y-4*depth,79*depth*k,27*depth*k),'#b99b67',None,z=-77.8+ring*.003,alpha=.045)
            A.line('avenue_lamp_post',[(x,y),(x,y-83*depth),(x-side*15*depth,y-89*depth)],'#666579',3*depth,z=-68+j*.002)
            A.shape('avenue_lamp_head',D.ellipse(x-side*16*depth,y-89*depth,5*depth,2.4*depth),'#e5c695',None,z=-67.9+j*.002)
            A.tree(x+side*48*depth,y-1*depth,1.05*depth,1900+j*2+side,-67+j*.01)
        for k in (-1,1):
            A.car(970+k*55*depth,y+5*depth,.058*depth,['#585868','#727075'][k>0],False,z=-65+j*.01)
        if j<7:
            for k in range(3):
                A.crowd(970+(k-1)*39*depth,y+22*depth,.20*depth,j*3+k,-63+j*.01)
    # The low wide civic building has a roof, side face and integrated glass lobby.
    right_start=set(bpy.data.objects)
    A.facade('civic_left_return',[(1117,418),(1196,374),(1208,873),(1125,833)],4,19,-73,1720)
    A.shape('civic_roof_plane',[(1117,418),(1196,353),(2032,345),(1950,375)],'#274244',None,z=-72)
    front=[(1196,374),(1950,375),(1957,878),(1208,873)]
    # Reuse the kit's facade palette and grid; office illumination is a narrow
    # horizontal strip inside a pane instead of a bright square filling it.
    A.shape('civic_broad_front_wall',front,'#292c3e',None,z=-71)
    winrng=random.Random(1721)
    for r in range(19):
        for c in range(18):
            lit=winrng.random()<.22
            color=winrng.choice(['#c6b18b','#edcd96','#a2b8c7','#9b8e82']) if lit else winrng.choice(['#252b41','#2b3149','#303449','#373e52'])
            a=(c+.10)/18;b=(c+.90)/18
            v=(r+(.42 if lit else .07))/19;w=(r+(.74 if lit else .93))/19
            D.batch_poly([D.qlerp(front,a,v),D.qlerp(front,b,v),D.qlerp(front,b,w),D.qlerp(front,a,w)],color,-70.99)
    D.flush_batches()
    for c in range(19):A.line('civic_front_upright',[D.qlerp(front,c/18,0),D.qlerp(front,c/18,1)],'#4a4a5a',1.5,z=-70.98)
    # Continuous floor bands make the wide architecture read independently of the sign.
    for j in range(20):
        v=j/19
        A.line('civic_continuous_floor_band',[D.qlerp(front,0,v),D.qlerp(front,1,v)],'#4a4d61',3,z=-70.8)
    lobby=[(1426,666),(1767,668),(1770,865),(1428,863)]
    T.gradient('civic_glass_lobby',lobby,['#225c7d','#315f7d','#1c3e59'],axis='X',low=1426,high=1770,z=-70.5)
    for c in range(10):
        A.line('lobby_glass_mullion',[D.qlerp(lobby,c/9,0),D.qlerp(lobby,c/9,1)],'#8298a2' if c in (2,7) else '#294359',2.3,z=-70.4)
    for r in range(6):A.line('lobby_glass_floor',[D.qlerp(lobby,0,r/5),D.qlerp(lobby,1,r/5)],'#66828f',2,z=-70.4)
    A.line('lobby_court_glyph_frame',[(1507,839),(1507,716),(1692,716)],'#b3cad1',3,z=-70.3)
    C.text('civic_lobby_C','C',1570,802,71,'#c1d1d4',-70.25)
    A.shape('civic_small_red_beacon',D.ellipse(1443,698,7,7),'#b74947',None,z=-70.2)
    A.line('civic_roof_parapet',[(1194,373),(1953,374)],'#8b8581',5,z=-70.1)
    for x in [1285,1817]:
        A.shape('civic_door_light',[(x,843),(x+26,843),(x+26,867),(x,867)],'#c2b88f',None,z=-69.9)
    right=set(bpy.data.objects)-right_start
    # Tall left corner: separate near/front and receding side faces.
    left_start=set(bpy.data.objects)
    A.facade('left_near_office', [(-230,-250),(323,-130),(272,1140),(-250,1320)],7,19,-57,1740,True)
    A.facade('left_glass_front',[(350,-44),(626,-37),(627,980),(277,1190)],9,25,-56,1741)
    A.facade('left_glass_return',[(626,-37),(794,371),(805,871),(627,980)],12,25,-55.9,1742)
    A.line('left_glass_cyan_front_trim',[(352,18),(625,18)],'#56c3d4',10,z=-55.8)
    A.line('left_glass_cyan_return_trim',[(625,18),(790,385)],'#60c9d7',6,z=-55.8)
    for j in range(6):
        x=355+j*47
        A.line('left_roof_upright',[(x,-2),(x,48)],'#697778',3,z=-55.7)
    A.shape('left_street_magenta_sign',[(773,840),(795,842),(795,912),(773,909)],'#b758b4',None,z=-55)
    A.shape('left_street_cyan_sign',[(800,829),(816,831),(816,876),(800,874)],'#64c8cf',None,z=-55)
    left=set(bpy.data.objects)-left_start
    # A few forecourt occupants establish scale, using the frozen crowd kit.
    for j,(x,y) in enumerate([(1265,959),(1444,905),(1662,960),(1874,1020),(1540,1093)]):
        A.crowd(x,y,.23+(y-900)/2400,j+31,-49)
    # Pressure travels away along the avenue, shrinking toward the vanishing point.
    disturbance=set(bpy.data.objects)
    for j in range(5):
        y=690+j*32
        ob=B.soft_glow('receding_pressure_haze',970,y,42+j*8,'#b8d2d8',.07,1)
        ob.location.z=-47+j*.01
    wave=A.group('avenue_pressure_retreat',set(bpy.data.objects)-disturbance,(970,600))
    A.pose(wave,[(1497,970,600,1,0),(1515,970,600,.65,0),(1543,970,600,.08,0)])
    # A slow forward/downward camera move, preserving the street's central axis.
    city=set(bpy.data.objects)-all_start-sky
    camera=A.group('avenue_forward_camera',city,(970,650))
    A.pose(camera,[(1497,970,650,1,0),(1520,970,624,1.10,0),(1543,970,595,1.22,0)])
    return {'objects':len(set(bpy.data.objects)-all_start),'left_objects':len(left),'civic_objects':len(right),'camera':'shared continuous forward/downward projection','native_asset_kit':'opening_lampfight_1456_r01/art.py'}
