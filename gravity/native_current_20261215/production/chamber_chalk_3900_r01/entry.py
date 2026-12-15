#!/usr/bin/env python3
"""Native child/chalk training sequence, exact global frames3900–4199."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve()
sp=importlib.util.spec_from_file_location('chamber_chalk_art',HERE.parent/'art.py');K=importlib.util.module_from_spec(sp);sp.loader.exec_module(K)
H=K.H;E=K.E;A=K.A;D=K.D

def toy_motion(first,last,keys):
    g,_=H.sun_toy(first,last,keys[0][1],keys[0][2],keys[0][3],keys[0][4])
    A.pose(g,keys)
    for f,x,y,s,a in keys:g.scale.y=s*.37;g.keyframe_insert('scale',frame=f)
    return g

def chair_and_standing_child():
    first,last=3900,4021
    env=E.room(first,last,[(first,.84),(last,.84)],toy=False)
    A.pose(env['root'],[(3900,563,166,1.7,0),(3915,497,211,1.4,0),(3930,429,261,1.12,0),(3945,424,259,1.12,0),(3960,416,256,1.1,0),(3990,306,203,1.19,0),(4021,294,208,1.25,0)])
    actor=H.child(first,last,{3900:'bend',3945:'bend',3958:'stand',4021:'stand'},[(3900,454,500,1.39,0),(3915,398,506,1.16,0),(3930,356,483,.94,0),(3945,341,480,.96,0),(3960,351,485,1,0),(3990,235,493,1.12,0),(4021,215,501,1.17,0)],quarter=True,name='chalk_sequence_child')
    # H.child already parented the head to the feet pivot (480,478).
    # Convert design positions to that parent space before calling the utility.
    headkeys=[(3900,534,316,1.25,0),(3915,534,316,1.25,0),(3930,534,316,1.20,0),(3945,534,316,1.20,0),(3958,500,270,1.15,0),(3960,500,270,1.15,0),(3990,480,270,1.2,0),(4021,480,270,1.2,0)]
    A.pose(actor['head'],[(f,x,y-208,s,a) for f,x,y,s,a in headkeys])
    H.opacity([o for o in actor['objects'] if o.name.startswith('child_5G_shirt')],[(3900,0),(3949,0),(3958,1),(4021,1)],'hidden_bent_back_stamp')
    toy_motion(first,last,[(3900,640,485,1.8,12),(3915,554,484,1.5,12),(3930,483,468,1.27,12),(3945,472,470,1.25,12),(3960,468,471,1.22,12),(3990,361,475,1.4,12),(4021,351,485,1.48,12)])
    chair=K.chair(first,last,True,[(3900,0),(3910,0),(3918,1),(4021,1)])
    A.pose(chair['root'],[(3900,520,230,1.05,0),(3915,500,245,1.02,0),(3930,454,247,1,0),(3945,480,270,1,0),(3960,480,264,1.03,0),(3990,380,234,1.18,0),(4021,367,237,1.22,0)])

def pushups_and_jet():
    first,last=4022,4078
    env=E.room(first,last,[(first,.83),(last,.83)])
    A.pose(env['root'],[(first,430,254,1.12,0),(last,434,254,1.12,0)])
    K.gauge_pointer(env['gauge'],[(first,-98),(last,-98)])
    actor=K.floor_child(first,last,{4022:'plank',4024:'plank',4033:'prone',4048:'prone',4060:'plank',4067:'plank',4071:'prone',4078:'prone'},name='pushup_child')
    K.chair(first,last,False,[(4022,1),(4036,.9),(4054,.3),(4069,0),(4078,0)],{4022:'M703 239 L690 283 L665 270 L674 252',4078:'M703 239 L690 283 L665 270 L674 252'})
    K.jet(first,last,[(4022,0),(4037,0),(4053,.8),(4060,1),(4078,1)],[(4022,480,270,1,0),(4065,480,270,1,0),(4071,490,250,1,0),(4074,480,280,1,0),(4078,480,280,1,0)])
    K.dim_dip(first,last)

def all_fours_and_sled():
    first,last=4079,4199
    env=E.room(first,last,[(first,.83),(last,.83)])
    A.pose(env['root'],[(4079,430,254,1.12,0),(4110,427,254,1.12,0),(4199,394,255,1.2,0)])
    # Exact source holds 9 through F4081, then rotates to 46 as the light returns.
    K.gauge_pointer(env['gauge'],[(4079,-98),(4081,-98),(4082,-56),(4083,-28),(4084,-15),(4085,-8),(4086,-5),(4199,-5)])
    actor=K.floor_child(first,last,{4079:'all_fours',4110:'all_fours',4199:'all_fours_low'},[(4079,300,490,1,0),(4110,299,493,1,0),(4199,274,500,1.06,0)],name='all_fours_child')
    K.jet(first,last,[(4079,1),(4084,1),(4092,.72),(4105,0),(4199,0)],[(4079,480,280,1,0),(4085,480,270,1,0),(4199,480,270,1,0)])
    sled=K.sled(first,last)
    K.dim_dip(first,last)
    return {'environment':env,'actor':actor,'sled':sled}

UNITS=[('chair5g',3900,4021,chair_and_standing_child),('jet9g',4022,4078,pushups_and_jet),('sled',4079,4199,all_fours_and_sled)]
DEPENDENCIES=['chamber_chalk_3900_r01/art.py','chamber_training_3719_r01/art.py','chamber_training_3719_r01/environment.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']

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
    if any(not 3900<=f<=4199 for f in frames):raise ValueError('Chalk unit scope is3900..4199')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for name,a,b,fn in UNITS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        start=time.monotonic();scene=build(args,name);bs=time.monotonic()-start
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True)
            receipts.append({'source_frame':f,'shot':45 if f<4022 else 46 if f<4079 else 47,'unit':name,'output':scene.render.filepath,'render_seconds':time.monotonic()-start,'build_seconds':bs,'objects':len(scene.objects),'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'CHALK_{name.upper()}_NATIVE.blend'))
    paths=[HERE]+[K.ROOT/p for p in DEPENDENCIES]
    r={'schema':'gravity-chalk300/1','backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(K.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'CHALK_EXECUTION.json').write_text(json.dumps(r,indent=2));print('CHALK_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))

if __name__=='__main__':main()
