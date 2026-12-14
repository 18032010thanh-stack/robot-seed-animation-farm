"""Correct active R18 inventory while reusing the unchanged full41 native scene.

The first motion proof retained legacy R11 inventory fields in its inherited
frame receipt. This adapter records that provenance separately and emits the
actual R12 all41 artwork inventory. It performs no native scene edits/saves.
"""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
VERSION='GRAVITY_V1_CUP_R18_FULL41_CACHED_MOTION_INVENTORY_ADAPTER_1'
MOTION_SOURCE='3e72d822d520b4b8cb4eedd244af3bd3312886b626013bd67dfcd36766dcfe3b'
START,END=7954,7994
SCENE_FILE='cup_r18_cached_7954_7994_native_motion_foundation.blend'


def source_identity():
    from research.cup_r11_cached import entry as cached
    from research.cup_r18_motion import entry as motion_entry
    sid,files,r12_files,base_files=motion_entry.source_identity()
    if sid!=MOTION_SOURCE:raise RuntimeError('Frozen complete motion source changed')
    closure=GRAVITY/'research/cup_r18_motion/source_closure.json'
    if cached.read_json(closure)!={'source_sha256':sid,'files':files}:raise RuntimeError('Frozen motion published closure differs')
    paths=set(files)|{closure.relative_to(GRAVITY).as_posix()}
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    h=hashlib.sha256();closed={}
    for relative in sorted(paths):
        p=GRAVITY/relative;h.update(relative.encode());h.update(b'\0');h.update(p.read_bytes());closed[relative]=cached.sha(p)
    return h.hexdigest(),closed,files,r12_files,base_files


def inventory(scene,state,report):
    art=state['objects'];meshes=[o for o in scene.objects if o.type=='MESH']
    actual={'version':VERSION+'/retained_R12_art',
        'art_geometry_source_sha256':'04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4',
        'art_motion_source_sha256':MOTION_SOURCE,'persistent_mesh_objects':len(art),
        'vertices':sum(len(o.data.vertices) for o in art),
        'draw_stats':{'objects':len(art),'triangles':sum(len(o.data.polygons) for o in art),
                      'opacity_groups':0,'render_layers':0},
        'authored_source_frames':list(range(START,END+1)),
        'native_corrective_frames_per_object':41,'mesh_bank_per_frame':False,
        'reference_image_inputs':0,'physical_contact_pass':False,'G1':False,'G2':False,'G3':False}
    if (actual['persistent_mesh_objects']!=report['motion_completion']['persistent_mesh_objects']
        or actual['vertices']!=report['motion_completion']['art_vertices']
        or actual['persistent_mesh_objects']!=56 or actual['vertices']!=210675):
        raise RuntimeError('Active native art inventory differs from the complete motion proof')
    return {'native_art':actual,'mesh_objects':len(meshes),
        'mesh_vertices':sum(len(o.data.vertices) for o in meshes),
        'inventory_scope':'Actual scene-owned native mesh datablocks and current retained R12 artwork; no scene edits or rebake.'}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--start',type=int,default=7975)
    parser.add_argument('--end',type=int,default=7975);parser.add_argument('--out',type=Path)
    parser.add_argument('--cache-root',type=Path);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--source-id',action='store_true')
    parser.add_argument('--require-cache',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources,motion_sources,r12_sources,base_files=source_identity()
    if args.source_id:print(sid);return
    if not START<=args.start<=args.end<=END:raise ValueError('Native CUP diagnostic motion scope is7954..7994')
    if args.out is None:raise ValueError('--out required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Actual rendering requires GitHub Actions')
    import bpy
    from research.cup_r11_cached import entry as cached
    from research.cup_r11_sequence import entry as base
    from research.cup_r12_layers import entry as r12
    from research.cup_r18_motion import entry as native,motion
    started=time.monotonic();runtime=cached.runtime_identity();root=cached.cache_root(args.cache_root)
    base_cache=root/(cached.BASE_SOURCE+'-blender-'+cached.BLENDER_VERSION)
    r12_cache=root/(native.R12_SOURCE+'-layers-blender-'+cached.BLENDER_VERSION)
    cache=root/(MOTION_SOURCE+'-motion-blender-'+cached.BLENDER_VERSION)
    if args.require_cache and not all(p.is_dir() for p in (base_cache,r12_cache,cache)):
        raise RuntimeError('--require-cache prohibits all native preparations')
    with cached.cache_lock(root):
        base_hit=base_cache.exists()
        if not base_hit:cached.prepare(root,base_cache,base,base_files,runtime)
        base_manifest=cached.validate_cache(base_cache,base_files,runtime)
    with r12.candidate_lock(root,native.R12_SOURCE):
        r12_hit=r12_cache.exists()
        if not r12_hit:r12.prepare(root,r12_cache,base_cache,base_manifest,native.R12_SOURCE,r12_sources,runtime)
        parent=r12.validate_cache(r12_cache,native.R12_SOURCE,r12_sources,runtime,base_manifest)
    with r12.candidate_lock(root,MOTION_SOURCE):
        hit=cache.exists()
        if not hit:native.prepare(root,cache,r12_cache,parent,MOTION_SOURCE,motion_sources,runtime)
        manifest=native.validate_cache(cache,MOTION_SOURCE,motion_sources,runtime,parent)
    scene=native.open_scene(cache/native.SCENE_FILE,MOTION_SOURCE);state=motion.restore_state(scene)
    replay=native.replay_all(scene,state,cached.read_json(cache/'all_frames_proof.json'))
    report=cached.read_json(cache/'build_receipt.json');active=inventory(scene,state,report)
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    artifact=durable/SCENE_FILE
    if artifact.exists():
        if artifact.is_symlink() or cached.sha(artifact)!=manifest['saved_scene_sha256']:
            raise RuntimeError('Unchanged full41 native artifact SHA differs')
    else:
        part=durable/(SCENE_FILE+'.partial');shutil.copyfile(cache/native.SCENE_FILE,part)
        if cached.sha(part)!=manifest['saved_scene_sha256']:raise RuntimeError('Native scene copy differs')
        part.replace(artifact)
    args.out.mkdir(parents=True,exist_ok=True);startup=time.monotonic()-started
    by_frame={r['frame']:r for r in report['all41_diagnostics']}
    art_frames=[{'frame':r['frame'],'maximum_authored_projection_error_px':r['maximum_authored_projection_error_px'],
        'same_domain_layer_inversions':len(r['same_domain_layer_inversions']),
        'domain_bounds_px':r['domain_bounds_px']} for r in report['all41_diagnostics']]
    for frame in range(args.start,args.end+1):
        base.scene_frame(frame);original=cached.read_json(base_cache/'base_receipts'/f'F{frame:06d}.json')
        receipt=dict(original,**active)
        receipt.update(version=VERSION,frame=frame,source_seconds=frame/30.,source_sha256=sid,source_closure=sources,
            base_source_sha256=cached.BASE_SOURCE,r12_source_sha256=native.R12_SOURCE,
            motion_source_sha256=MOTION_SOURCE,base_R11_native_art_provenance=original['native_art'],
            saved_scene=str(artifact.relative_to(GRAVITY)),saved_scene_source_sha256=MOTION_SOURCE,
            saved_scene_sha256=manifest['saved_scene_sha256'],saved_replay=replay,
            native_frame_coverage_complete=True,authored_art_frames=list(range(START,END+1)),
            art_frames=art_frames,full_scene_animation_complete=False,
            motion_completion=report['motion_completion'],native_motion_frame=by_frame[frame],
            temporal_summary=report['temporal_summary'],all41_saved_replay=replay,
            native_motion_build_receipt_sha256=cached.sha(cache/'build_receipt.json'),
            full_native_motion_build_evidence=report if frame==args.start else None,
            full_native_motion_evidence_receipt_frame=args.start,
            cache_runtime_binding=runtime,cache_schema=native.CACHE_SCHEMA,
            cache_manifest_sha256=cached.sha(cache/'cache_manifest.json'),cache_hit=hit,
            r12_cache_hit=r12_hit,base_cache_hit=base_hit,
            native_rig_rebuilds_this_command=0 if base_hit else 1,
            native_r12_mesh_builds_this_command=0 if r12_hit else 1,
            missing_art_bake_invocations_this_command=0 if hit else 1,
            adapter_geometry_material_animation_edits=0,adapter_native_scene_saves=0,
            build_seconds=startup,commit=os.environ.get('GITHUB_SHA','local-build-only'),
            run_id=os.environ.get('GITHUB_RUN_ID'),source_image_inputs=0,reference_image_inputs=0,
            external_reference_images=0,local_render_calls=0,G1=False,G2=False,G3=False,
            limitations=original['limitations']+[
                'Complete native41-frame coverage is a diagnostic motion foundation. Physical contact and visual motion are not approved.',
                'The five R12 canary states are unchanged; R13 rejected hands and unreviewed R15/R17 changes are not merged.',
                'Active artwork and scene inventory are measured from this saved native scene. The old R11 inventory is retained only in explicitly named provenance.',
                'The editable scene keeps the frozen R18 motion source identity; the inventory adapter and frame receipt have their own complete source identity.',
                'Finite tracked rays and bone-marker distances cannot certify total surface ownership, fingertip-pad contact or hidden clearance.',
                'Entry7958, fast rise7959, far-hand view change7969 and expression7989–7991 require actual sequence review.'])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.monotonic()
            bpy.ops.render.render(write_still=True,scene=scene.name);png=Path(scene.render.filepath)
            if not png.is_file():raise RuntimeError('No actual GitHub motion output')
            receipt.update(render_seconds=time.monotonic()-t,png_sha256=cached.sha(png),bytes=png.stat().st_size)
        cached.write_json(durable/f'F{frame:06d}.json',receipt)
        if args.build_only:cached.write_json(HERE/'native_adapter_receipt.json',receipt)
    print('CUP_R18_FULL41_CACHE_RECEIPT',json.dumps({'source_sha256':sid,'motion_source_sha256':MOTION_SOURCE,
        'saved_scene_sha256':manifest['saved_scene_sha256'],'cache_hit':hit,'startup_seconds':startup,
        'active_art_vertices':active['native_art']['vertices'],'actual_scene_mesh_vertices':active['mesh_vertices'],
        'all41_native_replay_pass':True,'rendered':not args.build_only,'G1':False,'G2':False,'G3':False}),flush=True)


if __name__=='__main__':main()
