# Gravity V1 — frontal chamber window, F8376–8397

**Source ready for first native GitHub canaries; not visually approved.**
This is the actual22-frame PART05_003 exchange through the chamber window.
It does not retime the first RISE shot or reuse the failed downward-camera
path. Frozen RISE R11, neck-contact R12 and Return R12 remain unchanged.

## Implemented scene

The frontal child reuses V1's round head boundary, cropped curl, broken100G
letter forms, native Canvas and58-bone skinned depth support. The new view
has its own closed frontal neck, torso, sleeves, arms, cool head crescent,
pupils, brows and mouth. Six actual source head measurements provide the
small dolly and translation controls. The camera retains V1's fixed viewing
pitch; native cleanup uses the observed circle scale over the real support
surface. Every fill, line and facial surface uses the same triangulated
support facets, avoiding the coarse-fill/dense-stroke depth inconsistency.

The static chamber is real geometry: connected wall/floor planes carrying
V1's native procedural paint and loss helpers, plate seams, gravity mark,
pipe volumes, valve details, floor paving/cracks and a thick observation
window. Diagonal reflection ribbons are native meshes on the front glass
plane. They move with that pane's real parallax. The wooden mop shaft and
dark cap are closed native volumes with the retained V1 NPR materials and
outline construction; their22-frame trajectory is independent of the child.

The window has a stepped lower sill. A single sloping bevel initially cut
the source-visible shirt/forearms at designy520; saved-scene ray checks
caught this before rendering. The recessed lower band now sits behind the
child and connects to a forward return at the lower aperture edge. Five
closed reveal sections form the full native frame. This is an inferred
construction consistent with observed occlusion, not recovered original
architecture.

The actual events are implemented: the cap rises to the window, a contact
spark appears near8386, the cap falls with a fading ring, the brows relax,
the eyes blink around8391–8392 and the mouth opens near8388–8389. During
the blink the upper lid descends toward a slightly raised lower lid. The
camera, rig and prop have keys for all22source frames; the local proof has
four native art states only.

## Frozen source and dispatch

Source identity:
`489c7d1c0ab089e94f00ecd38a409f4bcabfaeb42249b130e71b2eedbf64ac24`.

The exact runtime hashes are in `source_closure.json`. From `gravity/`:

```text
blender -b --python research/chamber_window_v1/entry.py -- --shot chamber_window --art-profile hybrid_chamber_window --start 8376 --end 8376 --out {out} --save-scene
```

The strict live archive remains
`outputs/volume-489c7d1c0ab089e94/`, containing only allowed native frame
receipts and `.blend` files. Every frame receipt declares zero external
reference images. The detailed standalone receipt is written only for a
build-only invocation. Root owns commits, dispatch and visual promotion.

First source/render comparisons: **8376** and **8397**. Additional risks:
**8386** (mop/contact spark) and **8392** (blink/open mouth/drop ring).
The full motion range is **8376–8397** and remains unrendered.

## Native validation

Blender4.3.2 built four native states, saved and reopened the actual scene.
The58-bone pose matrices replay with zero error. The maximum checked head
control projection error is0.000175designpixels, and the maximum checked
mop control projection error is0.000103designpixels. These check control
and geometry consistency; they are not visual similarity scores.

`saved_ownership_receipt.json` checks twelve actor/window rays at8376 and
8397. The shirt, forearm and head probes all encounter native actor geometry
before the window. Glass transparency and final pigment still need actual
rendered inspection. No image, source frame, audio or external asset is
loaded into Blender. No local render call was made.

```text
blender -b --python research/chamber_window_v1/entry.py -- --start 8376 --end 8397 --frames 8376,8386,8392,8397 --out {proof_dir} --build-only --save-scene --verify-reopen
blender -b --python research/chamber_window_v1/verify_saved_ownership.py -- --blend {proof_dir}/chamber_window_8376_8397_animated.blend --out {proof_dir}/ownership.json
```

Metric chamber depths, the window construction and unseen lower anatomy
are hypotheses. The frontal cleanup, head crescent, glass/paint balance,
prop shape, camera parallax and continuous expressions all require exact
source comparison. Sparse native states do not establish a22-frame motion
pass. G1, G2 and G3 are false; this folder adds zero approved final frames.
