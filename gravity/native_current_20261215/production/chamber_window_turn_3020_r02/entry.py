#!/usr/bin/env python3
"""Isolated native turn repair F3020–3053; prior and later shots unchanged."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();sp=importlib.util.spec_from_file_location('chamber_window_art',HERE.parent/'art.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
D=A.D;C=A.C
sp=importlib.util.spec_from_file_location('chamber_window_environment',HERE.parent/'environment.py');E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E);E.attach(A)

def concern():
    A.room(2986,3019)
    h,obs=A.hero(2986,3019,{2986:'laugh',2992:'laugh',3000:'stern',3019:'stern'},True)
    A.pose(h,[(2986,465,181,1,0),(3019,449,181,1.045,0)])

def turn():
    A.room(3020,3053)
    for ob in bpy.data.objects:
        if ob.name.startswith(('room_window_metal_edge','room_left_wall','room_left_seam')):ob.location.x-=154
    A.shape('room_threequarter_upper_frame',[(-120,-80),(1160,-80),(1160,30),(-120,96)],'#67606a',None,z=210)
    A.shape('room_threequarter_right_post',[(758,-100),(871,-100),(926,650),(801,650)],'#6f636e','#4a4351',2,z=211)
    for y in [16,146,283,424]:A.ellipse('side_frame_bolt',824,y,14,16,'#605b63','#4e4858',1.2,z=212)
    h,obs=A.hero(3020,3053,{3020:'stern',3026:'stern',3030:'laugh',3037:'laugh',3053:'neutral'},False,[(3020,270,420,1,0),(3028,220,475,1,-15),(3038,140,555,1,-25),(3053,110,565,1,-35)],True)
    A.pose(h,[(3020,395,252,1.06,0),(3030,426,242,1.06,-1),(3040,460,250,1.07,-1),(3053,477,260,1.08,0)])

def extreme():A.sunset(3123,3174)

def arrival_profile(first,last,keys):
    start=set(bpy.data.objects);D.Z=32
    A.halo(282,219,35,41,22)
    A.shape('entering_profile_shoulder','M271 248 L293 250 Q309 261 323 284 L329 341 L247 341 L246 280 Q250 258 271 248 Z',A.WHITE,A.INK,1.1)
    A.shape('entering_profile_collar','M271 242 L291 242 L299 261 L277 259 L265 252 Z',A.WHITE,A.INK,.9)
    A.line('entering_profile_gold','M279 262 L294 286 L300 340',A.GOLD,1.6)
    h,obs=A.side_face(first,last);A.pose(h,[(first,282,219,.10,0),(last,282,219,.10,0)])
    for f in [first,last]:h.scale.x=-.10;h.keyframe_insert('scale',frame=f)
    root=A.group('entering_hero_profile',set(bpy.data.objects)-start,(282,219));A.pose(root,keys)
    return root,set(bpy.data.objects)-start

def arrival():
    first,last=2820,2897;start=set(bpy.data.objects);E.native_wall(first,last)
    q=[(265,32),(630,77),(656,291),(230,270)];outer=[(236,-25),(657,53),(697,315),(184,302)]
    E.window(q,outer,first,last,[(2820,0),(2846,0),(2865,1),(last,1)])
    actor=set(bpy.data.objects)
    h,obs=arrival_profile(2873,2888,[(2873,200,225,1,0),(2878,280,225,1,0),(2882,309,223,1,0),(2888,367,209,1,0)]);A.visible(obs,2873,2888)
    hh,oo=A.hero(2887,last,'neutral',False,[(2887,252,415,1,-75),(last,252,415,1,-75)])
    A.pose(hh,[(2887,367,196,.43,0),(2891,383,195,.44,0),(last,383,195,.44,0)]);A.visible(oo,2889,last)
    C.clip_materials(set(bpy.data.objects)-actor,A.p2(q),'arrival_actor_window_crop')
    env=A.group('arrival_window_camera',set(bpy.data.objects)-start,(480,270));A.pose(env,[(first,480,270,1,0),(last,478,270,1.045,-.2)])
    ch,obs=E.rear_child(first,last,'shoulder');A.pose(ch,[(first,615,380,1.35,0),(2865,630,383,1.42,0),(last,636,386,1.46,0)])

def wave():
    first,last=2898,2985;start=set(bpy.data.objects);E.native_wall(first,last)
    q=[(116,-50),(726,24),(762,427),(41,399)];outer=[(-15,-130),(760,-80),(817,489),(-45,487)]
    E.window(q,outer,first,last,[(first,1),(last,1)])
    actor=set(bpy.data.objects)
    h,obs=A.hero(first,last,{first:'neutral',2899:'neutral',2904:'laugh',last:'laugh'},False,[(first,252,415,1,-75),(2901,252,415,1,-75),(2910,270,420,1,0),(last,270,420,1,0)])
    A.pose(h,[(first,299,189,.67,0),(2910,299,189,.67,0),(last,306,192,.69,0)])
    C.clip_materials(set(bpy.data.objects)-actor,A.p2(q),'waving_hero_window_crop')
    g=A.group('close_window_camera_bob',set(bpy.data.objects)-start,(480,270));A.pose(g,[(first,480,270,1,0),(2922,482,265,1,0),(2954,477,276,1.01,0),(last,480,280,1.015,-.1)])
    ch,obs=E.rear_child(first,last,'up',[(first,423,390,1,0),(2931,423,390,1,0),(2940,423,170,1,0),(last,423,170,1,0)])
    A.pose(ch,[(first,752,620,1.91,0),(2927,750,620,1.91,0),(last,768,621,1.94,0)])

def control():E.control_window(3054,3087)

def departure():
    first,last=3088,3122;start=set(bpy.data.objects);E.native_wall(first,last,False,True);E.vault()
    A.shape('chamber_bottom_plinth',[(-200,414),(1200,457),(1200,510),(-200,467)],'#514e5e','#3a364c',1.3,z=-60)
    A.shape('chamber_floor',[(-300,461),(1200,510),(1200,850),(-300,850)],'#514d62',None,z=-59)
    A.line('floor_plate_edge',[(-300,472),(1200,522)],'#272b45',2.8,z=-58)
    A.line('floor_edge_lip',[(-300,478),(1200,529)],'#7b7181',1,z=-57)
    q=[(349,28),(611,-45),(616,140),(344,196)];outer=[(331,-20),(633,-70),(649,163),(325,227)]
    E.window(q,outer,first,last,[(first,1),(3090,1),(3096,0),(last,0)])
    actor=set(bpy.data.objects)
    h,obs=arrival_profile(first,3096,[(first,620,111,.85,0),(3090,630,112,.85,0),(3096,696,112,.85,0)]);A.visible(obs,first,3096)
    C.clip_materials(set(bpy.data.objects)-actor,A.p2(q),'departing_window_hero_clip')
    A.ellipse('child_ground_shadow',480,529,102,17,'#2f2e47',None,z=218,alpha=.65)
    ch,obs=E.rear_child(first,last,'lower');A.pose(ch,[(first,480,220,1,0),(last,484,216,1,0)])
    g=A.group('wide_child_camera_drift',set(bpy.data.objects)-start,(480,270));A.pose(g,[(first,480,270,1,0),(last,482,271,1.015,.1)])

SHOTS=[(19,2820,2897,arrival),(20,2898,2985,wave),(21,2986,3019,concern),(22,3020,3053,turn),(23,3054,3087,control),(24,3088,3122,departure),(25,3123,3174,extreme)]

def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    sid,a,b,fn=next(s for s in SHOTS if s[0]==shot);fn();D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round((16 if shot==25 else 5)*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.3
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 3020<=f<=3053 for f in frames):raise ValueError('R02 repair is strictly limited to F3020..3053')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for shot,a,b,fn in SHOTS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        print('TURN_R02_BUILD_START '+str(shot),flush=True);start=time.monotonic();scene=build(args,shot);bs=time.monotonic()-start;print('TURN_R02_BUILD_DONE '+str(bs),flush=True)
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True);receipts.append({'source_frame':f,'shot':shot,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':bs,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'PART02_{shot:03d}_NATIVE.blend'))
    paths=[HERE,HERE.parent/'art.py',HERE.parent/'environment.py']+[A.ROOT/p for p in ['opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']]
    r={'schema':'gravity-window-turn-repair/2','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{(str(p.relative_to(A.ROOT)) if p.is_relative_to(A.ROOT) else 'chamber_window_turn_3020_r02/'+p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL','repair_scope':[3020,3053],'rig_contract':{'sleeve_cuff_palm_share_one_solved_wrist':True,'upper_arm_length':145,'forearm_length':145,'actor_geometry_builds_per_shot':1,'post3053_changed':False}}
    (args.out/'CHAMBER_WINDOW_EXECUTION.json').write_text(json.dumps(r,indent=2));print('CHAMBER_WINDOW_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))
if __name__=='__main__':main()
