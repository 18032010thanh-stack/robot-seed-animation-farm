"""Preserve verified native PNG/Blender artifacts in a draft GitHub release.

Only the explicit current request is archived. No reference media, comparisons,
audio, arbitrary workspace files, or public release publication are accepted.
"""
import hashlib
import base64
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile


HTTP_PHASE = 'initialization'


def checkpoint_request(opener, request, phase):
    """Name the operation, never a signed URL or token, in failure evidence."""
    global HTTP_PHASE
    HTTP_PHASE = phase
    return opener(request, timeout=60)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,request,fp,code,message,headers,new_url):
        return None


def verify_garment_cache_archive(path,artifact,source_id,commit):
    """Accept only the declared full-shot native cloth cache, without pixels."""
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert artifact.get('digest')=='sha256:'+digest,'Garment artifact digest mismatch'
    expected={'manifest.json'}|{shot+'/'+shot+'_'+kind+'.blend'
        for shot in ('rise','cup') for kind in ('native_prebake','cached_absolute')}
    with zipfile.ZipFile(path) as archive:
        names=set(archive.namelist())
        assert names==expected and len(archive.infolist())==len(expected),'Unexpected garment cache members'
        for info in archive.infolist():
            assert ((info.external_attr>>16)&0o170000)!=0o120000,'Garment cache symlink prohibited'
        manifest=json.loads(archive.read('manifest.json'))
        assert manifest['source_sha256']==source_id and manifest['commit']==commit,'Garment cache source mismatch'
        assert manifest['blender_version']=='4.3.2' and manifest['external_reference_images']==0
        assert set(manifest['shots'])=={'rise','cup'}
        files=manifest['files'];assert {f['path'] for f in files}==expected-{'manifest.json'} and len(files)==4
        for item in files:
            data=archive.read(item['path'])
            assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
        for shot,scope in [('rise',[8058,8117]),('cup',[7954,7994])]:
            row=manifest['shots'][shot];assert row['range']==scope
            assert row['path']==shot+'/'+shot+'_cached_absolute.blend'
            assert row['sha256']==next(f['sha256'] for f in files if f['path']==row['path'])
    return {'file':path.name,'sha256':digest,'bytes':path.stat().st_size,
        'artifact_id':artifact['id'],'kind':'FULL_SHOT_EMBEDDED_GARMENT_CACHE',
        'frames':[],'shot_frames':[],'source_sha256':source_id,'commit':commit,
        'cache_picture_ranges':{'rise':[8058,8117],'cup':[7954,7994]},'visual_status':'NOT_FINAL'}


def verify_archive(path,artifact,source_id,commit,native_sources=None):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert artifact.get('digest')=='sha256:'+digest,'Artifact digest mismatch'
    permitted_sources=set(native_sources.values()) if native_sources is not None else {source_id}
    with zipfile.ZipFile(path) as archive:
        names=set(archive.namelist()); native={}; frames=[]
        for info in archive.infolist():
            name=info.filename;parts=PurePosixPath(name).parts
            assert not name.startswith('/') and '..' not in parts,'Unsafe archive path'
            assert ((info.external_attr>>16)&0o170000)!=0o120000,'Symlink prohibited'
            allowed=(re.fullmatch(r'render_frames/(?:[0-9a-f]{64}(?:\.png|\.frame\.json)|batch_receipt\.json)',name)
                     or re.fullmatch(r'outputs/(?:volume|native-insert)-[0-9a-f]{16}/(?:F\d{6}\.json|[A-Za-z0-9_-]+\.blend)',name))
            assert allowed,'Unexpected non-native artifact member: '+name
            if re.fullmatch(r'outputs/(?:volume|native-insert)-[0-9a-f]{16}/F\d{6}\.json',name):
                receipt=json.loads(archive.read(name))
                assert receipt['source_sha256'] in permitted_sources and receipt['commit']==commit
                assert parts[1].endswith(receipt['source_sha256'][:16]),'Native directory/source mismatch'
                assert receipt['external_reference_images']==0
                native[(receipt['source_sha256'],receipt['frame'])]=receipt
            if name.endswith('.frame.json'):frames.append(json.loads(archive.read(name)))
        assert frames and native,'No verified native frames'
        pngs=set()
        for frame in frames:
            name='render_frames/'+frame['key']+'.png';pngs.add(name)
            data=archive.read(name);actual=hashlib.sha256(data).hexdigest()
            assert len(data)==frame['bytes'] and actual==frame['sha256']
            expected_source=native_sources[frame['shot']] if native_sources is not None else source_id
            assert native[(expected_source,frame['frame'])]['png_sha256']==actual
        assert pngs=={n for n in names if n.endswith('.png')},'Unreceipted image'
        assert any(n.endswith('.blend') for n in names),'Editable scene absent'
    return {'file':path.name,'sha256':digest,'bytes':path.stat().st_size,
            'artifact_id':artifact['id'],'frames':sorted({frame for _,frame in native}),
            'shot_frames':sorted([[f['shot'],f['frame']] for f in frames]),
            'source_sha256':source_id,'native_source_ids':sorted({sid for sid,_ in native}),
            'commit':commit,'visual_status':'NOT_FINAL'}


def main():
    if os.environ.get('GITHUB_ACTIONS')!='true':
        raise RuntimeError('Archive writes run only in the authorized GitHub workflow')
    repo=os.environ['GITHUB_REPOSITORY'];run=os.environ['GITHUB_RUN_ID']
    attempt=os.environ['GITHUB_RUN_ATTEMPT'];commit=os.environ['GITHUB_SHA']
    assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo)
    execution={'run_id':run,'attempt':attempt,'commit':commit}
    token=os.environ['GH_TOKEN'];prefix='https://api.github.com/repos/'+repo
    headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json',
             'X-GitHub-Api-Version':'2022-11-28','User-Agent':'gravity-native-checkpoint'}
    def api(path,data=None):
        body=None if data is None else json.dumps(data).encode()
        h=dict(headers)
        if body is not None:h['Content-Type']='application/json'
        verb='POST' if data is not None else 'GET'
        with checkpoint_request(urllib.request.urlopen,urllib.request.Request(prefix+path,data=body,headers=h),verb+' '+path.split('?',1)[0]) as r:
            return json.load(r)
    recovery_path=os.environ.get('GRAVITY_ARCHIVE_RECOVERY_CONFIG')
    if recovery_path:
        recovery=json.loads(Path(recovery_path).read_text())
        assert set(recovery)=={'run_id','attempt','project_path','request_path'},'Unexpected recovery input'
        run=str(recovery['run_id']);attempt=str(recovery['attempt'])
        assert run.isdigit() and attempt.isdigit()
        metadata=api('/actions/runs/'+run)
        assert metadata['repository']['full_name']==repo
        assert metadata['head_branch']=='gravity-full-native-20261213'
        assert metadata['status']=='completed' and int(attempt)<=int(metadata['run_attempt'])
        commit=metadata['head_sha'];assert re.fullmatch(r'[0-9a-f]{40}',commit)
        def committed_json(path):
            assert re.fullmatch(r'gravity/[A-Za-z0-9_-]+\.json',path),'Unsafe recovery input path'
            blob=api('/contents/'+path+'?ref='+commit)
            assert blob['type']=='file' and blob['encoding']=='base64'
            return json.loads(base64.b64decode(blob['content'],validate=False))
        project=committed_json(recovery['project_path'])
        request=committed_json(recovery['request_path'])
    else:
        request=json.loads(Path('render-request.json').read_text())
        project=json.loads(Path('render-project.json').read_text())
    if request.get('archive_native_checkpoint') is not True:
        print(json.dumps({'checkpoint_archive':'SKIPPED_NOT_REQUESTED'}));return
    source_id=request['native_source_sha256']
    native_sources=request.get('native_sources')
    if native_sources is not None:
        assert isinstance(native_sources,dict) and set(native_sources)=={s['id'] for s in project['shots']},'Exact per-shot native source bindings required'
        assert all(isinstance(v,str) and re.fullmatch(r'[0-9a-f]{64}',v) for v in native_sources.values()),'Invalid native source binding'
        assert not request.get('prepare_garment_cache'),'Mixed-source garment cache is not supported'
    assert run.isdigit() and attempt.isdigit() and re.fullmatch(r'[0-9a-f]{64}',source_id)
    metadata=api('/actions/runs/'+run+'/artifacts?per_page=100')
    assert metadata['total_count']<=100,'Archive paging required'
    artifacts=[x for x in metadata['artifacts'] if re.fullmatch('gravity-frames-'+run+r'-b\d+-'+attempt,x['name'])]
    assert artifacts and all(not x['expired'] for x in artifacts),'Current native artifacts absent'
    cache_name='gravity-garment-cache-'+run+'-'+attempt
    if request.get('prepare_garment_cache') is True:
        caches=[x for x in metadata['artifacts'] if x['name']==cache_name]
        assert len(caches)==1 and not caches[0]['expired'],'Required full-shot garment cache absent'
        artifacts+=caches
    tag='gravity-v1-checkpoint-'+run+'-'+attempt
    with tempfile.TemporaryDirectory(prefix='gravity-native-archive-') as temporary:
        folder=Path(temporary);verified=[];files=[]
        for artifact in artifacts:
            endpoint=prefix+'/actions/artifacts/'+str(artifact['id'])+'/zip'
            try:
                checkpoint_request(urllib.request.build_opener(NoRedirect).open,urllib.request.Request(endpoint,headers=headers),'GET artifact redirect '+str(artifact['id']))
                raise RuntimeError('Expected a temporary artifact download redirect')
            except urllib.error.HTTPError as error:
                if error.code!=302:raise
                location=error.headers['Location']
            assert urllib.parse.urlsplit(location).scheme=='https'
            path=folder/(artifact['name']+'.zip')
            # Download signed storage URL without forwarding the GitHub token.
            with checkpoint_request(urllib.request.urlopen,location,'GET signed native artifact '+str(artifact['id'])) as response,path.open('wb') as out:
                while block:=response.read(1024*1024):out.write(block)
            if artifact['name']==cache_name:
                verified.append(verify_garment_cache_archive(path,artifact,source_id,commit))
            else:
                verified.append(verify_archive(path,artifact,source_id,commit,native_sources))
            files.append(path)
        required={(s['id'],f) for s in project['shots'] for f in range(s['frames'][0],s['frames'][1]+1)}
        archived={(shot,frame) for row in verified for shot,frame in row['shot_frames']}
        manifest=folder/'NATIVE_CHECKPOINT.json'
        manifest.write_text(json.dumps({'status':'DRAFT_RESEARCH_CHECKPOINT_NOT_FINAL',
            'run_id':run,'commit':commit,'source_sha256':source_id,
            'archive_execution':execution,
            'native_sources':native_sources,'archives':verified,
            'archive_scope':'current_run_and_attempt_new_native_artifacts_only',
            'requested_frame_receipts':len(required),'archived_frame_receipts':len(archived),
            'complete_requested_frame_coverage':archived==required,
            'reused_source_run_ids':request.get('reuse_run_ids',[]),
            'reference_media_included':False,'final_approved_frames':0},indent=2)+'\n')
        files.append(manifest)
        existing=[x for x in api('/releases?per_page=100') if x['tag_name']==tag]
        if existing:
            release=existing[0]
            assert release['draft'] and release['target_commitish']==commit,'Refusing to alter a different or published release'
        else:
            release=api('/releases',{'tag_name':tag,'target_commitish':commit,
                'name':'Gravity V1 native checkpoint — NOT FINAL',
                'body':'Verified native Blender scenes, PNGs and receipts from run '+run+'.\n\nThis is a preservation checkpoint, not a visual or motion PASS. No reference images, comparison boards or source audio are included. Source commit: '+commit+'.',
                'draft':True,'prerelease':True,'make_latest':'false'})
        upload=release['upload_url'].split('{',1)[0]
        assert urllib.parse.urlsplit(upload).hostname=='uploads.github.com'
        known={x['name']:x for x in api('/releases/'+str(release['id'])+'/assets?per_page=100')}
        assets=[]
        for path in files:
            data=path.read_bytes();digest='sha256:'+hashlib.sha256(data).hexdigest()
            if path.name in known:asset=known[path.name]
            else:
                h=dict(headers);h['Content-Type']='application/zip' if path.suffix=='.zip' else 'application/json'
                url=upload+'?'+urllib.parse.urlencode({'name':path.name})
                with checkpoint_request(urllib.request.urlopen,urllib.request.Request(url,data=data,headers=h),'POST native release asset '+path.name) as response:asset=json.load(response)
            assert asset['size']==len(data) and asset.get('digest')==digest,'Release asset digest mismatch'
            assets.append({'id':asset['id'],'name':asset['name'],'sha256':digest.split(':',1)[1]})
        result={'status':'DRAFT_NATIVE_CHECKPOINT_VERIFIED','release_id':release['id'],
                'url':release['html_url'],'tag':tag,'run_id':run,'commit':commit,'assets':assets}
        Path('checkpoint-archive.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result))


if __name__=='__main__':
    try:main()
    except urllib.error.HTTPError as error:
        detail=''
        if HTTP_PHASE.startswith(('GET /','POST /','POST native release')):
            try:detail=str(json.loads(error.read()).get('message',''))[:300]
            except (ValueError,UnicodeDecodeError):pass
        raise SystemExit(json.dumps({'checkpoint_archive':'HTTP_FAILURE','status':error.code,
            'operation':HTTP_PHASE,'message':detail})) from None
