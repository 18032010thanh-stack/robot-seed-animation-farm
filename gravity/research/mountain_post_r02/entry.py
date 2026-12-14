"""Bounded native POST destruction repair; preserve the frozen R02 PRE scene."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_MOUNTAIN_POST_R02_CONNECTED_MASSIF_AND_OWNED_SHOCK'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());h=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        raw=(ROOT/relative).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('Frozen POST dependency changed: '+relative)
        h.update(relative.encode()+b'\0'+raw)
    return h.hexdigest(),closure


def closed_surface_checks(patch):
    objects=[*patch['core'],patch['shelf'],*patch['rings']]
    objects.extend(obj for obj in patch['collection'].objects if obj.type=='MESH' and any(mat and mat.node_tree and
        any(n.bl_idname=='ShaderNodeVolumePrincipled' for n in mat.node_tree.nodes) for mat in obj.data.materials)
        )
    rows=[]
    for obj in objects:
        count=Counter()
        for p in obj.data.polygons:
            ids=list(p.vertices)
            for a,b in zip(ids,ids[1:]+ids[:1]):count[tuple(sorted((a,b)))]+=1
        bad=sum(v!=2 for v in count.values())
        rows.append({'object':obj.name,'boundary_or_nonmanifold_edges':bad})
        if bad:raise RuntimeError('Open structural or dust volume: '+obj.name)
    return {'closed_objects_checked':len(rows),'boundary_or_nonmanifold_edges':0,'objects':rows}


def ring_probes(scene,patch):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from bpy_extras.object_utils import world_to_camera_view
    result=[]
    for frame in (21720,21735,21744):
        scene.frame_set(frame);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
        vertices=[];faces=[]
        for obj in [*patch['core'],patch['shelf']]:
            evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh();offset=len(vertices)
            vertices.extend(evaluated.matrix_world@v.co for v in mesh.vertices)
            faces.extend(tuple(offset+i for i in p.vertices) for p in mesh.polygons);evaluated.to_mesh_clear()
        tree=BVHTree.FromPolygons(vertices,faces,all_triangles=False)
        for obj in patch['rings']:
            evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
            world=[evaluated.matrix_world@v.co for v in mesh.vertices]
            projected=[world_to_camera_view(scene,scene.camera,p) for p in world]
            bounds=[min(p.x for p in projected)*1920,min((1-p.y)*1080 for p in projected),
                    max(p.x for p in projected)*1920,max((1-p.y)*1080 for p in projected)]
            blocked=[]
            for index in range(0,len(world),len(world)//16):
                point=world[index];origin=scene.camera.matrix_world.translation;ray=point-origin;distance=ray.length
                hit=tree.ray_cast(origin,ray.normalized(),distance-.02)
                blocked.append(hit[0] is not None)
            result.append({'frame':frame,'ring':obj.name,'native_projected_bounds_px':bounds,
                           'probes':len(blocked),'occluded_by_core_or_shelf':sum(blocked),
                           'forest_and_volume_optics_require_actual_image':True})
            evaluated.to_mesh_clear()
    return result


def main():
    if '--source-id' in sys.argv:print(source_identity()[0]);return
    p=argparse.ArgumentParser();p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--save-scene',action='store_true');p.add_argument('--build-only',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if not 21716<=args.start<=args.end<=21744:raise ValueError('This route only renders POST21716-21744; PRE is preserved, graphic21714/15 excluded')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Blender imagery must render on GitHub Actions')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    from research.mountain_landscape_v1 import entry as seed
    from research.mountain_landscape_v1 import environment as base
    from research.mountain_landscape_r02 import entry as pre,verify
    from research.mountain_post_r02 import repair
    if bpy.app.version_string!='4.3.2':raise RuntimeError('Frozen native Blender4.3.2 required')
    pre_source,_=pre.source_identity();base_source,_=seed.source_identity()
    scene,state,_=seed.build_scene();pre_patch=pre.patch_scene(scene,state)
    old_names={o.name for o in scene.objects};old_mats={m.name for m in bpy.data.materials}
    expected_pre=verify.capture_scope(scene,old_names,old_mats)
    old_geometry=verify.geometry_digest(scene,old_names)
    patch=repair.patch(scene,state)
    topology=closed_surface_checks(patch);projections=ring_probes(scene,patch)
    (HERE/'construction_diagnostic.json').write_text(json.dumps(
        {'topology':topology,'ring_probes':projections,'repair':patch['receipt'],
         'construction_only_not_visual_approval':True},indent=2)+'\n') if args.build_only else None
    preserved=verify.capture_scope(scene,old_names,old_mats)
    visibility_changes=[{'frame':f,'object':name,'before':expected_pre[str(f)]['objects'][name]['hidden'],
                         'after':preserved[str(f)]['objects'][name]['hidden']}
        for f in base.PRE for name in old_names if expected_pre[str(f)]['objects'][name]['hidden']!=preserved[str(f)]['objects'][name]['hidden']]
    if visibility_changes:
        (HERE/'rejected_pre_visibility.json').write_text(json.dumps(visibility_changes,indent=2)+'\n')
        raise RuntimeError('POST-only visibility changed PRE: '+json.dumps(visibility_changes[:8]))
    pre_error=max(seed.difference(expected_pre[str(f)],preserved[str(f)]) for f in base.PRE)
    camera_error=max(seed.difference(expected_pre[str(f)]['objects'][scene.camera.name],preserved[str(f)]['objects'][scene.camera.name]) for f in base.FRAMES)
    field_error=max(seed.difference(expected_pre[str(f)]['field_and_effect_values'],preserved[str(f)]['field_and_effect_values']) for f in base.FRAMES)
    if pre_error!=0. or camera_error!=0. or field_error!=0. or old_geometry!=verify.geometry_digest(scene,old_names):
        raise RuntimeError('Protected PRE geometry/state or original camera/event field changed')
    expected=verify.capture_scope(scene);geometry=verify.geometry_digest(scene);graphs=verify.material_graph_digest(scene)
    for f in base.PRE:
        for name in patch['added']:
            if not expected[str(f)]['objects'][name]['hidden']:raise RuntimeError('POST object leaks into PRE: '+name)
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid;scene['preserved_pre_source_sha256']=pre_source
    scene['candidate_status']='CONNECTED_POST_CANDIDATE_ACTUAL_REVIEW_REQUIRED'
    scene['source_shot']='PART11_015';scene['excluded_source_frames']='21714,21715'
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);bpy.context.view_layer.update();blend=durable/f'mountain_post_r02_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);scene_sha=sha(blend)
    patch_receipt=patch['receipt'];added=patch['added'];hidden=patch['old_hidden_post']
    del patch,state,pre_patch
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=verify.capture_scope(scene);error=seed.difference(expected,replay)
    restored=verify.capture_scope(scene,old_names,old_mats)
    pre_saved_error=max(seed.difference(expected_pre[str(f)],restored[str(f)]) for f in base.PRE)
    if error>=3e-5 or pre_saved_error!=0. or geometry!=verify.geometry_digest(scene) or graphs!=verify.material_graph_digest(scene):
        raise RuntimeError('Saved native POST replay/geometry/shader or PRE preservation failed')
    external=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if external:raise RuntimeError('External raster dependency in native POST')
    contract=json.loads((HERE/'shot_contract.json').read_text())
    common={'version':VERSION,'source_sha256':sid,'preserved_pre_source_sha256':pre_source,'base_source_sha256':base_source,
        'commit':os.environ.get('GITHUB_SHA','local-build-only'),'run_id':os.environ.get('GITHUB_RUN_ID'),
        'source_reference_sha256':base.REFERENCE_SHA256,'source_closure_file_count':len(closure['files']),
        'runtime':bpy.app.version_string,'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,
        'size':[1920,1080],'picture_fps':30,'implemented_animation_scopes':[[21646,21713],[21716,21744]],
        'changed_visual_scope':[21716,21744],'renderable_scope':[21716,21744],'excluded_source_frames':[21714,21715],
        'native_baked_frames':97,'saved_scene_sha256':scene_sha,'native_live_geometry_attributes_sha256':geometry,
        'native_material_graph_sha256':graphs,'saved_scene_replay_maximum_error':error,
        'pre_preservation_maximum_error':pre_error,'saved_pre_preservation_maximum_error':pre_saved_error,
        'camera_all97_preservation_error':camera_error,'source_field_and_flash_all97_preservation_error':field_error,
        'original_geometry_sha256':old_geometry,'original_geometry_unchanged':True,
        'added_objects':len(added),'old_objects_hidden_only_in_post':hidden,
        'topology':topology,'ring_projection_and_occlusion_probes':projections,'repair':patch_receipt,
        'build_seconds':time.perf_counter()-started,'source_image_inputs':0,'external_reference_images':0,
        'local_render_calls':0,'runtime_private_reference_reads':0,
        'actual_native_R02_POST_viewed':False,'continuous_motion_compared':False,'full_scene_animation_complete':False,
        'G1':False,'G2':False,'G3':False,'known_open':contract['open_risks']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        receipt=dict(common,frame=frame,source_seconds=frame/30.,visual_status='POST_STRUCTURE_AND_SHOCK_CANDIDATE_UNAPPROVED')
        if not args.build_only:
            path=args.out.resolve()/f'frame_{frame:06d}.png';scene.render.filepath=str(path);t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            if not path.is_file():raise RuntimeError('Missing native POST image')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('MOUNTAIN_POST_R02_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','G1','G2','G3')}),flush=True)
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')


if __name__=='__main__':main()
