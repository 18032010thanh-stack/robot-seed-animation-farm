"""Render only the saved native scene in a fresh process, without author code."""
import argparse,sys
from pathlib import Path
import bpy

p=argparse.ArgumentParser(); p.add_argument('--frame',type=int,required=True); p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
scene.frame_set(a.frame+1)
scene.render.filepath=str(Path(a.output).resolve())
bpy.ops.render.render(write_still=True)
