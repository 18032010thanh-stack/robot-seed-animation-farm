"""Bounded production runtime for the reviewed native grip R04 source.

The art remains frozen. Save each animated shot once before its first requested
frame, reuse that scene for the rest of the batch, and set an explicit CPU budget.
"""
from pathlib import Path
import hashlib,importlib.util,json,sys
import bpy

HERE=Path(__file__).resolve()
tail=sys.argv[sys.argv.index('--')+1:]
if not any(v=='--threads' or v.startswith('--threads=') for v in tail):
    sys.argv+=['--threads','3']
save_requested='--save-native' in tail
entry=HERE.with_name('entry.py')
spec=importlib.util.spec_from_file_location('reviewed_grip_r04_native',entry)
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
original=native.build
checkpoints=[]

def build(args,frame):
    if not 1410<=frame<=1464:raise ValueError('Grip repair scope is exactly1410–1464')
    scene=original(args,frame)
    if not 1<=args.threads<=8:raise ValueError('Explicit threads must remain within1..8')
    scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    if save_requested:
        shot=native.shot_for_frame(frame)
        path=args.out/f'GRIP_R04_SHOT{shot:03d}_NATIVE.blend'
        if path.exists():raise RuntimeError('Refuse to replace a prior native snapshot')
        scene.frame_set(scene.frame_start)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        checkpoints.append({'shot':shot,'native_path':path.name,
            'native_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'native_bytes':path.stat().st_size,
            'authored_frames':[scene.frame_start,scene.frame_end],
            'resolution':[scene.render.resolution_x,scene.render.resolution_y],
            'samples':scene.cycles.samples,'threads':scene.render.threads,
            'native_scene_saved_before_render':True})
        record={'schema':'gravity-grip-r04-native-checkpoints/1',
            'checkpoints':checkpoints,'one_build_per_shot_per_batch':True,
            'compressed_native_snapshots':True,'reference_pixels_loaded':False,
            'reviewed_art_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [entry,HERE.with_name('grip_controls.py')]},
            'runtime_entry_sha256':hashlib.sha256(HERE.read_bytes()).hexdigest(),
            'final_quality_status':'HOLD','final_approved_frames':0}
        (args.out/'NATIVE_RUNTIME_CHECKPOINT.json').write_text(json.dumps(record,indent=2)+'\n')
    # The reviewed main loop would otherwise save a duplicate snapshot per frame.
    # The immutable runtime flag above still saves every newly built shot.
    args.save_native=False
    return scene

native.build=build
native.main()
