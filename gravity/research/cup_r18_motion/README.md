# CUP R18 — complete native41-frame diagnostic motion foundation

Use the separate inventory-corrected adapter in `research/cup_r18_cached`
for actual GitHub rendering. The native scene covers **F7954–F7994 inclusive**
(41 pictures,1.3667s at30FPS). It is not an approved CUP shot. **Physical
contact, G1, G2 and G3 remain false.** R13 stays rejected; R15 and R17 are
not merged. The five actual R12 canary states remain unchanged.

Native motion source: `3e72d822d520b4b8cb4eedd244af3bd3312886b626013bd67dfcd36766dcfe3b`.
Saved native blend: `492245cd94dcc1845f525426e0d3970d88ac9d36df08618baf44e7355a71c883`.
Inventory adapter: `70d765bd5ce940062c09751a2ffcc2e23d036d473b6209d827f7dababc220d0c`.

## What the audit found and completed

The retained R11 scene already has the full41 native rig, head, facial
visibility, bowl, garment, light and FX states. R12 deliberately replaced
its camera artwork with five refined support states and rejected other
render keys. Its `_shape` helper keys each corrective at frame−1/0,
frame/1 and frame+1/0. Consequently, all36 other integer frames had no active
corrective and fell back to the original design Basis. They were not
interpolated R12 artwork. The sparse entry's guard correctly prevented those
invalid intermediate pictures from being rendered.

R18 loads the existing frozen R12 scene, recovers each design Basis and its
actual rigid bone ownership, and calls the unchanged R12 support baker only
for the36 missing frames. It redraws no paths, creates no objects or meshes,
changes no layer offset, and does not rebuild the solved rig. Existing five
shape-key buffers are byte-identical. All56 evaluated art meshes at those
five canaries, including visibility, remain exactly equal to R12.

The same56 persistent art objects have210,675 vertices. All41 integer frames
now have total corrective weight1, with no Basis-only object. Every one of
the40 half-frame intervals also has weight1. The original render visibility
events at7958 and7969 are retained as deliberate source-timed view switches.
No crossfade or per-frame image mask was added.

## Native preservation and replay

One completion/save/reopen preparation took112.564s;
the complete initial command took127.128s. Both retained caches were hits.
The later inventory adapter reopens the identical blend in12.614s,
with zero geometry/material/animation edits and zero native scene saves.
No local render was made.

| Check | Measured result |
|---|---|
| New native art correctives |36 frames across the existing56 meshes |
| Original five canary buffers and evaluated art |Exactly unchanged |
| Whole41 retained physical/head/bowl/garment/face/FX state |Exactly unchanged |
| Retained animation owners and keyed data |237 owners; exact digest unchanged |
| Saved/reopened full evaluated art, native bones, camera and animated values |Exactly equal at every one of41 frames |
| Integer native corrective coverage |41/41; no Basis fallback |
| Half-frame corrective coverage |40/40; no Basis fallback |
| Maximum projection error against the inherited authored controls |0.033101px; a self-consistency check, not source accuracy |
| Tracked finite native camera probes |2436 across41 frames |
| Same-domain painter-order inversions at those probes |0 |
| Original47 F7975 regression rays |Exactly unchanged |
| Source raster or AI inputs |0 |

The native clothed construction has six observed garment/binding objects
with42 stored correctives each, including the pre-existing extra key. Their
evaluated corrective sum is1 throughout the41 frames. They remain hidden
from camera rays; visible cloth is the now-complete R12 body/arm art. This
coverage result does not certify garment silhouette or source likeness.

The raw `max_bone_length_difference_from_rest_m` diagnostic is approximately
75mm, inherited unchanged. The frozen native hand-marker axis is30mm while
the generic rest hand axis is105mm (`cup_r11_sequence/pose.py` and
`volumetric/character.py`). This raw rest-axis comparison is not a new link
stretch caused by R18; actual native bones are unchanged at every frame,
and the original rigid-palm/link proof remains separately preserved.

## Visible temporal risks retained for actual review

The source has a compressed approach pose at7958 followed by a fast rise
into the grasp at7959. Retained skeletal markers move by up to660.18px from
the off-screen7957 state into7958, and342.27px from7958 to7959. Source
inspection confirms the event is fast, but it does not approve the exact
native path or the compressed hand drawing. These two frames need special
attention in the actual clip.

The far hand switches from hooked caps to the frontal finger mass at7969.
Finite first-hit probes record42 owner transitions
across the shot, concentrated during the approach, hand turn and arm/neck
movement. They include temporary arm/body ownership around7970–7972 and
near-shoulder coverage entering7975. Those are diagnostic witnesses, not
certified matches to the source. No claim of zero whole-surface intersections
is made; inherited opposing-arm and physical head/bowl/hand failures remain.

Bone-marker distances to the actual bowl are stored for all41 frames.
For example, the two inner near-hand distal markers are4.69/5.01mm from
the bowl at7975 and19.66/24.68mm at7994. Early7959 distal-marker distances
span about99–360mm. These are unsigned distances from skeletal points,
not pad-surface contacts; they cannot establish a solved continuous grasp.
No contact threshold, rig pose or physical gate was relaxed.

Dense exact source inspection confirms the retained facial state kinds:

| Frames | Source and retained native state kind |
|---|---|
|7987–7988 |Open worried/neutral mouth state |
|7989 |Partial lowering lids and shallow smile |
|7990 |Very low open lids and smile |
|7991–7994 |Closed curved lids and smile |

The actual R12 brows, facial placement, head shading and neck silhouette
still differ from the source. Matching event timing does not approve their
geometry. The complete native proof preserves this existing timing without
rebuilding facial paths.

## Packaging and evidence

`native_build_receipt.json` preserves the first full41 proof, including its
legacy inherited R11 inventory fields. The correct current inventory is
explicit in its `motion_completion` and in `MOTION_AUDIT.json`. The production
proposal uses the separate cached adapter, whose frame receipts report the
actual210,675-vertex artwork and772,373 scene-owned mesh vertices. Its old
15,585-vertex R11 artwork record is moved to explicitly named provenance.
The saved native blend is unchanged by that correction.

`MOTION_AUDIT.json`, `source_motion_observations.json`, `source_closure.json`
and the full receipt record the source scope and limits. Source images and
the private expression comparison board remain outside the repository.
No actual render, dispatch, commit or push is performed here.
