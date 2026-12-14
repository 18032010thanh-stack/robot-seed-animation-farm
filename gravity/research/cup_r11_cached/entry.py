"""Reuse the frozen CUP41 native scene within one GitHub runner.

This adapter owns no artwork, poses or construction changes. Its first call
builds the unchanged base in a private, exact dependency copy. Later calls
reopen that saved scene with scripts disabled, verify native replay and
render the requested source frames. Cache payloads never enter outputs.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]

VERSION='GRAVITY_V1_CUP_R11_FROZEN_NATIVE_RUNNER_CACHE_1'
CACHE_SCHEMA='gravity-cup-native-cache/1'
BASE_SOURCE='5bda8a4e99e7adee3c7fafc7ca0dc72e90ec125dc5b9809e0f10da0057e9e126'
BLENDER_VERSION='4.3.2'
START,END=7954,7994
CHECK_FRAMES=(7962,7969,7975,7990,7994)
SCENE_FILE='cup_r11_frozen_7954_7994.blend'
ARTIFACT_FILE='cup_r11_cached_7954_7994_animated.blend'
# Imported by cup_bowl_r10/check_candidate.py even when only its native
# geometry helper is used. Keep the old base identity immutable, but bind
# this previously undeclared data dependency in the complete adapter source.
PREPARATION_DATA={'research/cup_solver_r06/source_targets.json':
    '88963b0f86c85348c8755555e8984b2aebd60937397f2f6456fceeff222405e8'}


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def read_json(path):return json.loads(Path(path).read_text())


def write_json(path,value):
    Path(path).write_text(json.dumps(value,indent=2)+'\n')


def source_identity():
    from research.cup_r11_sequence import entry as base
    base_sid,base_files=base.source_identity()
    if base_sid!=BASE_SOURCE:
        raise RuntimeError('Frozen CUP41 source identity changed')
    closure=GRAVITY/'research/cup_r11_sequence/source_closure.json'
    declared=read_json(closure)
    if declared!={'source_sha256':BASE_SOURCE,'files':base_files}:
        raise RuntimeError('Frozen CUP41 dependency closure differs')
    paths=set(base_files)
    for relative,expected in PREPARATION_DATA.items():
        if sha(GRAVITY/relative)!=expected:
            raise RuntimeError('Frozen CUP preparation data changed: '+relative)
        paths.add(relative)
    paths.add(closure.relative_to(GRAVITY).as_posix())
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest=hashlib.sha256();files={}
    for relative in sorted(paths):
        path=GRAVITY/relative
        digest.update(relative.encode());digest.update(b'\0');digest.update(path.read_bytes())
        files[relative]=sha(path)
    return digest.hexdigest(),files,base_files


def runtime_identity():
    import bpy
    version=bpy.app.version_string
    if version!=BLENDER_VERSION:
        raise RuntimeError('Frozen CUP cache requires Blender '+BLENDER_VERSION)
    build_hash=bpy.app.build_hash
    if isinstance(build_hash,bytes):build_hash=build_hash.decode('ascii')
    return {'version':version,'build_hash':build_hash}


def cache_root(override):
    root=(Path(override) if override else
          Path(os.environ.get('RUNNER_TEMP',tempfile.gettempdir()))/'gravity-cup-r11-native-cache').resolve()
    # The upload contract includes gravity/outputs and render_frames.
    # A cache inside the Gravity project can never be a preparation target.
    if root==GRAVITY or GRAVITY in root.parents:
        raise RuntimeError('CUP cache must be outside the Gravity project and its uploaded outputs')
    root.mkdir(parents=True,exist_ok=True)
    return root


@contextlib.contextmanager
def cache_lock(root):
    # renderctl normally runs commands sequentially. The process lock also
    # prevents two callers on one runner from building the same cache twice.
    with (root/(BASE_SOURCE+'.lock')).open('a+b') as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
        try:yield
        finally:fcntl.flock(lock.fileno(),fcntl.LOCK_UN)


def regular(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file():
        raise RuntimeError('Missing or nonregular native cache payload: '+path.name)
    return path


def scene_open(path,base):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),use_scripts=False)
    scenes=[s for s in bpy.data.scenes if s.get('pipeline')==base.VERSION]
    if len(scenes)!=1:raise RuntimeError('Cached frozen main scene is ambiguous or missing')
    scene=scenes[0];bpy.context.window.scene=scene
    if scene.get('gravity_r11_source_sha256')!=BASE_SOURCE:
        raise RuntimeError('Saved scene is not the frozen CUP41 source')
    if scene.camera is None or len([o for o in scene.objects if o.type=='ARMATURE'])!=1:
        raise RuntimeError('Cached native actor/camera is missing')
    if (scene.render.engine!='CYCLES' or scene.cycles.device!='CPU' or scene.cycles.samples!=16
        or (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)!=(1920,1080,100)
        or scene.render.fps!=30 or scene.render.fps_base!=1.):
        raise RuntimeError('Cached renderer or picture settings differ from the frozen source')
    for component in bpy.data.scenes:
        if (component.frame_start,component.frame_end)!=(START,END):
            raise RuntimeError('Cached component scene lacks the full CUP41 scope')
    if any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images):
        raise RuntimeError('External/reference image-backed cache inputs prohibited')
    return scene


def object_identity(scene,receipt):
    version=receipt['native_art']['version']
    art=sorted(o.name for o in scene.objects if o.get('gravity_r11_owner')==version)
    if len(art)!=receipt['native_art']['persistent_mesh_objects']:
        raise RuntimeError('Cached persistent art object count differs')
    names=art+['GravityHeadVolume','GravityGoldBowlClosedShell','GravityArmHand.L','GravityArmHand.R']
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    if len(rig.data.bones)!=58:raise RuntimeError('Cached rig is not the frozen 58-bone actor')
    return {'objects':names,'rig':rig.name,'camera':scene.camera.name,'scene':scene.name}


def native_capture(base,identity,frame):
    import bpy
    # This is the frozen entry's component-scene frame operation. It is
    # essential for the separately baked foreground steam scene.
    base.scene_frame(frame)
    capture=base.capture(identity['objects'],identity['rig'],identity['camera'])
    capture['component_frames']={s.name:s.frame_current for s in bpy.data.scenes}
    return capture


def verify_native(base,identity,expected):
    rows=[]
    for frame in reversed(CHECK_FRAMES):
        actual=native_capture(base,identity,frame);saved=expected[str(frame)]
        result=base.compare(saved,actual)
        if actual['component_frames']!=saved['component_frames']:
            raise RuntimeError('Cached component scene frame mismatch')
        rows.append({'frame':frame,**result,'component_frames_equal':True})
    return rows


def check_base_receipt(receipt,frame,base_files,blend_sha):
    if (receipt.get('frame')!=frame or receipt.get('source_sha256')!=BASE_SOURCE
        or receipt.get('source_closure')!=base_files
        or receipt.get('runtime')!=BLENDER_VERSION
        or receipt.get('saved_scene_sha256')!=blend_sha
        or receipt.get('actor_animation_scope')!=[START,END]
        or receipt.get('fx_animation_scope')!=[START,END]
        or receipt.get('full_scene_animation_complete') is not True
        or receipt.get('external_reference_images')!=0
        or receipt.get('source_image_inputs')!=0):
        raise RuntimeError('Frozen native build receipt binding failed at F'+str(frame))
    replay=receipt.get('saved_replay',[])
    if sorted(r['frame'] for r in replay)!=list(range(START,END+1)) or not all(r['pass'] for r in replay):
        raise RuntimeError('Frozen receipt lacks the original complete native replay')
    if 'png_sha256' in receipt or 'render_seconds' in receipt:
        raise RuntimeError('Preparation cache must contain build-only receipts, not rendered images')


def prepare(root,cache,base,base_files,runtime):
    import bpy
    work=Path(tempfile.mkdtemp(prefix='preparing-cup-',dir=root))
    source=work/'frozen_source'/'gravity';source.mkdir(parents=True)
    for relative,expected in {**base_files,**PREPARATION_DATA}.items():
        target=source/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(GRAVITY/relative,target)
        if sha(target)!=expected:raise RuntimeError('Copied frozen dependency differs: '+relative)
    # The frozen loader installs its immutable modules into this empty
    # namespace. It contains no copied mutable research implementation.
    (source/'research/cup_rigid_constraints_r10e').mkdir(parents=True,exist_ok=True)
    log=work/'native_prepare.log';started=time.monotonic()
    command=[bpy.app.binary_path,'-b','-t','3','--python-exit-code','1',
             '--python',str(source/'research/cup_r11_sequence/entry.py'),'--',
             '--start',str(START),'--end',str(END),'--out',str(work/'build_only_frames'),
             '--save-scene','--build-only']
    with log.open('w') as output:
        result=subprocess.run(command,cwd=source,stdout=output,stderr=subprocess.STDOUT,
                              timeout=900,check=False)
    if result.returncode:
        tail='\n'.join(log.read_text(errors='replace').splitlines()[-16:])
        raise RuntimeError('Frozen CUP41 preparation failed; no cache was accepted.\n'+tail)
    outputs=source/'outputs'/('volume-'+BASE_SOURCE[:16])
    original=regular(outputs/'cup_r11_sequence_7954_7994_animated.blend')
    blend_sha=sha(original)
    receipts=work/'base_receipts';receipts.mkdir()
    payloads={}
    for frame in range(START,END+1):
        path=regular(outputs/f'F{frame:06d}.json');receipt=read_json(path)
        check_base_receipt(receipt,frame,base_files,blend_sha)
        target=receipts/path.name;shutil.copyfile(path,target)
        payloads['base_receipts/'+path.name]=sha(target)
    target=work/SCENE_FILE;shutil.copyfile(original,target)
    if sha(target)!=blend_sha:raise RuntimeError('Native scene changed during cache preparation')
    scene=scene_open(target,base)
    identity=object_identity(scene,read_json(receipts/f'F{START:06d}.json'))
    snapshots={str(f):native_capture(base,identity,f) for f in CHECK_FRAMES}
    replay_path=work/'replay_keys.json';write_json(replay_path,snapshots)
    payloads[SCENE_FILE]=blend_sha;payloads[replay_path.name]=sha(replay_path)
    manifest={'schema':CACHE_SCHEMA,'base_source_sha256':BASE_SOURCE,'runtime':runtime,
        'saved_scene_sha256':blend_sha,'base_source_files':base_files,'payload_sha256':payloads,
        'preparation_data_sha256':PREPARATION_DATA,
        'source_frames':[START,END],'verification_frames':list(CHECK_FRAMES),'object_identity':identity,
        'native_build_invocations':1,'prepare_seconds':time.monotonic()-started,
        'base_build_commit':os.environ.get('GITHUB_SHA','local-build-only'),
        'base_build_run_id':os.environ.get('GITHUB_RUN_ID'),'source_image_inputs':0,
        'external_reference_images':0,'local_render_calls':0,'G1':False,'G2':False,'G3':False}
    write_json(work/'cache_manifest.json',manifest)
    # The manifest becomes visible atomically only after a successful full
    # native build, source/receipt checks, and scripts-disabled scene load.
    work.rename(cache)
    return manifest


def validate_cache(cache,base_files,runtime):
    manifest=read_json(regular(cache/'cache_manifest.json'))
    if (manifest.get('schema')!=CACHE_SCHEMA or manifest.get('base_source_sha256')!=BASE_SOURCE
        or manifest.get('runtime')!=runtime or manifest.get('base_source_files')!=base_files
        or manifest.get('preparation_data_sha256')!=PREPARATION_DATA
        or manifest.get('source_frames')!=[START,END]
        or manifest.get('verification_frames')!=list(CHECK_FRAMES)
        or manifest.get('native_build_invocations')!=1
        or manifest.get('external_reference_images')!=0):
        raise RuntimeError('CUP cache binding mismatch; refusing to reuse or overwrite it')
    required={SCENE_FILE,'replay_keys.json',*[f'base_receipts/F{f:06d}.json' for f in range(START,END+1)]}
    if set(manifest['payload_sha256'])!=required:
        raise RuntimeError('Native cache payload inventory differs')
    for relative,expected in manifest['payload_sha256'].items():
        if sha(regular(cache/relative))!=expected:
            raise RuntimeError('Native cache payload SHA256 mismatch: '+relative)
    if manifest['saved_scene_sha256']!=manifest['payload_sha256'][SCENE_FILE]:
        raise RuntimeError('Cached native scene SHA256 binding differs')
    for frame in range(START,END+1):
        check_base_receipt(read_json(cache/'base_receipts'/f'F{frame:06d}.json'),frame,
                           base_files,manifest['saved_scene_sha256'])
    return manifest


def publish_native_scene(cache,durable,expected):
    # Copy exact native bytes; no Blender resave and no .blend1 files are
    # created when several single-key commands share this artifact folder.
    target=durable/ARTIFACT_FILE
    if target.exists():
        if target.is_symlink() or sha(target)!=expected:
            raise RuntimeError('Existing adapter native artifact has a different SHA256')
    else:
        temporary=durable/(ARTIFACT_FILE+'.partial')
        shutil.copyfile(cache/SCENE_FILE,temporary)
        if sha(temporary)!=expected:raise RuntimeError('Native artifact copy SHA256 mismatch')
        temporary.replace(target)
    return target


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,default=START);parser.add_argument('--end',type=int,default=END)
    parser.add_argument('--out',type=Path);parser.add_argument('--cache-root',type=Path)
    parser.add_argument('--save-scene',action='store_true');parser.add_argument('--build-only',action='store_true')
    parser.add_argument('--source-id',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources,base_files=source_identity()
    if args.source_id:print(sid);return
    if not START<=args.start<=args.end<=END:raise ValueError('CUP41 global frames are 7954..7994')
    if args.out is None:raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':
        raise RuntimeError('User requires actual Blender rendering on GitHub Actions')
    import bpy
    from research.cup_r11_sequence import entry as base
    started=time.monotonic();runtime=runtime_identity();root=cache_root(args.cache_root)
    cache=root/(BASE_SOURCE+'-blender-'+BLENDER_VERSION)
    with cache_lock(root):
        hit=cache.exists()
        if not hit:prepare(root,cache,base,base_files,runtime)
        manifest=validate_cache(cache,base_files,runtime)
    scene=scene_open(cache/SCENE_FILE,base)
    identity=object_identity(scene,read_json(cache/'base_receipts'/f'F{START:06d}.json'))
    if identity!=manifest['object_identity']:raise RuntimeError('Cached native object identity differs')
    replay=verify_native(base,identity,read_json(cache/'replay_keys.json'))
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    artifact=publish_native_scene(cache,durable,manifest['saved_scene_sha256'])
    args.out.mkdir(parents=True,exist_ok=True)
    startup=time.monotonic()-started
    for frame in range(args.start,args.end+1):
        base.scene_frame(frame)
        original=read_json(cache/'base_receipts'/f'F{frame:06d}.json')
        receipt=dict(original,version=VERSION,source_sha256=sid,source_closure=sources,
            base_source_sha256=BASE_SOURCE,base_version=base.VERSION,
            base_source_closure=base_files,base_build_commit=original['commit'],
            preparation_data_sha256=PREPARATION_DATA,
            commit=os.environ.get('GITHUB_SHA','local-build-only'),run_id=os.environ.get('GITHUB_RUN_ID'),
            saved_scene_sha256=manifest['saved_scene_sha256'],saved_scene=str(artifact.relative_to(GRAVITY)),
            saved_scene_source_sha256=BASE_SOURCE,cache_schema=CACHE_SCHEMA,cache_hit=hit,
            cache_runtime_binding=runtime,cache_manifest_sha256=sha(cache/'cache_manifest.json'),
            cache_replay=replay,cache_build_invocations_this_command=0 if hit else 1,
            base_build_seconds=original['build_seconds'],build_seconds=startup,
            source_image_inputs=0,reference_image_inputs=0,external_reference_images=0,
            local_render_calls=0,G1=False,G2=False,G3=False,
            limitations=original['limitations']+[
                'Cache reuse preserves the frozen geometry and its failed contact diagnostics; it grants no visual or contact approval.',
                'The editable native scene retains its base source identity; the render adapter and frame receipt have their own complete source identity.'])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.monotonic()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            png=Path(scene.render.filepath)
            if not png.is_file():raise RuntimeError('No actual GitHub Blender output')
            receipt.update(render_seconds=time.monotonic()-t,png_sha256=sha(png),bytes=png.stat().st_size)
        write_json(durable/f'F{frame:06d}.json',receipt)
    print('CUP_R11_CACHE_RECEIPT',json.dumps({'source_sha256':sid,'base_source_sha256':BASE_SOURCE,
        'cache_hit':hit,'startup_seconds':startup,'native_builds':0 if hit else 1,
        'saved_scene_sha256':manifest['saved_scene_sha256'],'verified_frames':list(CHECK_FRAMES),
        'rendered':not args.build_only,'G1':False,'G2':False}),flush=True)


if __name__=='__main__':main()
