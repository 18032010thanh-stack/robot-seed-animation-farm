"""Read-only native head/camera data for a bounded NPR material experiment."""
from pathlib import Path
import bpy, json, hashlib

ROOT = Path('/workspace/scratch/21938aeb3c20')
OUT = ROOT / 'private_qa/rise_head_style'
rows = []
for batch, frame in [('b001', 8058), ('b002', 8087), ('b003', 8117)]:
    path = ROOT / f'private_qa/volume_r08_{batch}/outputs/volume-25eb0c7f5e3bea66/rise_{frame}_{frame}_animated.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    head = bpy.data.objects['GravityHeadVolume']
    camera = scene.camera
    projection = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1920, y=1080)
    rows.append(dict(frame=frame, blend_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        head_matrix=list(map(list, head.matrix_world)),
        radius=float(head['gravity_head_radius']),
        camera_matrix=list(map(list, camera.matrix_world)),
        projection_matrix=list(map(list, projection)),
        material=head.data.materials[0].name,
        material_signature=head.data.materials[0].get('gravity_material_signature')))
(OUT / 'native_geometry.json').write_text(json.dumps(rows, indent=2) + '\n')
print(json.dumps({'frames': [r['frame'] for r in rows], 'local_render': False, 'source_scene_changed': False}))
