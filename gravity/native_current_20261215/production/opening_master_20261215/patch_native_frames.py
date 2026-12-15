"""Replace verified native PNG frames, re-encoding only intersecting closed GOPs.

Unchanged copied GOPs must retain every decoded frame hash. Context within an
affected GOP has one explicit additional lossy generation. Source PNG receipts
remain authoritative. This helper never grants visual approval.
"""
import argparse
import bisect
import copy
import datetime
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

MASTER = Path(__file__).resolve().parent
if not (MASTER / 'splice_prefix.py').exists():
    MASTER = MASTER.parent / 'planck-cut-benchmark/gravity/production/opening_master_20261215'
sys.path.insert(0, str(MASTER))
from splice_prefix import sha, run, probe, decode_hashes, native_segment


def inspect_frames(path):
    d = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
        '-show_frames', '-show_entries',
        'stream=time_base:frame=key_frame,best_effort_timestamp', '-of', 'json', str(path)]))
    tb = Fraction(d['streams'][0]['time_base'])
    rows = d['frames']
    if any(Fraction(int(x['best_effort_timestamp'])) * tb != Fraction(i, 30)
           for i, x in enumerate(rows)):
        raise RuntimeError('Video does not have exact i/30 presentation timestamps')
    keys = [i for i, x in enumerate(rows) if x['key_frame'] == 1]
    if not keys or keys[0] != 0:
        raise RuntimeError('Video must begin with a keyframe')
    return len(rows), keys


def audio_packets(path):
    d = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'a', '-show_streams',
        '-show_packets', '-show_data_hash', 'sha256', '-show_entries',
        'stream=index,codec_name,time_base:packet=stream_index,pts,dts,duration,size,data_hash',
        '-of', 'json', str(path)]))
    # Stream index can change when muxing; compare codec/time base and exact payload/timing.
    return {'streams': [{k: x[k] for k in ('codec_name', 'time_base')} for x in d.get('streams', [])],
            'packets': [{k: x.get(k) for k in ('pts', 'dts', 'duration', 'size', 'data_hash')}
                        for x in d.get('packets', [])]}


def affected_gops(count, keys, relative_ids):
    boundaries = keys + [count]
    spans = []
    for frame in sorted(relative_ids):
        if not 0 <= frame < count:
            raise ValueError('Patch frame is outside the video')
        i = bisect.bisect_right(keys, frame) - 1
        a, b = boundaries[i], boundaries[i + 1]
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], b)
        else:
            spans.append([a, b])
    return spans


def copy_span(source, a, b, destination, expected):
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a/30:.12f}', '-i', source,
         '-map', '0:v:0', '-an', '-c:v', 'copy', '-frames:v', b-a,
         '-video_track_timescale', '30000', destination])
    actual = decode_hashes(destination)
    if actual != expected[a:b]:
        raise RuntimeError(f'Keyframe copy changed decoded content/alignment at {a}:{b}')
    inspect_frames(destination)
    return actual


def encode_gop(source, a, b, patches, destination, temporary):
    """source is an independently verified, copied, zero-based GOP video."""
    spans = []
    start = a
    for i in range(a + 1, b + 1):
        if i == b or ((i in patches) != (start in patches)):
            spans.append((start, i, start in patches))
            start = i
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', source]
    filters, labels = [], []
    context_count = sum(not p for _, _, p in spans)
    context_labels = [f'context{i}' for i in range(context_count)]
    if context_count > 1:
        filters.append('[0:v]split=' + str(context_count) + ''.join(f'[{s}]' for s in context_labels))
    elif context_count == 1:
        context_labels = ['0:v']
    ci, pi = 0, 1
    for j, (start, end, is_patch) in enumerate(spans):
        label = f'span{j}'
        if is_patch:
            directory = temporary / f'png_{a}_{j}'
            directory.mkdir()
            for frame in range(start, end):
                (directory / f'F{frame:06d}.png').symlink_to(Path(patches[frame]).resolve())
            cmd += ['-framerate', '30', '-start_number', start, '-i', directory / 'F%06d.png']
            filters.append(f'[{pi}:v]trim=end_frame={end-start},settb=1/30,setpts=N,format=yuv420p[{label}]')
            pi += 1
        else:
            filters.append(f'[{context_labels[ci]}]trim=start_frame={start-a}:end_frame={end-a},settb=1/30,setpts=N,format=yuv420p[{label}]')
            ci += 1
        labels.append(f'[{label}]')
    if len(labels) == 1:
        filters.append(labels[0] + 'null[out]')
    else:
        filters.append(''.join(labels) + f'concat=n={len(labels)}:v=1:a=0,settb=1/30,setpts=N[out]')
    cmd += ['-filter_complex_threads', '1', '-filter_complex', ';'.join(filters),
            '-map', '[out]', '-an', '-frames:v', b-a, '-r', '30', '-fps_mode', 'cfr',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-threads', '2',
            '-pix_fmt', 'yuv420p', '-x264-params', 'open-gop=0',
            '-video_track_timescale', '30000', destination]
    run(cmd)
    hashes = decode_hashes(destination)
    if len(hashes) != b-a:
        raise RuntimeError('Re-encoded GOP frame count differs from source')
    inspect_frames(destination)
    return hashes


def process_video(source, destination, patches, expected_size=(1920, 1080)):
    """Low-level video operation; production caller must validate native receipts first."""
    source, destination = Path(source), Path(destination)
    if destination.exists():
        raise RuntimeError('Refusing to overwrite an existing output')
    count, keys = inspect_frames(source)
    old_hashes = decode_hashes(source)
    if len(old_hashes) != count:
        raise RuntimeError('Decoded count and timestamp count differ')
    v = probe(source)
    if (v['width'], v['height'], v['avg_frame_rate'], v['codec_name']) != (*expected_size, '30/1', 'h264'):
        raise RuntimeError('Input video contract mismatch')
    if not patches:
        raise RuntimeError('No requested patch intersects this video')
    affected = affected_gops(count, keys, patches)
    spans, cursor = [], 0
    for a, b in affected:
        if cursor < a:
            spans.append((cursor, a, False))
        spans.append((a, b, True))
        cursor = b
    if cursor < count:
        spans.append((cursor, count, False))
    old_audio = audio_packets(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='native_patch_', dir=destination.parent) as td:
        temporary = Path(td)
        parts, expected, copied = [], [], []
        for n, (a, b, reencode) in enumerate(spans):
            copied_part = temporary / f'source{n:03d}.mp4'
            hashes = copy_span(source, a, b, copied_part, old_hashes)
            part = copied_part
            if reencode:
                part = temporary / f'part{n:03d}.mp4'
                hashes = encode_gop(copied_part, a, b, patches, part, temporary)
            else:
                copied.append([a, b])
            parts.append((part, b-a))
            expected.extend(hashes)
        manifest = temporary / 'concat.txt'
        manifest.write_text(''.join(f"file '{p.name}'\nduration {n/30:.12f}\n" for p, n in parts))
        candidate = temporary / 'candidate.mp4'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '1', '-i', manifest]
        if old_audio['streams']:
            cmd += ['-i', source, '-map', '0:v:0', '-map', '1:a', '-c:a', 'copy']
        else:
            cmd += ['-map', '0:v:0', '-an']
        cmd += ['-c:v', 'copy', '-video_track_timescale', '30000', '-map_metadata', '-1',
                '-movflags', '+faststart', '-metadata',
                'comment=Native Blender candidate; bounded GOP patch; visual HOLD', candidate]
        run(cmd)
        actual = decode_hashes(candidate)
        if actual != expected or len(actual) != count:
            raise RuntimeError('Final decoded sequence differs from verified pieces')
        for a, b in copied:
            if actual[a:b] != old_hashes[a:b]:
                raise RuntimeError('Final copied frames differ from base video')
        if inspect_frames(candidate)[0] != count:
            raise RuntimeError('Final timestamp/count mismatch')
        if audio_packets(candidate) != old_audio:
            raise RuntimeError('Stream-copied audio payload or timestamps changed')
        v = probe(candidate)
        if (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_read_frames'])) != (*expected_size, '30/1', count):
            raise RuntimeError('Final video stream contract mismatch')
        candidate.replace(destination)
    return {'frames': count, 'affected_gops_half_open': affected,
            'copied_ranges_half_open': copied, 'patched_relative_frames': sorted(patches),
            'reencoded_frame_count': sum(b-a for a, b in affected),
            'unchanged_context_reencoded_count': sum(b-a for a, b in affected)-len(patches),
            'copied_decoded_frame_identity': 'PASS', 'decoded_piece_identity': 'PASS',
            'exact_i_over_30_timestamps': 'PASS', 'audio_packet_payload_and_timing_identity': 'PASS',
            'audio_streams': len(old_audio['streams']), 'processing_wall_seconds': time.perf_counter()-started}


def read_patch_indices(paths, verify_pixels):
    from PIL import Image
    frames, index_evidence = {}, []
    for path in paths:
        p = Path(path).resolve()
        index = json.loads(p.read_text())
        if index.get('status') != 'VERIFIED_COMPLETE' or index.get('source_pixels_uploaded') is not False:
            raise RuntimeError('Patch index must be verified native candidate evidence')
        index_evidence.append({'path': str(p), 'sha256': sha(p), 'run_id': index['run_id'], 'commit': index['commit']})
        for row in index['frames']:
            if row.get('backend') != 'github' or row.get('visual_final') is not False:
                raise RuntimeError('Expected actual GitHub native candidate receipt')
            provenance = row['provenance']
            if provenance['run_id'] != index['run_id'] or provenance['commit'] != index['commit']:
                raise RuntimeError('Patch run/commit provenance mismatch')
            frame = row['frame']
            if frame in frames and frames[frame]['sha256'] != row['sha256']:
                raise RuntimeError('Conflicting patch revisions in the provided indices')
            if verify_pixels:
                image = Path(row['path'])
                if image.stat().st_size != row['bytes'] or sha(image) != row['sha256']:
                    raise RuntimeError('Patch PNG hash or size mismatch')
                with Image.open(image) as im:
                    im.load()
                    if im.size != (1920, 1080) or im.format != 'PNG':
                        raise RuntimeError('Patch PNG must be a decoded 1920x1080 native output')
            frames[frame] = row
    return frames, index_evidence


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plan', required=True)
    ap.add_argument('--out', required=True, help='Output MP4 path, never overwritten')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    plan_path = Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    base, receipt, rows = native_segment(**plan['base'])
    first = rows[0]['frame']
    patches, indices = read_patch_indices(plan['patch_indices'], not a.dry_run)
    required = set(plan['required_patch_frames'])
    missing = sorted(required - patches.keys())
    active = {f-first: row for f, row in patches.items() if f in required and first <= f < first+len(rows)}
    count, keys = inspect_frames(base)
    report = {'status': 'READY' if not missing else 'WAITING_FOR_PATCH_FRAMES',
              'base_frames': [first, first+count-1], 'required_patch_count': len(required),
              'missing_patch_frames': missing, 'intersecting_patch_frames': [first+i for i in sorted(active)],
              'affected_gops_half_open': affected_gops(count, keys, active),
              'base_sha256': receipt['sha256'], 'visual_final': False}
    if a.dry_run:
        print(json.dumps(report, indent=2))
        return
    if missing:
        raise RuntimeError('Required patch batch is incomplete: ' + ','.join(map(str, missing)))
    if plan.get('authorized') is not True:
        raise RuntimeError('Production patch plan requires existing explicit authorization')
    output = Path(a.out).resolve()
    output_receipt = output.with_name(output.stem + '_RECEIPT.json')
    if output.exists() or output_receipt.exists():
        raise RuntimeError('Refusing to overwrite production output or receipt')
    result = process_video(base, output, {f: row['path'] for f, row in active.items()})
    provenance = copy.deepcopy(rows)
    affected_ids = {i for start, end in result['affected_gops_half_open'] for i in range(start, end)}
    for i, row in enumerate(provenance):
        if i in active:
            previous = {'frame': row['frame'], 'png_sha256': row.get('sha256'), 'provenance': row.get('provenance')}
            row.clear()
            row.update(copy.deepcopy(active[i]))
            row['superseded_candidate'] = previous
        if i in affected_ids:
            row['candidate_gop_patch'] = {'input': 'original_native_png' if i in active else 'decoded_previous_lossy_candidate',
                                          'additional_h264_encoding': True}
    result.update({'schema': 'gravity-contiguous-candidate/1', 'output': output.name,
                   'sha256': sha(output), 'source_frames_inclusive': [first, first+count-1],
                   'fps': 30, 'size': [1920, 1080], 'target_full_film_frames': 34015,
                   'approved_final_frames': 0, 'visual_final': False, 'full_film_complete': False,
                   'reference_video_pixels_in_candidate': False, 'decode': 'PASS',
                   'timestamp_continuity': 'PASS', 'audio': 'unchanged stream copy of base audio',
                   'previous_video_sha256': receipt['sha256'],
                   'previous_receipt_sha256': sha(plan['base']['receipt']),
                   'patch_plan_sha256': sha(plan_path), 'patch_indices': indices,
                   'helper_sha256': sha(__file__), 'base_helper_sha256': sha(MASTER / 'splice_prefix.py'),
                   'applied_global_frames': [first+i for i in sorted(active)],
                   'reencoded_global_ranges_inclusive': [[first+x, first+y-1] for x, y in result['affected_gops_half_open']],
                   'stream_copied_global_ranges_inclusive': [[first+x, first+y-1] for x, y in result['copied_ranges_half_open']],
                   'frame_provenance': provenance,
                   'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   'encoding_note': 'H264 review candidate is lossy. Native PNG hashes remain authoritative. Only affected GOPs are re-encoded; unchanged context inside them has an explicit additional generation. Copied GOP decoded pixels and audio packet payload/timing are identical.'})
    temporary = output_receipt.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, indent=2) + '\n')
    temporary.replace(output_receipt)
    print(json.dumps({k: v for k, v in result.items() if k != 'frame_provenance'}, indent=2))


if __name__ == '__main__':
    main()
