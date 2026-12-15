"""First60 R03 native continuity repair; isolated scopes, immutable old source."""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('first60_continuity_art',HERE/'art.py')
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
D=A.D


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_freeze():
    freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for name,digest in freeze['source_pins'].items():
        if sha(ROOT/name)!=digest:raise RuntimeError('Source pin mismatch: '+name)
    return freeze


def build(args,shot):
    D.MATS={};D.BATCH={};D.Z=0
    scene=D.configure(args);scene.cycles.transparent_max_bounces=48
    scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    if shot==71:A.alarm();first,last=1593,1648
    elif shot==72:A.window_arrival();first,last=1677,1706
    else:raise ValueError(shot)
    D.flush_batches()
    for node in scene.node_tree.nodes:
        if node.type=='BLUR':node.size_x=max(1,round((3 if shot==71 else 2)*args.width/1920));node.size_y=node.size_x
        if node.type=='GLARE':node.size=7;node.threshold=1.3
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
    scene.frame_start=first;scene.frame_end=last
    scene['source_revision']=A.R.REVISION;scene['reference_pixels_loaded']=False
    scene['visual_final']=False
    assert not [im for im in bpy.data.images if im.source=='FILE']
    assert not [n for ma in bpy.data.materials if ma.use_nodes for n in ma.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3)
    ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    frames=D.parse_frames(args.frames)
    assert frames and all(1593<=f<=1648 or 1677<=f<=1706 for f in frames),'Isolated repair scope only'
    freeze=source_freeze();args.out.mkdir(parents=True,exist_ok=True);rows=[];native=[]
    for shot,first,last in ((71,1593,1648),(72,1677,1706)):
        fs=[f for f in frames if first<=f<=last]
        if not fs:continue
        start=time.monotonic();scene=build(args,shot);built=time.monotonic()-start
        for frame in fs:
            scene.frame_set(frame);out=args.out/f'F{frame:06d}.png';scene.render.filepath=str(out)
            start=time.monotonic();bpy.ops.render.render(write_still=True)
            rows.append({'source_frame':frame,'shot':shot,'output':str(out),'sha256':sha(out),
                         'render_seconds':time.monotonic()-start,'build_seconds':built,
                         'source_pixels_loaded':False,'visual_approval':False,
                         'landmarks':A.R.landmarks(frame) if shot==72 else {'hand_state':'hanging_open' if frame<=1612 else 'raised_open' if frame==1613 else 'cupped' if frame<=1644 else 'releasing_raised_hand','wrist_cuff_forearm_shared_timeline':True}})
        if args.save_native:
            folder=args.out/'native_evidence';folder.mkdir(exist_ok=True)
            path=folder/f'FIRST60_R03_SHOT{shot:03d}_NATIVE.blend';scene.frame_set(fs[0])
            bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
            native.append({'path':str(path),'sha256':sha(path)})
    receipt={'schema':'gravity-first60-continuity-r03/1','revision':A.R.REVISION,
             'backend':'native-github-actions' if os.environ.get('GITHUB_ACTIONS')=='true' else 'native-cloud',
             'frames':rows,'native':native,'size':[args.width,args.height],'samples':args.samples,
             'denoise':not args.no_denoise,'sources':freeze['source_pins'],
             'source_freeze_sha256':sha(HERE/'SOURCE_FREEZE.json'),'visual_final':False,
             'quality_status':'HOLD_NATIVE_CANDIDATE_NOT_FINAL'}
    (args.out/'FIRST60_CONTINUITY_EXECUTION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('FIRST60_R03_COMPLETE '+json.dumps({'frames':frames,'out':str(args.out)}))


if __name__=='__main__':main()
