# Gravity V1 RISE R12 — native neck contact

**Source ready for a bounded GitHub canary; no visual approval.** This
isolated candidate follows the actual seven-key R11 review recorded in
`actual_r11_review.json`. Frozen R11 and Return R12 are unchanged.

## Actual evidence and repair

The R11 native frames 8098, 8099, 8107 and 8108 show a warm U immediately
under the chin, while the exact source has a dark, closed neck junction.
R10E already had incorrect warm chips there. R11 reduces the measured warm
pixel area and brightness but leaves the wrong visible feature. Its dark
far-return contour also retracts away from the unchanged sleeve, exposing
a squared patch of room at full-resolution pixels (1081,565) and (1090,564)
in frame8098. The saved R11 scene confirms absent actor coverage there.
Existing overlapping surfaces have correct depth order at the tested rays.

The new correction changes the actual neck and return geometry. Once the
retained head compresses the cloth chart, the inner neck fold tucks inside
the head's silhouette. The existing head geometry then occludes the warm
pigment. The far return restores dark connected fabric at the same contact.
Its unchanged far sleeve still owns the outer shoulder edge. The reflection
material retains exactly the R11 strength; this is not a light-gain change,
timestamp visibility switch or source-image patch.

The compression chart is open below design head-bottom269.75 and closed
at273.50, with smooth interpolation. Source8077,8080,8087 and8092 show the
exposed return closing. Source8111,8114 and8117 show that it stays closed;
using only the older body-warp neck gap would falsely reopen it. This is
an authored pose corrective, not a claim to have measured hidden anatomy
or simulated cloth mechanics.

Open R11 states are retained. Their dark border is now present, but their
upper U proportions/material softness and lower seam still differ from the
source. The room/floor, pose, camera, head drawing, hands, legs, front hem,
finite underside return and outer far-sleeve rim are untouched. This
candidate does not claim to solve those retained visual discrepancies.

## Dispatch

From `gravity/`, use the same strict retained native route:

```text
blender -b --python research/rise_r12_neck_contact/entry.py -- --shot rise --art-profile hybrid_rise --start 8098 --end 8098 --out {out} --save-scene
```

Frozen source identity:
`067c68c1438982c1c1e38a643cb68d4b89c5a6014d3ec4fd02196a7855c9ed42`.

The complete 40-file runtime closure is in `source_closure.json`. The
archive remains `outputs/volume-067c68c1438982c1c/` with the existing native
frame receipts and saved scene. Root owns commit, dispatch and promotion.
The first canary is **8098**. The original seven risks are
**8058,8066,8070,8098,8099,8107,8108**; **8117** is an additional late
reopening holdout. Actual images must be compared against both R11 and
the exact private source before any full60 render or propagation.

## Meaningful build-only validation

`validate_native.py` builds all60 native rig poses, checks every section
contour and the unchanged hem/return, then saves/reopens eight native art
states. Blender4.3.2 completed this in48.33seconds with58bones, zero pose
matrix error, no external images and zero render calls. The retained
covered neck-cap crossing is reported as a baseline condition; no new
crossing is accepted. The proof is `native_receipt.json`.

`validate_contact.py` checks the actual saved geometry, not just generated
control points. In the closed8098 state, all161 sampled upper-pigment
triangle centroids are behind the opaque head fill. The8117 holdout has
194/194 behind the head. The8058 open state has0/138 behind the head, so
the original visible return remains. Both observed squared-notch rays now
hit the dark body return. The lower probe(1087,589) still has no actor hit;
this bounded fix does not claim every lower seam discrepancy is repaired.
The minimum sampled head occlusion margin is about0.404mm. These are
geometry diagnostics, not pixel/shader equivalence or a visual gate.

```text
blender -b --python research/rise_r12_neck_contact/validate_native.py -- --out {proof_dir}
blender -b --python research/rise_r12_neck_contact/validate_contact.py -- --blend {proof_dir}/RISE_R12_RISK_KEYS_BUILD_ONLY.blend --out {proof_dir}/contact_geometry_receipt.json
```

Only GitHub Actions may render. This folder adds zero approved final
frames. G1, G2 and G3 remain false; full motion and final assembly remain
outside this canary's evidence.
