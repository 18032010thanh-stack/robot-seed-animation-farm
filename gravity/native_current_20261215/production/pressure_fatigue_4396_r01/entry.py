"""Native fatigue, bone demonstration and camera pullback: F4396..4541."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('fatigue_actors',HERE/'actors.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
W=A.W;E=A.E

def build(frame,args):
    s=E.lib.init_scene('PRESSURE_FATIGUE_NATIVE',args,4396,4541);s.cycles.use_denoising=not args.no_denoise;s.cycles.transparent_max_bounces=64;s.frame_set(frame)
    W.build(frame,A.contact(frame));A.build(frame)
    s['quality_status']='HOLD_NATIVE_CANDIDATE_NOT_FINAL';s['geometry_space']='native projected wall/actor contours';s['reference_pixels_loaded']=False
    return s

def source_hashes():
    root=HERE.parents[1];paths=['production/pressure_fatigue_4396_r01/entry.py','production/pressure_fatigue_4396_r01/environment.py','production/pressure_fatigue_4396_r01/actors.py','production/pressure_fatigue_4396_r01/head_motion.json','production/origin_home_r01/environment.py','production/opening_monument_r01/art.py','production/opening_plaza_r01/entry.py','production/opening_plaza_r01/geometry.py','production/opening_impacts_r01/build_impacts.py']
    return [{'path':p,'sha256':hashlib.sha256((root/p).read_bytes()).hexdigest()} for p in sorted(paths)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(not 4396<=f<=4541 for f in frames):raise ValueError('Scope4396..4541')
    a.out.mkdir(parents=True,exist_ok=True);ev=a.out/'native_evidence';ev.mkdir(exist_ok=True)
    r={'schema':'gravity-pressure-fatigue146/1','source_files':source_hashes(),'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        start=time.perf_counter();s=build(f,a);p=a.out/f'F{f:06d}.png';s.render.filepath=str(p)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Raster inputs forbidden')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'FATIGUE_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True)
        r['frames'].append({'frame':f,'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[a.width,a.height],'build_render_seconds':time.perf_counter()-start,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(r,indent=2))
    print('PRESSURE_FATIGUE_COMPLETE',frames)
if __name__=='__main__':main()
