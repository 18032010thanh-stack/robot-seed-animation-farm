"""Render a continuous source-frame interval using only a saved native scene."""
import argparse, json, sys, time
from pathlib import Path
import bpy

p=argparse.ArgumentParser()
p.add_argument('--start',type=int,required=True)
p.add_argument('--end',type=int,required=True)
p.add_argument('--directory',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
assert a.start<a.end
assert scene.frame_start<=a.start+1 and scene.frame_end>=a.end
out=Path(a.directory).resolve();out.mkdir(parents=True,exist_ok=True)
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
start=time.monotonic()
for frame in range(a.start,a.end):
    scene.frame_set(frame+1)
    scene.render.filepath=str(out/f'F{frame:06d}.png')
    bpy.ops.render.render(write_still=True)
    print(json.dumps({'source_frame':frame,'elapsed_seconds':round(time.monotonic()-start,3)}),flush=True)

