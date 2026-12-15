#!/usr/bin/env python3
"""Native rest/window/light sequence at global source F4711..4885."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve()
s=importlib.util.spec_from_file_location('rest_native_art',HERE.parent/'art.py');R=importlib.util.module_from_spec(s);s.loader.exec_module(R)
A=R.A;D=R.D

def rest_face():
    first,last=4711,4722
    R.close_floor(first,last)
    R.shape('close_rest_shirt','M-120 316 L61 401 Q113 451 171 436 L250 515 L217 628 L-155 644 Z','#a1a3ad',R.INK,4,z=12)
    R.shape('close_rest_neck','M144 441 Q161 429 182 418 L251 496 L211 548 L166 510 Z','#d6d5e1',R.INK,3,z=15)
    R.line('close_rest_collar','M66 421 Q57 475 139 550 M100 447 Q124 468 130 496','#76718a',2.5,z=16)
    h=R.round_head(first,last,{4711:1,4713:1,4715:.5,4717:.05,4719:0,4722:0})
    R.pose_head(h,[(first,359,377,1.98,-53),(last,358,365,1.98,-53)],(5,-2))

def sound_window():
    first,last=4723,4737;w=R.sound_window(first,last,True)
    R.pose(w['root'],[(first,480,280,.88,0),(last,480,270,1,0)])

def face_flash():
    first,last=4767,4778
    R.shape('warm_face_floor',[(-300,-300),(1400,-300),(1400,800),(-300,800)],'#bbb9a9',None,z=-30)
    R.shape('warm_orange_pad',[(0,-100),(99,-50),(111,183),(-20,237)],'#e7c54c','#574642',2,z=-25)
    R.shape('warm_diagonal_floor_edge',[(-40,272),(985,-4),(1000,35),(-28,314)],'#3f4b6e','#433d4f',2,z=-24)
    R.line('warm_diagonal_gold_seam',[(-40,267),(985,-10)],'#b78743',7,z=-23.9)
    h=R.round_head(first,last,name='flash_lit_child_head')
    R.pose_head(h,[(first,518,353,2.94,8),(last,518,353,2.94,8)],(14,-13))
    R.light_pool('warm_rim_air',402,179,430,330,[(first,.65),(last,.25)],'#fff0ad',.25,z=20)
    R.glass_flare(first,last,[(first,.86),(4769,.55),(4772,.12),(4775,0),(last,0)],(316,219),130)

def guard_light():
    g=R.module('rest_scoped_guard',HERE.parent/'guard.py');g.build(R)

def warm_hand():
    g=R.module('rest_scoped_hand',HERE.parent/'hand_r02.py');g.build(R)

def overhead_rest():
    g=R.module('rest_scoped_overhead',HERE.parent/'overhead.py');g.build(R)

UNITS=[('rest_face',4711,4722,rest_face),('sound_window',4723,4737,sound_window),('guard_light',4738,4766,guard_light),('face_flash',4767,4778,face_flash),('warm_hand',4779,4794,warm_hand),('overhead_rest',4795,4885,overhead_rest)]
DEPENDENCIES=['chamber_rest_4711_r01/art.py','chamber_rest_4711_r01/guard.py','chamber_rest_4711_r01/hand_r02.py','chamber_rest_4711_r01/overhead.py','chamber_training_3719_r01/art.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']

def build(args,unit):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=96
    # This scoped scene has no rooftop dust/city ID passes. Retain only native
    # rendered-light bloom, avoiding redundant blurs without changing geometry.
    n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=1.4;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
    name,a,b,fn=next(q for q in UNITS if q[0]==unit);fn();D.flush_batches()
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for key in fc.keyframe_points:key.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not any(a<=f<=b for _,a,b,_ in UNITS) for f in frames):raise ValueError('Requested unit is not authored in this working revision')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    for name,a,b,fn in UNITS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        t=time.monotonic();scene=build(args,name);bs=time.monotonic()-t
        if any(im.source=='FILE' and im.filepath for im in bpy.data.images):raise RuntimeError('Raster production inputs are forbidden')
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True)
            p=Path(scene.render.filepath);receipts.append({'source_frame':f,'unit':name,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'render_seconds':time.monotonic()-t,'build_seconds':bs,'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'REST_{name.upper()}_NATIVE.blend'),compress=True)
    paths=[HERE]+[R.ROOT/p for p in DEPENDENCIES]
    r={'schema':'gravity-rest175/1','backend':'native-github-actions' if os.getenv('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':{str(p.relative_to(R.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'REST_EXECUTION.json').write_text(json.dumps(r,indent=2));print('REST_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))

if __name__=='__main__':main()
