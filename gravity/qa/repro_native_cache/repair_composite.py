# Compositor-only repair using both existing native EXRs; no geometry rerender.
# Preserved reproduction copy; output paths remain under ignored outputs/.
"""Re-composite two previously rendered native EXRs; no scene geometry is rerendered."""
import bpy
import hashlib
import json
import time
from pathlib import Path
import numpy as np

project=Path(__file__).resolve().parents[2]
base=project/'outputs'/'native-cache-audit'
base.mkdir(parents=True,exist_ok=True)
source=base.parents[1]/'outputs/native-058bc80511069137/F008098.blend'
cache=base/'NATIVE_ROOM_OVERSCAN_F008098.exr'
fg=base/'RAW_FOREGROUND_8098.exr'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='aac18dd8269a957e8b120e3578c96f190715f5e228e18106130aa42babb10e95'
assert sha(cache)=='18cd3d1fac98a4f4034f35f67a2559acbff6053ecc43af1ab4a5873ca56b1693'
s=bpy.context.scene
assert s.frame_current==8098 and s.render.engine=='CYCLES'
for o in s.objects:
    if o.type=='MESH':o.hide_render=True
s.cycles.samples=1;s.cycles.device='CPU'
s.render.film_transparent=True;s.render.threads_mode='FIXED';s.render.threads=2
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8';s.render.use_compositing=True;s.use_nodes=True
if hasattr(s.render,'compositor_device'):s.render.compositor_device='CPU'
nodes=s.node_tree.nodes;nodes.clear();links=s.node_tree.links
ni=nodes.new('CompositorNodeImage');ni.image=bpy.data.images.load(str(fg),check_existing=False)
bi=nodes.new('CompositorNodeImage');bi.image=bpy.data.images.load(str(cache),check_existing=False)
crop=nodes.new('CompositorNodeCrop');crop.use_crop_size=True;crop.relative=False
# Blender4.3 Y1 is the upper border and Y2 is the lower border; unlike X1/X2.
# The preceding attempt reversed these and computed an empty output domain.
crop.max_x=2880;crop.min_x=960;crop.min_y=1620;crop.max_y=540
links.new(bi.outputs['Image'],crop.inputs['Image'])
over=nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;over.use_premultiply=False
links.new(crop.outputs['Image'],over.inputs[1]);links.new(ni.outputs['Image'],over.inputs[2])
out=nodes.new('CompositorNodeComposite');out.use_alpha=True
links.new(over.outputs['Image'],out.inputs['Image'])
fo=nodes.new('CompositorNodeOutputFile');fo.base_path=str(base);fo.file_slots[0].path='VALID_CROPPED_NATIVE_CACHE_'
fo.format.file_format='OPEN_EXR';fo.format.color_mode='RGBA';fo.format.color_depth='32';fo.format.exr_codec='ZIP'
links.new(crop.outputs['Image'],fo.inputs[0])
candidate=base/'frame_008098_native_cached_repaired.png';s.render.filepath=str(candidate)
start=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-start
report={'frame':8098,'repair':'Crop min_y is upper border 1620; max_y is lower border540',
        'recomposition_only':True,'native_geometry_rendered':0,'existing_native_inputs':
        [{'path':str(p),'sha256':sha(p)} for p in [cache,fg]],'external_reference_inputs':[],
        'composite_seconds':elapsed,'candidate':str(candidate),'candidate_sha256':sha(candidate),
        'source_blend_sha256_after':sha(source),'source_scene_frame':8098,'inputs':{}}
for path in [fg,base/'VALID_CROPPED_NATIVE_CACHE_8098.exr']:
    im=bpy.data.images.load(str(path),check_existing=False)
    w,h=im.size;a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)
    report['inputs'][path.name]={'sha256':sha(path),'size':[w,h],
       'min_rgba':a.min((0,1)).tolist(),'max_rgba':a.max((0,1)).tolist(),'mean_rgba':a.mean((0,1)).tolist(),
       'alpha_zero_fraction':float((a[:,:,3]==0).mean()),'alpha_one_fraction':float((a[:,:,3]==1).mean())}
(base/'repair_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('REPAIR_COMPOSITE '+json.dumps(report),flush=True)
