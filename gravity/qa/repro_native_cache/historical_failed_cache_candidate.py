# Historical rejected zero-height-crop driver. Do not rerun by default.
# Preserved reproduction copy; output paths remain under ignored outputs/.
"""Two renders of the same saved authored scene; no source-video input."""
import bpy
import hashlib
import json
import time
from pathlib import Path

project=Path(__file__).resolve().parents[2]
base=project/'outputs'/'native-cache-audit'
base.mkdir(parents=True,exist_ok=True)
source=project/'outputs/native-058bc80511069137/F008098.blend'
source_receipt=json.loads(source.with_suffix('.json').read_text())
original_hash=hashlib.sha256(source.read_bytes()).hexdigest()
if original_hash!='aac18dd8269a957e8b120e3578c96f190715f5e228e18106130aa42babb10e95':
    raise RuntimeError('Saved R04 scene changed before audit')
room_cut=607
report={'status':'STARTED_NO_VISUAL_PASS','frame':8098,'source_blend':str(source),
        'source_blend_sha256':original_hash,'source_code_sha256':source_receipt['source_sha256'],
        'baseline_png_sha256':source_receipt['png_sha256'],
        'baseline_render_seconds':source_receipt['render_seconds'],
        'native_room_orders_inclusive':[1,607],'native_foreground_orders_inclusive':[608,723],
        'external_reference_inputs':[], 'blender_version':bpy.app.version_string}
def save_report():
    (base/'candidate_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
def setup():
    s=bpy.context.scene
    ordered=[o for o in s.objects if 'canvas_order' in o]
    if sorted(int(o['canvas_order']) for o in ordered)!=list(range(1,724)):
        raise RuntimeError('Ambiguous canvas order; do not guess a different cut')
    if s.frame_current!=8098 or s.render.engine!='CYCLES' or s.use_nodes:
        raise RuntimeError('Unexpected saved scene or compositor')
    if s.camera.data.type!='ORTHO' or abs(s.camera.data.ortho_scale-960)>1e-5:
        raise RuntimeError('Unexpected projection; audit cannot resample it')
    if list(bpy.data.images):raise RuntimeError('Original authored scene already contains image inputs')
    s.render.threads_mode='FIXED';s.render.threads=2
    s.cycles.device='CPU'
    return s,ordered

# Native static cache: double the camera extent and output dimensions together.
# The centre crop retains exactly2 output pixels per authored design unit.
s,ordered=setup()
for o in ordered:o.hide_render=int(o['canvas_order'])>room_cut
s.camera.data.ortho_scale=1920
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.film_transparent=False
s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='32';s.render.image_settings.exr_codec='ZIP'
cache=base/'NATIVE_ROOM_OVERSCAN_F008098.exr'
s.render.filepath=str(cache)
print('AUDIT_PHASE background_cache_begin',flush=True)
start=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-start
report['cache']={'file':str(cache),'sha256':hashlib.sha256(cache.read_bytes()).hexdigest(),
                 'render_seconds':elapsed,'dimensions':[3840,2160],
                 'camera_ortho_scale':1920,'pixels_per_design_unit':2,
                 'samples':s.cycles.samples,'threads':s.render.threads,
                 'storage':'scene-linear32-bit RGBA OpenEXR; ZIP lossless',
                 'native_objects':607,'reference_derived_pixels':False}
save_report()
print('AUDIT_PHASE background_cache_done '+json.dumps(report['cache']),flush=True)

# Restore the unchanged saved native actor/FX and camera. Only the static room
# is omitted from this render. Four front contact objects remain in place.
bpy.ops.wm.open_mainfile(filepath=str(source))
s,ordered=setup()
for o in ordered:o.hide_render=int(o['canvas_order'])<=room_cut
s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.use_compositing=True;s.use_nodes=True
if hasattr(s.render,'compositor_device'):s.render.compositor_device='CPU'
tree=s.node_tree;tree.nodes.clear();nodes=tree.nodes;links=tree.links
native=nodes.new('CompositorNodeRLayers');native.layer=s.view_layers[0].name
cache_image=bpy.data.images.load(str(cache),check_existing=False)
if tuple(cache_image.size)!=(3840,2160) or not cache_image.is_float:
    raise RuntimeError('Unexpected native cache format')
background=nodes.new('CompositorNodeImage');background.image=cache_image
crop=nodes.new('CompositorNodeCrop');crop.use_crop_size=True
if hasattr(crop,'relative'):crop.relative=False
crop.min_x=960;crop.max_x=2880;crop.min_y=540;crop.max_y=1620
links.new(background.outputs['Image'],crop.inputs['Image'])
over=nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1
over.use_premultiply=False
links.new(crop.outputs['Image'],over.inputs[1]);links.new(native.outputs['Image'],over.inputs[2])
output=nodes.new('CompositorNodeComposite');links.new(over.outputs['Image'],output.inputs['Image'])
candidate=base/'frame_008098_native_cached.png';s.render.filepath=str(candidate)
print('AUDIT_PHASE native_foreground_composite_begin',flush=True)
start=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-start
report['candidate']={'file':str(candidate),'sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),
                     'render_and_composite_seconds':elapsed,'dimensions':[1920,1080],
                     'samples':s.cycles.samples,'threads':s.render.threads,
                     'native_foreground_objects':116,'cache_crop_xyxy':[960,540,2880,1620],
                     'cache_colorspace':cache_image.colorspace_settings.name,
                     'compositor':'Blender native render layer over central crop of native-only EXR',
                     'resampling':'none; integer crop at original pixel density'}
report['status']='RENDERED_DIAGNOSTIC_ONLY_NO_VISUAL_PASS'
report['source_blend_sha256_after']=hashlib.sha256(source.read_bytes()).hexdigest()
if report['source_blend_sha256_after']!=original_hash:raise RuntimeError('Original blend changed')
save_report()
print('AUDIT_PHASE complete '+json.dumps(report),flush=True)
