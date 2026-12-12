# Historical driver: saves valid foreground, then triggers known invalid-crop EXR abort.
# Preserved reproduction copy; output paths remain under ignored outputs/.
"""One actual f8098 foreground render; reuse and inspect the original native cache."""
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
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='aac18dd8269a957e8b120e3578c96f190715f5e228e18106130aa42babb10e95'
assert sha(cache)=='18cd3d1fac98a4f4034f35f67a2559acbff6053ecc43af1ab4a5873ca56b1693'
s=bpy.context.scene
assert s.frame_current==8098 and s.render.engine=='CYCLES' and not s.use_nodes
assert not list(bpy.data.images)
ordered=[o for o in s.objects if 'canvas_order' in o]
assert sorted(int(o['canvas_order']) for o in ordered)==list(range(1,724))
for o in ordered:o.hide_render=int(o['canvas_order'])<=607
s.render.film_transparent=True
s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.device='CPU'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.use_compositing=True;s.use_nodes=True
if hasattr(s.render,'compositor_device'):s.render.compositor_device='CPU'
tree=s.node_tree;tree.nodes.clear();nodes=tree.nodes;links=tree.links
native=nodes.new('CompositorNodeRLayers');native.layer=s.view_layers[0].name
cache_image=bpy.data.images.load(str(cache),check_existing=False)
background=nodes.new('CompositorNodeImage');background.image=cache_image
crop=nodes.new('CompositorNodeCrop');crop.use_crop_size=True;crop.relative=False
crop.min_x=960;crop.max_x=2880;crop.min_y=540;crop.max_y=1620
links.new(background.outputs['Image'],crop.inputs['Image'])
over=nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;over.use_premultiply=False
links.new(crop.outputs['Image'],over.inputs[1]);links.new(native.outputs['Image'],over.inputs[2])
output=nodes.new('CompositorNodeComposite');links.new(over.outputs['Image'],output.inputs['Image'])
files=nodes.new('CompositorNodeOutputFile');files.base_path=str(base)
files.format.file_format='OPEN_EXR';files.format.color_mode='RGBA';files.format.color_depth='32'
files.format.exr_codec='ZIP';files.file_slots[0].path='RAW_FOREGROUND_'
links.new(native.outputs['Image'],files.inputs[0])
files.file_slots.new('CROPPED_NATIVE_CACHE_')
links.new(crop.outputs['Image'],files.inputs[1])
report={'frame':8098,'source_blend_sha256':sha(source),'cache_sha256':sha(cache),
        'film_transparent_before':s.render.film_transparent,
        'transparent_max_bounces':s.cycles.transparent_max_bounces,
        'composite_use_alpha':output.use_alpha,
        'alpha_over_inputs':[(i.name,i.identifier) for i in over.inputs],
        'crop_readback':{key:getattr(crop,key) for key in ['relative','min_x','max_x','min_y','max_y','use_crop_size']},
        'external_reference_inputs':[]}
s.render.filepath=str(base/'foreground_diagnostic_F008098.png')
start=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-start
report['render_seconds']=elapsed;report['film_transparent_after']=s.render.film_transparent
report['outputs']={}
for name in ['RAW_FOREGROUND_8098.exr','CROPPED_NATIVE_CACHE_8098.exr']:
    path=base/name
    if not path.exists():raise RuntimeError('Missing diagnostic output '+name)
    im=bpy.data.images.load(str(path),check_existing=False)
    w,h=im.size;a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)
    report['outputs'][name]={'sha256':sha(path),'size':[w,h],
        'min_rgba':a.min((0,1)).tolist(),'max_rgba':a.max((0,1)).tolist(),'mean_rgba':a.mean((0,1)).tolist(),
        'alpha_zero_fraction':float((a[:,:,3]==0).mean()),'alpha_one_fraction':float((a[:,:,3]==1).mean()),
        'top_left_rgba':a[-1,0].tolist()}
    im.save_render(str(path.with_suffix('.png')),scene=s)
report['source_blend_sha256_after']=sha(source)
(base/'foreground_diagnostic.json').write_text(json.dumps(report,indent=2)+'\n')
print('FOREGROUND_DIAGNOSTIC '+json.dumps(report),flush=True)
