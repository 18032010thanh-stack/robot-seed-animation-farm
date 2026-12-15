"""Encode a bounded verified native frame segment and preserve exact PNG provenance."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from PIL import Image


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(part)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--index', type=Path, required=True)
    p.add_argument('--first', type=int, required=True)
    p.add_argument('--last', type=int, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    index = json.loads(a.index.read_text())
    if index.get('status') != 'VERIFIED_COMPLETE':
        raise RuntimeError('Segment requires a complete verified canonical index')
    rows = sorted((r for r in index['frames'] if a.first <= r['frame'] <= a.last), key=lambda r: r['frame'])
    if [r['frame'] for r in rows] != list(range(a.first, a.last + 1)):
        raise RuntimeError('Segment contains a gap or duplicate')
    a.out.mkdir(parents=True, exist_ok=True)
    stem = f'GRAVITY_V1_NATIVE_F{a.first:06d}_F{a.last:06d}_1080P30_CANDIDATE'
    movie = a.out / (stem + '.mp4')
    receipt = a.out / (stem + '_RECEIPT.json')
    if movie.exists() or receipt.exists():
        raise RuntimeError('Refusing to overwrite an existing segment')
    for r in rows:
        source = Path(r['path'])
        if source.stat().st_size != r['bytes'] or sha(source) != r['sha256']:
            raise RuntimeError('Source frame bytes do not match canonical provenance')
        with Image.open(source) as im:
            if im.size != (1920, 1080):
                raise RuntimeError('Unexpected source size')
            im.verify()
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='gravity_segment_encode_') as temporary:
        folder = Path(temporary)
        for r in rows:
            os.symlink(str(Path(r['path']).resolve()), folder / f'F{r["frame"]:06d}.png')
        command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '30',
            '-start_number', str(a.first), '-i', str(folder / 'F%06d.png'), '-frames:v', str(len(rows)),
            '-an', '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '16',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(movie)]
        subprocess.run(command, check=True)
    encoded_seconds = time.monotonic() - started
    metadata = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames',
        '-show_streams', '-show_format', '-of', 'json', str(movie)]))
    video = next(s for s in metadata['streams'] if s['codec_type'] == 'video')
    if int(video['nb_read_frames']) != len(rows) or video['avg_frame_rate'] != '30/1' or (video['width'], video['height']) != (1920, 1080):
        raise RuntimeError('Encoded frame count, dimensions or frame rate changed')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(movie), '-f', 'null', '-'], check=True)
    result = {'schema': 'gravity-contiguous-segment-candidate/1', 'output': movie.name,
        'sha256': sha(movie), 'bytes': movie.stat().st_size, 'frames': len(rows),
        'source_frames_inclusive': [a.first, a.last], 'fps': 30, 'size': [1920, 1080],
        'codec': 'h264', 'pixel_format': 'yuv420p', 'encoding': {'encoder': 'libx264', 'crf': 16,
            'preset': 'medium', 'threads': 2, 'lossless': False, 'encode_seconds': encoded_seconds},
        'decode': 'PASS', 'reference_video_pixels_in_candidate': False, 'audio': 'silent visual candidate',
        'approved_final_frames': 0, 'visual_final': False, 'visual_status': 'HOLD',
        'canonical_index_sha256': sha(a.index), 'canonical_index_path': str(a.index.resolve()),
        'run_id': index['run_id'], 'commit': index['commit'], 'lock_id': index['lock_id'],
        'frame_provenance': rows, 'original_png_bytes_authority': 'Per-frame SHA256 and GitHub retained artifact receipts; video compression is lossy',
        'artifact_receipts': [{'artifact_id': d['artifact_id'], 'artifact_name': d['artifact_name'],
            'sha256': d['verified_archive_sha256']} for f in sorted((a.index.parent / 'artifact_downloads').glob('*.json'))
            for d in [json.loads(f.read_text())]],
        'native_evidence_preserved': index['native_files']}
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('output', 'sha256', 'frames', 'source_frames_inclusive', 'decode', 'visual_final', 'encoding')}, indent=2))


if __name__ == '__main__':
    main()
