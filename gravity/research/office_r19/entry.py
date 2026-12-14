"""Source-closed OFFICE R19 preservation proof; imagery on GitHub Actions only."""
from __future__ import annotations

import argparse
import array
import copy
import hashlib
import heapq
import importlib
import json
import os
from pathlib import Path
import struct
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

from research.office_r18.entry import capture, numeric_difference, FRAMES

VERSION = 'GRAVITY_V1_OFFICE_R19_PRESERVED_NATIVE_CEILING_EVENT_1'
KEYS = (330, 332, 326, 335)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    closure = json.loads((HERE/'source_closure.json').read_text())
    digest = hashlib.sha256()
    for relative, expected in sorted(closure['files'].items()):
        path = ROOT/relative
        if sha(path) != expected:
            raise RuntimeError('Frozen OFFICE dependency changed: '+relative)
        digest.update(relative.encode()+b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest(), closure


def mesh_identity(scene):
    """Raw native mesh/topology/point-color identity for every scene mesh.

    All transforms/visibility and the animated C1 evaluated surfaces are
    checked separately at all46 states. This binding prevents a furniture,
    receiver or actor-rest geometry change hiding behind the narrow delta.
    """
    digest = hashlib.sha256()
    count = 0
    for obj in sorted(scene.objects, key=lambda obj: obj.name):
        if obj.type != 'MESH':
            continue
        count += 1
        mesh = obj.data
        digest.update(obj.name.encode()+b'\0')
        coordinates = array.array('f', [0.]) * (3*len(mesh.vertices))
        mesh.vertices.foreach_get('co', coordinates)
        digest.update(coordinates.tobytes())
        for polygon in mesh.polygons:
            digest.update(struct.pack('<II', polygon.material_index, len(polygon.vertices)))
            digest.update(struct.pack('<'+'I'*len(polygon.vertices), *polygon.vertices))
        for mat in mesh.materials:
            digest.update((mat.name if mat else '').encode()+b'\0')
        for attribute in sorted(mesh.color_attributes, key=lambda attr: attr.name):
            digest.update(attribute.name.encode()+b'\0')
            colors = array.array('f', [0.]) * (4*len(attribute.data))
            attribute.data.foreach_get('color', colors)
            digest.update(colors.tobytes())
    return {'sha256': digest.hexdigest(), 'mesh_objects': count}


def capture_scope(scene, office=None):
    import bpy
    states, event = {}, {}
    for frame in FRAMES:
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        states[str(frame)] = capture(scene)
        if office is not None:
            event[str(frame)] = office.event_snapshot(scene)
    return states, event


def preserved_state(states, exclusions):
    values = copy.deepcopy(states)
    mat, node = exclusions['material_node']
    for row in values.values():
        del row['pigment_controls'][mat][node]
        for name in exclusions['object_visibility']:
            del row['environment'][name]['hidden']
    return values


def difference_details(left, right):
    """Keep concrete diagnostics if a cross-run preservation gate fails."""
    maximum_by_category, largest = {}, []

    def visit(a, b, path):
        if isinstance(a, dict):
            for key in a:
                visit(a[key], b[key], path+[key])
        elif isinstance(a, list):
            for index, (x, y) in enumerate(zip(a, b)):
                visit(x, y, path+[str(index)])
        elif isinstance(a, (int, float)) and not isinstance(a, bool):
            delta = abs(a-b)
            category = path[1]
            maximum_by_category[category] = max(maximum_by_category.get(category, 0.), delta)
            if delta:
                heapq.heappush(largest, (delta, '/'.join(path), a, b))
                if len(largest) > 30:
                    heapq.heappop(largest)
    visit(left, right, [])
    return {'maximum_by_category': maximum_by_category,
            'largest_differences': [{'absolute_error': row[0], 'path': row[1],
                                     'baseline_value': row[2], 'candidate_value': row[3]}
                                    for row in sorted(largest, reverse=True)]}


def load_modules():
    sys.path.insert(0, str(ROOT/'research/office_actor_r15_staging'))
    office = importlib.import_module('research.office_r19.illustrated_office')
    actor = importlib.import_module('research.office_actor_r15_staging.office_actors')
    sys.modules['illustrated_office'] = office
    sys.modules['office_actors'] = actor
    driver = importlib.import_module('build_office')
    from research.office_r15_joint_surface import surface
    return office, actor, driver, surface


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--save-scene', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--compare-preserved-native', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if not 309 <= args.start <= args.end <= 354:
        raise ValueError('Only source OFFICE309-354 is implemented here')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid, closure = source_identity()
    import bpy
    started = time.perf_counter()
    prior = prior_sha = prior_mesh = prior_fields = None
    if args.compare_preserved_native:
        if not args.build_only:
            raise ValueError('Saved R18 preservation comparison is build-only')
        prior_sha = sha(args.compare_preserved_native)
        bpy.ops.wm.open_mainfile(filepath=str(args.compare_preserved_native.resolve()), use_scripts=False)
        prior_scene = bpy.context.scene
        if prior_scene.get('source_dependency_sha256') != closure['preserved_r18_source_sha256']:
            raise RuntimeError('Preservation comparison requires the exact R18 source')
        prior, _ = capture_scope(prior_scene)
        prior_mesh = mesh_identity(prior_scene)
        from research.office_r18 import illustrated_office as r18
        prior_fields = r18.static_field_identity(prior_scene)
    office, actor, driver, surface = load_modules()
    scene, state = driver.build_scene(with_actors=True)
    construction = surface.bake(scene, FRAMES)
    cut_keys = 0
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                if round(key.co.x, 6) in (312., 315.):
                    key.interpolation = 'CONSTANT'
                    cut_keys += 1
    scene.render.use_motion_blur = False
    scene.frame_set(args.start)
    bpy.context.view_layer.update()
    structural = office.validate(state)
    structural['actor_structure'] = actor.validate(state['actor_pair'])
    exclusions = office.preservation_exclusions(state)
    fields = office.static_field_identity(scene)
    geometry = mesh_identity(scene)
    external = [im.name for im in bpy.data.images if im.source in {'FILE', 'MOVIE', 'SEQUENCE'}]
    if external:
        raise RuntimeError('External image input in OFFICE candidate')
    expected, event = capture_scope(scene, office)
    prior_error = None
    if prior is not None:
        if prior_mesh != geometry or prior_fields != fields:
            raise RuntimeError('Native geometry changed outside the ceiling ownership correction')
        prior_values = preserved_state(prior, exclusions)
        new_values = preserved_state(expected, exclusions)
        prior_error = numeric_difference(prior_values, new_values)
        if prior_error >= 3.e-5:
            diagnosis = difference_details(prior_values, new_values)
            (HERE/'preservation_diagnosis.json').write_text(json.dumps(diagnosis, indent=2)+'\n')
            print('OFFICE_R19_PRESERVATION_DIAGNOSIS', json.dumps(diagnosis), flush=True)
            raise RuntimeError('Non-ceiling R18 state changed: '+str(prior_error))
    durable = ROOT/'outputs'/('volume-'+sid[:16])
    durable.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    scene['pipeline'] = VERSION
    scene['source_dependency_sha256'] = sid
    scene['candidate_status'] = 'ACTUAL_SOURCE_IMAGE_AND_MOTION_REVIEW_REQUIRED'
    scene.frame_set(args.start)
    blend = durable/f'office_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()), compress=True)
    scene_sha = sha(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()), use_scripts=False)
    scene = bpy.context.scene
    saved_fields = office.static_field_identity(scene)
    saved_geometry = mesh_identity(scene)
    if geometry != saved_geometry or fields != saved_fields:
        raise RuntimeError('Saved native mesh or receiving-field identity changed')
    replay, replay_event = capture_scope(scene, office)
    error = numeric_difference(expected, replay)
    event_error = numeric_difference(event, replay_event)
    if max(error, event_error) >= 3.e-5:
        raise RuntimeError('Saved OFFICE scene does not replay exactly: '+str(max(error, event_error)))
    common = {
        'version': VERSION, 'source_sha256': sid,
        'commit': os.environ.get('GITHUB_SHA', 'local-build-only'),
        'run_id': os.environ.get('GITHUB_RUN_ID'),
        'source_reference_sha256': office.REFERENCE_SHA256,
        'source_closure_file_count': len(closure['files']), 'runtime': bpy.app.version_string,
        'renderer': 'CYCLES', 'device': 'CPU', 'samples': scene.cycles.samples,
        'size': [1920,1080], 'picture_fps': 30, 'implemented_animation_scope': [309,354],
        'full_scene_animation_complete': False, 'source_cuts': [313,316],
        'source_cut_outgoing_constant_keys': cut_keys, 'motion_blur_enabled': False,
        'native_surface_baked_frames': construction['visible_baked_frames'],
        'native_source_hidden_basis_frames': construction['source_hidden_basis_frames'],
        'preserved_r18_native_scene_sha256': prior_sha,
        'preserved_r18_maximum_state_error_except_exact_changes': prior_error,
        'preservation_comparison_performed': prior is not None,
        'intended_changed_state_fields': exclusions,
        'all_scene_native_mesh_identity': geometry,
        'preserved_r18_native_mesh_identity': prior_mesh,
        'native_field_geometry_and_weight_identity': fields,
        'preserved_r18_native_field_identity': prior_fields,
        'saved_scene_sha256': scene_sha,
        'saved_scene_replay_maximum_error': error,
        'saved_ceiling_event_replay_maximum_error': event_error,
        'ceiling_event_all46': event,
        'build_seconds': time.perf_counter()-started,
        'source_image_inputs': 0, 'external_reference_images': 0,
        'production_files_changed': False, 'frozen_r15_through_r18_runtime_preserved': True,
        'structural': structural, 'G1': False, 'G2': False, 'G3': False,
        'known_open': [
            'Actual R19 images have not been reviewed; this restores a source-supported producer, not an approved final effect.',
            'Frozen R18 local-versus-GitHub proofs already differ by6.383657e-5 in a hidden F313 thumb matrix; this inherited cross-run discrepancy is documented separately and is not treated as zero.',
            'Peak331-333 ceiling warmth/shadows and late334-335 fan footprint require actual source comparison.',
            'R18 pre-event apron intensity, foreground cool pool and right-wall angular light remain unresolved.',
            'The inherited R15 actor, other office art and complete46 movement remain unapproved.',
            'No local rendered image or source/reference pixel is used by this build.']}
    for frame in range(args.start, args.end+1):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        receipt = dict(common, frame=frame, source_seconds=frame/30.,
                       ceiling_event=office.event_snapshot(scene),
                       visible_hero=not bpy.data.objects['OFFICE HERO anatomical arm L'].hide_render,
                       visual_status='UNREVIEWED_ACTUAL_NATIVE_CANDIDATE')
        if not args.build_only:
            scene.render.filepath = str(args.out.resolve()/f'frame_{frame:06d}.png')
            render_started = time.perf_counter()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            path = Path(scene.render.filepath)
            if not path.is_file():
                raise RuntimeError('No native Blender output')
            receipt.update(render_seconds=time.perf_counter()-render_started,
                           png_sha256=sha(path), bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt, indent=2)+'\n')
        print('OFFICE_R19_RECEIPT', json.dumps({key: receipt.get(key) for key in
              ('frame','source_sha256','build_seconds','render_seconds',
               'saved_scene_replay_maximum_error','preserved_r18_maximum_state_error_except_exact_changes',
               'G1','G2','G3')}), flush=True)
    if args.build_only:
        (HERE/'native_build_receipt.json').write_text(json.dumps(common, indent=2)+'\n')


if __name__ == '__main__':
    main()
