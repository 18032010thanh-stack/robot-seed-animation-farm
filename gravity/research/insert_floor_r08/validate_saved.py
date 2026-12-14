"""Read-only compare the actual baseline scene with the bounded floor build."""
import argparse,sys,json,hashlib
from pathlib import Path
from collections import Counter
import bpy
ap=argparse.ArgumentParser();ap.add_argument('--baseline',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
def capture(path):
 bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False);s=bpy.context.scene;items=Counter()
 for o in s.objects:
  if o.type!='MESH':continue
  points=[tuple(round(float(v),7) for v in o.matrix_world@p.co) for p in o.data.vertices]
  polys=[list(p.vertices) for p in o.data.polygons]
  items[hashlib.sha256(json.dumps([points,polys],separators=(',',':')).encode()).hexdigest()]+=1
 return items,dict(Counter(o.get('gravity_component') for o in s.objects if o.get('gravity_component'))),list(sum([list(r) for r in s.camera.matrix_world],[]))
old,_,oldcam=capture(a.baseline);new,roles,newcam=capture(a.candidate);same=sum((old&new).values())
assert oldcam==newcam
assert roles=={'insert_floor_gap_core':11,'insert_floor_soft_worn_arc':2},roles
assert sum(old.values())==sum(new.values())==198
assert same==185,same
r={'status':'READ_ONLY_SAVED_NATIVE_DIAGNOSTIC','baseline_scene_sha256':hashlib.sha256(a.baseline.read_bytes()).hexdigest(),'candidate_scene_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'frame':8137,'retained_complete_mesh_geometries':same,'changed_floor_meshes':13,'total_meshes':198,'camera_equal':True,'target_roles':roles,'local_render_calls':0,'G1':False,'G2':False,'G3':False}
a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
