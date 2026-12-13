"""GitHub-only native OFFICE proof on the actual source timeline.

This integrates the illustrative 3D environment and optional source-specific
adult pair. Native builds and environment images cannot pass the scene gate.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import bpy
import illustrated_office as office


def source_id():
    digest = hashlib.sha256()
    paths = [ROOT/name for name in ('build_office.py', 'illustrated_office.py',
             'office_actors.py', 'data/office_actors_309_354.json',
             'data/office_309_354.json', 'volumetric/character.py',
             'volumetric/materials.py', 'native_canvas.py', 'rise_head_track.py', 'render_config.json')]
    for path in sorted(set(paths)):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()


def build_scene(with_actors=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cfg = json.loads((ROOT / 'render_config.json').read_text())
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = cfg['samples']
    scene.cycles.seed = cfg['seed']
    scene.cycles.use_animated_seed = False
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 128
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new('Office cool world')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes['Background']
    background.inputs['Color'].default_value = (.06, .11, .22, 1.)
    background.inputs['Strength'].default_value = .18
    state = office.build(scene, office.FRAME_SCOPE[0])
    if with_actors:
        import office_actors
        state['actor_pair'] = office_actors.build(scene, state)
    for frame in range(office.FRAME_SCOPE[0], office.FRAME_SCOPE[1]+1):
        office.set_frame(state, frame, keyframe=True)
        if with_actors:
            office_actors.set_frame(state['actor_pair'], frame, keyframe=True)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            interpolation = 'CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
            for point in curve.keyframe_points:
                point.interpolation = interpolation
    return scene, state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--with-actors', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not office.FRAME_SCOPE[0] <= args.start <= args.end <= office.FRAME_SCOPE[1]:
        raise ValueError('Office scope is exactly source309–354; no placeholder route')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('All Blender rendering must occur on GitHub Actions')
    args.out.mkdir(parents=True, exist_ok=True)
    sid = source_id()
    durable = ROOT / 'outputs' / ('volume-' + sid[:16])
    durable.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    scene, state = build_scene(with_actors=args.with_actors)
    build_seconds = time.perf_counter()-started
    office.set_frame(state, args.start)
    structural = office.validate(state)
    pair = state.get('actor_pair')
    if pair:
        import office_actors
        office_actors.set_frame(pair, args.start)
        structural['actor_structure'] = office_actors.validate(pair)
        structural['environment_mesh_objects'] = structural['mesh_objects']
        structural['mesh_objects'] = sum(obj.type=='MESH' for obj in scene.objects)
        meshes = {obj.data for obj in scene.objects if obj.type=='MESH'}
        structural['unique_meshes'] = len(meshes)
        structural['mesh_vertices_unique'] = sum(len(mesh.vertices) for mesh in meshes)
        structural['actor_pair_renderable'] = True
        structural['structural_status'] = 'NATIVE_ACTOR_ENVIRONMENT_BUILD_ONLY'
    if args.save_scene:
        bpy.ops.wm.save_as_mainfile(
            filepath=str(durable / f'office_{args.start}_{args.end}_animated.blend'), compress=True)
    for frame in range(args.start, args.end+1):
        action = office.set_frame(state, frame)
        actor_state = office_actors.set_frame(pair, frame) if pair else None
        if pair:
            action = dict(action, actor_content_status='REAL_PAIR_INTEGRATED_SEE_NATIVE_ACTOR_STATE')
        receipt = dict(structural, frame=frame, source_seconds=frame/30,
                       source_sha256=sid, environment_module_sha256=office.source_id(),
                       commit=os.environ.get('GITHUB_SHA', 'local-build-only'),
                       run_id=os.environ.get('GITHUB_RUN_ID'),
                       runtime=bpy.app.version_string, renderer='CYCLES', device='CPU',
                       samples=scene.cycles.samples, build_seconds=build_seconds,
                       picture_fps=30, size=[1920, 1080], external_reference_images=0,
                       native_environment_state=action,
                       native_actor_state=actor_state,
                       implemented_animation_scope=list(office.FRAME_SCOPE),
                       full_scene_animation_complete=False,
                       missing_source_content=[] if pair else ['hero', 'protagonist', 'actor-collision-deformation'],
                       unverified_source_content=['source silhouette and gesture','window/slab collision and deformation',
                                                  'lighting and depth','continuous 46-frame motion'],
                       visual_status='ACTOR_ENVIRONMENT_CANDIDATE_NOT_APPROVED' if pair else 'ENVIRONMENT_CANDIDATE_NOT_SCENE_APPROVAL')
        if not args.build_only:
            scene.render.filepath = str(args.out.resolve() / f'frame_{frame:06d}.png')
            started = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            path = Path(scene.render.filepath)
            if not path.is_file():
                raise RuntimeError('Native OFFICE output is absent')
            receipt.update(render_seconds=time.perf_counter()-started,
                           png_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           bytes=path.stat().st_size)
        (durable / f'F{frame:06d}.json').write_text(json.dumps(receipt, indent=2)+'\n')
        print('OFFICE_RECEIPT '+json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
