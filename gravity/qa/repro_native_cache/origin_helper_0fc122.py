"""Hash-verified native Cycles room cache for source frames8058–8117 only.

ensure_room_cache(cfg, callback) calls callback() on a cache miss. The callback
must return the background-only scene (or scene,stats) at frame8098 with the
original 960-unit camera and607 room meshes. A miss may replace Blender's
current scene; build the foreground scene after this call.

configure_compositor(scene, metadata, (cx,cy,width,roll,tilt)) loads only the
verified native EXR. The actor and foreground contact geometry remain native.
Actual frame8098 has been compared against direct Cycles. Translated/scaled
camera frames require their own A/B validation; this module assigns no PASS.
"""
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
              'native_room_cache.py','build_scene.py','legacy_contours/tools2.py')
SCHEMA='native-room-cache-v1'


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


def _verify(metadata):
    """Always rehash EXR bytes and compare current source/Blender provenance."""
    identity=metadata['cache_identity'];directory,path,manifest=_paths(identity)
    data=json.loads(manifest.read_text())
    if data.get('schema')!=SCHEMA or data.get('cache_identity')!=identity:
        raise RuntimeError('Native room manifest identity mismatch')
    p=data['provenance']
    if hashlib.sha256(_json(p).encode()).hexdigest()!=identity:
        raise RuntimeError('Native room provenance hash mismatch')
    if p['files']!=_dependencies() or p['blender']!=_blender_identity():
        raise RuntimeError('Native room cache source or Blender version has changed')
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
    """Return native cache metadata; render607 native room meshes only on miss."""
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
    produced=build_background_callback()
    s=produced[0] if isinstance(produced,tuple) else produced
    if not isinstance(s,bpy.types.Scene):raise TypeError('Room callback must return a Blender scene')
    _check_scene(s,cfg)
    meshes=[o for o in s.objects if o.type=='MESH']
    if s.frame_current!=8098 or len(meshes)!=607 or any(o.hide_render for o in meshes):
        raise ValueError('Room callback must contain exactly607 visible room meshes at8098')
    if sorted(int(o.get('canvas_order',-1)) for o in meshes)!=list(range(1,608)):
        raise ValueError('Room callback must preserve the verified native room order1–607')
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
              'pixels_per_design_unit':2,'room_mesh_objects':607,
              'cache_render_seconds':elapsed,'created_from_frame':8098,
              'validation_status':'CAMERA_EQUIVALENCE_REQUIRES_ARTIFACT_QA'}
        staging=manifest.with_suffix('.partial.json')
        staging.write_text(json.dumps(data,indent=2)+'\n');staging.replace(manifest)
    finally:
        if temporary.exists():temporary.unlink()
    data['cache_hit']=False
    return data


def configure_compositor(scene,metadata,camera_tuple):
    """Compose the verified native room behind the scene's transparent render."""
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
        raise RuntimeError('Refuse to overwrite an existing compositor')
    allowed=Path(m['cache_path']).resolve()
    for im in bpy.data.images:
        if im.source in {'FILE','MOVIE','SEQUENCE'}:
            if im.source!='FILE' or Path(bpy.path.abspath(im.filepath)).resolve()!=allowed or im.is_dirty:
                raise RuntimeError('Unverified image-backed input in native foreground scene')
    image=bpy.data.images.load(str(allowed),check_existing=True)
    if tuple(image.size)!=(3840,2160) or not image.is_float or image.colorspace_settings.name!='Linear Rec.709':
        raise RuntimeError('Native cache must be a3840x2160 scene-linear float EXR')
    image.alpha_mode='PREMUL'
    scene.render.film_transparent=True;scene.render.use_compositing=True;scene.use_nodes=True
    if hasattr(scene.render,'compositor_device'):scene.render.compositor_device='CPU'
    nodes=scene.node_tree.nodes;nodes.clear();links=scene.node_tree.links
    room=nodes.new('CompositorNodeImage');room.name='Verified native room';room.image=image
    output=room.outputs['Image'];scale=960/width
    x=2*(480-cx)*scale;y=2*(cy-270)*scale
    if abs(scale-1)>1e-12 or abs(x)>1e-12 or abs(y)>1e-12:
        transform=nodes.new('CompositorNodeTransform');transform.name='Source camera projection'
        transform.filter_type='BICUBIC'
        transform.inputs['X'].default_value=x;transform.inputs['Y'].default_value=y
        transform.inputs['Angle'].default_value=0;transform.inputs['Scale'].default_value=scale
        links.new(output,transform.inputs['Image']);output=transform.outputs['Image']
    crop=nodes.new('CompositorNodeCrop');crop.name='Native central1920x1080'
    crop.use_crop_size=True;crop.relative=False
    crop.max_x=2880;crop.min_x=960
    # Blender4.3 Y1/min_y is UPPER and Y2/max_y is LOWER. Reversing gives zero height.
    crop.min_y=1620;crop.max_y=540
    links.new(output,crop.inputs['Image'])
    native=nodes.new('CompositorNodeRLayers');native.layer=scene.view_layers[0].name
    over=nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;over.use_premultiply=False
    links.new(crop.outputs['Image'],over.inputs[1]);links.new(native.outputs['Image'],over.inputs[2])
    composite=nodes.new('CompositorNodeComposite');composite.use_alpha=True
    links.new(over.outputs['Image'],composite.inputs['Image'])
    scene['native_room_cache_identity']=m['cache_identity']
    scene['native_room_cache_sha256']=m['cache_sha256']
    scene['native_room_cache_camera']=list(camera_tuple)
    return image
