#!/usr/bin/env python3
"""Native window, portrait tower and roof throw, source F1677..1834."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();sp=importlib.util.spec_from_file_location('towerthrow_art',HERE.parent/'art.py');H=importlib.util.module_from_spec(sp);sp.loader.exec_module(H)
A=H.A;C=H.C;D=H.D;T=H.T;B=H.B;N=H.N;P=H.P;LINE=H.LINE

def window_arrival():
    # Camera starts wide on the empty facade; the hero flies in from the right,
    # turns toward the glass, and the camera settles into the cracked close view.
    start=set(bpy.data.objects);H.blue_window(1677,1706,False)
    D.draw('window_right_wide_wall',[(2160,-1000),(4000,-1000),(4000,2200),(2160,2200)],'#202d4b',None,z=94)
    for x in [-1876,-814]:
        D.draw('window_repeated_left_post',[(x,-800),(x+180,-800),(x+153,1800),(x-30,1800)],'#14233d',LINE,3,z=90)
        C.line('window_repeated_post_edge',[(x+177,-800),(x+150,1800)],'#6b6474',3,z=91)
    # Entering front view is authored separately from the back/profile contact.
    h,obs=H.arrival_hero(1682,1685)
    C.pose(h,[(1682,2460,380,.90,0),(1683,1830,380,.95,0),(1684,1000,390,1.02,0),(1685,1010,410,1.12,-4)])
    A.bound_visible(obs,1682,1685)
    # Flight trail follows the right-to-left arrival; it is native transparent geometry.
    trail=D.draw('window_approach_light_trail',[(900,760),(2600,460),(2600,478),(900,777)],'#ffe8b8',None,z=-25,alpha=.62);C.visible(trail,1683,1687)
    h,obs=H.profile_hero(1686,1706);C.pose(h,[(1686,820,880,.82,-4),(1688,820,840,.95,0),(1706,820,840,1.02,0)]);A.bound_visible(obs,1686,1706)
    world=C.group('window_native_camera_move',set(bpy.data.objects)-start,(960,540))
    C.pose(world,[(1677,734,475,.47,0),(1680,734,475,.47,0),(1682,960,540,.47,0),(1685,960,540,.63,0),(1688,960,540,1,0),(1706,960,540,1.15,0)])

def skyline():
    A.sky(1707,1742,True);start=set(bpy.data.objects)
    A.portrait_tower(1707,1742,[(1707,990,720,.83,0),(1742,990,720,.83,0)])
    rng=random.Random(1707)
    for j in range(27):
        x=-250+j*92;y=640+rng.uniform(-60,150);w=rng.uniform(80,150)
        A.facade('skyline_foreground_block',[(x,y),(x+w,y),(x+w,1400),(x,1400)],max(4,int(w/18)),22,-30+j*.01,1707+j,j%7==0)
    # Civic clock tower sits in front of the portrait block, source landmark.
    D.draw('city_clock_tower',[(804,880),(804,722),(915,722),(915,880)],'#6e828c',LINE,2,z=-20)
    D.draw('city_clock_roof',[(784,728),(860,598),(933,728)],'#7893a1',LINE,2,z=-19)
    D.draw('city_clock_face',D.ellipse(861,750,21,21),'#e3e1c5',None,z=-18)
    C.line('city_clock_hands','M861 734 L861 752 L872 757','#4b6477',3,z=-17)
    # Tall stepped needle on the right, authored native glass bands.
    for j,(x,y,w,h) in enumerate([(1590,570,115,750),(1609,410,80,180),(1624,279,50,150),(1638,180,22,120)]):
        A.facade('stepped_needle_segment',[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],5,14,-25+j*.01,1750+j)
    C.line('stepped_needle_antenna',[(1649,180),(1649,100)],'#a1b5bd',3,z=-20)
    g=C.group('skyline_slow_camera_push',set(bpy.data.objects)-start,(960,600));C.pose(g,[(1707,960,600,1,0),(1742,960,600,1.34,0)])

def portrait_close():
    T.gradient('close_portrait_night',[(-1000,-1000),(3000,-1000),(3000,2000),(-1000,2000)],['#202a3d','#10182b'],z=-150)
    H.fine_portrait_tower(1743,1764,[(1743,-289,2076,4.9,-5),(1764,-660,2416,6.4,-5)])

def roof_walk():
    H.rooftop(1765,1778)
    H.rooftop_actor(1765,1778,'front',[(1765,1020,580,.70,0),(1778,1070,650,.82,0)])
    H.bright_shaft(1765,1778,[(1765,1000,235,1,0),(1778,1000,259,1.06,0)])
    A.papers(1765,1778,22)

def face_close():
    H.rooftop(1779,1792)
    # Same circular head, with facial features pivoting left as the face turns.
    hs=C.protag_head(1739,1792,960,500,212,False);C.freeze_geometry(hs,1779)
    for ob in hs:
        if any(k in ob.name for k in ['eye','brow','mouth','glint']):
            ob.location.x-=35;ob.keyframe_insert('location',frame=1779);ob.location.x+=25;ob.keyframe_insert('location',frame=1792)
    h=C.group('roof_close_head_camera',hs,(960,500));C.pose(h,[(1779,1100,405,3.65,0),(1792,1080,405,3.65,0)])
    # Bent elbow and forearm on the near side remain between the lens and face.
    D.draw('close_raised_arm','M205 -300 Q241 -121 338 74 L450 39 L583 307 Q684 520 746 718 L750 1200 L465 1200 L472 968 Q361 862 317 728 Q267 574 255 366 L188 197 Q163 -10 205 -300 Z','#d7d1df',LINE,16,z=90)
    D.draw('close_arm_cool_shadow','M570 277 Q684 520 746 718 L750 1200 L645 1200 L659 841 L624 694 L570 517 L495 284 Z','#a29aaf',None,z=91)
    C.line('close_forearm_inner_tendon','M456 561 Q468 722 525 810 L582 881','#92869f',12,z=92)
    C.line('close_elbow_fold','M474 966 L566 968',LINE,13,z=92)
    C.line('close_arm_warm_edge','M217 -200 Q213 153 271 315 Q277 568 330 727 Q368 847 470 958','#e3c191',7,z=93)
    for k in range(5):
        C.line('head_motion_tick',[(1810+k*19,62+k*45),(1870+k*19,40+k*45)],'#b1b8ca',1.1,z=94,alpha=.28)

def release_actor():
    # First state holds the shaft. After contact is released the native upper
    # arms pivot while new forearms settle into the recoiling stance.
    first,last=1793,1819
    rear,ro=H.rooftop_actor(first,1808,'rear',[(1793,1200,578,.45,0),(1807,1200,570,.47,0),(1808,1280,570,.47,0)]);A.bound_visible(ro,first,1808)
    g,obs=H.rooftop_actor(1809,last,'front',[(1809,1260,600,.48,3),(1811,1220,600,.48,-7),(1819,1090,580,.48,8)]);A.bound_visible(obs,1809,last)
    H.crouch_legs(g,obs,1809,last)
    obs={o for o in bpy.data.objects if o==g or o.parent==g or o.parent and o.parent.parent==g}
    prefixes=('protag_near_arm','protag_far_arm','native_curled_gripping_hand','grip_finger_knuckle','protag_arm_warm_rim','protag_armband','protag_band','protag_band_ribbon')
    for ob in list(obs):
        if ob.name.startswith(prefixes):bpy.data.objects.remove(ob,do_unlink=True)
    start=set(bpy.data.objects);D.Z=28
    left0='M891 494 Q870 480 865 451 L839 361 L851 263 L881 267 L879 359 L915 445 L916 485 Z'
    left1='M891 494 Q870 510 872 544 L860 600 L836 628 L840 654 L870 656 L905 623 Q918 588 919 555 L916 494 Z'
    right0='M1034 490 Q1069 480 1081 448 L1105 360 L1086 264 L1055 270 L1061 356 L1022 436 L1016 480 Z'
    right1='M1034 490 Q1054 500 1062 531 L1075 587 L1104 635 L1085 661 L1049 610 L1026 565 L1016 480 Z'
    D.Z=44
    N.morph('release_native_near_arm',{first:left0,1808:left0,1811:left1,last:left1},'#d1cbd9',LINE,4,120)
    D.Z=28
    N.morph('release_native_far_arm',{first:right0,1808:right0,1811:right1,last:right1},'#c3bdcf',LINE,4,120)
    for j,(a,b,aa) in enumerate([((866,263),(847,642),-15),((1071,264),(1090,647),20)]):
        hand=A.small_hand(*a,.48,aa,z=37);h=C.group('release_native_hand_follow',hand,a)
        C.pose(h,[(first,*a,1,0),(1808,*a,1,0),(1811,*b,1,-aa),(last,*b,1,-aa)])
    new=set(bpy.data.objects)-start
    A.bound_visible(new,1809,last)
    root=C.group('release_explicit_arm_poses',new,(960,700));root.parent=g
    root.location=(0,0,0)

    return g,set(bpy.data.objects)

def roof_release():
    bg=H.rear_rooftop(1793,1819)
    wall_start=set(bpy.data.objects)
    wall=D.draw('roof_service_block',[(1570,390),(2400,-90),(2400,870),(1570,650)],'#a6a4af',LINE,3,z=-8)
    C.visible(set(bpy.data.objects)-wall_start,1793,1810)
    cam=C.group('roof_release_background_camera',bg,(960,540));C.pose(cam,[(1793,960,540,1,0),(1807,960,540,1,0),(1811,890,540,1.08,0),(1819,960,540,1,0)])
    release_actor()
    shaft,obs=H.bright_shaft(1793,1819,[(1793,1000,350,1,0),(1808,1000,350,1,0),(1810,1000,340,1.03,0),(1811,-1800,75,1.06,0),(1813,-4600,-400,1.2,0)])
    A.bound_visible(obs,1793,1813)
    A.papers(1793,1819,34)
    # Traced flight lines are independently authored curves, never raster motion.
    for j in range(26):
        y=110+j*29;ob=C.line('throw_rapid_horizontal_streak',[(-400,y),(2350,y-50)],'#bed4e2',.45+j%3*.25,z=120,alpha=.18);C.visible(ob,1809,1814)
    for j in range(1):
        ob=C.line('release_air_arc',D.ellipse(1270,680,215+j*25,85+j*9,-20,64),'#d4d9df',1.5,z=121,alpha=.46);C.visible(ob,1811,1817)

def tracking():
    A.sky(1820,1834,True)
    H.fine_portrait_tower(1820,1834,[(1820,450,1440,2.25,-6),(1827,-40,1780,3.65,-5),(1834,-518,2400,6,-5)])
    # Projectile is modeled in perspective as a near concrete base and a long
    # tapered faceted tube converging on the golden facade.
    start=set(bpy.data.objects);D.Z=30
    D.draw('tracking_concrete_base',[(755,1140),(1110,1050),(1230,1320),(800,1400)],'#625d70',LINE,5)
    D.draw('tracking_base_top',[(755,1140),(833,1050),(1060,1000),(1110,1050)],'#8d8390',LINE,4)
    D.draw('tracking_base_right',[(1110,1050),(1230,1320),(1290,1230),(1180,1020)],'#3b3e56',LINE,4)
    for j in range(7):
        x=790+j*50;C.line('tracking_rebar',[(x,1170),(x-20,1380),(x+20,1440)],'#252b40',7)
    shaft,obs=A.shaft(1820,1834,(937,1014),(1060,480),24,False,z=42);C.pose(shaft,[(1820,998.5,747,1,0),(1834,998.5,747,1,0)])
    g=C.group('native_projectile_perspective',set(bpy.data.objects)-start,(960,900));C.pose(g,[(1820,-300,920,2.5,-31),(1824,600,950,1.6,-14),(1828,945,960,1.03,0),(1834,1040,880,.77,0)])
    A.radial_streaks(1040,480,1820,1827,seed=1820,count=60,z=120,color='#c7d9e1',width=.45)
    for ob in bpy.data.objects:
        if ob.name.startswith('radial_native'):
            pass

SHOTS=[(72,1677,1706,window_arrival),(73,1707,1742,skyline),(74,1743,1764,portrait_close),(75,1765,1778,roof_walk),(76,1779,1792,face_close),(77,1793,1819,roof_release),(78,1820,1834,tracking)]

def build(args,shot):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.actions):
        for item in list(block):
            if item.users==0:block.remove(item)
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    sid,a,b,fn=next(s for s in SHOTS if s[0]==shot);fn();D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round(2*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.3
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 1677<=f<=1834 for f in frames):raise ValueError('Tower throw route1677..1834')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b,fn in SHOTS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        start=time.monotonic();scene=build(args,shot);build_seconds=time.monotonic()-start
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True);receipts.append({'source_frame':f,'shot':shot,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':build_seconds,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'OPEN{shot:03d}_NATIVE.blend'))
    paths=[HERE,HERE.parent/'art.py',H.ROOT/'opening_lampfight_1456_r01/entry.py',H.ROOT/'opening_lampfight_1456_r01/art.py',H.ROOT/'opening_lampfight_1456_r01/arm_pose_r04.py',H.ROOT/'opening_lamp_1324_r01/entry.py',H.ROOT/'opening_broadcast_1141_r01/art.py',H.ROOT/'opening_beam_r01/entry.py',H.ROOT/'opening_throw_r01/entry.py',H.ROOT/'opening_necklift_r01/entry.py',H.ROOT/'opening_rooftop_r01/entry.py',H.ROOT/'opening_monument_r01/art.py',H.ROOT/'opening_plaza_r01/entry.py',H.ROOT/'opening_plaza_r01/geometry.py',H.ROOT/'opening_impacts_r01/build_impacts.py']
    receipt={'schema':'gravity-opening-towerthrow/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(H.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'TOWERTHROW_EXECUTION.json').write_text(json.dumps(receipt,indent=2));print('TOWERTHROW_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))
if __name__=='__main__':main()
