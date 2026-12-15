#!/usr/bin/env python3
"""Native training poses, anonymous blue cuff and gauge, F3719–3899."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve()
sp=importlib.util.spec_from_file_location('chamber_training_art',HERE.parent/'art.py');H=importlib.util.module_from_spec(sp);sp.loader.exec_module(H)
sp=importlib.util.spec_from_file_location('chamber_training_environment',HERE.parent/'environment.py');E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E);E.attach(H)
A=H.A;D=H.D

def pose_dissolves():
    first,last=3719,3810;start=set(bpy.data.objects)
    light=[(first,0),(3727,0),(3733,.78),(3749,.78),(3755,0),(3765,0),(3771,.78),(last,.78)]
    env=E.room(first,last,light)
    H.child(3719,3732,{3719:'kneel',3732:'kneel'},[(3719,415,469,.976,0),(3732,415,469,.976,0)],[(3719,1),(3727,1),(3728,.84),(3732,.08)],name='first_kneeling_child')
    H.child(3728,3754,{3728:'hips',3754:'hips'},[(3728,368,478,1,0),(3754,368,478,1,0)],[(3728,.16),(3733,1),(3749,1),(3750,.84),(3754,.08)],name='standing_hands_waist_child')
    H.child(3750,3770,{3750:'kneel',3770:'kneel'},[(3750,445,474,1,0),(3770,445,474,1,0)],[(3750,.16),(3755,1),(3765,1),(3766,.84),(3770,.08)],name='second_kneeling_child')
    H.child(3766,3810,{3766:'stand',3810:'stand'},[(3766,425,482,.96,0),(3810,425,482,.96,0)],[(3766,.16),(3771,1),(3810,1)],name='standing_arms_down_child')
    world=H.group('pose_sequence_camera',set(bpy.data.objects)-start,(480,270))
    H.pose(world,[(first,480,270,1,0),(3778,480,270,1,0),(last,430,357,1.25,0)])

def hand_crop():
    first,last=3811,3846;E.blue_background(first,last);g=H.blue_hand(first,last)
    H.pose(g,[(first,480,270,1,0),(last,520,276,1.015,-.5)])

def bending():
    first,last=3847,3880;env=E.room(first,last,[(first,.78),(last,.78)])
    H.pose(env['root'],[(first,430,210,1.25,0),(last,438,176,1.32,-2)])
    H.child(first,last,{first:'stand',3855:'stand',3869:'bend',last:'bend'},[(first,351,454,1.43,0),(3855,351,454,1.43,0),(last,353,442,1.55,-1.5)],quarter=True,name='bending_child')

def gauge_close():
    first,last=3881,3899
    A.shape('gauge_close_background',[(-400,-400),(1400,-400),(1400,1000),(-400,1000)],'#6b5736',None,z=-100)
    g=E.gauge(first,last,480,279,560,-139,True)
    H.pose(g,[(first,480,279,1,0),(last,468,286,1.035,2.5)])

UNITS=[('pose_crossfades',3719,3810,pose_dissolves),('blue_cuff',3811,3846,hand_crop),('child_bends',3847,3880,bending),('gauge5',3881,3899,gauge_close)]
SHOTS=[(38,3719,3727),(39,3728,3749),(40,3750,3765),(41,3766,3810),(42,3811,3846),(43,3847,3880),(44,3881,3899)]
DEPENDENCIES=['chamber_training_3719_r01/art.py','chamber_training_3719_r01/environment.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']

def build(args,unit):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=96
    name,a,b,fn=next(u for u in UNITS if u[0]==unit);fn();D.flush_batches()
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 3719<=f<=3899 for f in frames):raise ValueError('Training unit scope is3719..3899')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for name,a,b,fn in UNITS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        start=time.monotonic();scene=build(args,name);bs=time.monotonic()-start
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':f,'shot':next(s for s,x,y in SHOTS if x<=f<=y),'unit':name,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':bs,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'TRAINING_{name.upper()}_NATIVE.blend'))
    paths=[HERE]+[H.ROOT/p for p in DEPENDENCIES]
    r={'schema':'gravity-training181/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(H.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'TRAINING_EXECUTION.json').write_text(json.dumps(r,indent=2));print('TRAINING_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))

if __name__=='__main__':main()
