"""Native Blender driver for the actual feet insert, source 8118--8143.

This separate shot entry point preserves the frozen first-wide cache producer.
All visible content is authored geometry; reference imagery is never loaded.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import bpy
from native_canvas import Canvas
from closeup_native import draw_closeup


def source_id():
    names = ('build_closeup.py', 'closeup_native.py', 'native_canvas.py',
             'head_native.py', 'room_native.py', 'render_config.json')
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode())
        digest.update((ROOT / name).read_bytes())
    return digest.hexdigest()


def build(frame, cfg):
    if not 8118 <= frame <= 8143:
        raise ValueError('This authored insert covers only source frames8118--8143')
    if cfg['engine'] != 'CYCLES':
        raise ValueError('The current insert is specified for native Cycles')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = cfg['width']
    scene.render.resolution_y = cfg['height']
    scene.render.resolution_percentage = 100
    scene.render.fps = cfg['fps']
    scene.render.fps_base = 1
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.view_settings.view_transform = cfg['view_transform']
    scene.view_settings.look = cfg['look']
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.cycles.device = 'CPU'
    scene.cycles.samples = cfg['samples']
    scene.cycles.use_denoising = False
    scene.cycles.seed = cfg['seed']
    scene.cycles.use_animated_seed = False
    scene.cycles.transparent_max_bounces = cfg['transparent_max_bounces']
    scene.world = bpy.data.worlds.new('Insert world')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    data = bpy.data.cameras.new('Source insert projection')
    camera = bpy.data.objects.new('Source insert projection', data)
    scene.collection.objects.link(camera)
    camera.location = (480, -270, 1000)
    camera.rotation_euler = (0, 0, 0)
    data.type = 'ORTHO'
    data.ortho_scale = 960
    data.clip_start = .1
    data.clip_end = 2000
    scene.camera = camera
    scene.frame_start = 8118
    scene.frame_end = 8143
    scene.frame_set(frame)
    scene['source_global_frame'] = frame
    scene['shot'] = 'G_RISE_LEGS_CLOSE'
    canvas = Canvas((0, 0, 960, 540), 2, name='ReferenceFeetInsert',
                    scene=scene, depth=1, layer_step=.003)
    draw_closeup(canvas, frame)
    stats = canvas.finalize()
    if any(im.source in {'FILE', 'MOVIE', 'SEQUENCE'} for im in bpy.data.images):
        raise RuntimeError('Image-backed scene input is forbidden in this insert')
    stats.update(frame=frame, source_time_seconds=frame/30,
                 shot='G_RISE_LEGS_CLOSE', renderer=scene.render.engine,
                 blender_version=bpy.app.version_string, samples=cfg['samples'],
                 mesh_objects=sum(o.type == 'MESH' for o in scene.objects),
                 font_objects=sum(o.type == 'FONT' for o in scene.objects),
                 image_backed_inputs=0, external_reference_images=0,
                 visual_status='NOT_REVIEWED')
    return scene, stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not 8118 <= args.start <= args.end <= 8143:
        raise ValueError('Requested range must stay within the actual insert')
    args.out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((ROOT / 'render_config.json').read_text())
    identity = source_id()
    durable = ROOT / 'outputs' / ('native-insert-' + identity[:16])
    durable.mkdir(parents=True, exist_ok=True)
    for frame in range(args.start, args.end+1):
        started = time.perf_counter()
        scene, stats = build(frame, cfg)
        stats.update(build_seconds=time.perf_counter()-started,
                     source_sha256=identity,
                     commit=os.environ.get('GITHUB_SHA', 'local-uncommitted'),
                     run_id=os.environ.get('GITHUB_RUN_ID'))
        if args.save_scene and frame == args.start:
            bpy.ops.wm.save_as_mainfile(filepath=str(durable/f'F{frame:06d}.blend'),
                                      compress=True)
        if not args.build_only:
            image = args.out.resolve() / f'frame_{frame:06d}.png'
            scene.render.filepath = str(image)
            started = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            stats['render_seconds'] = time.perf_counter()-started
            stats['png_sha256'] = hashlib.sha256(image.read_bytes()).hexdigest()
            stats['bytes'] = image.stat().st_size
        (durable/f'F{frame:06d}.json').write_text(json.dumps(stats, indent=2)+'\n')
        print('NATIVE_RECEIPT '+json.dumps(stats), flush=True)


if __name__ == '__main__':
    main()
