"""Native first-minute speech repair, retaining frozen bridge and flare modules."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import bpy

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen_flare_r02_for_speech',ROOT.parent/'opening_bridge_flare_r02/entry.py')
FLARE=importlib.util.module_from_spec(spec);spec.loader.exec_module(FLARE)
BRIDGE=FLARE.M
sys.path.insert(0,str(ROOT))
from acting import hero_speech
from controls import arm_pose
ORIGINAL_DRAW=BRIDGE.draw_actors
def draw(c,f):
    if 854<=f<=915:hero_speech(c,f)
    else:ORIGINAL_DRAW(c,f)
BRIDGE.draw_actors=draw

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=BRIDGE.frames(args.frames)
    if not all(854<=f<=915 for f in frames):raise ValueError('Only scope854..915')
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    freeze=json.loads((ROOT/'SOURCE_FREEZE.json').read_text())
    base=ROOT.parents[1]
    for rel,digest in freeze['source_pins'].items():
        assert hashlib.sha256((base/rel).read_bytes()).hexdigest()==digest,rel
    record={'schema':'gravity-bridge-acting-native/1','status':'CANDIDATE_NOT_FINAL',
            'scope':[854,915],'fps':30,'size':[args.width,args.height],
            'source_pins':freeze['source_pins'],'frames':[],
            'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud',
            'reference_pixels_loaded':False,'visual_final':False}
    for f in frames:
        started=time.perf_counter()
        if f in (883,884,885):scene,stats=FLARE.build(f,args)
        else:scene,stats=BRIDGE.build(f,args.width,args.height,args.samples,args.threads)
        if args.no_denoise:scene.cycles.use_denoising=False
        scene.frame_set(f);scene['acting_revision']='Speech R03: small offer, release, offer, late chest beat'
        p=out/f'F{f:06d}.png';scene.render.filepath=str(p)
        stats.update(frame=f,build_seconds=time.perf_counter()-started,arm_controls=arm_pose(f))
        if args.save_native:
            native=ev/f'BRIDGE_ACTING_R03_F{f:06d}_NATIVE_CHECKPOINT.blend'
            bpy.ops.wm.save_as_mainfile(filepath=str(native),compress=True)
            stats['native_checkpoint']={'path':native.name,'sha256':hashlib.sha256(native.read_bytes()).hexdigest()}
        started=time.perf_counter();bpy.ops.render.render(write_still=True)
        stats.update(render_seconds=time.perf_counter()-started,png=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),visual_final=False)
        record['frames'].append(stats)
        (ev/'render_receipt.json').write_text(json.dumps(record,indent=2)+'\n')
        print('BRIDGE_ACTING_FRAME '+json.dumps(stats),flush=True)
    print('BRIDGE_ACTING_COMPLETE '+json.dumps({'frames':frames,'visual_final':False}),flush=True)

if __name__=='__main__':main()
