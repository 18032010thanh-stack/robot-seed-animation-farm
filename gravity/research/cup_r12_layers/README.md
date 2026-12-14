# CUP R12 — native curved-support layer repair

This is a bounded repair of a defect observed in the actual GitHub F7975
render, not a new character, contact solver or full-shot approval. The
actual review and original ray diagnostic are preserved in
`research/cup_r11_review/`. No reference image is included in these files.

## What changed

The R11 fill meshes used large triangles, while their outlines used much
smaller triangles. Lifting both onto a curved depth field produced different
linear approximations of that field. The 0.018 mm painter step could not
prevent the shirt's upper outline from appearing through the later neck
fill, or several forearm outlines from appearing through later shading.

R12 subdivides long native triangles before applying the same curved support
field. The maximum edge is 8 half-resolution design pixels for the body and
arms, and 4 for the hands and hooked-finger variant. It then applies a
0.4 mm painter step centered within each semantic domain. The maximum
ordering-offset change relative to R11 is **2.101 mm**, below an enforced
2.5 mm bound. The global character translation remains **0.0 m**.

The existing authored paths, palettes, hand view controls, body controls,
actual rig, head geometry and normal field, bowl, camera, room and physical
FX are retained. Added vertices refine the curved support; they do not
trace a source image. The repair uses native nonplanar armature-bound meshes,
without raster textures or a compositor character card.

The resulting art consists of the same 56 persistent objects, now with
70,225 triangles and 210,675 vertices. This is a deliberately bounded
five-key diagnostic candidate. It does not introduce a separate object bank
for every frame.

## Verified scope and result

Frozen R12 source:
`04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4`.
Its closure contains 86 files, including all 83 dependencies of the frozen
cache adapter and the three R12 Python modules.

One native art build used the already validated full41 cache. It took
17.45 seconds including save/reopen verification, performed **zero new
full41 construction builds**, and made **zero local render calls**.

| Verification | Result |
|---|---|
| Actual F7975 ray locations | All 47 queried |
| Points with inverted same-domain painter order | 15 before; 0 after |
| Largest reversed depth | 24.204 mm before; 0 after |
| 2D overlap coverage at those 47 locations | Exactly unchanged |
| Saved/reopened ray regression | Same result; pass |
| Art states authored and replayed | F7962, F7969, F7975, F7990, F7994 |
| Saved/reopened sampled artwork error | 0.0 m at all five keys |
| Bone/root/camera matrix replay error | 0.0 at all five keys |
| Art/face visibility and every component-scene frame | Equal at all five keys |
| All evaluated vertices of protected head, bowl and both construction hands | 0.0 m change at all five keys |
| All protected pose bones, root, camera and lens | 0.0 change at all five keys |

The exact saved scene SHA256 is
`d3797f03b3033da05ac4b63bcd414901e6ef57d9958eb00be72bedb6f75315f6`.
The published artifact copy is 21,530,215 bytes and retains these exact bytes.

`native_layer_depth_receipt.json` records the evaluated depth evidence,
unchanged coverage, preservation and replay checks. The complete build
receipt is `native_build_receipt.json`. These are construction/replay
results; **G1, G2 and G3 remain false until their actual visual gates pass**.

## Runtime and cache binding

The frozen full41 source remains
`5bda8a4e99e7adee3c7fafc7ca0dc72e90ec125dc5b9809e0f10da0057e9e126`.
The frozen cache adapter remains
`3b5a6c3904b25ab476a0c7f4a88290cc40d89ead79d99651f0d1e51260eb204f`.
Neither was edited. R12 reuses that adapter's strict source, Blender 4.3.2
build, native scene and payload checks. On a cold GitHub runner the frozen
adapter prepares its full41 native scene once, outside uploaded outputs.
R12 then prepares its five-key art once; later commands in the same runner
batch reuse the saved R12 scene.

The additional import-time input previously missing from the old 80-file
closure remains explicitly bound:

| Input | SHA256 |
|---|---|
| `research/cup_solver_r06/source_targets.json` | `88963b0f86c85348c8755555e8984b2aebd60937397f2f6456fceeff222405e8` |

It is numeric target data, not source pixels. R12 includes the file in its
complete identity and receipts. Caches are bound to the full R12 source
closure, the base saved scene SHA256, Blender version/build, R12 saved scene
SHA256, native object inventory and all payload hashes. Invalid caches are
rejected. Both base and candidate preparation intermediates remain outside
the Gravity project and uploaded `outputs`.

All opens use `use_scripts=False`. Every component scene, including the
foreground steam scene, receives the requested source frame before capture
or rendering. Art uses render visibility only; animated viewport exclusion
is avoided because it previously caused stale evaluated meshes.

The artifact directory is `outputs/volume-04c81eab9a6288c1`. It contains only
native `.blend` and `F######.json` payloads. The scene is copied byte for byte,
so repeated sparse commands do not produce `.blend1` files. Receipts include
`external_reference_images: 0`, base and adapter source identities, the full
new closure, explicit sparse art scope and failed/unknown quality gates.
No archive or local-render guard was weakened.

## Dispatch interface

From `gravity`, use the standard existing controller command shape:

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r12_layers/entry.py -- \
  --start 7975 --end 7975 --out OUTPUT --save-scene
```

The entry accepts **only F7962, F7969, F7975, F7990 and F7994**. Any interval
containing another frame is rejected. `--build-only` performs native
preparation/verification and writes receipts without rendering.
`--source-id` works in ordinary Python. Optional `--cache-root` must remain
outside the Gravity project.

`controller_proposal.json` lists the five sparse keys, with F7975 first.
Render F7975 for direct comparison, then F7962/F7969 construction risks.
Rendering requires the actual GitHub Actions environment. This candidate
does not dispatch, commit or publish anything itself.

## Remaining failures

The inherited F7962 and F7969 construction intersections remain recorded
and unchanged. The layer repair does not resolve physical hand/head/bowl
contact and does not extend the frozen F7975 canary's proof to other poses.

The current mitten-like hand design, closed wrist contours, head-band shape,
skin/cloth palette and light integration, bowl styling and room mismatch
remain visible-review work. This candidate deliberately leaves those paths
and materials unchanged so its actual render can isolate the layer repair.

The physical actor and FX retain the base full41 baked timeline, but the new
art has only five valid states. Its intermediate states are not usable;
`full_scene_animation_complete` is explicitly false. No continuous motion,
full-shot contact, final picture or final video approval is claimed.
