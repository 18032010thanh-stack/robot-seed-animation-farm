"""Read-only native ray probe of actual saved R10D/R10E frame; never render."""
import bpy
import hashlib
import json
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
frame, output = int(args[0]), Path(args[1])
scene = bpy.context.scene
scene.frame_set(frame)
depsgraph = bpy.context.evaluated_depsgraph_get()
camera = scene.camera
view = camera.data.view_frame(scene=scene)
width, height = scene.render.resolution_x, scene.render.resolution_y
origin = camera.matrix_world.translation.copy()
xmin, xmax = min(v.x for v in view), max(v.x for v in view)
ymin, ymax = min(v.y for v in view), max(v.y for v in view)
points = [(1040, 565), (1050, 560), (1060, 555), (1070, 547), (1050, 520), (1070, 535)]
rows = []
for px, py in points:
    local = Vector((xmin + px / width * (xmax - xmin),
                    ymin + (1 - py / height) * (ymax - ymin), view[0].z))
    direction = (camera.matrix_world.to_3x3() @ local).normalized()
    start = origin.copy()
    skipped = []
    hit = None
    for attempt in range(200):
        ok, location, normal, face, obj, matrix = scene.ray_cast(depsgraph, start, direction, distance=100)
        if not ok:
            break
        if obj.hide_render or not getattr(obj, 'visible_camera', True):
            skipped.append(obj.name)
            start = location + direction * 0.0001
            continue
        material = None
        try:
            mat_index = obj.evaluated_get(depsgraph).data.polygons[face].material_index
            material = obj.material_slots[mat_index].name
        except (IndexError, AttributeError):
            pass
        hit = {'object': obj.name, 'material': material, 'depth_m': (location - origin).length,
               'world_xyz': list(location), 'face': face}
        break
    rows.append({'pixel_xy': [px, py], 'first_camera_enabled_mesh_hit': hit,
                 'skipped_camera_hidden_hits': skipped})
blend = Path(bpy.data.filepath)
data = {'schema': 'gravity.r10e.saved-glint-visibility-probe.v1', 'frame': frame,
        'blend': str(blend), 'blend_sha256': hashlib.sha256(blend.read_bytes()).hexdigest(),
        'method': 'Saved scene.frame_set only; native scene.ray_cast; camera-hidden support skipped.',
        'rows': rows, 'limits': ['Native ray casting does not model transparent shader transmission.',
                               'This probe identifies owning visible geometry at sampled pixels, not source anatomy.'],
        'runtime_setters_called': False, 'local_render_calls': 0, 'saved_scene_modified': False}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(data, indent=2) + '\n')
print('R10E_GLINT_PROBE', json.dumps({'frame': frame, 'objects': [r['first_camera_enabled_mesh_hit']['object'] if r['first_camera_enabled_mesh_hit'] else None for r in rows]}))
