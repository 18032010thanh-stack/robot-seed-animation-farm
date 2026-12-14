"""R02 pre-shot canopy/soil/cloud repair; no local Blender rendering."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_MOUNTAIN_LANDSCAPE_R02_NATIVE_CURVED_CLOUDS_AND_CROWNS'
FRAMES=tuple(range(21646,21714))+tuple(range(21716,21745))


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());h=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        data=(ROOT/relative).read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:raise RuntimeError('Frozen R02 source changed: '+relative)
        h.update(relative.encode()+b'\0'+data)
    return h.hexdigest(),closure


def patch_scene(scene,state):
    import bpy
    from volumetric.materials import linear_rgba
    from research.mountain_landscape_v1 import environment
    from research.mountain_landscape_r02 import canopy,clouds
    collection=bpy.data.collections.new('MOUNTAIN R02 pre-only canopy and curved cloud repair')
    scene.collection.children.link(collection)
    old_pre=[o.name for o in state['pre_clouds']]
    for obj in state['pre_clouds']:
        environment.animate_visibility(obj,pre=False,post=False)
    soil_nodes={};soil_receipt={}
    for material_name,new_color in [('MOUNTAIN forest soil','293d66'),('MOUNTAIN bare gullies','2b3f67')]:
        mat=bpy.data.materials[material_name]
        node=next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeRGB')
        old=tuple(node.outputs[0].default_value);new=linear_rgba(new_color)
        soil_nodes[mat.name]=node.name
        for frame in (21646,21713,21714,21715,21716,21744):
            node.outputs[0].default_value=new if frame<=21713 else old
            node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
        for curve in mat.node_tree.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT'
        soil_receipt[mat.name]={'native_RGB_node':node.name,'pre_base_hex':new_color,
                                'pre_base_linear':list(new),'restored_post_base_linear':list(old),
                                'heat_mix_and_field_untouched':True}
    crowns,canopy_receipt=canopy.build(state,collection)
    cloud_objects,cloud_receipt=clouds.build(scene,collection)
    added=[o.name for o in collection.objects]
    return {'collection':collection,'added':added,'old_pre_clouds':old_pre,'soil_nodes':soil_nodes,
            'receipt':{'soil':soil_receipt,'canopy':canopy_receipt,'clouds':cloud_receipt}}


def main():
    if '--source-id' in sys.argv:print(source_identity()[0]);return
    parser=argparse.ArgumentParser();parser.add_argument('--start',required=True,type=int);parser.add_argument('--end',required=True,type=int)
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--save-scene',action='store_true');parser.add_argument('--build-only',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if args.start>args.end or any(f not in FRAMES for f in range(args.start,args.end+1)):
        raise ValueError('Only21646–21713 or21716–21744; graphic21714/21715 excluded')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    from research.mountain_landscape_v1 import entry as seed
    from research.mountain_landscape_r02 import verify
    if bpy.app.version_string!='4.3.2':raise RuntimeError('This frozen native candidate requires Blender4.3.2')
    base_source,_=seed.source_identity()
    scene,state,environment=seed.build_scene();structural=environment.validate(state)
    old_names={o.name for o in scene.objects};old_materials={m.name for m in bpy.data.materials}
    expected_base=verify.capture_scope(scene,old_names,old_materials)
    original_geometry=verify.geometry_digest(scene,old_names)
    patch=patch_scene(scene,state)
    patched_base=verify.capture_scope(scene,old_names,old_materials)
    preservation=verify.preservation(expected_base,patched_base,patch['old_pre_clouds'],patch['soil_nodes'],patch['added'])
    preservation['old_geometry_sha256']=original_geometry
    preservation['old_geometry_unchanged']=original_geometry==verify.geometry_digest(scene,old_names)
    if preservation['pre_core_maximum_error']!=0 or preservation['post_original_objects_material_sockets_and_fields_maximum_error']!=0 or not preservation['old_geometry_unchanged']:
        raise RuntimeError('Native R02 changed protected baseline construction: '+json.dumps(preservation))
    all_expected=verify.capture_scope(scene);geometry=verify.geometry_digest(scene);graphs=verify.material_graph_digest(scene)
    for frame in environment.POST:
        for name in patch['added']:
            if not all_expected[str(frame)]['objects'][name]['hidden']:raise RuntimeError('New pre cloud/crown visible after impact')
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid;scene['base_source_sha256']=base_source
    scene['candidate_status']='R02_BUILD_ONLY_PRE_SHOT_REPAIR_UNAPPROVED';scene['excluded_source_frames']='21714,21715'
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);bpy.context.view_layer.update();blend=durable/f'mountain_r02_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);scene_sha=sha(blend)
    receipt_patch=patch['receipt'];old_pre=patch['old_pre_clouds'];soil_nodes=patch['soil_nodes'];added=patch['added']
    del state,patch
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=verify.capture_scope(scene);error=seed.difference(all_expected,replay)
    geometry_replayed=verify.geometry_digest(scene);graphs_replayed=verify.material_graph_digest(scene)
    replayed_old=verify.capture_scope(scene,old_names,old_materials)
    restored=verify.preservation(expected_base,replayed_old,old_pre,soil_nodes,added)
    if error>=3e-5 or geometry!=geometry_replayed or graphs!=graphs_replayed:
        raise RuntimeError('Saved native R02 replay, material graph or scene-owned geometry failed')
    if restored['post_original_objects_material_sockets_and_fields_maximum_error']!=0:
        raise RuntimeError('Saved native scene did not restore original POST materials/states')
    external=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if external:raise RuntimeError('External raster dependency in native R02 scene')
    contract=json.loads((HERE/'shot_contract.json').read_text())
    common={'version':VERSION,'source_sha256':sid,'base_source_sha256':base_source,
            'commit':os.environ.get('GITHUB_SHA','local-build-only'),'run_id':os.environ.get('GITHUB_RUN_ID'),
            'source_reference_sha256':environment.REFERENCE_SHA256,'source_closure_file_count':len(closure['files']),
            'runtime':bpy.app.version_string,'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
            'implemented_animation_scopes':[[21646,21713],[21716,21744]],'changed_visual_scope':[21646,21713],
            'excluded_source_frames':[21714,21715],'native_baked_frames':len(FRAMES),'saved_scene_sha256':scene_sha,
            'native_live_geometry_attributes_sha256':geometry,'native_material_graph_sha256':graphs,
            'saved_scene_replay_maximum_error':error,'saved_live_geometry_equal':geometry==geometry_replayed,
            'saved_material_graph_equal':graphs==graphs_replayed,'build_seconds':time.perf_counter()-started,
            'baseline_preservation':preservation,'saved_baseline_preservation':restored,'repair':receipt_patch,
            'source_image_inputs':0,'external_reference_images':0,'local_render_calls':0,'runtime_private_reference_reads':0,
            'native_all_97_states_saved_and_replayed':True,'actual_R02_native_render_viewed':False,'continuous_motion_compared':False,
            'G1':False,'G2':False,'G3':False,'baseline_structural':structural,'known_open':contract['open_risks']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        receipt=dict(common,frame=frame,source_seconds=frame/30.,visual_status='R02_CANOPY_SOIL_CLOUD_CANDIDATE_UNAPPROVED')
        if not args.build_only:
            path=args.out.resolve()/f'frame_{frame:06d}.png';scene.render.filepath=str(path);t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            if not path.is_file():raise RuntimeError('Missing actual native R02 image')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('MOUNTAIN_R02_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','G1','G2','G3')}),flush=True)
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')


if __name__=='__main__':main()
