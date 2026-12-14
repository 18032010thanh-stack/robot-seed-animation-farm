#!/usr/bin/env python3
"""Mux a complete GitHub picture assembly with private permitted source audio.

Uses existing audio_verify checks. No media is uploaded and no picture is
rendered here. All34015 native picture frames must already exist in a verified
controller assembly. A successful mux remains subject to full-film artistic QA.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile
import audio_verify

FRAMES = 34015
FPS = Fraction(30, 1)
SIZE = [1920, 1080]
SOURCE_SHA256 = 'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
SOURCE_AUDIO_BASELINE = Path(__file__).resolve().parents[1] / 'analysis/source_audio_integrity.json'


def require(value, message):
    if not value:
        raise ValueError(message)


def verify_picture_contract(lock, delivery, picture):
    order = [frame for shot in lock['shots'] for frame in range(shot['start'], shot['end'] + 1)]
    require(order == list(range(FRAMES)), 'Picture lock must cover0--34014 exactly once in source order')
    require(lock['runtime']['kind'] == 'blender', 'Native Blender picture runtime required')
    require(Fraction(lock['fps']) == FPS and lock['size'] == SIZE, 'Wrong picture format')
    require(lock.get('audio') is None, 'GitHub assembly must be picture-only; private audio is added here')
    require(delivery['lock_id'] == lock['lock_id'], 'Delivery belongs to a different picture lock')
    require(delivery['frames'] == FRAMES and Fraction(delivery['fps']) == FPS and delivery['size'] == SIZE,
            'Delivery is not the complete required picture')
    require(delivery['decode'] == 'PASS' and delivery['audio'] is False, 'Unverified or already-muxed picture')
    require(audio_verify.digest_file(picture) == delivery['sha256'], 'Picture differs from GitHub delivery receipt')


def verify_picture_packet_times(packets, timebase):
    presentation = sorted(Fraction(p['pts']) * timebase for p in packets)
    require(presentation == [Fraction(f, 30) for f in range(FRAMES)],
            'Presentation timestamps contain a gap, duplicate or source-order offset')
    require(all(Fraction(p['duration']) * timebase == 1 / FPS for p in packets),
            'Each picture packet must cover exactly1/30second')
    require(max(Fraction(p['pts'] + p['duration']) * timebase for p in packets) == Fraction(FRAMES, 30),
            'Picture endpoint differs from6803/6seconds')


def verify_source_audio(snapshot):
    baseline = json.loads(SOURCE_AUDIO_BASELINE.read_text())
    require(baseline['file_sha256'] == SOURCE_SHA256, 'Audio baseline belongs to a different source')
    for key in ('codec_name', 'profile', 'sample_rate', 'channels', 'channel_layout', 'extradata_hash',
                'start_seconds', 'duration_seconds', 'end_seconds'):
        require(snapshot['audio'].get(key) == baseline['audio'].get(key), 'Source audio configuration/timing differs: ' + key)
    for key in ('initial_padding', 'trailing_padding'):
        require(snapshot['audio'].get(key, 0) == baseline['audio'].get(key, 0), 'Source audio padding differs: ' + key)
    for key, value in baseline['packets'].items():
        require(snapshot['packets'].get(key) == value, 'Source audio packet identity differs: ' + key)
    require(Fraction(snapshot['expected_video']['audio_tail_seconds']) == Fraction(1471, 22050),
            'Original2942-sample-frame audio tail is missing or altered')
    return {'source_sha256': SOURCE_SHA256, 'baseline_sha256': audio_verify.digest_file(SOURCE_AUDIO_BASELINE),
            'packet_identity_and_timing': 'EXACT_MATCH',
            'historical_decoder_pcm_not_required': True}


def picture_snapshot(path):
    probe = audio_verify.run_json(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', str(path)])
    videos = [s for s in probe['streams'] if s['codec_type'] == 'video']
    require(len(videos) == 1, 'Exactly one video stream required')
    video = videos[0]
    require(int(video['nb_read_frames']) == FRAMES, 'Decoded picture coverage is incomplete')
    require(Fraction(video['r_frame_rate']) == FPS and Fraction(video['avg_frame_rate']) == FPS,
            'Picture must remain constant30fps')
    require([video['width'], video['height']] == SIZE, 'Picture must remain1920x1080')
    require(Fraction(video.get('start_time', '0')) == 0, 'Unexpected video start offset')
    packets = audio_verify.run_json(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_packets', '-show_entries', 'packet=pts,dts,duration,size,data_hash',
        '-show_data_hash', 'sha256', '-of', 'json', str(path)])['packets']
    require(len(packets) == FRAMES, 'Encoded picture packet count differs from frame count')
    timebase = Fraction(video['time_base'])
    verify_picture_packet_times(packets, timebase)
    timing = [[str(Fraction(p[k]) * timebase) for k in ('pts', 'dts', 'duration')] for p in packets]
    return {'stream': audio_verify.stream_summary(video),
            'packet_count': len(packets),
            'packet_payload_sha256': audio_verify.canonical_hash([[p['size'], p['data_hash']] for p in packets]),
            'packet_timing_sha256': audio_verify.canonical_hash(timing)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--picture', type=Path, required=True)
    parser.add_argument('--delivery', type=Path, required=True)
    parser.add_argument('--lock', type=Path, required=True)
    parser.add_argument('--private-audio', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    args = parser.parse_args()
    out, receipt = args.out.resolve(), args.receipt.resolve()
    sources = {p.resolve() for p in (args.picture, args.delivery, args.lock, args.private_audio)}
    require(out not in sources and receipt not in sources and out != receipt, 'Output aliases an input')
    require(not out.exists() and not receipt.exists(), 'Choose new output and receipt paths')
    require(out.suffix.lower() == '.mp4', 'Master container must be MP4')
    lock, delivery = json.loads(args.lock.read_text()), json.loads(args.delivery.read_text())
    verify_picture_contract(lock, delivery, args.picture)
    before_picture = picture_snapshot(args.picture)
    before_audio = audio_verify.snapshot(args.private_audio, FRAMES, str(FPS))
    audio_binding = verify_source_audio(before_audio)
    require(before_audio['audio']['codec_name'] == 'aac', 'Preserved AAC input expected')
    require(Fraction(before_audio['audio']['start_seconds']) == 0, 'Audio offset must remain zero')
    tail = Fraction(before_audio['expected_video']['audio_tail_seconds'])
    require(tail == Fraction(1471, 22050), 'Unexpected source audio tail; investigate before mux')
    out.parent.mkdir(parents=True, exist_ok=True)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='gravity-private-mux-', dir=out.parent) as tmp:
        candidate = Path(tmp) / 'candidate.mp4'
        # Copy both streams. In particular: no apad, atrim, shortest, resample,
        # frame insertion or source-video input. Preserve the actual AAC tail.
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-xerror',
            '-i', str(args.picture), '-i', str(args.private_audio), '-map', '0:v:0', '-map', '1:a:0',
            '-c', 'copy', '-map_metadata', '-1', '-movflags', '+faststart', str(candidate)], check=True)
        after_picture = picture_snapshot(candidate)
        audio_comparison = audio_verify.compare(before_audio, audio_verify.snapshot(candidate))
        require(after_picture['packet_payload_sha256'] == before_picture['packet_payload_sha256'],
                'Picture bitstream changed during mux')
        require(after_picture['packet_timing_sha256'] == before_picture['packet_timing_sha256'],
                'Picture timing changed during mux')
        require(audio_comparison['status'] == 'EXACT_DATA_AND_TIMING_MATCH', 'Audio data or timestamps changed')
        result = {
            'status': 'TECHNICAL_MUX_PASS_REQUIRES_FULL_FILM_ART_AND_AV_QA',
            'lock_id': lock['lock_id'], 'file': out.name,
            'sha256': audio_verify.digest_file(candidate),
            'picture': after_picture, 'audio': audio_comparison,
            'source_audio_identity': audio_binding,
            'source_audio_tail_seconds': str(tail), 'picture_frames': FRAMES,
            'fps': str(FPS), 'size': SIZE, 'public_media_upload': False,
            'visual_qa_pass': False, 'motion_qa_pass': False, 'full_playback_audio_sync_pass': False,
        }
        candidate.replace(out)
        receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'out': str(out), 'receipt': str(receipt)}))


if __name__ == '__main__':
    main()
