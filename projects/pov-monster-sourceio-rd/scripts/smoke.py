"""Gate 0: verify SourceIO registration and a tiny original CPU render.
This is deliberately NOT an imported map or visual fidelity test.
"""
import json
import os
import time
from pathlib import Path

import addon_utils
import bpy

out = Path(os.environ["POV_SMOKE_OUT"])
(out / "frames").mkdir(parents=True, exist_ok=True)
started = time.monotonic()
assert bpy.app.version >= (4, 5, 0), bpy.app.version_string
module = addon_utils.enable("SourceIO", default_set=True, persistent=True)
if module is None:
    raise RuntimeError("SourceIO add-on did not enable")

from SourceIO.blender_bindings.operators.source1_operators import (
    SOURCEIO_OT_BSPImport, SOURCEIO_OT_MDLImport,
    SOURCEIO_OT_VTFImport, SOURCEIO_OT_VMTImport,
)

operators = []
for cls in (SOURCEIO_OT_BSPImport, SOURCEIO_OT_MDLImport, SOURCEIO_OT_VTFImport, SOURCEIO_OT_VMTImport):
    namespace, name = cls.bl_idname.split(".", 1)
    op = getattr(getattr(bpy.ops, namespace), name)
    op.get_rna_type()  # Raises if the operator is not actually registered.
    operators.append(cls.bl_idname)
print("SOURCEIO_REGISTERED", operators, flush=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 2
scene.cycles.use_denoising = False
scene.render.resolution_x = 320
scene.render.resolution_y = 180
scene.render.resolution_percentage = 100
scene.render.fps = 15
scene.render.fps_base = 1.0
scene.frame_start = 1
scene.frame_end = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(out / "frames" / "frame-")
scene.render.threads_mode = "FIXED"
scene.render.threads = 2

cube = bpy.data.objects.get("Cube")
assert cube is not None and scene.camera is not None
cube.rotation_euler.z = 0
cube.keyframe_insert(data_path="rotation_euler", frame=1)
cube.rotation_euler.z = 2.8
cube.keyframe_insert(data_path="rotation_euler", frame=30)
scene.frame_set(1)
render_start = time.monotonic()
bpy.ops.render.render(animation=True)
elapsed = time.monotonic() - render_start
assert len(list((out / "frames").glob("frame-*.png"))) == 30
report = {
    "status": "sourceio_registered_and_frames_rendered",
    "blender": bpy.app.version_string,
    "sourceio_module": str(module.__file__),
    "registered_operators": operators,
    "frame_count": 30,
    "fps": 15,
    "resolution": [320, 180],
    "seconds": 2,
    "render_seconds": elapsed,
    "seconds_per_frame": elapsed / 30,
    "elapsed_seconds": time.monotonic() - started,
    "bsp_import": "NOT_TESTED",
    "mdl_import": "NOT_TESTED",
    "facial_flex": "NOT_TESTED",
    "reference_match": "NOT_TESTED",
}
(out / "metrics.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report), flush=True)
