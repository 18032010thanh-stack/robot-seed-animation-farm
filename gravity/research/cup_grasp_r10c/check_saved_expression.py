"""Read-only expression keys/visibility check of an opened native blend."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from volumetric.face import _select_group

parser=argparse.ArgumentParser()
parser.add_argument('--output',required=True)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
frames=set(range(7954,7995))
objects=[o for o in scene.objects if o.get('gravity_face_state_group')]
failures=[]
for obj in objects:
 action=obj.animation_data.action if obj.animation_data else None
 for path in ('hide_render','hide_viewport'):
  curve=next((c for c in action.fcurves if c.data_path==path),None) if action else None
  keys={int(round(p.co.x)) for p in curve.keyframe_points} if curve else set()
  missing=sorted(frames-keys)
  if missing:failures.append({'object':obj.name,'path':path,'missing_frames':missing})
  if curve and any(p.interpolation!='CONSTANT' for p in curve.keyframe_points):
   failures.append({'object':obj.name,'path':path,'failure':'visibility key interpolation is not CONSTANT'})
rows=[]
for frame in sorted(frames):
 scene.frame_set(frame);bpy.context.view_layer.update()
 visible=[o for o in objects if not o.hide_render]
 groups=sorted({o['gravity_face_state_group'] for o in visible})
 expected,timing_status=_select_group(None,frame,'cup')
 rows.append({'frame':frame,'expected_group':expected,'visible_groups':groups,
              'visible_objects':len(visible),'pass':groups==[expected],
              'timing_status':timing_status})
receipt={'status':'NATIVE_EXPRESSION_KEY_REPLAY_ONLY','pass':not failures and all(r['pass'] for r in rows),
         'scene_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
         'face_module_sha256':hashlib.sha256((HERE.parents[1]/'volumetric/face.py').read_bytes()).hexdigest(),
         'checked_expression_objects':len(objects),'frames':rows,'key_failures':failures,
         'local_render_calls':0,'visual_expression_approval':False,'G1':False,'G2':False}
Path(args.output).write_text(json.dumps(receipt,indent=2)+'\n')
print('CUP_EXPRESSION_REPLAY',receipt['pass'],len(objects),len(rows),args.output,flush=True)
