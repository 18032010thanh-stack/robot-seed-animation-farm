#!/usr/bin/env python3
"""Native TV push and four-portrait broadcast at global F4886..5026."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve()
s=importlib.util.spec_from_file_location('tv_native_art',HERE.parent/'art.py');V=importlib.util.module_from_spec(s);s.loader.exec_module(V)
A=V.A;D=V.D

def retime_portrait_sequence(p):
    """Scoped timing from direct review of all141 source frames.

    The shared helper remains byte-immutable. Only this scene's generated
    overlay actions and native lower-third geometry are retimed.
    """
    overlays=sorted((o for o in p['objects'] if o.name.startswith('four_portrait_unlit_overlay')),key=lambda o:min(pt.co.x for sp in o.data.splines for pt in sp.points))
    for ob,(a,b) in zip(overlays,[(4994,4996),(4999,5001),(5004,5006),(5009,5011)]):
        ma=ob.data.materials[0];nt=ma.node_tree;nt.animation_data_clear()
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');mix=out.inputs['Surface'].links[0].from_node
        for f,value in [(4983,1),(a,1),(b,0),(5026,0)]:mix.inputs[0].default_value=value;mix.inputs[0].keyframe_insert('default_value',frame=f)
    root=p['title_root'];root.animation_data_clear();root.location=D.xyz((266*2,454*2),0);root.scale=(1,1,1);root.rotation_euler=(0,0,0)
    for ob in root.children:
        V.visible([ob],4995 if ob.type=='FONT' else 4992,5026)
        if ob.type!='CURVE':continue
        for sp in ob.data.splines:
            for pt in sp.points:
                original=pt.co.copy();x=(original.x+960)/2
                for f,right in [(4983,53),(4991,53),(4992,195),(4993,326),(4994,484),(5026,484)]:
                    extra=4 if ob.name.startswith('four_title_drop_shadow') else 0
                    pt.co=(2*min(x,right+extra)-960,original.y,original.z,original.w);pt.keyframe_insert('co',frame=f)

def portrait_plate():
    V.plate_gradient('fullscreen_native_sky_underfill',['#d9a279','#bd9b98','#6d7395'],z=-90)
    p=V.four_portraits(4983,5026)
    retime_portrait_sequence(p)
    A.pose(p['root'],[(4983,480,270,.96,0),(4995,480,270,.94,0),(5010,480,270,.97,0),(5026,480,270,1,0)])

def screen_push():
    m=V.module('tv_native_screen_projection',HERE.parent/'push.py');m.build(V)

UNITS=[('screen_push',4886,4982,screen_push),('four_portraits',4983,5026,portrait_plate)]
DEPENDENCIES=['chamber_tv_4886_r01/art.py','chamber_tv_4886_r01/push.py','chamber_training_3719_r01/art.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']

def build(args,unit):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=96
    n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=1.4;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
    name,a,b,fn=next(q for q in UNITS if q[0]==unit);fn();D.flush_batches()
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for key in fc.keyframe_points:key.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=a;scene.frame_end=b;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not any(a<=f<=b for _,a,b,_ in UNITS) for f in frames):raise ValueError('Requested scope not yet authored')
    args.out.mkdir(parents=True,exist_ok=True);receipts=[]
    paths=[HERE]+[V.ROOT/p for p in DEPENDENCIES]
    source_snapshot={str(p.relative_to(V.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    for name,a,b,fn in UNITS:
        fs=[f for f in frames if a<=f<=b]
        if not fs:continue
        t=time.monotonic();scene=build(args,name);bs=time.monotonic()-t
        if any(im.source=='FILE' and im.filepath for im in bpy.data.images):raise RuntimeError('Raster production inputs forbidden')
        for f in fs:
            scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True);p=Path(scene.render.filepath)
            receipts.append({'source_frame':f,'unit':name,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'render_seconds':time.monotonic()-t,'build_seconds':bs,'source_pixels_loaded':False,'visual_approval':False})
        if args.save_native:scene.frame_set(fs[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'TV_{name.upper()}_NATIVE.blend'),compress=True)
    if source_snapshot!={str(p.relative_to(V.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}:raise RuntimeError('Source closure changed during native render')
    out={'schema':'gravity-tv141/1','backend':'native-github-actions' if os.getenv('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':source_snapshot,'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'TV_EXECUTION.json').write_text(json.dumps(out,indent=2));print('TV_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))

if __name__=='__main__':main()
