# Preserved actual-frame native-plane probe; no default rerun.
"""Two actual R06 camera frames using only a verified native-rendered room EXR."""
import bpy
import hashlib
import json
from pathlib import Path
import time

ROOT=Path(__file__).resolve().parents[2]
base=ROOT/'outputs'/'native-plane-audit';base.mkdir(parents=True,exist_ok=True)
manifest=ROOT/'outputs/native-room-cache/0fc122a9c1e1a93a5612d53289ba91b0eb8d4ee2f2357e40a743eb396c6c6f6d/manifest.json'
metadata=json.loads(manifest.read_text())
cache=Path(metadata['cache_path'])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(cache)==metadata['cache_sha256']=='df10ab816afe24edabe3dee7241834eec6539d9822363be9dd89096ec9eaa73a'
assert metadata['native_only'] and metadata['external_reference_inputs']==[]
for name,digest in metadata['provenance']['files'].items():assert sha(ROOT/name)==digest
expected={8058:'5d2aef73f7283ac2ab39dc5c51abaa7b0fa72af9503d14e3e62db69ad6d5c0d8',
          8117:'d55ac33dd81cb61df9814258430b8b34d56574f7188ab51d7b9a4615a1bf2f8a'}
records=[]
for frame,camera in [(8058,(480,273,960,0,0)),(8117,(476.5,265,941,0,0))]:
    source=ROOT/'outputs/native-8e3c740c8a609879'/f'F{frame:06d}.blend'
    baseline=ROOT/'outputs/local-native-r06'/f'frame_{frame:06d}.png'
    assert sha(baseline)==expected[frame]
    original_sha=sha(source);bpy.ops.wm.open_mainfile(filepath=str(source))
    s=bpy.context.scene;assert s.frame_current==frame and s.render.engine=='CYCLES'
    assert not [i for i in bpy.data.images if i.source in {'FILE','MOVIE','SEQUENCE'}]
    meshes=[o for o in s.objects if o.type=='MESH']
    assert all('canvas_order' in o for o in meshes)
    room=[o for o in meshes if int(o['canvas_order'])<=607];assert len(room)==607
    for o in room:o.hide_render=True
    s.render.threads_mode='FIXED';s.render.threads=2;s.use_nodes=False
    s.render.use_compositing=False;s.render.film_transparent=False
    before=time.perf_counter()
    image=bpy.data.images.load(str(cache),check_existing=False)
    assert tuple(image.size)==(3840,2160) and image.is_float
    assert image.colorspace_settings.name=='Linear Rec.709'
    image.alpha_mode='PREMUL'
    mesh=bpy.data.meshes.new('NativeRenderedRoomCacheMesh_PROBE')
    mesh.from_pydata([(-480,270,.5),(1440,270,.5),(1440,-810,.5),(-480,-810,.5)],[],[(0,3,2,1)])
    mesh.update();uv=mesh.uv_layers.new(name='NativeCacheUV')
    uv_by_vertex={0:(0,1),1:(1,1),2:(1,0),3:(0,0)}
    for loop in mesh.loops:uv.data[loop.index].uv=uv_by_vertex[loop.vertex_index]
    quad=bpy.data.objects.new('NativeRenderedRoomCache_PROBE',mesh);s.collection.objects.link(quad)
    cx,cy,width,roll,tilt=camera;assert roll==tilt==0
    scale=960/width;quad.scale=(scale,scale,1);quad.location=(480-scale*cx,-270+scale*cy,0)
    mat=bpy.data.materials.new('NativeRenderedRoomCacheEmission_PROBE');mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
    texture=nodes.new('ShaderNodeTexImage');texture.image=image;texture.interpolation='Linear';texture.extension='CLIP'
    uv_node=nodes.new('ShaderNodeUVMap');uv_node.uv_map=uv.name
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Strength'].default_value=1
    output=nodes.new('ShaderNodeOutputMaterial')
    links.new(uv_node.outputs['UV'],texture.inputs['Vector'])
    links.new(texture.outputs['Color'],emission.inputs['Color'])
    links.new(emission.outputs['Emission'],output.inputs['Surface']);mesh.materials.append(mat)
    configure_seconds=time.perf_counter()-before
    s.render.filepath=str(base/f'frame_{frame:06d}_native_plane.png')
    start=time.perf_counter();bpy.ops.render.render(write_still=True);elapsed=time.perf_counter()-start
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
       'native_cache_quads':1,'material':'opaque emission1, Linear image interpolation, original native EXR only',
       'plane_world_vertices':[list(v.co) for v in mesh.vertices],
       'plane_scale':list(quad.scale),'plane_location':list(quad.location),
       'compositor':False,'external_reference_images':0,
       'status':'RENDERED_UNREVIEWED_CAMERA_EQUIVALENCE'}
    records.append(record);(base/'render_receipts.json').write_text(json.dumps(records,indent=2)+'\n')
    print('NATIVE_PLANE_AUDIT '+json.dumps(record),flush=True)
