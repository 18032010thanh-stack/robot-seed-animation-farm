"""Collect four real R11 keys; image operations are QA only, never scene inputs."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from compare import still


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    snapshot = ROOT / 'outputs/source-snapshots/wide-r11-integrated-a'
    frozen = json.loads((snapshot / 'SOURCE_FREEZE.json').read_text())
    sid = frozen['source_sha256']
    output = ROOT / 'outputs/compare-r11-integrated'
    output.mkdir(parents=True, exist_ok=True)
    actuals = []
    for frame in (8058, 8089, 8098, 8117):
        ref = ROOT / f'private_reference/qa/r08_motion/SOURCE_F{frame:06d}.png'
        native = ROOT / f'outputs/local-r11-integrated/frame_{frame:06d}.png'
        receipt = snapshot / f'outputs/native-{sid[:16]}/F{frame:06d}.json'
        rec = json.loads(receipt.read_text())
        assert rec['source_sha256'] == sid and rec['png_sha256'] == sha(native)
        assert rec['external_reference_images'] == 0 and rec['native_cached_background']
        shutil.copyfile(ref, output / f'REFERENCE_F{frame:06d}.png')
        still(Path('unused_source_already_extracted'), native, frame, output)
        a, b = Image.open(ref).convert('RGB'), Image.open(native).convert('RGB')
        assert a.size == b.size == (1920, 1080)
        for label, box, scale in (
            ('BODY', (710, 260, 1280, 745), 1),
            ('CONTACT', (760, 600, 1060, 760), 2),
            ('UPPER_FX', (650, 85, 1280, 490), 1),
        ):
            crops = [im.crop(box) for im in (a, b)]
            w, h = crops[0].size
            board = Image.new('RGB', (w * scale * 2, h * scale + 30), '#111624')
            draw = ImageDraw.Draw(board)
            for i, crop in enumerate(crops):
                board.paste(crop.resize((w * scale, h * scale), Image.Resampling.NEAREST), (i * w * scale, 30))
                draw.text((i * w * scale + 6, 8), f'{"SOURCE" if i == 0 else "BLENDER R11 / NOT FINAL"} F{frame:06d}', fill='white')
            board.save(output / f'{label}_F{frame:06d}.png')
        actuals.append({'frame': frame, 'receipt': str(receipt.relative_to(ROOT)),
                        'receipt_sha256': sha(receipt), 'png_sha256': sha(native),
                        'source_sha256': sid, 'build_seconds': rec['build_seconds'],
                        'render_seconds': rec['render_seconds'], 'mesh_objects': rec['mesh_objects']})
    direct_path = ROOT / 'outputs/local-r10-w5/frame_008098.png'
    cached_path = ROOT / 'outputs/local-r11-integrated/frame_008098.png'
    direct = np.asarray(Image.open(direct_path).convert('RGBA')).astype(np.int16)
    cached = np.asarray(Image.open(cached_path).convert('RGBA')).astype(np.int16)
    delta = np.abs(direct - cached)
    mask = np.ones(delta.shape[:2], dtype=bool)
    mask[80:840, 640:1260] = False  # Exclude the changed native actor, contact and FX.
    maximum = delta[:, :, :3].max(axis=2)
    y, x = np.unravel_index(np.where(mask, maximum, -1).argmax(), mask.shape)
    box = (max(0, x-65), max(0, y-65), min(1920, x+66), min(1080, y+66))
    crops = [Image.open(p).convert('RGB').crop(box) for p in (direct_path, cached_path)]
    w, h = crops[0].size
    board = Image.new('RGB', (w*6, h*3+30), '#111624')
    draw = ImageDraw.Draw(board)
    for i, crop in enumerate(crops):
        board.paste(crop.resize((w*3, h*3), Image.Resampling.NEAREST), (i*w*3, 30))
        draw.text((i*w*3+6, 8), 'W5 DIRECT' if i == 0 else 'W5 NATIVE CACHE', fill='white')
    board.save(output / 'CACHE_W5_MAX_DIFFERENCE.png')
    report = {'source_sha256': sid, 'actuals': actuals,
              'temporal_shift_frames': 0, 'render_inputs_from_reference': 0,
              'cache_comparison': {'direct_png_sha256': sha(direct_path),
                'cached_png_sha256': sha(cached_path), 'excluded_rectangle_px': [640,80,1260,840],
                'pixels_compared': int(mask.sum()), 'mean_abs_rgba': delta[mask].mean(axis=0).tolist(),
                'max_abs_rgba': delta[mask].max(axis=0).tolist(), 'max_at_px': [int(x),int(y)],
                'pixels_max_channel_difference_gt20': int(((maximum > 20) & mask).sum()),
                'pixel_max_channel_percentiles_90_99_99_9_99_99': np.percentile(maximum[mask], [90,99,99.9,99.99]).tolist()},
              'status': 'COLLECTED_NOT_VISUALLY_REVIEWED',
              'limits': 'Foreground differs from the earlier direct W5 key and is excluded. Numeric diagnostics do not assign graphics, motion or final PASS.'}
    (output / 'INTEGRATION_EVIDENCE.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
