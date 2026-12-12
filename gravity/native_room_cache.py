"""Hash-verified native Cycles room cache for source frames8058–8117 only.

ensure_room_cache(cfg, callback) calls callback() on a cache miss. The callback
must return the background-only scene (or scene,stats) at frame8098 with the
original 960-unit camera and the pinned room mesh count. A miss may replace Blender's
current scene; build the foreground scene after this call.

configure_cached_room(scene, metadata, (cx,cy,width,roll,tilt)) projects only
the verified native EXR on an opaque emission quad behind native foreground.
The tested Blender orthographic projection avoids compositor Transform-domain
errors. configure_compositor remains a compatibility wrapper for the builder.
Actual8058/8117 probes show correct placement/alpha and small resampling
differences. Integration and full-motion QA are separate; this assigns no PASS.
"""
import ast
import hashlib
import inspect
import json
import math
import os
from pathlib import Path
import time

import bpy

ROOT=Path(__file__).resolve().parent
CACHE_ROOT=ROOT/'outputs'/'native-room-cache'
DEPENDENCIES=('room_native.py','native_canvas.py','render_config.json',
              'native_room_cache.py','build_scene.py','legacy_contours/tools2.py',
              'head_native.py')
SCHEMA='native-room-cache-v1'
# Current W5 native background, independently counted without rendering.
# See qa/room_w5_background_geometry.json. Chalk uses head_native.py, so
# that material/geometry dependency is part of the strict producer identity.
EXPECTED_ROOM_MESH_COUNT=1274
TRANSITION_ORIGIN='0fc122a9c1e1a93a5612d53289ba91b0eb8d4ee2f2357e40a743eb396c6c6f6d'
TRANSITION_PROOF=ROOT/'qa'/'native_room_cache_transition.json'
ORIGIN_HELPER=ROOT/'qa'/'repro_native_cache'/'origin_helper_0fc122.py'


def _json(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def _sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def _blender_identity():
    def text(v):return v.decode('utf-8','replace') if isinstance(v,bytes) else str(v)
    return {'version':bpy.app.version_string,'build_hash':text(bpy.app.build_hash),
            'build_branch':text(bpy.app.build_branch),'engine':'CYCLES','device':'CPU'}


def _dependencies():
    return {name:_sha(ROOT/name) for name in DEPENDENCIES}


def _paths(identity):
    if not isinstance(identity,str) or len(identity)!=64 or any(c not in '0123456789abcdef' for c in identity):
        raise ValueError('Invalid native cache identity')
    directory=CACHE_ROOT/identity
    return directory,directory/'room_linear.exr',directory/'manifest.json'


def _producer_signatures(path):
    """Fingerprint the unchanged producer, excluding cache-consumer functions."""
    tree=ast.parse(Path(path).read_text())
    functions={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
    names=('_json','_sha','_blender_identity','_dependencies','_paths','_check_scene')
    nodes={name:functions[name] for name in names}
    for n in tree.body:
        if isinstance(n,ast.Assign):
            for target in n.targets:
                if isinstance(target,ast.Name) and target.id in {'ROOT','CACHE_ROOT','DEPENDENCIES','SCHEMA','EXPECTED_ROOM_MESH_COUNT'}:
                    nodes[target.id]=n
    body=functions['ensure_room_cache'].body
    start=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign)
               and any(isinstance(t,ast.Name) and t.id=='produced' for t in n.targets))
    nodes['ensure_room_cache_render_body']=ast.Module(body=body[start:],type_ignores=[])
    return {name:hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()
            for name,node in nodes.items()}


def _consumer_transition(data):
    """One explicit consumer-only transition; retain the original producer record."""
    if data['cache_identity']!=TRANSITION_ORIGIN or not TRANSITION_PROOF.is_file():
        raise RuntimeError('Native cache source changed without a verified consumer transition')
    proof=json.loads(TRANSITION_PROOF.read_text())
    _,_,manifest=_paths(TRANSITION_ORIGIN)
    current=_dependencies();origin=data['provenance']['files']
    if (proof.get('schema')!='native-cache-consumer-transition-v1'
            or proof.get('origin_cache_identity')!=TRANSITION_ORIGIN
            or proof.get('origin_manifest_sha256')!=_sha(manifest)
            or proof.get('origin_cache_sha256')!=data['cache_sha256']
            or proof.get('consumer_helper_sha256')!=current['native_room_cache.py']
            or proof.get('allowed_changed_dependencies')!=['native_room_cache.py']):
        raise RuntimeError('Native consumer transition proof or origin identity does not match')
    changed={name for name in set(current)|set(origin) if current.get(name)!=origin.get(name)}
    if changed!={'native_room_cache.py'}:
        raise RuntimeError('Native consumer transition forbids changed background/render dependencies')
    if _sha(ORIGIN_HELPER)!=origin['native_room_cache.py']:
        raise RuntimeError('Original native cache helper snapshot differs from its creation hash')
    signatures=_producer_signatures(ORIGIN_HELPER)
    if signatures!=_producer_signatures(ROOT/'native_room_cache.py') or signatures!=proof.get('producer_signatures'):
        raise RuntimeError('Native cache render-producing logic changed; old cache cannot be reused')
    evidence=ROOT/'qa'/'native_cache_plane_audit.json'
    if proof.get('consumer_validation_sha256')!=_sha(evidence):
        raise RuntimeError('Native plane validation evidence changed after the consumer proof')
    return {'proof_path':str(TRANSITION_PROOF.relative_to(ROOT)),
            'proof_sha256':_sha(TRANSITION_PROOF),'origin_cache_identity':TRANSITION_ORIGIN,
            'consumer_helper_sha256':current['native_room_cache.py'],
            'producer_logic_unchanged':True,'cache_rerendered':False}


def _verify(metadata):
    """Always rehash EXR bytes and compare current source/Blender provenance."""
    identity=metadata['cache_identity'];directory,path,manifest=_paths(identity)
    data=json.loads(manifest.read_text())
    if data.get('schema')!=SCHEMA or data.get('cache_identity')!=identity:
        raise RuntimeError('Native room manifest identity mismatch')
    p=data['provenance']
    if hashlib.sha256(_json(p).encode()).hexdigest()!=identity:
        raise RuntimeError('Native room provenance hash mismatch')
    if p['blender']!=_blender_identity():
        raise RuntimeError('Native room cache Blender version has changed')
    if p['files']!=_dependencies():
        data['consumer_transition']=_consumer_transition(data)
    if data.get('external_reference_inputs')!=[] or not data.get('native_only'):
        raise RuntimeError('Native room cache lacks exclusive native provenance')
    if data.get('cache_path')!=str(path.resolve()) or not path.is_file():
        raise RuntimeError('Native room EXR path mismatch or missing file')
    if data.get('dimensions')!=[3840,2160] or data.get('pixels_per_design_unit')!=2:
        raise RuntimeError('Unexpected native cache projection')
    if _sha(path)!=data.get('cache_sha256'):
        raise RuntimeError('Native room EXR bytes do not match the recorded hash')
    for key in ('cache_path','cache_sha256'):
        if key in metadata and metadata[key]!=data[key]:
            raise RuntimeError('Caller metadata differs from native manifest: '+key)
    return data


def _compatible_existing_cache(provenance):
    """Only the documented original cache can cross the consumer change."""
    _,_,manifest=_paths(TRANSITION_ORIGIN)
    if not manifest.is_file():return None
    # A genuinely changed producer is a cache miss. Do not attempt the old
    # consumer-only transition (and abort) when an updated scene needs its
    # own newly rendered cache. No pixels from this stale entry are reused.
    origin=json.loads(manifest.read_text())
    expected=json.loads(_json(origin['provenance']))
    expected['files']['native_room_cache.py']=provenance['files']['native_room_cache.py']
    if expected!=provenance:return None
    data=_verify({'cache_identity':TRANSITION_ORIGIN})
    expected=json.loads(_json(data['provenance']))
    expected['files']['native_room_cache.py']=provenance['files']['native_room_cache.py']
    if expected!=provenance:
        raise RuntimeError('Existing native cache configuration, callback, or background source changed')
    data['cache_hit']=True
    data['cache_reused_via_consumer_transition']=True
    return data


def _check_scene(s,cfg):
    if s.render.engine!='CYCLES' or s.cycles.device!='CPU':
        raise ValueError('Native room cache supports Cycles CPU only')
    if (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)!=(1920,1080,100):
        raise ValueError('Native room cache requires1920x1080 at100 percent')
    if s.render.pixel_aspect_x!=1 or s.render.pixel_aspect_y!=1:
        raise ValueError('Native room cache requires square pixels')
    cam=s.camera
    if (cam is None or cam.data.type!='ORTHO' or abs(cam.data.ortho_scale-960)>1e-6
            or any(abs(a-b)>1e-6 for a,b in zip(cam.location,(480,-270,1000)))
            or any(abs(v)>1e-6 for v in cam.rotation_euler)):
        raise ValueError('Native room cache requires the original canvas camera')
    checks={'samples':s.cycles.samples,'seed':s.cycles.seed,
            'transparent_max_bounces':s.cycles.transparent_max_bounces,
            'view_transform':s.view_settings.view_transform,'look':s.view_settings.look}
    if any(checks[k]!=cfg[k] for k in checks):
        raise ValueError('Scene differs from native cache render configuration')
    if s.cycles.use_denoising or s.cycles.use_animated_seed:
        raise ValueError('Native cache requires fixed sampling and no denoising')
    if s.view_settings.exposure!=0 or s.view_settings.gamma!=1:
        raise ValueError('Native cache requires exposure0/gamma1')


def ensure_room_cache(cfg,build_background_callback):
    """Return native cache metadata; render the pinned native room only on miss."""
    if cfg.get('engine')!='CYCLES' or cfg.get('device')!='CPU' or (cfg.get('width'),cfg.get('height'))!=(1920,1080):
        raise ValueError('Unsupported native cache configuration')
    try:callback_source=inspect.getsource(build_background_callback)
    except (OSError,TypeError) as exc:
        raise ValueError('Cache callback must have readable authored Python source') from exc
    provenance={'files':_dependencies(),'configuration':json.loads(_json(cfg)),
                'blender':_blender_identity(),
                'callback_source_sha256':hashlib.sha256(callback_source.encode()).hexdigest(),
                'source_frame':8098,'scope':[8058,8117],'camera':[480,270,1920,0,0],
                'format':'scene-linear RGBA32 OpenEXR ZIP'}
    identity=hashlib.sha256(_json(provenance).encode()).hexdigest()
    directory,path,manifest=_paths(identity)
    if manifest.is_file():
        result=_verify({'cache_identity':identity});result['cache_hit']=True
        return result
    if path.exists():
        raise RuntimeError('Incomplete cache has EXR without provenance; refuse unverified reuse')
    compatible=_compatible_existing_cache(provenance)
    if compatible is not None:return compatible
    produced=build_background_callback()
    s=produced[0] if isinstance(produced,tuple) else produced
    if not isinstance(s,bpy.types.Scene):raise TypeError('Room callback must return a Blender scene')
    _check_scene(s,cfg)
    meshes=[o for o in s.objects if o.type=='MESH']
    if s.frame_current!=8098 or len(meshes)!=EXPECTED_ROOM_MESH_COUNT or any(o.hide_render for o in meshes):
        raise ValueError(f'Room callback must contain exactly{EXPECTED_ROOM_MESH_COUNT} visible room meshes at8098')
    if sorted(int(o.get('canvas_order',-1)) for o in meshes)!=list(range(1,EXPECTED_ROOM_MESH_COUNT+1)):
        raise ValueError(f'Room callback must preserve native room order1–{EXPECTED_ROOM_MESH_COUNT}')
    if s.use_nodes or any(i.source in {'FILE','MOVIE','SEQUENCE'} for i in bpy.data.images):
        raise RuntimeError('Room cache source must have no compositor or image-backed inputs')
    if _dependencies()!=provenance['files']:
        raise RuntimeError('Room source changed while building the native cache')
    directory.mkdir(parents=True,exist_ok=True)
    temporary=directory/('room-'+str(os.getpid())+'.partial.exr')
    s.camera.data.ortho_scale=1920
    s.render.resolution_x=3840;s.render.resolution_y=2160
    s.render.film_transparent=False
    settings=s.render.image_settings
    settings.file_format='OPEN_EXR';settings.color_mode='RGBA';settings.color_depth='32';settings.exr_codec='ZIP'
    s.render.filepath=str(temporary)
    started=time.perf_counter()
    try:
        bpy.ops.render.render(write_still=True)
        elapsed=time.perf_counter()-started
        if not temporary.is_file():raise RuntimeError('Cycles did not produce native room EXR')
        if _dependencies()!=provenance['files']:
            raise RuntimeError('Room source changed during cache rendering')
        temporary.replace(path)
        data={'schema':SCHEMA,'cache_identity':identity,'cache_path':str(path.resolve()),
              'cache_sha256':_sha(path),'provenance':provenance,'native_only':True,
              'external_reference_inputs':[],'dimensions':[3840,2160],
              'pixels_per_design_unit':2,'room_mesh_objects':len(meshes),
              'cache_render_seconds':elapsed,'created_from_frame':8098,
              'validation_status':'CAMERA_EQUIVALENCE_REQUIRES_ARTIFACT_QA'}
        staging=manifest.with_suffix('.partial.json')
        staging.write_text(json.dumps(data,indent=2)+'\n');staging.replace(manifest)
    finally:
        if temporary.exists():temporary.unlink()
    data['cache_hit']=False
    return data


def configure_cached_room(scene,metadata,camera_tuple):
    """Use the tested native emission plane under Blender's real camera projection."""
    m=_verify(metadata)
    _check_scene(scene,m['provenance']['configuration'])
    if not 8058<=scene.frame_current<=8117:
        raise ValueError('Native room cache is scoped to source8058–8117')
    if len(camera_tuple)!=5 or not all(math.isfinite(float(v)) for v in camera_tuple):
        raise ValueError('Invalid source camera tuple')
    cx,cy,width,roll,tilt=map(float,camera_tuple)
    if width<=0 or abs(roll)>1e-8 or abs(tilt)>1e-8:
        raise ValueError('Native cached room supports a flat, unrotated orthographic view only')
    half_h=width*540/960/2
    if cx-width/2<-478 or cx+width/2>1438 or cy-half_h<-268 or cy+half_h>808:
        raise ValueError('Camera viewport exceeds native cache coverage/filter margin')
    if scene.use_nodes and len(scene.node_tree.nodes):
        raise RuntimeError('Refuse to discard an existing compositor')
    if any(o.get('native_room_cache_plane') for o in scene.objects):
        raise RuntimeError('Native room cache plane is already configured')
    allowed=Path(m['cache_path']).resolve()
    for im in bpy.data.images:
        if im.source in {'FILE','MOVIE','SEQUENCE'}:
            if im.source!='FILE' or Path(bpy.path.abspath(im.filepath)).resolve()!=allowed or im.is_dirty:
                raise RuntimeError('Unverified image-backed input in native foreground scene')
    image=bpy.data.images.load(str(allowed),check_existing=True)
    if tuple(image.size)!=(3840,2160) or not image.is_float or image.colorspace_settings.name!='Linear Rec.709':
        raise RuntimeError('Native cache must be a3840x2160 scene-linear float EXR')
    image.alpha_mode='PREMUL'
    mesh=bpy.data.meshes.new('NativeRenderedRoomCacheMesh')
    mesh.from_pydata([(-480,270,.5),(1440,270,.5),(1440,-810,.5),(-480,-810,.5)],[],[(0,3,2,1)])
    mesh.update();uv=mesh.uv_layers.new(name='NativeCacheUV')
    uv_by_vertex={0:(0,1),1:(1,1),2:(1,0),3:(0,0)}
    for loop in mesh.loops:uv.data[loop.index].uv=uv_by_vertex[loop.vertex_index]
    quad=bpy.data.objects.new('NativeRenderedRoomCache',mesh);scene.collection.objects.link(quad)
    scale=960/width;quad.scale=(scale,scale,1)
    quad.location=(480-scale*cx,-270+scale*cy,0)
    quad['native_room_cache_plane']=True;quad['native_cache_sha256']=m['cache_sha256']
    material=bpy.data.materials.new('NativeRenderedRoomCacheEmission');material.use_nodes=True
    nodes=material.node_tree.nodes;nodes.clear();links=material.node_tree.links
    texture=nodes.new('ShaderNodeTexImage');texture.image=image
    texture.interpolation='Linear';texture.extension='CLIP'
    uv_node=nodes.new('ShaderNodeUVMap');uv_node.uv_map=uv.name
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Strength'].default_value=1
    output=nodes.new('ShaderNodeOutputMaterial')
    links.new(uv_node.outputs['UV'],texture.inputs['Vector'])
    links.new(texture.outputs['Color'],emission.inputs['Color'])
    links.new(emission.outputs['Emission'],output.inputs['Surface']);mesh.materials.append(material)
    scene.render.film_transparent=False;scene.render.use_compositing=False;scene.use_nodes=False
    scene['native_room_cache_identity']=m['cache_identity']
    scene['native_room_cache_sha256']=m['cache_sha256']
    scene['native_room_cache_camera']=list(camera_tuple)
    scene['native_room_cache_consumer_sha256']=_sha(ROOT/'native_room_cache.py')
    if 'consumer_transition' in m:
        scene['native_room_cache_transition_proof_sha256']=m['consumer_transition']['proof_sha256']
    return image


def configure_compositor(scene,metadata,camera_tuple):
    """Builder compatibility: native plane replaces the rejected compositor path."""
    return configure_cached_room(scene,metadata,camera_tuple)
