"""Exercise the frozen R12 actor/art validator at every source picture.

No runtime art, pose, material, scene builder or render guard is modified.
This expands construction coverage only. It does not build the shared room
or full-scene FX and cannot pass image or motion quality.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
VALIDATOR = GRAVITY / 'research/rise_r12_neck_contact/validate_native.py'


def main():
    spec = importlib.util.spec_from_file_location('frozen_r12_validator', VALIDATOR)
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    validator.VALIDATION_FRAMES = tuple(range(8058, 8118))
    validator.main()
    args = sys.argv[sys.argv.index('--') + 1:]
    out = Path(args[args.index('--out') + 1])
    receipt_path = out / 'native_receipt.json'
    receipt = json.loads(receipt_path.read_text())
    assert receipt['native_frames'] == list(range(8058, 8118))
    assert receipt['hybrid']['full_art_animation_complete'] is True
    assert len(receipt['saved_replay']) == 60
    assert max(x['saved_pose_matrix_max_error'] for x in receipt['saved_replay']) == 0
    assert receipt['render_calls'] == 0
    old = out / receipt['saved_blend']['name']
    new = out / 'RISE_R12_FULL60_ART_BUILD_ONLY.blend'
    old.rename(new)
    receipt['saved_blend']['name'] = new.name
    receipt['coverage_extension'] = {
        'source_runtime_unchanged': True,
        'validator': VALIDATOR.relative_to(GRAVITY).as_posix(),
        'exact_native_art_states': 60,
        'complete_shared_room_or_fx_scene': False,
        'actual_motion_or_visual_approval': False,
        'scope': 'All60 native illustrated actor states and58bone saved replay only',
    }
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print('RISE_R12_ALL60_ART_PROOF ' + json.dumps({
        'frames': 60,
        'saved_blend_sha256': receipt['saved_blend']['sha256'],
        'build_seconds': receipt['elapsed_seconds'],
        'render_calls': 0,
        'G1': False, 'G2': False, 'G3': False,
    }), flush=True)


if __name__ == '__main__':
    main()
