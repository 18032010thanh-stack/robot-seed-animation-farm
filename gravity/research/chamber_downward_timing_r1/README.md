# Downward-camera timing study — rejected analytic candidate

Scope: source F8266–8315, 50 frames at 30 FPS. This study is an analytic
camera-only diagnosis. It has no Blender scene, no local render, no accepted
runtime candidate and no G1/G2/G3 pass. It preserves the previously failed
combined camera/room/actor gate.

## Exactly what changed

`fit_timing.py` preserves the frozen three-state spatial camera hypothesis,
static room landmark positions, lens, filmback, rig proportions, stance and
old articulated actor controls. From F8280 to F8302 it changes one scalar in
`u = s + a*s*(1-s)`, where `s` is the retained eased time. The early camera and
both endpoint states stay unchanged. The fitted lead is
`a = 0.5361432313965051`; its allowed range was −0.9 to +0.9. The time map stays
monotone, with minimum derivative 0.4638567686034949 with respect to `s`.
This does not mean constant camera speed or a recovered original motion.

The single bounded robust least-squares solve converged after 5 evaluations.
It used 98 static-room tracking observations with patch NCC at least 0.82.
F8292 and the whole `pipe_band` track were excluded from this numerical fit.
Those source frames and details had been seen during earlier work. They are
**numerical exclusions, not globally unseen source evidence**. The patch
tracks are quantized to 2 pixels and retain compression/occlusion uncertainty.

## Measured camera effect

| Observation set | Count | Old RMS distance | New RMS distance | Old maximum | New maximum |
|---|---:|---:|---:|---:|---:|
| All static-room samples | 289 | 31.173 px | 14.615 px | 88.826 px | 35.232 px |
| Moving interval samples | 127 | 46.543 px | 21.002 px | 88.826 px | 35.232 px |
| Numerically excluded samples | 55 | 34.462 px | 15.567 px | 79.269 px | 30.905 px |

The improvement supports a timing error in the inherited camera. It does not
establish timing as the only error. The old camera/room gauge was already a
rejected hypothesis, and both its spatial path and landmark depths remain
fixed in this experiment. Early and settled camera states have exactly zero
numerical change in the analytic comparison.

## Why the old actor cannot be reused under this timing

At F8292 the old actor was evaluated without refitting. Left/right wrist
errors change from 9.08/3.65 px to 125.31/116.68 px; elbow errors change from
86.38/40.43 px to 261.62/182.32 px. The camera helps the room while exposing
large compensation in the old articulated actor controls. The ankle errors
improve to about 50 px but remain outside their stated 14 px uncertainty.
These observations reject the combined old actor plus retimed camera. They
do not identify a need to alter limb lengths.

## Conditional closest-path diagnostic

`path_timing_lower_bound.json` independently minimizes observation residual
along the same frozen spatial path at three existing training keys. It
creates no runtime keys and changes no room or source observations.

| Source frame | Closest virtual path frame | RMS distance there | Maximum point error there |
|---|---:|---:|---:|
| 8286 | 8287.504849 | 16.494 px | 29.886 px |
| 8290 | 8291.666681 | 11.807 px | 21.027 px |
| 8296 | 8296.368050 | 7.110 px | 9.583 px |

These are conditional minima for the chosen observations and frozen spatial
path. The reported maximum is the maximum point residual at the RMS-minimizing
path state; it is not a separately solved minimax bound. Nor is this a bound
on every possible physical camera/room reconstruction. Even this independent
choice of path time leaves a substantial multi-landmark residual, especially
at F8286 and F8290. More temporal controls cannot repair that frozen spatial
hypothesis by themselves.

## Preservation and next permitted work

`timing_trial_receipt.json` retains the exact hashes of all seven inputs,
all residual vectors, solver result, timing scalar and failed gates. The
existing trial and lower-bound receipts are preserved unchanged. The separate
R10 timing and R11 spatial-path studies remain rejected; their extra
parameters and evaluation budgets are not silently inherited as approval.

The next useful construction must first support a coherent camera/room gauge
from direct source evidence, including floor directions, basin geometry,
static features and planted feet. A single continuous actor path can then be
re-evaluated under that projection with fixed segment lengths and consistent
depth branches. Adding per-frame image warps, sliding feet or arbitrary
anatomical scale to absorb projection error would not resolve this cause.
Stop after bounded evidence if the monocular gauge remains underconstrained.
