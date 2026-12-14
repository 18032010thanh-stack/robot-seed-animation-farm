# Gravity V1 — actual RISE return F8144–8265

**SOURCE_READY; not visually approved.** This isolated candidate implements
the real 122-frame return shot. It does not extend or retime the earlier
F8058–8117 crouch and does not modify the frozen `rise_r11_art` candidate.

## Implemented native components

- The retained V1 native chamber, perspective camera construction, 58-bone
  actor, semantic nonplanar illustration support, inverse skinning and
  bounded scalar warm-edge fields are reused.
- Actual 122-frame source head coordinates are recorded as numerical
  controls. Nine background similarity measurements supply this shot's own
  zoom, shift and slight roll. These measurements contain no source pixels.
- New semantic controls and closed limb, clothing, hand and neck contours
  implement the crouch return, rise, standing strain, knee collapse around
  F8238–8240 and renewed effort at the end. They are source-shot cleanup
  states attached to the actual rig, not a general 360-degree character view.
- The existing native head silhouette, pigment fields and chalk system are
  reused. New face events include tired/neutral eyes and mouth, gritted
  strain, squeezed eyes, tears, a brief wide-eye reaction, then recovery.
- Native leg-bone graphics follow the new pose. The separate long-bone
  explanation assembles, bends, breaks and falls, with x50/x30/arrow events.
  The short flash and ground-supported contact rings are native geometry
  and materials. The 100G print reuses the retained broken-bar proportions.
- The entry records exact source frames, rejects frames outside 8144–8265
  and rejects actual rendering outside GitHub Actions.

## Risk request

Use **8144, 8158, 8197, 8220, 8235, 8240, 8265**. These cover the return crouch,
exhaled rise, renewed strain, standing alignment, tears/flash, actual knee
impact and final renewed effort. They are a structural and visual canary;
they do not constitute the 122-frame motion proof.

Run from `gravity`:

```sh
blender -b --python research/rise_return_r12/entry.py -- --shot rise_return --art-profile hybrid_rise_return --start 8144 --end 8265 --frames 8144,8158,8197,8220,8235,8240,8265 --out /tmp/rise_return_keys --save-scene
```

For parallel GitHub batches, use each frame as both `--start` and `--end`
and omit `--frames`. Each process still bakes the same 122-frame rig and
camera scope, then constructs only the requested native art/FX states.
Omit `--frames` for an actual continuous requested range. The durable scene
and frame receipts go to `outputs/volume-<source-id-prefix>/`.

## Native structural replay

`validate_native.py` builds all 122 rig/camera keys and the seven risk art/FX
states, saves the real `.blend`, reopens it, then verifies matrix replay,
head projection and exclusive state visibility. It never renders:

```sh
blender -b --python research/rise_return_r12/validate_native.py -- --out /tmp/rise_return_native_check
```

The recorded Blender 4.3.2 replay passed in 35.94 seconds: 58 bones,
zero external image inputs, zero render calls, zero saved-pose matrix error,
and maximum head control reprojection error below 0.00034 design pixels.
Fixed limb lengths are conserved within 0.000026 m. The complete exact source
closure and SHA are in `source_closure.json`; evidence and per-frame values
are in `native_receipt.json`.

The first full-entry build completed retained room construction and all 122
pose keys before an empty-space support-grid guard rejected a single union
bound spanning both standing and crouched poses. The correction now derives
each support bound from its actual emitted contours. The bounded seven-key
saved/reopened replay passed with that correction. This replay deliberately
does not repeat the expensive unchanged chamber rebuild.

## Open limits and required actual review

**G1, G2 and G3 remain false.** No image or motion match is claimed.
The observed head-circle fit and background similarity are useful controls,
not recovery of original anatomy or the original 3D camera. Authored hidden
joint depths remain inferred. Fixed-limb ray fitting has a maximum residual
of about 0.234 m; this is retained explicitly for review, not concealed by
bone stretching. New body, hands, pose silhouettes, warm boundaries,
depth/occlusion, floor contacts and explanatory timing require actual
GitHub source comparisons before promotion. Only seven native art states
were structurally replayed; full 122-frame visual continuity is still gated.

The original video and all source-containing private analysis images remain
outside this folder and are never runtime inputs or repository assets.

## Archive packaging revision

The current source identity is `7b70e01cda8b3c3b9554bcc9aeca716d61c7d26d65c59abb51992d239d728402`. Its entry uses the existing
`outputs/volume-<source-id-prefix>/` archive contract and writes only allowed
frame receipts and saved scenes there. Actual frame receipts include the
structural/validation context, `external_reference_images: 0` and the saved
scene hash when applicable. A standalone `native_receipt.json` is produced
only by build-only execution.

This revision changes packaging only. The preserved `native_receipt.json`
belongs to the previously built source `ff874929638cb266e85c1650f436674f92378c82baa5f6eb8458f6d6c5cdca66`. It has not been
rewritten to claim a new Blender replay. `packaging_revision.json` records
that original receipt hash, both source identities, the entry-only change
and successful `py_compile` validation. No geometry, pose, illustration,
FX, camera or other runtime source changed, and no Blender rebuild or
render was run for the packaging revision.
