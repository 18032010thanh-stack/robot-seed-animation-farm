"""Verify/materialize connector-downloaded OFFICE R14 artifacts using retained tools.

No network, dispatch, render or visual approval. Reuses artifact_manager for
immutable ZIP ingest and renderctl for frozen-frame identity/PNG validation.
"""
import argparse,hashlib,json,os,re,shutil,stat,sys,zipfile
from pathlib import Path,PurePosixPath

GRAVITY=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(GRAVITY/'control'),str(GRAVITY/'control/tools')]
import artifact_manager,renderctl

REPO='18032010thanh-stack/robot-seed-animation-farm'
RUN=49098244508
COMMIT='543df703a8667ed26575f330b48471fc4667aa26'
SID='98332a1192cb0378653494f4ce99be4ab06d278e9ca9e0e79c1dffcd05e4a6ed'
FRAMES=(309,311,316,319,321,330,335,340,346,350,354)
IMAGE_KEYS={'external_reference_images','reference_pixels','reference_image_inputs',
            'image_inputs','raster_inputs','source_pixels'}


def zero_image_flags(value,path='root'):
    if isinstance(value,dict):
        for key,item in value.items():
            if key in IMAGE_KEYS:
                assert item in (0,False,None),(path,key,item)
            zero_image_flags(item,path+'.'+key)
    elif isinstance(value,list):
        for i,item in enumerate(value):zero_image_flags(item,f'{path}[{i}]')


def safe_extract(archive,target,artifact_id):
    identity=target/'ARTIFACT_IDENTITY.json'
    if target.exists():
        assert identity.exists(),'Existing output directory has no artifact identity'
        assert renderctl.read(identity)['artifact_id']==artifact_id
    else:target.mkdir(parents=True)
    records=[]
    with zipfile.ZipFile(archive) as z:
        seen=set();total=0
        for item in z.infolist():
            name=item.filename;q=PurePosixPath(name)
            assert not q.is_absolute() and '..' not in q.parts and '\\' not in name
            assert q.parts and q.parts[0] in ('render_frames','outputs'),name
            assert not stat.S_ISLNK(item.external_attr>>16)
            if item.is_dir():continue
            assert name not in seen;seen.add(name);total+=item.file_size
            assert total<2_000_000_000,'Unexpected artifact expansion'
            data=z.read(item);dest=target/name
            assert dest.resolve().is_relative_to(target.resolve())
            digest=hashlib.sha256(data).hexdigest()
            if dest.exists():assert not dest.is_symlink() and renderctl.sha(dest)==digest
            else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            records.append({'path':name,'bytes':len(data),'sha256':digest})
    renderctl.write(identity,{'artifact_id':artifact_id,'archive_sha256':renderctl.sha(archive),'members':records})
    return records


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True)
    ap.add_argument('--metadata',type=Path,required=True)
    ap.add_argument('--artifact-id',type=int,required=True)
    ap.add_argument('--zip',type=Path,required=True)
    args=ap.parse_args();w=args.workspace.resolve();root=w/'artifacts/office_r14'
    metadata=renderctl.read(args.metadata)
    matches=[a for a in metadata['artifacts'] if a['id']==args.artifact_id]
    assert len(matches)==1;raw=matches[0]
    assert raw['workflow_run']['id']==RUN and raw['workflow_run']['head_sha']==COMMIT
    match=re.fullmatch(r'gravity-frames-'+str(RUN)+r'-(b\d{3})-1',raw['name'])
    assert match,raw['name'];batch=match.group(1)
    state={'repository':REPO,'run_id':RUN}
    artifact={**raw,'bytes':raw['size_in_bytes']}
    cache=root/'verified_actions'
    ingested=artifact_manager.store(cache,state,artifact,
                    lambda dest:shutil.copyfile(args.zip,dest),'ingest')
    archive=Path(ingested['archive'])
    records=safe_extract(archive,root/batch,args.artifact_id)
    friendly_archive=root/f'{batch}.zip'
    if friendly_archive.exists():assert renderctl.sha(friendly_archive)==renderctl.sha(archive)
    else:os.link(archive,friendly_archive)
    lock=renderctl.read(root/'plan/render-lock.json')
    plan=renderctl.read(root/'plan/render-plan.json');renderctl.validate_plan(lock,plan)
    assert lock['size']==[1920,1080] and lock['fps']=='30'
    freeze=renderctl.read(GRAVITY/'research/office_r14/native_checkpoint_manifest.json')
    assert freeze['driver_source_id']==SID
    deps={p['path'].removeprefix('gravity/'):p['sha256'] for p in freeze['production_dependencies']}
    assert all(s['deps']==deps for s in lock['shots'])
    expected_all={key:(shot,frame) for shot,frame,key in renderctl.expected(lock)}
    expected_frames={f for b in plan['batches'] if b['id']==batch for c in b['chunks']
                     for f in range(c['start'],c['end']+1)}
    found,bad=renderctl.cache_index([root/batch],lock)
    assert not bad,bad
    assert {expected_all[k][1] for k in found}==expected_frames
    output=root/batch/'outputs'/f'volume-{SID[:16]}'
    rows=[]
    for key,(digest,png) in found.items():
        shot,frame=expected_all[key]
        assert frame in FRAMES
        receipt=output/f'F{frame:06d}.json';native=renderctl.read(receipt)
        assert (native['source_sha256'],native['commit'],int(native['run_id']))==(SID,COMMIT,RUN)
        assert (native['frame'],native['size'],native['picture_fps'])==(frame,[1920,1080],30)
        assert native['runtime']=='4.3.2' and native['renderer']=='CYCLES' and native['device']=='CPU'
        assert native['actor_pair_renderable'] is True
        assert native['native_actor_state']['version']=='office_adult_pair_r14_1'
        assert native['native_environment_state']['source_reference_sha256']==freeze['reference_sha256']
        assert native['environment_module_sha256']==freeze['environment_source_id']
        assert native['native_actor_state']['source_sha256']==freeze['actor_source_id']
        assert native['png_sha256']==digest and native['bytes']==png.stat().st_size
        assert native['external_reference_images']==0
        zero_image_flags(native)
        destination=root/f'OFFICE_R14_FRAME_{frame:06d}.png'
        if destination.exists():assert renderctl.sha(destination)==digest
        else:os.link(png,destination)
        rows.append({'frame':frame,'batch':batch,'path':str(destination.relative_to(w)),
            'sha256':digest,'bytes':png.stat().st_size,'controller_key':key,
            'native_receipt':str(receipt.relative_to(w)),
            'native_receipt_sha256':renderctl.sha(receipt),'render_seconds':native['render_seconds'],
            'head_projected_pixel':native['native_actor_state']['protagonist_head_native_center_px'],
            'no_image_inputs':True,'executed_source_hashes_match_freeze':True,
            'size':[1920,1080],'picture_fps':30,'visual_status':'NOT_REVIEWED'})
    blends=[{'path':str((root/batch/r['path']).relative_to(w)),
              'bytes':r['bytes'],'sha256':r['sha256']} for r in records if r['path'].endswith('.blend')]
    assert len(blends)==len(expected_frames),(batch,'unexpected saved-scene count')
    batch_receipt={'status':'ZIP_CONTROLLER_NATIVE_PNG_AND_BLEND_HASH_VERIFIED_NOT_VISUAL_PASS',
      'run':RUN,'commit':COMMIT,'source_sha256':SID,'batch':batch,
      'artifact_id':args.artifact_id,'artifact_name':raw['name'],
      'zip_bytes':artifact['bytes'],'zip_sha256':artifact_manager.api_hash(artifact),
      'api_digest_matched':True,'frames':sorted(rows,key=lambda r:r['frame']),'blends':blends}
    renderctl.write(root/f'{batch}_verified_frames.json',batch_receipt)
    batches=[renderctl.read(p) for p in sorted(root.glob('b???_verified_frames.json'))]
    all_frames=sorted([r for b in batches for r in b['frames']],key=lambda r:r['frame'])
    assert len({r['frame'] for r in all_frames})==len(all_frames)
    all_done=[r['frame'] for r in all_frames]==list(FRAMES)
    report={'schema':'gravity.office-r14-native-actual-verification.v1',
      'status':('ALL11' if all_done else 'PARTIAL')+'_ACTUAL_NATIVE_KEYS_HASH_VERIFIED_NOT_VISUAL_PASS',
      'run':RUN,'commit':COMMIT,'source_sha256':SID,'frames_expected':list(FRAMES),
      'frames':all_frames,'blends':[r for b in batches for r in b['blends']],
      'artifacts':[{'batch':b['batch'],'artifact_id':b['artifact_id'],
          'zip_sha256':b['zip_sha256'],'zip_bytes':b['zip_bytes']} for b in batches],
      'frozen_lock_id':lock['lock_id'],'plan_id':plan['plan_id'],
      'full46_motion_verified':False,'G1':False,'G2':False,'G3':False,
      'production_expansion_allowed':False,'final_approved_frames':0,
      'verification_reuses':['control/tools/artifact_manager.py','control/renderctl.py'],
      'verifier_sha256':renderctl.sha(Path(__file__)),'local_render_calls':0}
    renderctl.write(GRAVITY/'qa/office_r14_native_outputs_verified.json',report)
    print(json.dumps({'batch':batch,'frames':[r['frame'] for r in rows],
          'zip_sha256':batch_receipt['zip_sha256'],'zip_bytes':artifact['bytes'],
          'all_verified_frames':[r['frame'] for r in all_frames],'saved_blends':len(blends)},indent=2))


if __name__=='__main__':main()
