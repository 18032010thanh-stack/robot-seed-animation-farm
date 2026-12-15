#!/usr/bin/env python3
"""Native lamp fight, source F1456..1676. No raster production inputs."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();sp=importlib.util.spec_from_file_location('lampfight_native_art',HERE.parent/'art.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
C=A.C;D=A.D;T=A.T;B=A.B;N=A.N;L=A.L;P=A.P

def squeeze():
    # Defocused street lights are analytic native UV meshes.
    T.gradient('two_hand_night_background',[(-300,-300),(2200,-300),(2200,1400),(-300,1400)],['#332c39','#172436'],z=-60)
    for j,(x,y,r) in enumerate([(120,100,165),(470,120,180),(1000,210,130),(1730,300,170),(1810,890,180),(420,960,120)]):
        ob=B.soft_glow('street_bokeh_native',x,y,r,'#b5975e',.44,1);ob.location.z=-55+j*.1
    T.gradient('smooth_close_pole_metal',[(235,1400),(605,1400),(1320,-420),(950,-420)],['#b5a88d','#506374','#283d4e'],axis='X',low=-520,high=250,z=1)
    A.line('smooth_pole_left_edge',[(235,1400),(950,-420)],A.LINE,5,z=2);A.line('smooth_pole_right_edge',[(605,1400),(1320,-420)],A.LINE,5,z=2)
    A.shape('smooth_pole_highlight',[(246,1400),(294,1400),(1009,-420),(961,-420)],'#a5ab9e',None,z=2.1,alpha=.5)
    # Two copies of the proven native close hand are separately posed; source
    # pole geometry is removed from each copy before assembly.
    for j,(cx,cy,sc,angle) in enumerate([(1015,245,.76,-27),(665,815,.71,-27)]):
        before=set(bpy.data.objects);L.compressed_hand(1456,1464,False);new=set(bpy.data.objects)-before
        keep=('protagonist_gripping_hand','hand_cool_cel_shadow','pole_gripping_finger','pole_finger','hand_dorsum','thumb_','native_dorsal')
        for ob in list(new):
            if not ob.name.startswith(keep):bpy.data.objects.remove(ob,do_unlink=True);new.remove(ob)
        C.freeze_geometry(new,1456)
        for ob in new:
            if ob.type=='CURVE':
                for spl in ob.data.splines:
                    for pt in spl.points:
                        rx=pt.co.x+960
                        if rx>1500:pt.co.x+=(rx-1500)*1.8
        h=A.group('separated_hand_'+str(j),new,(800,570));A.pose(h,[(1456,cx,cy,sc,angle),(1459,cx,cy,sc,angle),(1464,cx+(8 if j else -5),cy+(9 if j else -11),sc,angle)])
    scars=set(bpy.data.objects)
    for j,p in enumerate(['M765 503 Q791 571 833 602 L781 646 L771 705','M817 391 L809 467 L845 536 L803 590 L848 655','M706 643 L746 679 L736 749','M843 515 Q889 551 868 585 L850 602']):
        A.line('two_hand_crushed_longitudinal_crease',p,'#1d2f3d',11,z=50+j*.01)
        A.line('two_hand_crease_specular',T.moved(p,-4,-4),'#70808b',3,z=50.1+j*.01)
    A.visible(set(bpy.data.objects)-scars,1461,1464)
    A.short_flash(1460,1460,'#f5f3df',.62,90)
    A.debris(1461,1464,20,(660,320,1110,930),True)

def lift():
    A.shopping_street(1465,1468,'lift');A.fracture(1465,1468,'lift')
    actor,obs=A.protagonist(1465,1468,'front','hold',(465,750),.80)
    pole,po=A.shaft(1465,1468,(-150,725),(1665,460),89,True,z=30);A.pose(pole,[(1465,757.5,592.5,1,0),(1468,746,576,1,0)])
    A.debris(1465,1468,42,(0,310,1990,1030),True);A.papers(1465,1468,22)
    A.shape('foreground_paving_below_curb',[(-200,1050),(2200,895),(2200,1500),(-200,1500)],'#373c50',None,z=99.5)
    for x in range(-200,2400,280):A.line('foreground_paving_perspective',[(x,1010-x*.05),(x+350,1400)],'#222b40',4,z=99.6)
    A.shape('foreground_torn_curbstone',[(-200,920),(2200,798),(2200,895),(-200,1050)],'#62535a',A.LINE,4,z=100)
    for x in range(-100,2100,240):A.line('curbstone_break',[(x,913-x*.052),(x+7,1035-x*.052)],'#282e40',3,z=101)
    A.line('foreground_raised_steel_rail',[(-100,841),(2110,787)],'#2b2b3c',13,z=102)
    for x in [120,680,1230,1750]:A.shape('foreground_rail_stanchion',[(x,840),(x+23,840),(x+18,701),(x-4,703)],'#343448',A.LINE,3,z=103)

def swing():
    bg=set(bpy.data.objects);A.shopping_street(1469,1479,'rear');bg=set(bpy.data.objects)-bg
    A.fracture(1469,1479)
    for mode,a,b,xx in [('rear',1469,1474,952),('side',1475,1477,960),('front',1478,1479,961)]:
        g,obs=A.protagonist(a,b,mode,'hold',(xx,807),.50);A.bound_visible(obs,a,b)
        A.pose(g,[(a,xx,807,.50,3 if mode=='rear' else -3),(b,xx+12,811,.50,-4 if mode=='front' else 0)])
    before=set(bpy.data.objects);pole,po=A.shaft(1469,1479,(1590,835),(-380,460),67,True,z=30);A.pose(pole,[(1469,605,647.5,1,0),(1479,605,647.5,1,0)])
    pivot=A.group('lamp_swing_at_grip',set(bpy.data.objects)-before,(957,714));A.pose(pivot,[(1469,957,714,1,0),(1473,957,714,1,-12),(1476,957,714,.95,-52),(1479,957,714,.93,-114)])
    A.debris(1469,1479,50,(0,580,1920,1080),True);A.papers(1469,1479,26)
    A.spark_burst(465,790,1470,1474,90);A.short_flash(1471,1472,'#fff2c9',.43,150)
    for j in range(28):
        y=230+j*26;ob=A.line('swing_directional_speed_streak',[(-200,y),(2200,y-220)],'#92a8bd',.8+j%3*.5,z=120,alpha=.32);A.visible(ob,1475,1479)
    # Camera orbit is represented by continuous background shift/tilt while
    # the three independently authored views preserve actor silhouette.
    g=A.group('street_orbit_background',bg,(960,540));A.pose(g,[(1469,960,540,1,0),(1475,880,540,1.03,1),(1479,760,540,1.07,-2)])

def impact_swing():
    bg=A.shape('swing_impact_dark',[(-1000,-1000),(3000,-1000),(3000,2000),(-1000,2000)],'#1b2331',None,z=-50)
    ma=bg.data.materials[0];cp=ma.copy();bg.data.materials[0]=cp
    for no in cp.node_tree.nodes:
        if no.type=='EMISSION':
            no.inputs['Color'].default_value=(*D.rgb('#1b2331'),1);no.inputs['Color'].keyframe_insert('default_value',frame=1480);no.inputs['Color'].default_value=(*D.rgb('#d5c8aa'),1);no.inputs['Color'].keyframe_insert('default_value',frame=1481)
    actor,obs=A.protagonist(1480,1481,'front','hold',(646,672),.43)
    for ob in obs:
        if hasattr(ob.data,'materials'):
            ob.data.materials.clear();ob.data.materials.append(D.mat('#eee3bf'))
    p,po=A.shaft(1480,1481,(337,702),(1604,328),41,True,z=55,flash=True);A.pose(p,[(1480,970.5,515,1,0),(1481,988,517,1,0)])
    for ob in po:
        if hasattr(ob.data,'materials'):ob.data.materials.clear();ob.data.materials.append(D.mat('#161f2b'))
    A.radial_streaks(1580,300,1480,1481,count=145,z=3)

def low_road():
    A.sky(1482,1496)
    A.facade('low_left_tower',[(-350,-150),(440,-240),(640,709),(-200,1080)],20,34,-80,1482,True)
    A.facade('low_center_tower',[(500,40),(875,15),(919,700),(540,711)],18,28,-79,1483)
    A.facade('low_right_tower',[(1270,7),(2240,-340),(2150,1080),(1230,716)],28,35,-80,1484)
    A.facade('low_arcade',[(290,420),(1180,328),(1210,698),(350,759)],31,12,-74,1485,True)
    A.shape('wet_low_road',[(-300,675),(2200,675),(2200,1500),(-300,1500)],'#232d41',None,z=-55)
    for x in [-900,-440,30,620,1050,1550,2000,2700]:A.line('low_road_perspective_lane',[(1040+(x-1040)*.04,671),(x,1400)],'#a9a2ab',5,z=-54)
    for y in [720,790,912,1110]:A.line('low_road_crossings',[(-300,y),(2200,y-34)],'#6d6978',4,z=-54)
    for i in range(18):
        x=i*125-100;y=730+(i%5)*65;A.shape('road_reflection_shard',[(x,y),(x+70,y-5),(x+140,y+14),(x+25,y+32)],['#586b85','#a2928c','#52637a'][i%3],None,z=-53)
    for j,(x,y,s,c) in enumerate([(386,864,1.78,'#1f3f3b'),(965,748,.62,'#686270'),(1345,725,.42,'#303943'),(1630,706,.28,'#7e765d')]):
        obs=A.car(x,y,s,c,False,z=-20+j);g=A.group('shockwave_lifted_car',obs,(x,y));A.pose(g,[(1482,x,y,1,0),(1487,x,y,1,0),(1492,x-25,y-35,1,-5),(1496,x-90,y-85,1,-13)])
    # Pressure front is a faceted rising ribbon, with separate dust at road level.
    start=set(bpy.data.objects)
    plume='M0 0 Q-140 -150 -180 -270 Q-244 -382 -220 -488 Q-146 -427 -120 -351 Q-116 -524 -70 -650 Q-16 -558 -4 -414 Q77 -591 151 -642 Q194 -566 149 -427 Q237 -491 302 -445 Q266 -316 182 -210 L325 -15 Z'
    A.shape('native_pressure_front',T.moved(plume,1430,740),'#627c9e',None,z=80)
    for k,p in enumerate(['M0 0 Q-140 -150 -180 -270 Q-244 -382 -220 -488','M-4 -414 Q77 -591 151 -642','M149 -427 Q237 -491 302 -445']):A.line('pressure_front_bright_edge',T.moved(p,1430,740),'#bcc8d4',4,z=81+k*.1)
    pg=A.group('pressure_front_travel',set(bpy.data.objects)-start,(1430,740));A.pose(pg,[(1482,1100,690,.10,0),(1487,1430,740,.62,0),(1490,1700,800,1.85,0),(1494,2300,900,2.4,0),(1496,3000,1000,3,0)]);A.visible(set(bpy.data.objects)-start,1483,1496)
    A.radial_streaks(1100,680,1487,1496,1482,75,100,'#d2d9e2',2)
    fog=A.shape('shockwave_road_dust',[(-200,800),(2200,770),(2200,1400),(-200,1400)],'#abbdd0',None,z=102,alpha=.58);A.visible(fog,1493,1496)
    A.debris(1486,1496,38,(810,300,1860,920),True)

def avenue():
    start=set(bpy.data.objects);A.sky(1497,1543)
    A.shape('avenue_road',[(-500,1500),(960,585),(2900,1500)],'#343c4b',None,z=-84)
    # Specific stepped near blocks frame the vanishing point and lighted avenue.
    for name,q,cols,rows,seed,warm in [
        ('avenue_left_near',[(-360,-250),(180,-80),(375,1270),(-320,1400)],12,23,1497,True),
        ('avenue_left_tall',[(240,-70),(692,20),(780,1160),(345,1270)],19,39,1498,False),
        ('avenue_right_near',[(1180,398),(2110,270),(2150,1280),(1160,1150)],15,42,1499,True),
        ('avenue_right_tall',[(1280,-140),(1760,-260),(1800,440),(1260,483)],22,28,1500,False),
        ('avenue_far_left',[(745,300),(860,330),(866,925),(778,1030)],8,30,1501,False),
        ('avenue_far_right',[(1065,350),(1162,320),(1160,1030),(1066,925)],8,31,1502,False)]:A.facade(name,q,cols,rows,-79,seed,warm)
    for j in range(9):
        y=1005-j*49;w=320*(.74**j);x=960
        A.line('avenue_crosswalk',[(x-w*.65,y+12),(x+w*.65,y+12)],'#6f6f79',1.2,z=-65)
        for k in [-1,1]:
            bx=x+k*w;A.line('avenue_street_lamp',[(bx,y+22),(bx,y-28),(bx+k*8,y-28)],'#756d6f',2,z=-64)
            B.soft_glow('avenue_native_lamp_glow',bx,y-28,55*(.80**j),'#f0c783',.35,1).location.z=-63+j*.01
            A.tree(bx+k*31,y+9,.28*(.80**j),j+k,-62)
        for k in range(3):
            xx=x+(k-1)*w*.32;yy=y+5+k*9;ss=.09*(.83**j)
            A.car(xx,yy,ss,['#4e525d','#716059','#494f62'][k],False,z=-61+j*.01)
    for i in range(20):A.crowd(725+i*27,1113-(i%4)*11,.28,i,-55)
    A.shape('avenue_blue_sign',[(1490,736),(1730,736),(1730,971),(1490,971)],'#2b6789','#70a9c3',4,z=-54)
    C.text('avenue_native_sign_c','C',1572,900,138,'#a6c9d9',-53)
    for x in [320,690]:A.line('cyan_roof_edge',[(x,-30),(x+116,7)],'#68d9e3',7,z=-60)
    # Distant pressure disturbance races away on the road axis.
    for j in range(8):
        ob=B.soft_glow('distant_avenue_pressure',960,740+j*24,100-j*9,'#a6ced8',.13,1);ob.location.z=-48+j*.01
        for f,s,y in [(1497,1,0),(1514,.62,40),(1543,.12,100)]:ob.scale=(s,s,1);ob.location.y=y;ob.keyframe_insert('scale',frame=f);ob.keyframe_insert('location',frame=f)
    g=A.group('avenue_slow_camera_push',set(bpy.data.objects)-start,(960,540));A.pose(g,[(1497,960,540,1,0),(1543,946,515,1.15,0)])

def shoulder_hold():
    bg=set(bpy.data.objects);A.shopping_street(1544,1592,'quiet');city=set(bpy.data.objects)-bg;cg=A.group('quiet_street_camera_height',city,(960,540));A.pose(cg,[(1544,960,660,1,0),(1592,960,660,1,0)]);A.fracture(1544,1592);bg=set(bpy.data.objects)-bg
    A.recolor(bg,1571,1572,.12)
    a,obs=A.protagonist(1544,1592,'side','shoulder',(730,740),.88)
    A.pose(a,[(1544,730,740,.88,0),(1571,780,742,1.02,0),(1572,780,742,1.02,0),(1592,1020,742,1.16,0)])
    p,po=A.shaft(1544,1592,(450,650),(168,-895),106,False,z=27);A.pose(p,[(1544,309,-122.5,1,0),(1571,350,-122.5,1.08,0),(1572,350,-122.5,1.08,0),(1592,563,-122.5,1.16,-1)])
    A.papers(1544,1592,25)
    glow=B.soft_glow('protagonist_last_spotlight',885,620,440,'#eadfc0',.09,1);glow.location.z=60;A.visible(glow,1572,1592)

def alarm_whip():
    cloud=set(bpy.data.objects);A.sky(1593,1676,True);cloud=set(bpy.data.objects)-cloud
    g,obs=A.human_alarm();A.bound_visible(obs,1593,1648)
    # Two-frame back turn precedes the native sweep across the cloud field.
    before=set(bpy.data.objects);D.Z=0;B.rear_hero();turn=set(bpy.data.objects)-before;C.freeze_geometry(turn,670);root=next(o for o in turn if o.name=='rear_hero_followthrough');A.pose(root,[(1649,1000,255,2.35,-12),(1650,1160,60,2.55,-25)]);A.visible(turn,1649,1650)
    skygroup=A.group('cloud_whip_pan',cloud,(960,540));A.pose(skygroup,[(1593,960,540,1,0),(1649,960,540,1,0),(1652,480,180,1.4,-27),(1654,1160,620,1.1,-17),(1655,960,540,1,0),(1676,960,540,1,0)])
    before=set(bpy.data.objects);tower,to=A.portrait_tower(1655,1676,[(1655,500,970,1.05,-20),(1676,260,930,1.08,-17)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    # Different rear view: cropped torso supports a shaft across both shoulders.
    before=set(bpy.data.objects);actor,ao=A.protagonist(1655,1676,'rear','bar',(1210,1230),.89);A.pose(actor,[(1655,1210,1230,.89,0),(1676,1110,1180,.89,0)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    before=set(bpy.data.objects);pole,po=A.shaft(1655,1676,(-180,920),(2040,920),62,False,z=30);A.pose(pole,[(1655,930,920,1,0),(1676,870,870,1,0)])
    bright=set(bpy.data.objects);A.shape('foreground_steel_upper_plane',[(-180,858),(2040,881),(2040,900),(-180,882)],'#bdc6d9',None,z=31.2);A.shape('foreground_steel_main_plane',[(-180,882),(2040,900),(2040,960),(-180,982)],'#727892',None,z=31.1)
    hg=A.group('foreground_steel_planes',set(bpy.data.objects)-bright,(930,920));A.pose(hg,[(1655,930,920,1,0),(1676,870,870,1,0)]);A.visible(set(bpy.data.objects)-before,1655,1676)
    for j in range(22):
        y=-200+j*75;ob=A.line('whip_native_direction_streak',[(-300,y),(2400,y+950)],'#c1d2dd',1.2,z=110,alpha=.45);A.visible(ob,1651,1654)
    A.papers(1593,1676,33)

SHOTS=[(64,1456,1464,squeeze),(65,1465,1468,lift),(66,1469,1479,swing),(67,1480,1481,impact_swing),(68,1482,1496,low_road),(69,1497,1543,avenue),(70,1544,1592,shoulder_hold),(71,1593,1676,alarm_whip)]

def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    sid,a,b,fn=next(s for s in SHOTS if s[0]==shot);fn();D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round(3*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.3
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 1456<=f<=1676 for f in frames):raise ValueError('Lamp fight opening route is1456..1676')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b,fn in SHOTS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        start=time.monotonic();scene=build(args,shot);build_seconds=time.monotonic()-start
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True);receipts.append({'source_frame':f,'shot':shot,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':build_seconds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    sourcepaths=[HERE,HERE.parent/'art.py',HERE.parent/'arm_pose_r04.py',A.ROOT/'opening_lamp_1324_r01/entry.py',A.ROOT/'opening_broadcast_1141_r01/art.py',A.ROOT/'opening_beam_r01/entry.py',A.ROOT/'opening_throw_r01/entry.py',A.ROOT/'opening_necklift_r01/entry.py',A.ROOT/'opening_rooftop_r01/entry.py',A.ROOT/'opening_monument_r01/art.py',A.ROOT/'opening_plaza_r01/entry.py',A.ROOT/'opening_plaza_r01/geometry.py',A.ROOT/'opening_impacts_r01/build_impacts.py']
    receipt={'schema':'gravity-opening-lampfight/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(A.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sourcepaths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'LAMPFIGHT_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('LAMPFIGHT_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))
if __name__=='__main__':main()
