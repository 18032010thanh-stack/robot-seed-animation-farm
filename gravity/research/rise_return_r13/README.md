# Gravity V1 — return R13, authored anatomy and clothing

This isolated candidate repairs the failed return R12 body construction at
the real source interval **F8144–8265**. It preserves R12 and its actual-image
review. **No visual gate is approved.**

## Observed reason for the repair

The four verified GitHub R12 actuals at 8144, 8220, 8240 and 8265 showed hard
rectangular limb bands, stepped knee turns, block-like sleeves, an overly
plain neck/chest, incorrect standing eyes and a flat final recovery foot.
The leg-bone graphics also lacked the source head/neck/junction shapes.
The evidence is recorded in `qa/phase2_rise_return_r12_actual_review.md` and
its JSON companion. This is a character-art repair, not a lighting fit.

## What changed

`profiles.py` contains source-specific cubic profiles for the connected neck,
shirt, both sleeves, arms and trousers. The observed source poses at 8144,
8220, 8240 and 8265 own the main contour families. The rising 8158/8197 and
strained 8235 states use the actual retained semantic pose controls; the
near hanging calf and sleeve have additional observed rising contours.

The old three-point mitered ribbon is absent. Biceps, elbow, forearm and
integrated folded fingers share a curved envelope. Trousers have shaped
thighs, rounded knee turns, calf fullness and cuff returns. The shirt has a
curved neck opening, force folds and the heavier source 100G stencil. The
neck adds the source sternum and clavicle marks. Warm edge fields are
bounded by their owning surface; the top neck closure sits under the native
head. The far hand is painted behind the thigh through the complete shot.

All fills and strokes are lifted onto the retained common piecewise-linear
support surface and attached to the native 58-bone actor. The native head,
perspective camera, chamber, hidden support rig and physical limb-length
construction remain the retained V1 foundation.

The final left toe plant is a separate art control from knee collapse.
Squeezed eyes begin at 8220 (8219 is still open/gritted in the source), and
the late anger mark is reduced to the source's small mark. The white leg
graphics use curved femoral heads, necks, shafts and distal condyles, placed
on a recorded head/knee/ankle chain. The source-visible femoral graphics are
drawn; a tibia outline is not invented where the source does not expose one.
The impact ring is compact and centered under the source knee contact.

## Preservation and structural proof

`preservation_receipt.json` records the exact R12 source ID and confirms that
all 38 common runtime files are unchanged. Every retained pose field and
the camera/head controls match all 122 source frames. The extra toe-plant
control affects the authored foot only, not the retained skeleton targets.

The first full-entry build was intentionally stopped before saving after
the independent continuous-contour check found a wrapped-angle flip near
the knee landing and a crossed far-hand return. The fix uses the shortest
signed joint rotation and a continuous hand envelope. The preserved
topology diagnostic records the rejected check and the final result. This
was not an appearance iteration or a local render.

`validate_native.py` performs one bounded actor/camera/art build, excluding
the unchanged chamber reconstruction. It bakes all 122 rig poses, builds
all seven art/FX keys, saves a native Blender file, reopens it and replays
every retained pose matrix plus all key-art visibility and head controls.
The detailed result is `native_receipt.json`. Neither this proof nor the
continuous-profile topology check claims a source-image match.

```sh
blender -b -t 3 --python-exit-code 1 --python research/rise_return_r13/validate_native.py -- --out /tmp/return_r13_native
```

## GitHub actual canaries

The first actual request is **8144, 8220, 8240, 8265**. The complete art-risk
set is **8144, 8158, 8197, 8220, 8235, 8240, 8265**. Use
`controller_proposal.json` with the existing controller. For each first
canary, run from `gravity`, setting `F` to that exact source frame:

```sh
blender -b -t 3 --python-exit-code 1 --python research/rise_return_r13/entry.py -- --shot rise_return --art-profile hybrid_rise_return --start F --end F --out OUT --save-scene
```

The entry permits actual rendering only in GitHub Actions. The archive
layout is the existing `outputs/volume-<sid16>` contract. It writes only
native `.blend` files and `F######.json` receipts there; each frame receipt
includes `external_reference_images: 0`, its source closure and scene SHA.
Detailed standalone receipts are restricted to build-only output.

## Remaining gates

The actual four-frame source comparisons must judge silhouette, exposed
neck, sleeve/hand ownership, pants/cuff shape, face events and chalk anatomy.
Then all seven art keys and the full 122-frame motion must be reviewed.
R12's inferred camera/depth and approximately 0.234 m maximum joint-ray fit
residual remain declared limitations. This candidate does not integrate
the separate first-shot R12 neck or R13 floor candidates and does not fix
the retained room/floor image mismatch. No source images are runtime
inputs, and no reference pixels or licensed private media are stored here.
