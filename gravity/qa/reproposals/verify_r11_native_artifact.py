"""R11 evidence adapter; controller owns frame/PNG validation, no rendering."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'control'))
import renderctl

RUN = 49035705925
COMMIT = 'a1adb472145b183bcd09d53e55674460f772e8d0'
SOURCE = 'b1947dd45b1cce4630e62ef5575a32a6948f73d1a2fa1d57cbaa9d87cba0f4d3'
OUT = ROOT / 'outputs/github-r11'


def git_bytes(name):
    return subprocess.check_output(['git', 'show', COMMIT + ':gravity/' + name], cwd=ROOT.parent)


def main():
    target = OUT / 'TECHNICAL_VERIFICATION.json'
    if target.exists():
        raise FileExistsError('Do not repeat verified artifact work')
    lock = renderctl.read(OUT / 'plan/render-lock.json')
    renderctl.validate_lock(ROOT / 'render-project.json', lock)
    frames_root = OUT / 'artifact-frames'
    found, bad = renderctl.cache_index([frames_root / 'render_frames'], lock)
    expected = renderctl.expected(lock)
    assert len(expected) == len(found) == 60 and not bad
    assert [f for s, f, k in expected] == list(range(8058, 8118))
    # Bind the native source bundle to the exact render commit, not current HEAD.
    names = ['native_canvas.py', 'build_scene.py', 'room_native.py', 'contact_native.py',
             'character_native.py', 'head_native.py', 'rise_fx.py', 'render_config.json',
             'native_room_cache.py']
    names += ['legacy_contours/' + p.name for p in sorted((ROOT / 'legacy_contours').glob('*.py'))]
    source = hashlib.sha256()
    for name in names:
        source.update(name.encode()); source.update(git_bytes(name))
    source.update(b'native_room_cache=True')
    assert source.hexdigest() == SOURCE
    nr = frames_root / 'outputs' / ('native-' + SOURCE[:16])
    native = [renderctl.read(nr / f'F{f:06d}.json') for s, f, k in expected]
    identities = {r['native_cache_identity'] for r in native}
    assert len(identities) == 1
    identity = identities.pop()
    cache_dir = frames_root / 'outputs/native-room-cache' / identity
    cache = renderctl.read(cache_dir / 'manifest.json')
    provenance = cache['provenance']
    assert renderctl.canonical(provenance) == identity == cache['cache_identity']
    assert cache['native_only'] is True and cache['external_reference_inputs'] == []
    assert cache['dimensions'] == [3840, 2160] and cache['room_mesh_objects'] == 1274
    assert provenance['scope'] == [8058, 8117] and provenance['source_frame'] == 8098
    assert provenance['blender']['version'] == '4.3.2'
    assert provenance['configuration'] == json.loads(git_bytes('render_config.json'))
    for name, value in provenance['files'].items():
        assert hashlib.sha256(git_bytes(name)).hexdigest() == value, name
    assert 'head_native.py' in provenance['files']
    exr_sha = renderctl.sha(cache_dir / 'room_linear.exr')
    assert exr_sha == cache['cache_sha256']
    directory = OUT / 'frames'; directory.mkdir(exist_ok=True)
    hashes = {}
    for (shot, frame, key), receipt in zip(expected, native):
        png_sha, png = found[key]
        assert receipt['frame'] == frame and receipt['png_sha256'] == png_sha
        assert receipt['source_sha256'] == SOURCE and receipt['commit'] == COMMIT
        assert int(receipt['run_id']) == RUN and receipt['bytes'] == png.stat().st_size
        assert receipt['external_reference_images'] == 0 and receipt['image_backed_inputs'] == 1
        assert receipt['native_cached_background'] is True and receipt['samples'] == 16
        assert receipt['native_cache_sha256'] == exr_sha
        alias = directory / f'frame_{frame:06d}.png'
        if alias.exists(): raise FileExistsError(alias)
        os.link(png, alias)
        hashes[str(frame)] = png_sha
    assert (nr / 'F008058.blend').is_file()
    video = OUT / 'GRAVITY_R11_GITHUB_MOTION.mp4'
    shutil.copyfile(OUT / 'artifact-delivery/proof.mp4', video)
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
        '-show_format', '-of', 'json', str(video)]))
    streams = probe['streams']; vs = [s for s in streams if s['codec_type'] == 'video']
    assert len(vs) == 1 and vs[0]['width'] == 1920 and vs[0]['height'] == 1080
    assert vs[0]['r_frame_rate'] == '30/1' and int(vs[0]['nb_frames']) == 60
    assert float(vs[0]['duration']) == 2.0
    subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-f', 'null', '-'], check=True)
    ar = renderctl.read(ROOT / 'cache/github/18032010thanh-stack/robot-seed-animation-farm/49035705925/16643279088.json')
    assert ar['artifact_id'] == 16643279088 and ar['remote_digest_verified'] and ar['zip_crc'] == 'PASS'
    secs = [r['render_seconds'] for r in native]
    report = {'status': 'PASS_TECHNICAL_60_FRAMES_NOT_VISUAL', 'run_id': RUN,
        'source_commit': COMMIT, 'source_sha256': SOURCE, 'frame_range_inclusive': [8058, 8117],
        'count': 60, 'fps': 30, 'controller_lock_id': lock['lock_id'], 'controller_valid': 60,
        'invalid': [], 'native_receipts': 60, 'external_reference_inputs': 0,
        'room_cache_identity': identity, 'room_cache_sha256': exr_sha,
        'room_mesh_objects': 1274, 'native_cached_background': True,
        'cache_producer_git_blobs_match': True, 'cache_render_seconds': cache['cache_render_seconds'],
        'archive_sha256': ar['sha256'], 'archive_bytes': ar['bytes'],
        'video': {'file': video.name, 'sha256': renderctl.sha(video), 'width': 1920, 'height': 1080,
                  'frames': 60, 'duration_seconds': 2, 'fps': 30, 'audio': any(s['codec_type'] == 'audio' for s in streams), 'decode': 'PASS'},
        'render_seconds': {'min': min(secs), 'median': statistics.median(secs), 'max': max(secs), 'sum': sum(secs)},
        'frame_png_sha256': hashes, 'visual_status': 'ACTUAL_ALL60_REVIEW_PENDING',
        'limits': ['No subjective normal-speed or listening claim.', 'Cloud runtime provenance is preserved; native EXR is not a source-video image.']}
    target.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'count', 'source_sha256', 'room_cache_identity', 'room_cache_sha256', 'cache_render_seconds', 'video')}))


if __name__ == '__main__':
    main()
