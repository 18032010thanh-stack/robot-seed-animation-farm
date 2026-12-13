"""Verify whether the new native head producer changes native room pixels.

Read two Blender-generated EXRs only. This performs no render, image editing,
cache rebinding, provenance mutation or reference-image access.
"""
from pathlib import Path
import hashlib
import json
import bpy
import numpy as np

R=Path(__file__).resolve().parents[2]
OLD='e87923b7fe8da54bbad17082e767a58edba4cd6cc99aa9baa027e5f048be47db'
NEW='3eb63ca6a211a9e4641b60af938590dde55b6fb9d8bf63871be227c6a43b6125'


def read(identity):
    directory=R/'outputs/native-room-cache'/identity
    manifest=directory/'manifest.json';record=json.loads(manifest.read_text())
    p=directory/'room_linear.exr'
    assert record['native_only'] and record['external_reference_inputs']==[]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==record['cache_sha256']
    im=bpy.data.images.load(str(p),check_existing=False)
    assert tuple(im.size)==(3840,2160) and im.is_float
    pixels=np.empty(3840*2160*4,dtype=np.float32);im.pixels.foreach_get(pixels)
    assert np.isfinite(pixels).all() and np.count_nonzero(pixels)>3840*2160
    bpy.data.images.remove(im)
    return record,pixels,hashlib.sha256(manifest.read_bytes()).hexdigest()


old,a,old_manifest=read(OLD)
new,b,new_manifest=read(NEW)
delta=np.abs(a-b);same=bool(np.array_equal(a,b))
report={'status':'NATIVE_ROOM_PIXELS_EXACT_OLD_W5_PROJECTION_QA_REUSABLE' if same else 'NATIVE_ROOM_PIXELS_DIFFER_REQUIRES_ACTUAL_PROJECTION_REVIEW',
        'old_identity':OLD,'new_identity':NEW,'old_exr_sha256':old['cache_sha256'],'new_exr_sha256':new['cache_sha256'],
        'old_manifest_sha256':old_manifest,'new_manifest_sha256':new_manifest,
        'new_cache_render_seconds':new['cache_render_seconds'],'room_mesh_objects':new['room_mesh_objects'],
        'float_RGBA_components':int(a.size),'changed_components':int(np.count_nonzero(delta)),
        'max_abs_linear_RGBA_delta':float(delta.max()),'linear_RGBA_exact':same,
        'producer_files_changed':[k for k in old['provenance']['files'] if old['provenance']['files'][k]!=new['provenance']['files'][k]],
        'native_cache_helper_unchanged':old['provenance']['files']['native_room_cache.py']==new['provenance']['files']['native_room_cache.py'],
        'original_projection_QA':'qa/cache_room_w5_r11.json',
        'cache_manifest_mutated':False,'old_cache_guard_overridden':False,'reference_image_inputs':0,
        'limits':'This verifies the native background only. Final body/head/FX integration, reference likeness and motion still require their actual artifacts.'}
(R/'qa/cache_head_n3_r12.json').write_text(json.dumps(report,indent=2)+'\n')
print('CACHE_PIXEL_QA '+json.dumps(report),flush=True)
