# Chamber window R2 — shared upper-body contour candidate

Runtime source: `f26003aa011ba9f038f688296593f12bf20be7cb669decf7fd87cd59531258a3`.
True source range8376–8397. Frozen parent source:
`489c7d1c0ab089e94f00ecd38a409f4bcabfaeb42249b130e71b2eedbf64ac24`.
This successor preserves the actual V1 first/last failure evidence. It is a
native art repair, not a source-match pass. G1/G2/G3 remain false.

## Actual evidence and common cause

GitHub V1 actual8376 and8397 both show the same high-priority defect: a flat
near sleeve cap stops abruptly at the neck, while the far shoulder pinches
into a thick dark junction. The source has continuous curved shoulders and
an inset shirt collar. Independent closed neck/sleeve profiles and their
separate support domains created those discontinuities. The old renderer's
successful build did not validate this art construction.

Exact first/last source/native evidence is recorded in
`qa/phase2_chamber_window_actual_pair_review.md` and the earlier8397 report.
Private reference images are analysis only; no reference pixels enter runtime.

## Shared native repair

`profiles.py` owns one source-specific left and right cubic neck-to-shoulder
boundary. Sleeve caps consume the same segments. One final outer stroke owns
each neck/shoulder edge; sleeves no longer add a closed flat top seam. The skin
extends beneath the shoulders, while the inset curved shirt collar owns its
own visible inner edge. Caps, shirt and neck use the same body support/facet
field in this fixed-pose frontal shot. Forearm artwork and its arm ownership
remain exactly the frozen implementation.

The source outline is not merely a rounded rectangle. The new caps taper into
curved deltoid/upper-arm sides, asymmetric cuff curves and the existing folds.
A sampled topology guard found zero proper self-crossings in all four closed
profiles. That is an implementation guard, not an image-quality score.

The head skin circle, shadow and placement are retained. The late brow cubic
handles are flatter, and a native pupil highlight is clipped inside the eye
before the upper lid is drawn. The lid therefore owns the source-observed
late white crescent. The eye opening/blink, mouth event and camera timing stay
in the frozen controls. The stencil100G is rebuilt as heavy chamfered split
zero shapes and a source-specific1/G rather than thin segmented bars. The
shirt clips those editable native paths.

## Preservation and scope

The stage, room artwork, window geometry, glass diagonals, mop geometry,
lights, renderer,58-bone target construction and all22 camera/mop controls
are imported from the exact frozen V1. Source identity verifies every frozen
file against its original hash before building. No shared production runtime
or frozen candidate is edited. `verify_preservation.py` compares the actual
V1 saved scene with the new native proof without rendering.

The retained whole-image limitations remain visible: simpler room wear,
different floor marks, bright/hard glass diagonals, dome-like mop cap and weak
cool scalp/neck rim. This art repair does not change or conceal those issues.
The new contour, logo weight and expression must still be judged in actual
GitHub first/last stills and motion before acceptance.

## Dispatch

First actual canaries:8376 and8397. Root owns publication and dispatch.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/chamber_window_r2/entry.py -- \
  --shot chamber_window --art-profile hybrid_chamber_window \
  --start 8376 --end 8376 --out OUT --save-scene
```

Images are refused outside GitHub Actions. Build-only supports contiguous
native art ranges and--verify-reopen. Actual archive output follows
outputs/volume-<sid16> with F######.json and.blend only, and embeds the structural
receipt plus external_reference_images:0 in each F receipt. Local native build
proofs are not actual image or continuous-motion passes.


## Native build and saved-scene replay

One full 22-frame build saved and reopened the native scene in Blender 4.3.2.
Build time was 153.407706807 seconds. All 22 × 58 bone matrices replayed with
zero measured difference. Maximum artwork reprojection error was
0.0001400571 design pixels; maximum relative artwork-area error was
5.959284e-13. There were zero reference images and zero local render calls.
These checks establish saved native state, not appearance or motion quality.

The exact build receipt is `native_receipt.json`, SHA-256
`0fb13cdffff27919379a2a9dff1f818986c0e40e4f5b9f064d444a3b156fb3c7`.
The private full-range Blender proof has SHA-256
`50178ec99d20596fa732f34daca099d8043413752c6822358f00bfee1d9a5834`.
Its unchanged inherited generic sparse-art warning is superseded by the
explicit art_frames list containing all 22 frames; continuous rendered
motion is still unverified.

### Preservation result and its limits

The strict raw-geometry check against the actual V1 GitHub saved scene
**failed** for 5 of 614 non-art mesh/curve owners. The original failed receipt
is retained as `preservation_strict_hash_receipt.json`; it is not relabelled
as a pass. The bounded diagnostic classified those differences:

- 609 owners have identical raw geometry bytes.
- The mop cap and its outline have identical vertex coordinates and identical
  cyclically canonicalized polygon faces. Their surface is unchanged; raw
  polygon/loop ordering differs.
- Three camera-hidden native support meshes have unchanged topology/material
  indices but nonidentical local coordinates. Maximum differences are
  0.394225 mm for GravityNail3.R, 0.004172 mm for GravityNail4.R and
  0.0000298 mm for GravityTorsoNeck. Their camera visibility remains off, but
  they still contribute to native support/shadows. No pixel equivalence is
  claimed for them.
- Across all 22 frames, the 618 retained object/camera/rig/mop states differ
  by at most 3.576279e-7 in their stored transform values; visibility and
  renderer settings are unchanged.
- All 39 frozen V1 dependency hashes remain identical. No runtime change or
  rebuild was made to suppress these diagnostics.

`preservation_receipt.json` reports the classified result. The two detailed
JSON diagnostics preserve the measured coordinate and canonical topology
facts. The first/last actual canaries still decide whether the bounded art
repair is an improvement, and G1/G2/G3 remain false.
