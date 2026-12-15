"""Repair nine measured flash frames; immutable bridge geometry stays intact."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'opening_bridge_r01'/'entry.py'
spec=importlib.util.spec_from_file_location('frozen_bridge_for_flare_r02',BASE);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
FRAMES=tuple(f for start in (883,934,1081) for f in range(start,start+3))
def build(f,args):
    scene,stats=M.build(f,args.width,args.height,args.samples,args.threads)
    nt=scene.node_tree;boxes=[n for n in nt.nodes if n.type=='BOXMASK']
    if len(boxes)!=1:raise RuntimeError('Expected one frozen flash mask')
    box=boxes[0];box.name='FLASH_R02_NATIVE_MASK';box.mask_width=1.4;box.mask_height=.18;box.x=.5;box.y=.99
    # Node.width and Node.height size the node editor UI, not the mask.
    soft=next(l.to_node for l in box.outputs[0].links if l.to_node.type=='BLUR')
    soft.size_x=max(1,int(args.width*.10));soft.size_y=max(1,int(args.height*.09))
    factor=next(l.to_node for l in soft.outputs[0].links if l.to_node.type=='MATH')
    factor.inputs[1].default_value=next(1-(f-start)/3 for start in (883,934,1081) if start<=f<start+3)*.32
    scene['correction']='R02: real mask extents + both-axis soft haze; no source pixels'
    stats['correction']={'mask_width':box.mask_width,'mask_height':box.mask_height,'blur_xy':[soft.size_x,soft.size_y],'haze_factor':factor.inputs[1].default_value}
    return scene,stats

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=sorted(set(map(int,args.frames.split(','))))
    if not set(frames).issubset(FRAMES):raise ValueError('Only the nine scoped flash frames')
    out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-bridge-flare-r02/1','status':'CANDIDATE_NOT_FINAL','backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'frozen_bridge_entry_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'frames':[]}
    for f in frames:
        ts=time.perf_counter();scene,stats=build(f,args);scene.frame_set(f);p=out/f'F{f:06d}.png';scene.render.filepath=str(p)
        if args.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'FLARE_R02_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);stats.update(frame=f,path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=[args.width,args.height],samples=args.samples,build_render_seconds=time.perf_counter()-ts,visual_final=False);receipt['frames'].append(stats);(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
