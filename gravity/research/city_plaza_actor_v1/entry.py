"""Native final protagonist/plaza candidate; render on GitHub Actions only.

Reuses the frozen environment unchanged and the preserved V1 adult rig. All
poses are saved native actions; rendering uses only frame_set after reopen.
Known camera, contact, appearance and effect limitations remain fail/open.
"""
from __future__ import annotations
import argparse,hashlib,json,os,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'research/office_actor_r15_staging'))
VERSION='GRAVITY_V1_FINAL_PLAZA_ACTOR_1'
FRAMES=range(33894,34015)
KEYS=(33894,33930,33942,33960,33975,33990,34014)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());digest=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        p=ROOT/relative
        if sha(p)!=expected:raise RuntimeError('Frozen final actor dependency changed: '+relative)
        digest.update(relative.encode()+b'\0');digest.update(p.read_bytes())
    return digest.hexdigest(),closure

def capture(scene):
    import bpy
    from research.city_plaza_v1 import entry as env_entry
    result=env_entry.capture(scene);rig=bpy.data.objects['PLAZA ACTOR PROTAGONIST Rig']
    result['bones']={b.name:[list(r) for r in b.matrix] for b in rig.pose.bones}
    return result

def scope(scene):
    import bpy
    out={}
    for f in FRAMES:scene.frame_set(f);bpy.context.view_layer.update();out[str(f)]=capture(scene)
    return out

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,required=True);parser.add_argument('--end',type=int,required=True)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true');parser.add_argument('--compare-native',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if not FRAMES.start<=args.start<=args.end<FRAMES.stop:raise ValueError('Only PART16_048 final pullback is authored')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    from research.city_plaza_v1 import entry as env_entry
    from research.city_plaza_actor_v1 import protagonist
    prior=None;prior_sha=None
    if args.compare_native:
        if not args.build_only:raise ValueError('Local native comparison is build-only')
        prior_sha=sha(args.compare_native);bpy.ops.wm.open_mainfile(filepath=str(args.compare_native.resolve()),use_scripts=False);prior=scope(bpy.context.scene)
    scene,state,environment=env_entry.build_scene()
    frozen_before={o.name:{'mesh':sha_bytes(o.data) if o.type=='MESH' else None} for o in state['objects']}
    actor=protagonist.build(scene,state)
    structural=environment.validate(state);structural['actor']=protagonist.validate(actor)
    frozen_after={o.name:{'mesh':sha_bytes(o.data) if o.type=='MESH' else None} for o in state['objects']}
    if frozen_before!=frozen_after:raise RuntimeError('Actor construction changed frozen plaza geometry')
    expected=scope(scene);geometry=env_entry.mesh_digest()
    prior_error=env_entry.maximum_difference(prior,expected) if prior is not None else None
    if prior_error is not None and prior_error>=3e-5:raise RuntimeError('Rebuilt actor differs from native proof')
    occlusion=[protagonist.occlusion_diagnostic(actor,f) for f in KEYS]
    max_head=max(v['head_projection_error_px'] for v in actor['frame_diagnostics'].values())
    max_ankle=max(v['ankle_goal_error_m'] for row in actor['frame_diagnostics'].values() for v in row['legs'].values())
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid
    scene['candidate_status']='NATIVE_ACTOR_AND_ENVIRONMENT_CANDIDATE_GATES_OPEN';scene['missing_primary_actor']=False
    scene['source_shot']='PART16_048'
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);blend=durable/f'city_plaza_actor_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);scene_sha=sha(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=scope(scene);error=env_entry.maximum_difference(expected,replay)
    if error>=3e-5 or geometry!=env_entry.mesh_digest():raise RuntimeError('Saved actor native replay/mesh equality failed')
    common={'version':VERSION,'source_sha256':sid,'commit':os.environ.get('GITHUB_SHA','local-build-only'),
        'run_id':os.environ.get('GITHUB_RUN_ID'),'source_reference_sha256':environment.REFERENCE_SHA256,
        'source_closure_file_count':len(closure['files']),'runtime':bpy.app.version_string,
        'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
        'implemented_animation_scope':[FRAMES.start,FRAMES.stop-1],'source_shot':'PART16_048',
        'full_scene_animation_complete':False,'primary_actor_present':True,'daybreak_present':False,
        'native_baked_frames':len(FRAMES),'saved_scene_sha256':scene_sha,'native_mesh_sha256':geometry,
        'saved_scene_replay_maximum_error':error,'native_build_compare_scene_sha256':prior_sha,
        'native_build_compare_maximum_error':prior_error,'build_seconds':time.perf_counter()-started,
        'source_image_inputs':0,'external_reference_images':0,'local_render_calls':0,
        'frozen_plaza_geometry_preserved':True,'production_files_changed':False,
        'G1':False,'G2':False,'G3':False,'structural':structural,
        'maximum_head_projection_error_px':max_head,'maximum_unreachable_ankle_goal_m':max_ankle,
        'native_crater_occlusion_diagnostics':occlusion,
        'known_open':['No actual native render has yet been reviewed for this actor/plaza candidate.',
            'The frozen environment early camera maximum188.53px error remains unacceptable and unchanged.',
            'Hidden head/ankle placements are inferred from visible body/feet; exact scalar observations have uncertainty.',
            'Geometric visibility samples and closest surface distances are not physical planting, penetration or visual QA.',
            'Source foot-impact cracks, tiny fragments, native crease fidelity and inset-corner camera effects remain incomplete.',
            'The earlier33774–33893 broadcast/fountain/Daybreak shots are outside this entry.']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        receipt=dict(common,frame=frame,source_seconds=frame/30.,visual_status='ACTOR_ENVIRONMENT_CANDIDATE_NOT_APPROVED')
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name);p=Path(scene.render.filepath)
            if not p.is_file():raise RuntimeError('Missing actual native final-shot frame')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(p),bytes=p.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('CITY_PLAZA_ACTOR_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','maximum_head_projection_error_px','maximum_unreachable_ankle_goal_m','G1','G2','G3')}),flush=True)
    if args.build_only:
        (HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')
        (HERE/'pose_diagnostics.json').write_text(json.dumps(actor['frame_diagnostics'],indent=2)+'\n')

def sha_bytes(mesh):
    import struct
    h=hashlib.sha256()
    for v in mesh.vertices:h.update(struct.pack('<3f',*v.co))
    for p in mesh.polygons:
        h.update(struct.pack('<II',p.material_index,len(p.vertices)))
        for i in p.vertices:h.update(struct.pack('<I',i))
    return h.hexdigest()

if __name__=='__main__':main()
