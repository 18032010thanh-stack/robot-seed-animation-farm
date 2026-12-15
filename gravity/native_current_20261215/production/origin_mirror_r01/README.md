# Native mirror and sepia interlude, F3506–3718

This candidate covers five source shots. Production reads no images, video,
external fonts or raster masks. Private source frames are visual research only.
No halo is constructed in this sequence.

| Frames | Shot | Native construction |
| --- | --- | --- |
| 3506–3558 | PART02_033 | Actual rear actor, separately authored reflected front actor, native mirror aperture, counter occlusion and room parallax |
| 3559–3591 | PART02_034 | Local three-quarter feature rig, worried mouth, temple hand timing and native soft flash |
| 3592–3632 | PART02_035 | Shared world-space native chamber, local gauge view, rear child and sepia floor highlight |
| 3633–3676 | PART02_036 | Canted tiled room, two observed black silhouettes, central table/bed, furnishings and thin bright mark |
| 3677–3718 | PART02_037 | Open-to-closed uniform, source-directed pinch/fist hands, rounded sleeve contours and worried face |

## Run

```sh
blender -b --python gravity/production/origin_mirror_r01/entry.py -- \
  --frames 3506:3718 --out /absolute/output \
  --width 1920 --height 1080 --samples 16 --threads 3
```

The entry emits `F%06d.png`, `native_execution_receipt.json` and a compressed
native `.blend` for the first requested frame. `--save-blend` retains every
requested native snapshot. Receipts pin all nineteen Python dependencies,
Blender/backend, geometry counts, PNG hashes and zero external image inputs.

## Reuse and construction

The human face is read-only from `chamber_window_2820_r01/art.py`, SHA
`ff71259134f5d5255a47f02c0944827b3ce082195f475988c714ae456d3c73f1`.
The local adapter preserves animated point data and moves facial features and
iris aperture spaces in the same transform. The worried mouth is new geometry.
The frozen chamber is `origin_carry_r01/room.py`, SHA
`63cea23e821865531a672c8019ba459734975b9c0521ac4327c817f45a182718`.
Its generic `Batch` dependency is bound only during scoped import; frozen
modules are not edited. The complete dependency closure is in
`source_freeze.json`.

The mirror uses separate native front/back view geometry and an authored
parallax set clipped by native geometry/shader math. It is not a physically
ray-traced reflection. This method is stated explicitly so the candidate does
not imply a universal three-dimensional character rig. Foreground reflected
counter geometry occludes the reflected trousers. Silhouette-room figures are
described only by visible shapes and props; no identity or procedure is inferred.

## Actual review and remaining limits

**Candidate; zero approved frames; G1 and G2 remain HOLD.** Five current native
1080p frames, 3528, 3570, 3632, 3660 and 3705, were directly inspected against
private source reference. Earlier 640p canaries exposed and guided repairs to
counter occlusion, rear arms, temple facial alignment and button sleeve shape.
All 213 current native preview frames were directly inspected in eight
contiguous contact sheets. The 320×180, 30fps preview movie was encoded and
decoded successfully, and every original preview PNG hash was verified. This
preview coverage does not establish full1080 temporal quality acceptance.

Human likeness and expressions, reflected body proportions, hands and cloth,
painted wall wear, camera nuance, source light/shadow, the broad floor highlight
and silhouette detail remain approximations. Full production1080 temporal
review is required before any quality acceptance. Exact review coverage and
known limits are recorded in `output/origin_mirror_r01/visual_review_freeze.json`.
