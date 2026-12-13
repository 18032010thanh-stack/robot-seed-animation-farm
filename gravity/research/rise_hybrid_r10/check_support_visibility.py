"""Check the actual R10B native artifact after semantic support hiding.

No image is rendered. The source artifact remains unchanged on disk.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'legacy_contours'))
import bpy
import native_canvas
sys.modules['ink'] = native_canvas
from volumetric.illustration import hide_support_from_camera

p = argparse.ArgumentParser()
p.add_argument('--input', required=True, type=Path)
p.add_argument('--out', required=True, type=Path)
args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
before_sha = hashlib.sha256(args.input.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(args.input))
scene = bpy.context.scene
owned = [obj for obj in scene.objects if obj.get('gravity_role_in_hybrid')]
art = [obj for obj in scene.objects if obj.get('gravity_hybrid_version')]
face = [obj for obj in scene.objects if obj.get('gravity_face_version')]
original_art_camera = {obj.name: obj.visible_camera for obj in art}
original_camera = {obj.name: obj.visible_camera for obj in scene.objects}
before = []
for frame in (8058, 8087, 8117):
    scene.frame_set(frame)
    before.append({'frame': frame, 'camera_visible_construction_face':
        [obj.name for obj in face if obj.visible_camera and not obj.hide_render]})
policy = hide_support_from_camera(scene, {'objects': owned, 'rig': bpy.data.objects['GravityV1Rig']})
checks = []
for frame in range(8058, 8118):
    scene.frame_set(frame)
    assert not any(obj.visible_camera for obj in face)
    assert all(obj.visible_camera == original_art_camera[obj.name] for obj in art)
    checks.append({'frame': frame, 'camera_visible_construction_face': 0,
                   'visible_art_objects': sum(obj.visible_camera and not obj.hide_render for obj in art)})
changed = [obj.name for obj in scene.objects if obj.visible_camera != original_camera[obj.name]]
assert all(bpy.data.objects[name].get('gravity_face_version') for name in changed)
assert hashlib.sha256(args.input.read_bytes()).hexdigest() == before_sha
receipt = {'version': 'hybrid_semantic_support_visibility_check_1',
    'actual_input_run': 49089847382, 'actual_blend_sha256': before_sha,
    'input_file_unchanged': True, 'renders_performed': 0,
    'before': before, 'policy': policy, 'checks': checks,
    'art_objects_camera_flags_unchanged': len(art),
    'only_construction_facial_camera_flags_changed': changed,
    'status': 'NATIVE_VISIBILITY_PASS_ACTUAL_CORRECTED_RENDER_REQUIRED'}
args.out.parent.mkdir(parents=True, exist_ok=True)
args.out.write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({'status': receipt['status'], 'changed': len(changed),
                  'art_objects': len(art), 'frames_checked': len(checks)}))
