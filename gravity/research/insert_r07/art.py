"""Continue the retained native insert artwork, without changing its other parts.

This is the bounded near-wrist correction identified in the actual N9 audit.
It is authored surface geometry, not a source-image mask.  The full N9 drawing,
including its head timing, chalk, clothing, floor and late hand, is retained.
"""
from copy import deepcopy
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "gravity_insert_retained_n9", ROOT / "qa/reproposals/closeup_r06n9.py")
BASE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BASE)

# The lower strip remains one complete surface behind the wrist.  Its upper
# left return was 1--1.5 design pixels left of the observed source boundary.
# Adjust the existing curve rather than adding a floating patch or finger.
BASE.N9_FINGER_8126 = deepcopy(BASE.N9_FINGER_8126)
BASE.N9_FINGER_8126[0][3] = (146.1, 122, 151.0, 128, 155.8, 134.2)


def joint_domains(frame):
    phase = BASE._n_key(frame, [[0.], [1.], [0.], [0.], [0.]])[0]
    gray_old = [170.5, 124, (170.4, 126, 170.8, 129, 172, 130),
                (175, 131.5, 183, 133, 190, 134),
                (198, 135, 207, 136, 215, 136.5),
                (230, 120), (170.5, 120), 'Z']
    gray_target = [170.5, 124, (171, 127, 167.8, 132, 167, 134),
                   (169.7, 136.3, 175, 139, 180, 140),
                   (187, 140, 200, 138.7, 215, 136.5),
                   (230, 120), (170.5, 120), 'Z']
    dark_old = [160.5, 124, (160, 128, 159.8, 131.5, 159.8, 133.5),
                (163, 137, 167, 140, 171, 141.5),
                (173, 142.5, 175, 143, 177.5, 143.5),
                (190, 146, 202, 146.5, 215, 147),
                (230, 120), (160.5, 120), 'Z']
    # The real wrist occludes the narrow gray strip through y136--140, then
    # turns back to reveal its lower fragment.  Keep gray and dark domains
    # independent; an offset outline cannot express this ownership change.
    dark_target = [160.5, 124, (160.5, 128, 155.4, 132, 155.4, 135.2),
                   (155.4, 138.2, 158.6, 140.5, 164.5, 144.5),
                   (168, 147, 171.5, 149.4, 177.5, 149.5),
                   (188, 149.3, 202, 147, 215, 147),
                   (230, 120), (160.5, 120), 'Z']
    transform = BASE._n9_joint_transform(frame)
    return (BASE._map_path(BASE._mix_paths(dark_old, dark_target, phase), transform),
            BASE._map_path(BASE._mix_paths(gray_old, gray_target, phase), transform))


BASE._n9_joint_domains = joint_domains
draw_closeup = BASE.draw_closeup

