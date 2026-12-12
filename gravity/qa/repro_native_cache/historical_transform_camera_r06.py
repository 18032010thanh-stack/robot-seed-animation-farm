# Historical failed Transform-camera probe; no default rerun.
"""Actual8058/8117 saved R06 geometry, native cache camera equivalence only."""
import bpy
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import native_room_cache
base=ROOT/'outputs'/'native-camera-audit';base.mkdir(parents=True,exist_ok=True)
manifest=ROOT/'outputs/native-room-cache/0fc122a9c1e1a93a5612d53289ba91b0eb8d4ee2f2357e40a743eb396c6c6f6d/manifest.json'
metadata=json.loads(manifest.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
expected={8058:'5d2aef73f7283ac2ab39dc5c51abaa7b0fa72af9503d14e3e62db69ad6d5c0d8',
          8117:'d55ac33dd81cb61df9814258430b8b34d56574f7188ab51d7b9a4615a1bf2f8a'}
records=[]
for frame,camera in [(8058,(480,273,960,0,0)),(8117,(476.5,265,941,0,0))]:
    source=ROOT/'outputs/native-8e3c740c8a609879'/f'F{frame:06d}.blend'
    baseline=ROOT/'outputs/local-native-r06'/f'frame_{frame:06d}.png'
    assert sha(baseline)==expected[frame]
    original_sha=sha(source)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    s=bpy.context.scene
    assert s.frame_current==frame and s.render.engine=='CYCLES'
    meshes=[o for o in s.objects if o.type=='MESH']
    assert all('canvas_order' in o for o in meshes)
    room=[o for o in meshes if int(o['canvas_order'])<=607]
    assert len(room)==607
    for o in room:o.hide_render=True
    s.render.threads_mode='FIXED';s.render.threads=3
    configured=time.perf_counter()
    im=native_room_cache.configure_compositor(s,metadata,camera)
    configure_seconds=time.perf_counter()-configured
    s.render.filepath=str(base/f'frame_{frame:06d}_cached.png')
    begin=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-begin
    assert sha(source)==original_sha
    record={'frame':frame,'source_code_family':'R06 8e3c740c8a609879',
        'source_blend':str(source.relative_to(ROOT)),'source_blend_sha256':original_sha,
        'source_blend_unchanged':True,'baseline':str(baseline.relative_to(ROOT)),
        'baseline_sha256':sha(baseline),'candidate':str(Path(s.render.filepath).relative_to(ROOT)),
        'candidate_sha256':sha(s.render.filepath),'camera':camera,
        'cache_identity':metadata['cache_identity'],'cache_sha256':metadata['cache_sha256'],
        'cache_rendered':False,'configured_seconds':configure_seconds,'render_seconds':elapsed,
        'samples':s.cycles.samples,'threads':s.render.threads,'engine':s.render.engine,
        'hidden_room_meshes':len(room),'native_foreground_meshes':len(meshes)-len(room),
        'file_backed_images':[i.filepath for i in bpy.data.images if i.source in {'FILE','MOVIE','SEQUENCE'}],
        'external_reference_images':0,'status':'RENDERED_UNREVIEWED_CAMERA_EQUIVALENCE'}
    records.append(record)
    (base/'render_receipts.json').write_text(json.dumps(records,indent=2)+'\n')
    print('NATIVE_CAMERA_AUDIT '+json.dumps(record),flush=True)
