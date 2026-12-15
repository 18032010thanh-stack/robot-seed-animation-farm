"""Scoped native Pressure R02; production revisions only4490..4541."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
A=module('pressure_r02_actor',HERE/'actors.py');W=A.W;E=A.E
G=module('pressure_r02_glyphs',HERE/'glyphs.py')
OLD=module('pressure_r01_immutable_entry',HERE.parent/'pressure_fatigue_4396_r01/entry.py')

def build(frame,args):
    if frame<=4489:
        return OLD.build(frame,args),{'status':'EXACT_FROZEN_R01_DISPATCH','changed_pixels':False}
    scene=E.lib.init_scene('PRESSURE_FATIGUE_R02_NATIVE',args,4396,4541)
    scene.cycles.use_denoising=not args.no_denoise;scene.cycles.transparent_max_bounces=64;scene.frame_set(frame)
    W.build(frame,A.contact(frame));A.build(frame);glyph=G.build(frame,A,W)
    evaluated=G.evaluated_duplicate_bounds(scene,A,glyph)
    scene['quality_status']='HOLD_CANDIDATE_ACTION_REPAIR'
    scene['reference_pixels_loaded']=False;scene['profile_phase']=float(A.C.profile_phase(frame))
    scene['changed_source_frames']='4490..4541';scene['original_shin_bone_preserved']=True
    return scene,evaluated

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))))
    assert frames and all(4396<=f<=4541 for f in frames)
    args.out.mkdir(parents=True,exist_ok=True);native=args.out/'native_evidence';native.mkdir(exist_ok=True)
    freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text());root=HERE.parents[1]
    for name,digest in freeze['source_pins'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    motion=G.motion_audit(A,W)
    (native/'PRESSURE_R02_EVALUATED_ACTION_MOTION.json').write_text(json.dumps(motion,indent=2)+'\n')
    record={'schema':'gravity-pressure-r02-native-execution/1','source_files':freeze['files'],
            'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'source_freeze_sha256':hashlib.sha256((HERE/'SOURCE_FREEZE.json').read_bytes()).hexdigest(),
            'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,
            'visual_final':False,'evaluated_action_motion':motion['status'],'frames':[]}
    for frame in frames:
        start=time.perf_counter();scene,evaluated=build(frame,args)
        assert not any(im.source=='FILE' and im.filepath for im in bpy.data.images),'Raster inputs forbidden'
        png=args.out/f'F{frame:06d}.png';assert not png.exists(),'Preserve existing native output'
        scene.render.filepath=str(png)
        if args.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(native/f'PRESSURE_R02_F{frame:06d}_NATIVE.blend'),compress=True)
        bpy.ops.render.render(write_still=True)
        record['frames'].append({'frame':frame,'path':png.name,'sha256':hashlib.sha256(png.read_bytes()).hexdigest(),
            'size':[args.width,args.height],'build_render_seconds':time.perf_counter()-start,
            'evaluated_mesh_check':evaluated,'visual_final':False})
        (native/'render_receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    print('PRESSURE_R02_NATIVE_COMPLETE',frames)

if __name__=='__main__':main()
