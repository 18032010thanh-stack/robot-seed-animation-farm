"""Render an actual timeline frame after another pose to verify shard order.

Run inside Blender. The baseline PNG is another genuine render and is read only
by the external pixel comparison; it is never loaded into a Blender scene.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bpy
import build_scene


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--before',type=int,required=True)
    ap.add_argument('--frame',type=int,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--native-room-cache',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    cfg=json.loads((ROOT/'render_config.json').read_text())
    cache=None
    if a.native_room_cache:
        from native_room_cache import ensure_room_cache
        cache=ensure_room_cache(cfg,build_scene.background_builder(cfg))
    build_scene.build(a.before,cfg,room_cache=cache)
    scene,stats=build_scene.build(a.frame,cfg,room_cache=cache)
    a.out.mkdir(parents=True,exist_ok=True)
    target=a.out/f'after_{a.before}_frame_{a.frame:06d}.png'
    scene.render.filepath=str(target.resolve())
    bpy.ops.render.render(write_still=True)
    result={
        'source_sha256':build_scene.source_id(a.native_room_cache),
        'evaluation_order':[a.before,a.frame],
        'rendered_frame':a.frame,
        'png_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
        'renderer':stats['renderer'],
        'blender_version':stats['blender_version'],
        'image_backed_inputs':stats['image_backed_inputs'],
        'status':'AWAITING_SAME_VERSION_ISOLATED_FRAME_COMPARISON',
    }
    (a.out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print('ORDER_AUDIT '+json.dumps(result),flush=True)


if __name__=='__main__':main()
