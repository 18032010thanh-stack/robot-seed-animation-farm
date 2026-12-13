"""Private exact-source/R10D/R10E comparison using retained compare.py.

No resizing, timing shifts, rendering or source images in repository artifacts.
R10D exists at six keys only; other keys receive honest source/R10E pairs.
"""
import argparse
import json
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from compare_r10d_actual import GRAVITY, CROPS, compare

FRAMES = (8058, 8066, 8070, 8087, 8098, 8099, 8107, 8108, 8117)
SOURCE_SHA = 'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
REGIONS = {**CROPS, 'GLINT': (820, 450, 1120, 580),
           'SEAMS': (430, 0, 760, 350),
           'FLOOR_CROSSING': (1020, 740, 1280, 930),
           'FLOOR_LEFT': (190, 710, 710, 915)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workspace', type=Path, required=True)
    ap.add_argument('--prepare-missing-reference', action='store_true')
    a = ap.parse_args()
    w = a.workspace.resolve()
    out = w / 'private_qa/r10e_pairs'
    out.mkdir(parents=True, exist_ok=True)
    source = w / 'inputs/YTSave.to_YouTube_Media_JjM6StimdM4_What-If-You-Grew-Up-in-100x-Gravity_001_1080p.mp4'
    prior = json.loads((GRAVITY / 'qa/r10d_rise_independent_actual_review.json').read_text())
    baseline = {r['frame']: r for r in prior['verified_native_frames']}
    for frame, row in baseline.items():
        src = w / 'private_qa/r10d_pairs' / f'REFERENCE_F{frame:06d}.png'
        assert compare.digest(src) == row['source_sha256']
        target = out / src.name
        if target.exists():
            assert compare.digest(target) == row['source_sha256']
        else:
            os.link(src, target)
    missing = [f for f in FRAMES if not (out / f'REFERENCE_F{f:06d}.png').exists()]
    if missing and a.prepare_missing_reference:
        assert compare.digest(source) == SOURCE_SHA
        vf = 'select=' + '+'.join(f'eq(n\\,{f})' for f in missing)
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(source),
                        '-vf', vf, '-frames:v', str(len(missing)), '-fps_mode', 'vfr',
                        str(out / 'decoded_%03d.png')], check=True)
        for index, frame in enumerate(missing, 1):
            (out / f'decoded_{index:03d}.png').rename(out / f'REFERENCE_F{frame:06d}.png')
    verified = json.loads((GRAVITY / 'qa/r10e_native_outputs_verified.json').read_text())
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    results = []
    for row in verified['frames']:
        f = row['frame']; ref = out / f'REFERENCE_F{f:06d}.png'
        if not ref.exists():
            continue
        actual = w / row['path']
        assert compare.digest(actual) == row['sha256']
        paths = [ref]
        labels = ['PRIVATE ORIGINAL SOURCE']
        if f in baseline:
            old = w / baseline[f]['actual_png']
            assert compare.digest(old) == baseline[f]['actual_sha256']
            paths.append(old); labels.append('R10D ACTUAL')
        paths.append(actual); labels.append('R10E ACTUAL')
        images = [Image.open(p).convert('RGB') for p in paths]
        assert all(im.size == (1920, 1080) for im in images)
        compare.still(source, actual, f, out)
        for label, box in {'FULL': (0, 0, 1920, 1080), **REGIONS}.items():
            parts = [im.crop(box) for im in images]
            width, height = parts[0].size
            board = Image.new('RGB', (width * len(parts), height + 38), '#111624')
            draw = ImageDraw.Draw(board)
            for i, (name, part) in enumerate(zip(labels, parts)):
                title = 'SOURCE (private)' if i == 0 else name
                draw.text((i * width + 6, 7), f'{title} F{f}', font=font, fill='white')
                board.paste(part, (i * width, 38))
            kind = 'TRIPLE' if f in baseline else 'PAIR'
            target = out / f'{label}_{kind}_F{f:06d}.png'
            board.save(target)
            results.append({'frame': f, 'region': label, 'box': list(box),
                            'labels': labels, 'path': str(target.relative_to(w)),
                            'sha256': compare.digest(target)})
    manifest = {'schema': 'gravity.r10e-private-exact-comparisons.v1',
                'status': 'PRIVATE_ANALYTICAL_EVIDENCE_NOT_RENDER_OUTPUTS',
                'reference_video_sha256': SOURCE_SHA, 'temporal_shift_frames': 0,
                'resize': False, 'native_run': verified['run'], 'native_commit': verified['commit'],
                'native_source_sha256': verified['source_sha256'],
                'source_frames': [{'frame': f, 'sha256': compare.digest(out / f'REFERENCE_F{f:06d}.png')}
                                  for f in FRAMES if (out / f'REFERENCE_F{f:06d}.png').exists()],
                'R10D_actual_missing_at': [8099, 8107, 8108], 'comparisons': results,
                'reuses': ['tools/compare.py', 'qa/compare_r10d_actual.py'],
                'source_pixels_in_runtime': 0, 'local_render_calls': 0,
                'full60_motion_verified': False, 'G1': False, 'G2': False, 'G3': False}
    (out / 'COMPARISONS.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'frames': sorted({r['frame'] for r in results}),
                      'comparisons': len(results), 'private_path': str(out)}, indent=2))


if __name__ == '__main__':
    main()
