#!/usr/bin/env python3
"""Native54-frame approach to the ceremony television, source6687..6740."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve();sp=importlib.util.spec_from_file_location('ceremony_native_art',HERE.with_name('art.py'));V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V);D=V.D
DEPENDENCIES=['chamber_ceremony_tv_6687_r01/art.py','chamber_ceremony_tv_6687_r01/projection.py','chamber_tv_4886_r01/art.py','chamber_rest_4711_r01/art.py','chamber_training_3719_r01/art.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']

def build(args):
    D.MATS={};D.BATCH={};D.Z=0;scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();r=n.new('CompositorNodeRLayers');gl=n.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='MEDIUM';gl.threshold=1.3;gl.size=6;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],gl.inputs[0]);l.new(gl.outputs[0],o.inputs[0])
    V.build();D.flush_batches()
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=6687;scene.frame_end=6740;return scene

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True,type=Path);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    if any(not 6687<=f<=6740 for f in frames):raise ValueError('Frame outside authored ceremony54 unit')
    args.out.mkdir(parents=True,exist_ok=True);paths=[HERE]+[V.ROOT/p for p in DEPENDENCIES];pins={str(p.relative_to(V.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths};start=time.monotonic();scene=build(args);buildtime=time.monotonic()-start;receipts=[]
    if any(im.source=='FILE' and im.filepath for im in bpy.data.images):raise RuntimeError('Raster production input forbidden')
    for f in frames:
        scene.frame_set(f);scene.render.filepath=str(args.out/f'F{f:06d}.png');start=time.monotonic();bpy.ops.render.render(write_still=True);p=Path(scene.render.filepath);receipts.append({'source_frame':f,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'render_seconds':time.monotonic()-start,'build_seconds':buildtime,'source_pixels_loaded':False,'visual_approval':False})
    if args.save_native:scene.frame_set(frames[0]);bpy.ops.wm.save_as_mainfile(filepath=str(args.out/'CEREMONY54_NATIVE.blend'),compress=True)
    if pins!={str(p.relative_to(V.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}:raise RuntimeError('Source closure changed during render')
    data={'schema':'gravity-native-ceremony54/1','backend':'native-github-actions' if os.getenv('GITHUB_ACTIONS')=='true' else 'native-cloud','frames':receipts,'size':[args.width,args.height],'samples':args.samples,'denoise':not args.no_denoise,'sources':pins,'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'};(args.out/'CEREMONY_EXECUTION.json').write_text(json.dumps(data,indent=2));print('CEREMONY_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))

if __name__=='__main__':main()
