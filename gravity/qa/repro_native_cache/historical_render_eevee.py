# Historical one-attempt EEVEE audit; no demonstrated runtime benefit.
# Preserved reproduction copy; output paths remain under ignored outputs/.
import bpy
import json
import time
from pathlib import Path

project=Path(__file__).resolve().parents[2]
base=project/'outputs'/'eevee-audit'
base.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.render.threads_mode='FIXED'
s.render.threads=2
s.eevee.taa_render_samples=128
s.render.filepath=str(base/'frame_008098_eevee.png')
# Preserve every authored object, material, transparency flag and view setting.
# Only this isolated in-memory scene's engine, samples and output are changed.
start=time.perf_counter()
bpy.ops.render.render(write_still=True)
report={'status':'rendered','frame':8098,'engine':s.render.engine,
        'blender_version':bpy.app.version_string,'samples':s.eevee.taa_render_samples,
        'threads':s.render.threads,'render_seconds':time.perf_counter()-start,
        'output':s.render.filepath,'production_blend_saved':False}
(base/'render_result.json').write_text(json.dumps(report,indent=2)+'\n')
print('EEVEE_RENDER_RESULT '+json.dumps(report))
