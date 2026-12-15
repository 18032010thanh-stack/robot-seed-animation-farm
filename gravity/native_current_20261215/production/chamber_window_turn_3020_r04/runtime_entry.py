"""Runtime allocation and recoverable cache for the reviewed34-frame turn.

The reviewed entry/art/environment remain unchanged. Build the actor once per
requested batch, set an explicit CPU allocation, and preserve its animated
native scene before rendering any requested frames.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve()
stage_root=HERE.parents[2]
freeze=json.loads(HERE.with_name('SOURCE_FREEZE.json').read_text())
for relative,expected in freeze['source_pins'].items():
    assert hashlib.sha256((stage_root/relative).read_bytes()).hexdigest()==expected,relative
tail=sys.argv[sys.argv.index('--')+1:]
parser=argparse.ArgumentParser(add_help=False)
parser.add_argument('--threads',type=int,default=3)
runtime,remaining=parser.parse_known_args(tail)
if not 1<=runtime.threads<=8:
    raise ValueError('Explicit CPU allocation must remain within1..8 threads')
sys.argv=sys.argv[:sys.argv.index('--')+1]+remaining
entry=HERE.with_name('entry.py')
spec=importlib.util.spec_from_file_location('window_turn_reviewed_source',entry)
native=importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
configure_original=native.D.configure
build_original=native.build

def configure(args):
    scene=configure_original(args)
    scene.render.threads_mode='FIXED'
    scene.render.threads=runtime.threads
    return scene

def build(args,shot):
    scene=build_original(args,shot)
    if shot!=22 or (scene.frame_start,scene.frame_end)!=(3020,3053):
        raise RuntimeError('Runtime repair scope differs from reviewed turn34')
    if any(image.source=='FILE' and image.filepath for image in bpy.data.images):
        raise RuntimeError('Native turn contains an external raster input')
    from bpy_extras.object_utils import world_to_camera_view
    head=bpy.data.objects.get('native_profile_human_face')
    assert head is not None and bpy.data.objects.get('native_human_face') is None
    projected=[]
    for frame in range(3020,3054):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        assert not head.hide_render
        point=world_to_camera_view(scene,scene.camera,head.matrix_world.translation)
        projected.append({'frame':frame,'x':point.x*1920,'y':point.y*1080,
                          'scale':list(head.scale)})
    distances=[((b['x']-a['x'])**2+(b['y']-a['y'])**2)**.5 for a,b in zip(projected,projected[1:])]
    assert max(distances)<25,('Head-root continuity bound exceeded',max(distances))
    audit={'schema':'gravity-continuous-window-head-evaluated/1',
           'frames':[3020,3053],'persistent_head_identity':head.name,
           'front_profile_visibility_switch_removed':True,
           'head_root_projection_1920':projected,
           'max_adjacent_projected_head_root_step_px':max(distances),
           'pair3031_3032_step_px':distances[11],
           'source_freeze_sha256':hashlib.sha256(HERE.with_name('SOURCE_FREEZE.json').read_bytes()).hexdigest(),
           'visual_acceptance_requires_native_images':True,'final_status':'HOLD'}
    (args.out/'EVALUATED_HEAD_CONTINUITY.json').write_text(json.dumps(audit,indent=2)+'\n')
    if args.save_native:
        scene.frame_set(3020)
        path=args.out/'WINDOW_TURN_R04_NATIVE.blend'
        if path.exists():
            raise RuntimeError('Preserve prior native cache; use a new output folder')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        record={'schema':'gravity-window-turn-runtime-checkpoint/1',
            'native_path':path.name,'native_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'native_bytes':path.stat().st_size,'authored_frames':[3020,3053],
            'resolution':[scene.render.resolution_x,scene.render.resolution_y],
            'samples':scene.cycles.samples,'threads_mode':scene.render.threads_mode,
            'threads':scene.render.threads,'source_video_pixels':0,
            'native_scene_saved_before_render':True,'actor_builds_per_batch':1,
            'reviewed_source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [entry,HERE.with_name('art.py'),HERE.with_name('environment.py')]},
            'runtime_entry_sha256':hashlib.sha256(HERE.read_bytes()).hexdigest(),
            'final_quality_status':'HOLD'}
        (args.out/'NATIVE_RUNTIME_CHECKPOINT.json').write_text(json.dumps(record,indent=2)+'\n')
        args.save_native=False
    return scene

native.D.configure=configure
native.build=build
native.main()
