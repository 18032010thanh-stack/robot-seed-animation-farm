"""Native Blender two-frame mountain impact, source21714--21715.

Reuses the V1 Canvas/Cycles configuration. Only GitHub may render pictures.
The saved scene contains both actual discrete graphic states.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(HERE)]
VERSION='GRAVITY_V1_MOUNTAIN_IMPACT_NATIVE_R02'
START,END=21714,21715


def source_identity():
    paths=['native_canvas.py','render_config.json']+[p.relative_to(ROOT).as_posix() for p in sorted(HERE.glob('*.py'))]
    digest=hashlib.sha256();files={}
    for relative in sorted(paths):
        raw=(ROOT/relative).read_bytes();digest.update(relative.encode()+b'\0'+raw)
        files[relative]=hashlib.sha256(raw).hexdigest()
    return digest.hexdigest(),files


def build():
    import bpy
    from native_canvas import Canvas
    from art import draw
    cfg=json.loads((ROOT/'render_config.json').read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.name='MountainImpactNative'
    scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8';scene.render.film_transparent=False
    scene.render.use_file_extension=True;scene.render.use_motion_blur=False
    scene.view_settings.view_transform=cfg['view_transform'];scene.view_settings.look=cfg['look']
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.cycles.samples=cfg['samples'];scene.cycles.use_denoising=False
    scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False
    scene.cycles.transparent_max_bounces=cfg['transparent_max_bounces']
    scene.world=bpy.data.worlds.new('Graphic world');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0
    data=bpy.data.cameras.new('Graphic projection');camera=bpy.data.objects.new('Graphic projection',data)
    scene.collection.objects.link(camera);camera.location=(960,-540,2000);camera.rotation_euler=(0,0,0)
    data.type='ORTHO';data.ortho_scale=1920;data.clip_start=.1;data.clip_end=4000;scene.camera=camera
    scene.frame_start=START;scene.frame_end=END;scene['pipeline']=VERSION
    metadata={}
    for frame in (START,END):
        before=set(scene.objects)
        canvas=Canvas((0,0,1920,1080),1,name=f'MountainGraphicF{frame}',scene=scene,depth=1,layer_step=.01,tolerance=.16)
        metadata[str(frame)]={**draw(canvas,frame),**canvas.finalize()}
        for obj in set(scene.objects)-before:
            obj['source_graphic_frame']=frame
            for t in (START,END):
                obj.hide_render=t!=frame;obj.keyframe_insert(data_path='hide_render',frame=t)
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:key.interpolation='CONSTANT'
    assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    scene.frame_set(START)
    return scene,metadata


def capture(scene):
    return {o.name:{'hidden':o.hide_render,'matrix':list(sum((list(row) for row in o.matrix_world),[])),
        'vertices':len(o.data.vertices) if o.type=='MESH' else 0} for o in scene.objects}


def main():
    if '--source-id' in sys.argv:
        print(source_identity()[0]);return
    import bpy
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--build-only',action='store_true');ap.add_argument('--save-scene',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not START<=args.start<=args.end<=END:raise ValueError('Scope is the actual two source frames only')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Render on GitHub only')
    sid,files=source_identity();started=time.monotonic();scene,metadata=build()
    snapshots={}
    for frame in (START,END):scene.frame_set(frame);snapshots[frame]=capture(scene)
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    path=durable/'mountain_impact_21714_21715.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    blend_sha=hashlib.sha256(path.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);scene=bpy.context.scene
    replay=[]
    for frame in (END,START):
        scene.frame_set(frame);equal=capture(scene)==snapshots[frame]
        assert equal,'Saved native graphic replay changed';replay.append({'frame':frame,'equal':equal})
    common={'version':VERSION,'source_sha256':sid,'source_closure':files,'scope':[START,END],
        'representation':'authored_native_vector_geometry','blender_version':bpy.app.version_string,
        'saved_scene_sha256':blend_sha,'saved_replay':replay,'build_seconds':time.monotonic()-started,
        'external_reference_images':0,'source_image_inputs':0,'local_render_calls':0,
        'commit':os.environ.get('GITHUB_SHA','local-build-only'),'run_id':os.environ.get('GITHUB_RUN_ID'),
        'full_scene_animation_complete':True,'G1':False,'G2':False,'G3':False}
    args.out.mkdir(parents=True,exist_ok=True)
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);receipt={**common,'frame':frame,'native_art':metadata[str(frame)]}
        if not args.build_only:
            image=args.out.resolve()/f'frame_{frame:06d}.png';scene.render.filepath=str(image)
            started=time.monotonic();bpy.ops.render.render(write_still=True)
            receipt.update(render_seconds=time.monotonic()-started,png_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),bytes=image.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'source_sha256':sid,'scope':[START,END],'saved_replay':replay,'build_seconds':common['build_seconds'],'rendered':not args.build_only}))


if __name__=='__main__':main()
