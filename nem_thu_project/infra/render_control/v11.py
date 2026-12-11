#!/usr/bin/env python3
"""V11: local GitHub CLI coordinator. V10 vendor files are unchanged."""
import argparse, contextlib, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile
from fractions import Fraction
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'vendor/tools/render-control'))
import status as v10_status
import artifact_manager as v10_artifacts
import recovery_plan as v10_recovery

class Blocked(RuntimeError): pass

def require(ok, message):
    if not ok: raise Blocked(message)

def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def digest(obj): return hashlib.sha256(canonical(obj)).hexdigest()
def sha(path): return v10_artifacts.sha256(Path(path))
def load(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def save(path, obj):
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp=Path(f.name); f.write(canonical(obj)+b'\n'); f.flush(); os.fsync(f.fileno())
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)

def run(args, *, cwd=None, data=None, timeout=60, allow_fail=False):
    # No shell, no token in argv, and no raw stderr returned to AI.
    try:
        p=subprocess.run([str(a) for a in args],cwd=cwd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False,env={**os.environ,'GIT_LITERAL_PATHSPECS':'1','GH_PROMPT_DISABLED':'1','GH_NO_UPDATE_NOTIFIER':'1','GIT_TERMINAL_PROMPT':'0'})
    except (OSError, subprocess.TimeoutExpired) as e: raise Blocked(f'{args[0]} unavailable or timed out: {type(e).__name__}') from e
    if p.returncode and not allow_fail: raise Blocked(f'{args[0]} {args[1] if len(args)>1 else ""} exited {p.returncode}; inspect locally, no blind retry')
    return p

def gh(path, method='GET', obj=None):
    args=['gh','api','--hostname','github.com','--method',method,path.lstrip('/')]
    if obj is not None: args+=['--input','-']
    p=run(args,data=canonical(obj) if obj is not None else None,timeout=45)
    return json.loads(p.stdout) if p.stdout.strip() else None

def git(root,*args,allow_fail=False,timeout=60): return run(['git','-C',root,*args],allow_fail=allow_fail,timeout=timeout)
def text(p): return p.stdout.decode('utf-8','replace').strip()
def repo_name(x):
    require(isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x) and all(v not in ('.','..') for v in x.split('/')), 'Invalid repository')
    return x

def branch_name(x):
    require(isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./-]{0,99}',x) and '..' not in x and '//' not in x and all(not p.startswith('.') and not p.endswith('.lock') for p in x.split('/')) and not x.endswith(('/','.')) and x not in ('main','master','HEAD'), 'Require a valid task-specific branch')
    return x

def hex64(x): return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def hex40(x): return isinstance(x,str) and re.fullmatch('[0-9a-f]{40}',x) is not None
def integer(x,lo,hi): return type(x) is int and lo<=x<=hi

def path_safe(path):
    require(isinstance(path,str) and re.fullmatch(r'[A-Za-z0-9_. /-]+',path), 'Unsafe file path')
    p=PurePosixPath(path)
    require(not p.is_absolute() and p.as_posix()==path and all(v not in ('.','..') and not v.endswith(('.', ' ')) and v.lower() not in ('.git','.env','.git-credentials','credentials','secrets','id_rsa','id_ed25519','con','prn','aux','nul') and not re.fullmatch(r'(com|lpt)[1-9](\..*)?',v.lower()) for v in p.parts), f'Unsafe file: {path}')
    require(not any(v.lower().startswith('.env.') for v in p.parts) and p.suffix.lower() not in ('.pem','.key','.pfx','.p12','.kdbx'), f'Credential-like path refused: {path}')
    return p

def safe_local(root,path):
    p=path_safe(path); base=Path(root).resolve(); dest=base.joinpath(*p.parts)
    require(dest.is_file() and dest.resolve().is_relative_to(base) and all(not x.is_symlink() for x in [dest,*list(dest.parents)[:len(p.parts)-1]]),f'Missing or unsafe local file: {path}')
    return dest

def preflight_source():
    require(run([sys.executable,ROOT/'VERIFY_SOURCE.py'],timeout=30).returncode==0,'V10 source lock failed')
    lock=ROOT/'V11_LOCK.json'
    if lock.is_file():
        for path,expected in load(lock)['files'].items():
            require(sha(safe_local(ROOT,path))==expected,'V11 package file changed: '+path)

def request(raw):
    require(isinstance(raw,dict),'Request must be JSON object')
    keys={'task','repo','branch','head_sha','workflow','mode','render_key','fps','width','height','shards','max_parallel','job_timeout_minutes','max_artifact_bytes','watch_minutes'}
    require(set(raw)==keys,'Request keys differ from example schema')
    r=dict(raw); repo_name(r['repo']); branch_name(r['branch'])
    require(hex40(r['head_sha']) and r['head_sha']!='0'*40 and hex64(r['render_key']) and r['render_key']!='0'*64,'Expected locked commit and render identity SHA256')
    require(isinstance(r['task'],str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',r['task']),'Invalid task')
    require(isinstance(r['workflow'],str) and re.fullmatch(r'[A-Za-z0-9_.-]+\.ya?ml',r['workflow']),'Workflow filename required')
    require(r['mode'] in ('preview','production'),'Invalid mode')
    require(integer(r['fps'],1,120) and integer(r['width'],16,8192) and integer(r['height'],16,8192) and r['width']%2==r['height']%2==0,'Invalid integer FPS/even resolution')
    require(isinstance(r['shards'],list) and 1<=len(r['shards'])<=256,'Invalid shard count')
    seen=set(); jobs=set(); prev=None
    for s in r['shards']:
        require(isinstance(s,dict) and set(s)=={'id','start','end','job_name'},'Invalid shard fields')
        require(isinstance(s['id'],str) and re.fullmatch('[A-Za-z0-9_-]{1,32}',s['id']) and s['id'] not in seen,'Invalid/duplicate shard id')
        require(isinstance(s['job_name'],str) and re.fullmatch('[A-Za-z0-9 _.-]{1,80}',s['job_name']) and s['job_name'] not in jobs,'Invalid/duplicate job name')
        require(integer(s['start'],1,10_000_000) and integer(s['end'],s['start'],10_000_000),'Invalid frame range')
        require(prev is None or (s['start']==prev+1 if r['mode']=='production' else s['start']>prev),'Gap, overlap or unordered shards')
        seen.add(s['id']); jobs.add(s['job_name']); prev=s['end']
    require(integer(r['max_parallel'],1,len(r['shards'])) and integer(r['job_timeout_minutes'],1,360),'Invalid runner limits')
    require(integer(r['max_artifact_bytes'],1024,2_000_000_000) and integer(r['watch_minutes'],1,1440),'Invalid bounded download/watch limits')
    require(len(canonical(r['shards']))<=45000,'Shard dispatch payload too large')
    return r

def request_id(r): return digest(r)[:32]
def frames(r): return sum(s['end']-s['start']+1 for s in r['shards'])
def inputs(r):
    return {k:str(v) for k,v in dict(request_id=request_id(r),render_key=r['render_key'],mode=r['mode'],shards=canonical(r['shards']).decode(),fps=r['fps'],width=r['width'],height=r['height'],max_parallel=r['max_parallel'],job_timeout_minutes=r['job_timeout_minutes'],expected_head=r['head_sha']).items()}

@contextlib.contextmanager
def locked(directory):
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    with (directory/'writer.lock').open('a+b') as f:
        f.seek(0,2)
        if f.tell()==0: f.write(b'0'); f.flush()
        f.seek(0)
        if os.name=='nt':
            import msvcrt
            try: msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as e: raise Blocked('Another V11 writer is active') from e
        else:
            import fcntl
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError as e: raise Blocked('Another V11 writer is active') from e
        yield
        # Closing the handle releases OS lock even after process interruption.

class State:
    def __init__(self, directory, req=None):
        self.root=Path(directory).resolve(); self.path=self.root/'STATE.json'; self.checked={}
        if self.path.exists():
            self.data=load(self.path); self.r=request(self.data['request'])
            require(self.data['request_id']==request_id(self.r),'State request hash mismatch')
            if req is not None: require(request(req)==self.r,'State already belongs to a different request')
        else:
            require(req is not None,'Initialize with a request first'); self.r=request(req)
            self.data={'request':self.r,'request_id':request_id(self.r),'phase':'READY','created_at':utc(),'run_id':None,'clips':{},'retry_intents':{},'issues':{},'ignored_ids':[]}
            self.write()
    def write(self): self.data['updated_at']=utc(); save(self.path,self.data)
    def rid(self): return self.data['request_id']
    def valid_clip(self,rec):
        p=Path(rec['file'])
        try:
            stat=p.stat(); key=(stat.st_size,stat.st_mtime_ns,stat.st_ino,rec['sha256'])
            if self.checked.get(str(p))==key: return True
            if sha(p)!=rec['sha256']: return False
            self.checked[str(p)]=key; return True
        except OSError: return False
    def summary(self):
        verified=sum(s['end']-s['start']+1 for s in self.r['shards'] if s['id'] in self.data['clips'])
        return dict(request_id=self.rid(),phase=self.data['phase'],run_id=self.data['run_id'],verified_frames=verified,total_frames=frames(self.r),verified_shards=len(self.data['clips']),total_shards=len(self.r['shards']),runner_minutes_initial_ceiling=len(self.r['shards'])*self.r['job_timeout_minutes'],issues=list(self.data['issues'].values())[-8:],output=self.data.get('output'),visual_approval='NOT_USER_APPROVED')

def doctor(repo=None):
    result={'v10_core':'PASS','python':sys.version.split()[0],'tools':{n:bool(shutil.which(n)) for n in ('gh','git','ffprobe','ffmpeg')}}
    if result['tools']['gh']:
        try:
            result['github_login']=gh('user')['login']
            if repo: result['repository_permissions']=gh('repos/'+repo_name(repo)).get('permissions',{})
        except Blocked: result['github_login']='BLOCKED'
    result['ready']=all(result['tools'].values()) and result.get('github_login') not in (None,'BLOCKED')
    return result

def verify_media(path, count, fps, width, height):
    p=Path(path); require(p.is_file() and p.stat().st_size>0,'Video missing')
    probe=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',p],timeout=180).stdout)
    streams=probe.get('streams',[]); require(len(streams)==1 and streams[0]['codec_type']=='video','Expected exactly one video stream; audio added separately')
    v=streams[0]; require(v.get('codec_name')=='h264' and v.get('pix_fmt')=='yuv420p','Expected H.264 yuv420p clip')
    require(v.get('width')==width and v.get('height')==height,'Resolution mismatch')
    require(Fraction(v.get('avg_frame_rate','0/1'))==fps and Fraction(v.get('r_frame_rate','0/1'))==fps,'FPS mismatch')
    require(str(v.get('nb_read_frames'))==str(count),'Decoded frame count mismatch')
    dur=float(v.get('duration',probe['format'].get('duration','0')))
    require(abs(dur-count/fps)<=max(.05,1/fps),'Video duration mismatch')
    run(['ffmpeg','-nostdin','-v','error','-xerror','-i',p,'-map','0:v:0','-f','null','-'],timeout=300)
    return {'sha256':sha(p),'frames':count,'fps':fps,'width':width,'height':height,'duration':dur,'codec':v['codec_name'],'pix_fmt':v['pix_fmt']}

def receipt_identity(r, shard, run_id, attempt):
    return {'request_id':request_id(r),'render_key':r['render_key'],'head_sha':r['head_sha'],'run_id':run_id,'attempt':attempt,'shard_id':shard['id'],'start':shard['start'],'end':shard['end'],'fps':r['fps'],'width':r['width'],'height':r['height']}

def read_zip_clip(archive, dest, limit):
    # Never extract arbitrary paths; reject extras, duplicates, huge decompressed inputs.
    with zipfile.ZipFile(archive) as z:
        require(sorted(z.namelist())==['clip.mp4','receipt.json'],'Artifact must contain clip.mp4 and receipt.json only')
        require(z.getinfo('receipt.json').file_size<=16384 and 0<z.getinfo('clip.mp4').file_size<=limit,'Artifact unpacked size exceeds limit')
        rec=json.loads(z.read('receipt.json'))
        with z.open('clip.mp4') as src,Path(dest).open('wb') as out: shutil.copyfileobj(src,out)
    return rec

def accept_clip(st, snapshot, art, shard, attempt, archive):
    r=st.r; out=st.root/'clips'; out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as t:
        clip=Path(t)/'clip.mp4'; rec=read_zip_clip(archive,clip,r['max_artifact_bytes'])
        ident=receipt_identity(r,shard,snapshot['run_id'],attempt)
        require(all(rec.get(k)==v for k,v in ident.items()),'Artifact render identity mismatch')
        require(rec.get('sha256')==sha(clip),'Clip hash mismatch')
        expected=shard['end']-shard['start']+1
        media=verify_media(clip,expected,r['fps'],r['width'],r['height'])
        current=st.data['clips'].get(shard['id']); final=out/(shard['id']+'.mp4')
        if current:
            require(current['sha256']==media['sha256'],'Conflicting valid attempts for same shard; manual review')
        os.replace(clip,final)
        st.data['clips'][shard['id']]={**ident,**media,'artifact_id':art['id'],'artifact_digest':art['digest'],'file':str(final)}
        st.write()

def live_snapshot(st):
    s=v10_status.snapshot(st.r['repo'],st.data['run_id'],get=gh)
    require(s['head_sha']==st.r['head_sha'],'Run commit differs from request')
    return s

def find_run(st):
    r=st.r; prefix=f'repos/{r["repo"]}/actions/workflows/{quote(r["workflow"],safe="")}/runs'
    qs='?'+urlencode({'branch':r['branch'],'event':'workflow_dispatch','head_sha':r['head_sha']})
    runs=v10_status.collect(gh,prefix,'workflow_runs',qs)
    matches=[x for x in runs if x.get('display_title')=='rc11-'+st.rid() and x.get('head_sha')==r['head_sha'] and x.get('head_branch')==r['branch']]
    require(len(matches)<=1,'Duplicate matching runs; manual reconciliation required')
    if matches:
        require(integer(matches[0]['id'],1,10**18),'Invalid GitHub run ID')
        st.data.update(run_id=matches[0]['id'],phase='ATTACHED'); st.write()
    return st.data['run_id']

def gate_check(r, path):
    require(path is not None,'Production requires an inspected visual gate'); g=load(path)
    require(g.get('reviewed') is True and g.get('render_key')==r['render_key'] and g.get('head_sha')==r['head_sha'] and g.get('repo')==r['repo'] and g.get('settings')==[r['fps'],r['width'],r['height']], 'Visual gate missing or does not match current render')
    evidence=g.get('evidence',[])
    require(isinstance(evidence,list) and evidence and all(Path(x['file']).is_file() and sha(x['file'])==x['sha256'] for x in evidence),'Visual evidence missing or changed')
    return g

def dispatch(st, gate=None):
    if st.data['run_id']: return st.summary()
    if st.data['phase']!='READY':
        find_run(st); return st.summary()
    r=st.r
    if r['mode']=='production': gate_check(r,gate)
    meta=gh('repos/'+r['repo']); require(not meta.get('archived') and meta.get('permissions',{}).get('push') and r['branch']!=meta.get('default_branch'),'Repository not writable or branch is default')
    ref=gh('repos/'+r['repo']+'/git/ref/heads/'+quote(r['branch'],safe='/'))
    require(ref['object']['sha']==r['head_sha'],'Remote branch changed; create a newly locked request')
    w=gh('repos/'+r['repo']+'/actions/workflows/'+quote(r['workflow'],safe=''))
    require(w.get('state')=='active','Workflow is not active/registered')
    # Find previous matching run before committing a dispatch intent.
    if find_run(st): return st.summary()
    st.data.update(phase='DISPATCH_INTENT',dispatch_at=utc()); st.write()
    try:
        gh('repos/'+r['repo']+'/actions/workflows/'+quote(r['workflow'],safe='')+'/dispatches','POST',{'ref':r['branch'],'inputs':inputs(r)})
    except Blocked:
        st.data['phase']='DISPATCH_UNCERTAIN'; st.write(); raise
    st.data['phase']='DISPATCH_SENT'; st.write()
    find_run(st); return st.summary()

def poll(st):
    if not st.data['run_id']:
        require(st.data['phase']!='READY','Dispatch not requested')
        if not find_run(st): return st.summary()
    s=live_snapshot(st); save(st.root/'snapshot.json',s)
    r=st.r; by_id={x['id']:x for x in r['shards']}; seen=set(st.data['ignored_ids'])
    for a in s['artifacts']:
        m=re.fullmatch('rc11-'+st.rid()+r'-([A-Za-z0-9_-]+)-a([1-9][0-9]*)',a['name'])
        if not m or m.group(1) not in by_id: continue
        sid=m.group(1); attempt=int(m.group(2)); aid=a['id']; key=str(aid)
        if aid in seen: continue
        prior=st.data['clips'].get(sid)
        if prior and prior['artifact_id']==aid:
            if st.valid_clip(prior): continue
            del st.data['clips'][sid]
        try:
            require(attempt<=s['run_attempt'],'Future artifact attempt')
            require(a.get('digest') and integer(a.get('bytes'),1,r['max_artifact_bytes']),'Artifact lacks digest or exceeds byte budget')
            root=st.root/'artifact-cache'
            stored=v10_artifacts.inspect(root,s,a)
            if stored['action']!='REUSE': stored=v10_artifacts.download(root,s,a)
            require(stored.get('remote_digest_verified'),'API digest not verified')
            accept_clip(st,s,a,by_id[sid],attempt,stored['archive'])
            st.data['issues'].pop(key,None); seen.add(aid)
        except (Blocked,ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:
            # Network/download failures can be retried on later bounded polls. A known conflict blocks assembly.
            st.data['issues'][key]={'artifact_id':aid,'shard':sid,'error':str(e)[:240] if isinstance(e,Blocked) else type(e).__name__}
            if isinstance(e,Blocked) and 'Conflicting' in str(e): st.data['conflict']=True
        st.data['ignored_ids']=sorted(seen); st.write()
    # Revalidate recorded clips at each fresh process via hashes before declaring completeness.
    for sid,rec in list(st.data['clips'].items()):
        if not st.valid_clip(rec):
            st.data['clips'].pop(sid); st.data['ignored_ids']=[x for x in st.data['ignored_ids'] if x!=rec['artifact_id']]
            st.data['issues']['local-'+sid]={'shard':sid,'error':'Local clip missing or modified; re-collect'}
    rp=v10_recovery.plan(s); save(st.root/'recovery.json',rp)
    complete=len(st.data['clips'])==len(r['shards']) and not st.data.get('conflict')
    if s['run_status']=='completed' and str(s['run_attempt']) in st.data['retry_intents']:
        intent=st.data['retry_intents'][str(s['run_attempt'])]
        elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(intent['at'])).total_seconds()
        st.data['phase']='RETRY_PENDING' if elapsed<180 else 'NEEDS_REVIEW'
    elif s['run_status']=='completed':
        st.data['phase']='MEDIA_READY' if complete and s['run_conclusion']=='success' else ('MEDIA_READY_RUN_ATTENTION' if complete else 'NEEDS_REVIEW')
    else: st.data['phase']='RENDERING'
    st.data['run_status']=s['run_status']; st.data['run_conclusion']=s['run_conclusion']; st.write()
    return st.summary()

def targeted_retry(st,evidence,job_id=None):
    require(st.data['run_id'] is not None,'No attached run')
    poll(st)
    s=live_snapshot(st); plan=v10_recovery.plan(s,load(evidence)); save(st.root/'recovery.json',plan)
    missing={x['job_name'] for x in st.r['shards'] if x['id'] not in st.data['clips']}
    candidates=[x for x in plan['jobs'] if x['action']=='RETRY_CANDIDATE' and x['name'] in missing and (job_id is None or x['job_id']==job_id)]
    require(len(candidates)==1,'Require exactly one evidence-verified failed job with missing output; no bulk rerun')
    key=str(s['run_attempt']); require(key not in st.data['retry_intents'],'Retry already attempted or uncertain for this run attempt')
    jid=candidates[0]['job_id']; st.data['retry_intents'][key]={'job_id':jid,'at':utc(),'status':'INTENT'}; st.write()
    run(['gh','run','rerun',st.data['run_id'],'--job',jid,'--repo',st.r['repo']],timeout=60)
    st.data['retry_intents'][key]['status']='SENT'; st.data['phase']='RETRY_SENT'; st.write(); return st.summary()

def assemble(st):
    require(st.r['mode']=='production','Preview shards are not a continuous final video')
    require(len(st.data['clips'])==len(st.r['shards']) and not st.data.get('conflict'),'Missing/conflicting verified shards')
    r=st.r; dest=st.root/'output.mp4'
    for shard in r['shards']:
        rec=st.data['clips'][shard['id']]; require(sha(rec['file'])==rec['sha256'],'Local clip hash changed')
    assembly_key=digest([st.data['clips'][s['id']]['sha256'] for s in r['shards']])
    prev=st.data.get('output') or {}
    if prev.get('assembly_key')==assembly_key and dest.is_file() and sha(dest)==prev.get('sha256'):
        st.data['phase']='ASSEMBLED' if st.data.get('run_conclusion')=='success' else 'ASSEMBLED_RUN_ATTENTION'; st.write(); return st.summary()
    with tempfile.TemporaryDirectory(dir=st.root) as t:
        p=Path(t); names=[]
        for i,s in enumerate(r['shards']):
            rec=st.data['clips'][s['id']]; src=Path(rec['file'])
            name=f'{i:04d}.mp4'; names.append(name)
            try: os.link(src,p/name)
            except OSError: shutil.copyfile(src,p/name)
        (p/'list.txt').write_text(''.join(f"file '{n}'\n" for n in names),encoding='ascii')
        temp=p/'assembled.mp4'; run(['ffmpeg','-nostdin','-v','error','-xerror','-f','concat','-safe','1','-i','list.txt','-map','0:v:0','-c','copy',temp],cwd=p,timeout=300)
        result=verify_media(temp,frames(r),r['fps'],r['width'],r['height']); os.replace(temp,dest)
    st.data['output']={**result,'file':str(dest),'audio':'NOT_MIXED','status':'TECHNICAL_PASS','assembly_key':assembly_key}
    st.data['phase']='ASSEMBLED' if st.data.get('run_conclusion')=='success' else 'ASSEMBLED_RUN_ATTENTION'; st.write(); return st.summary()

def asset_plan(root, manifest):
    items=load(manifest); require(isinstance(items,list) and items,'Asset manifest must be explicit nonempty list')
    rows=[]; names=set()
    for item in items:
        require(set(item)=={'path','sha256','public_ok'} and type(item['public_ok']) is bool and hex64(item['sha256']),'Invalid manifest entry')
        name=item['path']; p=safe_local(root,name); require(name.casefold() not in names,'Duplicate path'); names.add(name.casefold())
        h=sha(p); require(h==item['sha256'],f'Input changed since manifest: {name}')
        old=git(root,'rev-parse','--verify','HEAD:'+name,allow_fail=True)
        blob=text(git(root,'hash-object','--no-filters','--',name))
        same=old.returncode==0 and text(old)==blob
        rows.append({**item,'bytes':p.stat().st_size,'git_blob':blob,'action':'REUSE' if same else 'STAGE'})
    return rows

def prepare_branch(root,branch,base_sha):
    branch_name(branch); require(hex40(base_sha),'Explicit base SHA required')
    require(not git(root,'status','--porcelain').stdout,'Working tree must be clean; do not switch dirty projects')
    require(text(git(root,'rev-parse',base_sha+'^{commit}'))==base_sha,'Base commit not found')
    existing=git(root,'rev-parse','--verify','refs/heads/'+branch,allow_fail=True)
    if existing.returncode==0:
        require(text(existing)==base_sha,'Existing branch points to another commit')
        git(root,'switch',branch)
    else: git(root,'switch','-c',branch,base_sha)
    return {'branch':branch,'head_sha':base_sha,'pushed':False}

def sync_assets(root,manifest,repo,branch,base_sha=None):
    repo_name(repo); branch_name(branch); root=Path(root).resolve(); rows=asset_plan(root,manifest)
    meta=gh('repos/'+repo); require(meta.get('permissions',{}).get('push') and not meta.get('archived') and branch!=meta.get('default_branch'),'Not allowed to push target')
    require(meta.get('private') is True or all(x['public_ok'] for x in rows),'Public distribution not confirmed for all listed inputs')
    origin=text(git(root,'remote','get-url','origin')); require(origin.lower().removesuffix('.git') in ('https://github.com/'+repo.lower(),'git@github.com:'+repo.lower(),'ssh://git@github.com/'+repo.lower()),'Origin mismatch')
    push_urls=text(git(root,'remote','get-url','--push','--all','origin')).splitlines()
    require(len(push_urls)==1 and push_urls[0].lower().removesuffix('.git') in ('https://github.com/'+repo.lower(),'git@github.com:'+repo.lower(),'ssh://git@github.com/'+repo.lower()),'Push URL mismatch')
    require(text(git(root,'branch','--show-current'))==branch,'Switch to approved task branch before sync')
    require(not git(root,'diff','--cached','--name-only','-z').stdout,'Unrelated staged files; refusing commit')
    head=text(git(root,'rev-parse','HEAD'))
    remote=text(git(root,'ls-remote','--heads','origin','refs/heads/'+branch,timeout=90))
    if remote: require(remote.split()[0]==head,'Local branch is not exactly at remote head; resolve manually')
    else:
        require(hex40(base_sha) and head==base_sha,'New branch needs explicit approved base commit')
        require(gh('repos/'+repo+'/commits/'+base_sha).get('sha')==base_sha,'Base commit not found remotely')
    changed=[x for x in rows if x['action']=='STAGE']; allowed={x['path'] for x in changed}
    if changed:
        for x in changed: git(root,'add','--',x['path'])
        staged=set(git(root,'diff','--cached','--name-only','-z').stdout.decode().strip('\0').split('\0'))
        require(staged==allowed,'Unexpected staged path; inspect index manually')
        for x in changed:
            require(sha(safe_local(root,x['path']))==x['sha256'] and text(git(root,'rev-parse',':'+x['path']))==x['git_blob'],'Git filters or local changes altered locked bytes; handle explicitly')
        parent=head
        git(root,'commit','-m','V11 sync explicit render inputs',timeout=120)
        head=text(git(root,'rev-parse','HEAD'))
        require(text(git(root,'rev-parse','HEAD^'))==parent,'Unexpected commit parent')
        require(set(git(root,'diff','--name-only','-z',parent,head).stdout.decode().strip('\0').split('\0'))==allowed,'Commit includes unexpected paths')
        for x in rows: require(text(git(root,'rev-parse','HEAD:'+x['path']))==x['git_blob'],'Committed bytes differ from locked input')
    if changed or not remote: git(root,'push','--no-follow-tags','origin','HEAD:refs/heads/'+branch,timeout=600)
    return {'head_sha':head,'staged':len(changed),'reused':len(rows)-len(changed),'repo':repo,'branch':branch}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    d=sub.add_parser('doctor'); d.add_argument('--repo')
    r=sub.add_parser('repo-create'); r.add_argument('repo'); r.add_argument('--visibility',choices=['public','private'],required=True); r.add_argument('--yes',action='store_true',required=True)
    b=sub.add_parser('branch'); b.add_argument('root',type=Path); b.add_argument('--name',required=True); b.add_argument('--base-sha',required=True); b.add_argument('--yes',required=True,action='store_true')
    f=sub.add_parser('fingerprint'); f.add_argument('root',type=Path); f.add_argument('manifest',type=Path); f.add_argument('settings',type=Path)
    for c in ('asset-plan','sync'):
        a=sub.add_parser(c); a.add_argument('root',type=Path); a.add_argument('manifest',type=Path)
        if c=='sync': a.add_argument('--repo',required=True); a.add_argument('--branch',required=True); a.add_argument('--base-sha'); a.add_argument('--yes',required=True,action='store_true')
    for c in ('init','status','dispatch','collect','watch','resume','retry','assemble','gate'):
        a=sub.add_parser(c); a.add_argument('state',type=Path)
        if c=='init': a.add_argument('request',type=Path)
        if c=='dispatch': a.add_argument('--gate',type=Path); a.add_argument('--yes',required=True,action='store_true')
        if c in ('watch','resume'): a.add_argument('--interval',type=int,default=10); a.add_argument('--retry-evidence',type=Path); a.add_argument('--auto-retry',action='store_true')
        if c=='retry': a.add_argument('--evidence',type=Path,required=True); a.add_argument('--job',type=int); a.add_argument('--yes',required=True,action='store_true')
        if c=='gate': a.add_argument('--out',type=Path,required=True); a.add_argument('--reviewed',action='store_true',required=True)
    a=p.parse_args(); preflight_source()
    if a.cmd=='doctor': result=doctor(a.repo)
    elif a.cmd=='repo-create':
        repo_name(a.repo); run(['gh','repo','create',a.repo,'--'+a.visibility],timeout=90); result={'repo':a.repo,'visibility':a.visibility,'created':True}
    elif a.cmd=='branch': result=prepare_branch(a.root,a.name,a.base_sha)
    elif a.cmd=='asset-plan': result=asset_plan(a.root,a.manifest)
    elif a.cmd=='fingerprint':
        rows=asset_plan(a.root,a.manifest); settings=load(a.settings)
        require(isinstance(settings,dict) and settings,'Locked renderer/settings JSON required')
        result={'render_key':digest({'inputs':sorted([{'path':x['path'],'sha256':x['sha256']} for x in rows],key=lambda x:x['path']),'settings':settings})}
    elif a.cmd=='sync': result=sync_assets(a.root,a.manifest,a.repo,a.branch,a.base_sha)
    else:
        with locked(a.state):
            st=State(a.state,load(a.request) if a.cmd=='init' else None)
            if a.cmd in ('init','status'): result=st.summary()
            elif a.cmd=='dispatch': result=dispatch(st,a.gate)
            elif a.cmd=='collect': result=poll(st)
            elif a.cmd=='retry': result=targeted_retry(st,a.evidence,a.job)
            elif a.cmd=='assemble': result=assemble(st)
            elif a.cmd=='gate':
                require(st.r['mode']=='preview' and st.data.get('run_conclusion')=='success' and len(st.data['clips'])==len(st.r['shards']) and not st.data.get('conflict'),'Gate requires every preview shard verified and successful run')
                evidence=[{'file':rec['file'],'sha256':rec['sha256'],'shard':sid} for sid,rec in st.data['clips'].items()]
                require(all(sha(x['file'])==x['sha256'] for x in evidence),'Preview changed')
                result={'reviewed':True,'reviewed_at':utc(),'render_key':st.r['render_key'],'head_sha':st.r['head_sha'],'repo':st.r['repo'],'settings':[st.r['fps'],st.r['width'],st.r['height']],'preview_request':st.rid(),'evidence':evidence}; save(a.out,result)
            else:
                require(5<=a.interval<=120,'Poll interval 5-120 seconds'); require(not a.auto_retry or a.retry_evidence,'Automatic retry requires exact evidence file')
                deadline=time.monotonic()+st.r['watch_minutes']*60; last=None; read_errors=0
                while True:
                    try: result=poll(st); read_errors=0
                    except Blocked:
                        read_errors+=1
                        if read_errors>=3 or time.monotonic()>=deadline: raise
                        time.sleep(min(30,a.interval*read_errors)); continue
                    if not st.data['run_id'] and st.data.get('dispatch_at') and (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(st.data['dispatch_at'])).total_seconds()>180:
                        st.data['phase']='ATTACH_UNCERTAIN'; st.write(); result=st.summary(); break
                    sig=(result['phase'],result['verified_frames'],len(result['issues']))
                    if sig!=last: print(json.dumps(result,ensure_ascii=True),flush=True); last=sig
                    if result['phase'] in ('MEDIA_READY','MEDIA_READY_RUN_ATTENTION'):
                        if st.r['mode']=='production': result=assemble(st)
                        break
                    if result['phase']=='NEEDS_REVIEW':
                        if a.auto_retry:
                            try: result=targeted_retry(st,a.retry_evidence)
                            except Blocked: break
                        else: break
                    if time.monotonic()>=deadline: break
                    time.sleep(a.interval)
    print(json.dumps(result,ensure_ascii=True,indent=2))
    if a.cmd in ('watch','resume') and result['phase'] not in ('MEDIA_READY','ASSEMBLED'): return 3
    if a.cmd=='doctor' and not result['ready']: return 2
    return 0

if __name__=='__main__':
    try: raise SystemExit(main())
    except (Blocked,ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:
        print(json.dumps({'status':'BLOCKED','reason':str(e)[:300] if isinstance(e,Blocked) else type(e).__name__}),file=sys.stderr); raise SystemExit(2)
    except KeyboardInterrupt: print('Interrupted; state retained. Resume explicitly.',file=sys.stderr); raise SystemExit(130)
