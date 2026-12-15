"""Native avenue repair, frame1497..1543, with frozen V1 city assets."""
import argparse, hashlib, importlib.util, json, os, sys, time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('frozen_lampfight_avenue',HERE.parent/'opening_lampfight_1456_r01/entry.py')
OLD=importlib.util.module_from_spec(spec);spec.loader.exec_module(OLD)
sp=importlib.util.spec_from_file_location('avenue_composition_r03',HERE/'composition.py')
ART=importlib.util.module_from_spec(sp);sp.loader.exec_module(ART)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True)
    for n,v in [('width',1920),('height',1080),('samples',16),('threads',3)]:ap.add_argument('--'+n,type=int,default=v)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);fs=OLD.D.parse_frames(args.frames)
    if not fs or any(not 1497<=f<=1543 for f in fs):raise ValueError('Only avenue1497..1543')
    freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for rel,h in freeze['source_pins'].items():assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h,rel
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    start=time.perf_counter()
    OLD.SHOTS=[(s,a,b,(lambda:ART.build(OLD.A)) if s==69 else fn) for s,a,b,fn in OLD.SHOTS]
    scene=OLD.build(args,69);scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    scene.cycles.use_denoising=not args.no_denoise
    scene.frame_set(fs[0]);scene['source_pixels_loaded']=False;scene['avenue_revision']='R03 broad civic plaza with long receding avenue'
    assert not any(im.source=='FILE' and im.filepath for im in bpy.data.images),'Raster image input not allowed'
    build_seconds=time.perf_counter()-start
    record={'schema':'gravity-avenue-native/1','scope':[1497,1543],'frames':[],'source_pins':freeze['source_pins'],
            'build_seconds':build_seconds,'build_once':True,'size':[args.width,args.height],'samples':args.samples,
            'threads':args.threads,'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','visual_final':False,'source_pixels_loaded':False}
    if args.save_native:
        native=ev/'AVENUE_R03_NATIVE.blend';bpy.ops.wm.save_as_mainfile(filepath=str(native),compress=True)
        record['native_checkpoint']={'path':native.name,'sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'saved_before_first_render':True}
    for f in fs:
        scene.frame_set(f);p=out/f'F{f:06d}.png';scene.render.filepath=str(p);t=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        row={'source_frame':f,'png':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'render_seconds':time.perf_counter()-t,'visual_final':False}
        record['frames'].append(row);(ev/'render_receipt.json').write_text(json.dumps(record,indent=2)+'\n')
        print('AVENUE_FRAME '+json.dumps(row),flush=True)
    print('AVENUE_COMPLETE '+json.dumps({'frames':fs,'build_seconds':build_seconds,'visual_final':False}),flush=True)
if __name__=='__main__':main()
