"""Native service-window TV and child reflection, F7632..7691."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('window_tv_reflection',HERE/'art.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
E=A.E

def source_hashes():
    root=HERE.parents[1];prod=HERE.parent;pins=json.loads((prod/'chamber_tv_4886_r01/SHARED_HELPER_FREEZE.json').read_text())['source_closure']
    paths=[prod/k for k in pins]
    for k,h in pins.items():
        if hashlib.sha256((prod/k).read_bytes()).hexdigest()!=h:raise RuntimeError('Frozen helper changed: '+k)
    paths += [HERE/'entry.py',HERE/'art.py',prod/'origin_home_r01/environment.py',prod/'chamber_tv_4886_r01/SHARED_HELPER_FREEZE.json']
    return [{'path':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(set(paths))]

def build(frame,args):
    s=E.lib.init_scene('WINDOW_TV_REFLECTION_NATIVE',args,7632,7691);s.cycles.use_denoising=not args.no_denoise;s.cycles.transparent_max_bounces=96;s.frame_set(frame)
    A.build(frame);s['reference_pixels_loaded']=False;s['quality_status']='HOLD_NATIVE_CANDIDATE_NOT_FINAL';s['camera_method']='Observed quadrilateral interpolation with separate foreground and reflection parallax'
    return s

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(not 7632<=f<=7691 for f in frames):raise ValueError('Scope7632..7691')
    a.out.mkdir(parents=True,exist_ok=True);ev=a.out/'native_evidence';ev.mkdir(exist_ok=True)
    r={'schema':'gravity-window-tv-reflection60/1','source_files':source_hashes(),'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        start=time.perf_counter();s=build(f,a);p=a.out/f'F{f:06d}.png';s.render.filepath=str(p)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Raster inputs forbidden')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'WINDOW_TV_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);r['frames'].append({'frame':f,'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[a.width,a.height],'build_render_seconds':time.perf_counter()-start,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(r,indent=2))
    print('WINDOW_TV_REFLECTION_COMPLETE',frames)
if __name__=='__main__':main()
