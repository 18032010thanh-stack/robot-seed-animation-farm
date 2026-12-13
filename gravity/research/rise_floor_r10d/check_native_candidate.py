"""Apply isolated floor candidate to a saved native scene; never render."""
import bpy
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from candidate import apply_candidate

out=Path(sys.argv[sys.argv.index('--')+1]);out.parent.mkdir(parents=True,exist_ok=True)
original=Path(bpy.data.filepath);original_hash=hashlib.sha256(original.read_bytes()).hexdigest()
scene=bpy.context.scene
camera=scene.camera
before={}
for f in (8058,8087,8117):
    scene.frame_set(f)
    before[f]={'camera':list(sum((list(row) for row in camera.matrix_world),[])),
               'objects':len(scene.objects),'visible':sorted(o.name for o in scene.objects if not o.hide_render)}
result=apply_candidate()
for f in (8058,8087,8117):
    scene.frame_set(f)
    after={'camera':list(sum((list(row) for row in camera.matrix_world),[])),
           'objects':len(scene.objects),'visible':sorted(o.name for o in scene.objects if not o.hide_render)}
    assert after==before[f]
assert not [i for i in bpy.data.images if i.source in {'FILE','MOVIE','SEQUENCE'}]
assert not [n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
assert hashlib.sha256(original.read_bytes()).hexdigest()==original_hash
result.update({'schema':'gravity.r10d-floor.native-check.v1','render_invoked':False,
               'input_blend_sha256':original_hash,'input_unchanged':True,
               'camera_and_visibility_identical_frames':[8058,8087,8117],
               'external_images':0,'candidate_module_sha256':hashlib.sha256(Path(__file__).with_name('candidate.py').read_bytes()).hexdigest(),
               'parameter_file_sha256':hashlib.sha256(Path(__file__).with_name('contact_field_candidate.json').read_bytes()).hexdigest()})
out.write_text(json.dumps(result,indent=2)+'\n')
print('NATIVE_FLOOR_CANDIDATE',json.dumps(result))
