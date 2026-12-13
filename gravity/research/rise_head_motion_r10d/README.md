# R10D isolated shared head motion candidate

This continues the approved AI V1 execution. It changes one early RISE head
phase shared by the authored drawing and the native rig. Production runtime
is unchanged by this directory. No local Blender render or reference-image
input is used.

## Reason and evidence

The actual R10M full60 review found that F8066's head had descended about
8.58 full-resolution pixels less than the source relative to F8058. The
source and native sleeve/chest movement differed by only1–2 pixels and the
window by1 pixel. The independent evidence is
`qa/r10m_early_head_motion_diagnostic.json`; the complete actual review is
`qa/r10m_rise_independent_motion_review.json`.

The original `wide_layout` and `_rise_targets` use a shared-shaped smoothstep
between F8058 and F8074. A shorter easing window was investigated and rejected:
it fitted F8064/F8066 but reached the final position too early and worsened
F8070. The frozen candidate keeps the original easing and adds one localized
phase pulse centered at F8066. Its amplitude and width are fitted to F8064 and
F8066. A monotonicity constraint prevents the head from moving backward.

## One control for drawing and rig

`rise_head_track.py` is pure Python and imports only `math`. Both candidate
modules call `source_head_xy(frame, baseline_xy)`. For the early interval,
with `u=(frame-8058)/16`, the shared phase is:

```
u*u*(3-2*u)
+ amplitude * sin(pi*u)**2 * exp(-0.5*((frame-8066)/sigma)**2)
```

The fixed endpoints are `(526.5,181.5)` and `(534.75,198.0)` in the retained
960×540 source design space. The caller's exact values are returned at
F8058, F8074 and outside the early interval. Radius, camera, expressions,
root, torso targets, arms, feet and later motion remain with the baseline.

The drawing formerly reused head `dx/dy` to warp its torso. The candidate
therefore carries `HeadMotionDelta` in its controls and subtracts that delta
from the existing body warp. The whole head, curl and face use the corrected
Skull. The existing neck bridge intersects that same corrected head. It
does not move only the face or move the torso to conceal the discrepancy.

`character_native.py` is an isolated copy of the R10C drawing with those
control changes. `volumetric_character.py` is the corresponding isolated rig
copy. The two `baseline_*.py` files preserve their exact prior sources.
`integration.patch` describes the small changes for root integration;
copy the pure helper to `gravity/rise_head_track.py` at the same time and
include it in both driver source closures.

## Source validation and its limits

The measured points are high-contrast inner head-outline arcs, excluding the
curl attachment. They are compared as displacement from F8058 so static
source/native outline bias is removed. These circles are motion diagnostics,
not measurements of head anatomy. Existing source head anchors carry about
2 design pixels of uncertainty.

| Frame | Role | Prior 2D error, design px | Candidate prediction, design px |
|---|---|---:|---:|
| 8062 | Earlier validation | 0.460 | 0.431 |
| 8064 | Parameter fit | 2.062 | 0.583 |
| 8066 | Parameter fit | 4.791 | 0.278 |
| 8067 | New numerical validation | 4.202 | 0.425 |
| 8068 | Model-selection validation | 2.763 | 0.563 |
| 8069 | New numerical validation | 1.488 | 0.605 |
| 8070 | Model-selection validation | 0.143 | 0.177 |
| 8074 | Protected endpoint | 0.831 | 0.831 |

F8068/F8070 were excluded from parameter optimization, but they were used to
reject the shortened-ease family. They must not be described as blind
holdouts. F8067/F8069 numerical coordinates were inspected only after the
parameters were frozen; their source video images had already been reviewed.
The validation checks horizontal position, vertical position and measured
arc radius. No radius control or local head arc was changed.

`measure_source.py` reads private exact source/native PNGs and writes
`source_measurements.json`. `reproduce_phase_fit.py` uses only the two
training rows and verifies that the result reproduces the frozen helper.
It never rewrites the helper. All candidate positions in those receipts are
predictions, not new render results.

## Native proof and integration boundary

`check_candidate.py` builds the candidate in Blender without rendering. It
checks all60 rig/camera poses, early17 native art states, body-control
preservation, head radius, finite geometry, inverse skinning, source-plane
reprojection, neck overlap, native visibility and saved-file replay. It
reloads the saved `.blend` with scripts disabled and replays native keys
without a pose setter or art rebuild. The result is recorded separately in
`native_motion_receipt.json`.

The completed build contained 17 native art states with 1,578,753 finite
evaluated vertices. Its initial post-reload visibility check had a checker
frame-selection error: the pose replay left the scene at F8058 while a later
loop compared another frame's expected objects. The saved scene was retained.
`reload_saved_candidate.py` then read that exact scene, set each inspected
frame explicitly, and verified all60 forward/reverse rig and camera poses,
the17 art states, and60 head/neck control intersections in10.43 seconds.
The maximum bone-head error was7.44e-7m; minimum head/neck overlap was1.422
design pixels. The saved scene hash remained unchanged. The checker error
and corrected verification are recorded in
`checker_frame_selection_error.json`; no candidate control was changed to
make the check pass, and no art was rebuilt for that verification.

This proof uses the R10C art baseline plus this head change. The already
preserved R10D garment candidate and the root-owned floor candidate remain
separate. Their earlier receipts are not a combined approval: the R10D
garment receipt deliberately preserved the old head. Root must check the
integrated source, neck/cloth interaction and actual GitHub canary again.

G1, G2 and G3 remain open. These numerical checks do not certify visible
neckline quality, source likeness, contact shadows, full60 art playback,
audio or production expansion.
