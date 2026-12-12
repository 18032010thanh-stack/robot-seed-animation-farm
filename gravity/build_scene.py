"""Native Blender reconstruction of a verified reference timeline interval.

The old authored contour controls are evaluated into mesh geometry. No image,
video, Cairo surface, Pillow pixel buffer or custom render engine is loaded.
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
from room_native import draw_room, draw_contact_foreground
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


def source_id():
    files=[ROOT/n for n in ('native_canvas.py','build_scene.py','room_native.py','character_native.py','head_native.py','rise_fx.py','render_config.json')]
    files+=sorted((ROOT/'legacy_contours').glob('*.py'))
    h=hashlib.sha256()
    for p in files:
        h.update(p.relative_to(ROOT).as_posix().encode());h.update(p.read_bytes())
    return h.hexdigest()


def build(frame,cfg):
    if not 8058<=frame<=8265:
        raise ValueError('This authored interval is 8058–8265; refuse placeholder content outside it')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine=cfg['engine'];s.render.resolution_x=cfg['width'];s.render.resolution_y=cfg['height']
    s.render.resolution_percentage=100;s.render.fps=cfg['fps'];s.render.fps_base=1
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
    s.render.film_transparent=False;s.render.use_file_extension=True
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
    canvas.box(-4000,-4000,8000,8000,'0d1228')
    camera,controls=wide_layout(frame) if frame<=8117 else weight.rise_layout(frame)
    cx,cy,width,roll,tilt=camera
    with tools2.tx(canvas,480,270,960/width,-roll):
        with tools2.tx(canvas,-cx,-cy):
            draw_room(canvas)
            if frame<=8117:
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
    for image in bpy.data.images:
        if image.source in {'FILE','MOVIE','SEQUENCE'}:
            raise RuntimeError('Image-backed scene input forbidden in this native canary')
    stats.update({'frame':frame,'source_time_seconds':frame/30,'renderer':s.render.engine,
                  'blender_version':bpy.app.version_string,'samples':cfg['samples'],
                  'mesh_objects':sum(o.type=='MESH' for o in s.objects),
                  'font_objects':sum(o.type=='FONT' for o in s.objects),
                  'image_backed_inputs':0,'visual_status':'NOT_REVIEWED'})
    return s,stats


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
    cfg=json.loads((ROOT/'render_config.json').read_text());sid=source_id()
    durable=ROOT/'outputs'/('native-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    for frame in range(a.start,a.end+1):
        started=time.perf_counter();s,stats=build(frame,cfg);stats['build_seconds']=time.perf_counter()-started
        stats['source_sha256']=sid;stats['commit']=os.environ.get('GITHUB_SHA','local-uncommitted');stats['run_id']=os.environ.get('GITHUB_RUN_ID')
        if a.save_scene and frame==a.start:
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
