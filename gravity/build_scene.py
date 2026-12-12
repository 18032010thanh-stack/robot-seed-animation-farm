"""Native Blender reconstruction of a verified reference timeline interval.

Authored contour controls are evaluated into mesh geometry. A verified native
Blender room render may be cached; reference imagery, Cairo/Pillow pixel buffers
and custom render engines are never scene inputs.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'legacy_contours'))
import bpy
import native_canvas
sys.modules['ink']=native_canvas
import tools2
import weight
from room_native import draw_room
from contact_native import draw_contact_foreground
from character_native import draw_character, wide_layout
from rise_fx import draw_rise_fx


def chalk_label(p,x,y,text,size,col='fff9d6',stroke='342b42',bold=False):
    """The reference's force labels are authored strokes, independent of fonts."""
    shapes={
        '×':[[.08,-.54,(.43,-.12)],[.43,-.54,(.08,-.12)]],
        '5':[[.51,-.77,(.09,-.77),(.06,-.39),(.34,-.43),(.64,-.35,.58,-.03,.30,-.02),(.18,-.02,.11,-.05,.04,-.11)]],
        '3':[[.04,-.68,(.24,-.85,.53,-.79,.53,-.60),(.53,-.45,.35,-.38,.22,-.39),(.53,-.40,.64,-.25,.50,-.09),(.38,.04,.15,.01,.03,-.10)]],
        '0':[[.28,-.78,(.02,-.79,.01,-.08,.26,-.02),(.57,.02,.62,-.76,.28,-.78)]]}
    with tools2.tx(p,x,y,size):
        for i,ch in enumerate(text):
            if ch not in shapes:raise ValueError('Unspecified reference chalk glyph '+ch)
            with tools2.tx(p,i*.66,0):
                for q in shapes[ch]:
                    p.line(q,col, .052)
                    # Sparse secondary flecks reproduce authored chalk break-up.
                    p.line(q,'ffffff65',.018)


weight.lettering=chalk_label


def source_id(use_room_cache=False):
    files=[ROOT/n for n in ('native_canvas.py','build_scene.py','room_native.py','contact_native.py','character_native.py','head_native.py','rise_fx.py','render_config.json')]
    if use_room_cache:files.append(ROOT/'native_room_cache.py')
    files+=sorted((ROOT/'legacy_contours').glob('*.py'))
    h=hashlib.sha256()
    for p in files:
        h.update(p.relative_to(ROOT).as_posix().encode());h.update(p.read_bytes())
    h.update(b'native_room_cache='+str(bool(use_room_cache)).encode())
    return h.hexdigest()


def build(frame,cfg,room_cache=None,background_only=False):
    if not 8058<=frame<=8265:
        raise ValueError('This authored interval is 8058–8265; refuse placeholder content outside it')
    if room_cache is not None and (frame>8117 or background_only):
        raise ValueError('Native room cache is scoped to the verified first wide shot')
    if background_only and frame!=8098:
        raise ValueError('Native cache background must use the canonical authored room view')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine=cfg['engine'];s.render.resolution_x=cfg['width'];s.render.resolution_y=cfg['height']
    s.render.resolution_percentage=100;s.render.fps=cfg['fps'];s.render.fps_base=1
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
    s.render.film_transparent=room_cache is not None;s.render.use_file_extension=True
    s.view_settings.view_transform=cfg['view_transform'];s.view_settings.look=cfg['look'];s.view_settings.exposure=0;s.view_settings.gamma=1
    if cfg['engine']=='CYCLES':
        s.cycles.device='CPU';s.cycles.samples=cfg['samples'];s.cycles.use_denoising=False
        s.cycles.seed=cfg['seed'];s.cycles.use_animated_seed=False
        s.cycles.transparent_max_bounces=cfg['transparent_max_bounces']
    s.world=bpy.data.worlds.new('World');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0,0,0,1)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0
    camdata=bpy.data.cameras.new('Reference camera');cam=bpy.data.objects.new('Reference camera',camdata)
    s.collection.objects.link(cam);cam.location=(480,-270,1000);cam.rotation_euler=(0,0,0)
    camdata.type='ORTHO';camdata.ortho_scale=960;camdata.clip_start=.1;camdata.clip_end=2000;s.camera=cam
    s.frame_start=8058;s.frame_end=8265;s.frame_set(frame)
    canvas=native_canvas.Canvas((0,0,960,540),2,name='ReferenceRise',scene=s,depth=1,layer_step=.003)
    if room_cache is None:canvas.box(-4000,-4000,8000,8000,'0d1228')
    camera,controls=wide_layout(frame) if frame<=8117 else weight.rise_layout(frame)
    cx,cy,width,roll,tilt=camera
    with tools2.tx(canvas,480,270,960/width,-roll):
        with tools2.tx(canvas,-cx,-cy):
            if room_cache is None:draw_room(canvas)
            if background_only:pass
            elif frame<=8117:
                draw_character(canvas,frame,controls)
                draw_contact_foreground(canvas)
                draw_rise_fx(canvas,frame)
            else:weight.press(canvas,frame,controls)
    stats=canvas.finalize()
    # These named controls expose the authored contact/pose coordinates in .blend.
    for name,(x,y,scale) in controls.items():
        obj=bpy.data.objects.new('CONTROL_'+name,None);s.collection.objects.link(obj)
        obj.location=(x,-y,0);obj.scale=(scale,scale,1);obj.empty_display_type='PLAIN_AXES';obj.empty_display_size=4
        obj['source_frame']=frame;obj['role']='procedural contour control, source in legacy_contours/weight.py'
    if room_cache is not None:
        from native_room_cache import configure_compositor
        configure_compositor(s,room_cache,camera)
    backed=[]
    for im in bpy.data.images:
        if im.source not in {'FILE','MOVIE','SEQUENCE'}:continue
        if room_cache is None or im.source!='FILE':
            raise RuntimeError('Reference/external image-backed input forbidden')
        path=Path(bpy.path.abspath(im.filepath)).resolve()
        if path!=Path(room_cache['cache_path']).resolve():
            raise RuntimeError('Only the recorded native-room EXR may be a cached scene input')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=room_cache['cache_sha256']:
            raise RuntimeError('Native cache changed after provenance verification')
        backed.append(im)
    stats.update({'frame':frame,'source_time_seconds':frame/30,'renderer':s.render.engine,
                  'blender_version':bpy.app.version_string,'samples':cfg['samples'],
                  'mesh_objects':sum(o.type=='MESH' for o in s.objects),
                  'font_objects':sum(o.type=='FONT' for o in s.objects),
                  'image_backed_inputs':len(backed),'native_cached_background':room_cache is not None,
                  'external_reference_images':0,'background_only':background_only,
                  'visual_status':'NOT_REVIEWED'})
    if room_cache is not None:
        stats['native_cache_identity']=room_cache['cache_identity']
        stats['native_cache_sha256']=room_cache['cache_sha256']
    return s,stats


def background_builder(cfg):
    """One source-identical callback for production and same-scene order QA."""
    def create_native_background():
        return build(8098,cfg,background_only=True)
    return create_native_background


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true')
    ap.add_argument('--native-room-cache',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
    cfg=json.loads((ROOT/'render_config.json').read_text());sid=source_id(a.native_room_cache)
    cache=None
    if a.native_room_cache:
        if not 8058<=a.start<=a.end<=8117:raise ValueError('Cache scope is source8058–8117')
        from native_room_cache import ensure_room_cache
        cache=ensure_room_cache(cfg,background_builder(cfg))
    durable=ROOT/'outputs'/('native-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    for frame in range(a.start,a.end+1):
        started=time.perf_counter();s,stats=build(frame,cfg,room_cache=cache);stats['build_seconds']=time.perf_counter()-started
        stats['source_sha256']=sid;stats['commit']=os.environ.get('GITHUB_SHA','local-uncommitted');stats['run_id']=os.environ.get('GITHUB_RUN_ID')
        if a.save_scene and frame==a.start:
            if cache is not None:
                for im in bpy.data.images:
                    if im.source=='FILE':
                        im.filepath='//'+os.path.relpath(cache['cache_path'],durable)
            bpy.ops.wm.save_as_mainfile(filepath=str(durable/f'F{frame:06d}.blend'),compress=True)
        if not a.build_only:
            s.render.filepath=str(a.out.resolve()/f'frame_{frame:06d}.png');t=time.perf_counter()
            bpy.ops.render.render(write_still=True);stats['render_seconds']=time.perf_counter()-t
            p=Path(s.render.filepath)
            if not p.is_file():raise RuntimeError('Native render did not create expected PNG')
            stats['png_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();stats['bytes']=p.stat().st_size
        (durable/f'F{frame:06d}.json').write_text(json.dumps(stats,indent=2)+'\n')
        print('NATIVE_RECEIPT '+json.dumps(stats),flush=True)


if __name__=='__main__':main()
