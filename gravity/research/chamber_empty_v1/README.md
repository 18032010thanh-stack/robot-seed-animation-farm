# Gravity V1 — PART05_005 empty chamber, F8437–8521

**Source ready for actual GitHub canaries; all visual gates remain false.**
This isolated native scene implements the real 85-frame chamber interval.
It does not extend the prior camera-downward candidate or import the
unapproved first-shot floor repair.

## Retained and new native components

The retained V1 editable wall, vault, seams, wear, vent, tally and annotation
artwork is re-anchored once to the first observed source view and transferred
to fixed native wall planes. Its pigment uses projective material coordinates
attached to those planes; no source image, frame texture or camera cache is
loaded. The 991 wall objects are actual glossy-ray contributors.

A physical window aperture is cut from every underlying wall-art layer.
Four frame prisms, deep reveals, glass and diagonal reflection geometry
surround the opening. The far-window peek uses the frozen reusable elderly
cleaner head from `research/cleaner_character_v1/head.py`, with its bald skull,
white brows, ears and nose. The actual sill/wall hides the lower head.
The hidden initial head becomes visible through the aperture as it rises.

The floor has a real circular opening, sloped bank and lower reflective
bottom. Cycles glossy rays reflect the same static chamber objects into it.
This is not a duplicated room image or a compositing plane. Source-observed
fracture paths, floor scuffs and irregular foreground pigment stay attached
to the world floor. Native green rails, a shallow bench, skirting and the
orange pad complete this view's specific room composition.

Initial dark foot impressions have native relief/crease geometry. Their
material fades as the warm reflective state develops. The later pale
footprint contours and 820 separate chalk grains remain on the real basin
surface. Short native polish streaks and a small world-contact glint have
their own source event track. All 85 camera, warm-state, foot-material and
cleaner-peek controls are baked, so the scene supports a continuous render.

## Native proof and the bounded camera correction

The first build (`405eda3062…`) exposed a concrete camera-parallax problem:
although the window aligned, the far basin was too far left and part of the
right pale footprint landed outside it. That scene and its exact diagnostic
remain preserved privately; it was never visually approved or rendered.

One three-parameter end-camera position solve used 11 observed outer-basin
points while retaining the room, basin, authored footprint profiles and
measured window center/width track. The numerical point RMS changed from
44.04 to 1.33 design pixels, with a maximum point residual of 3.61. The
60-evaluation limit was reached. This is an inferred guide calibration,
not recovery of the original camera and not a visual approval. The camera
now moves closer and slightly lower while the lens/shift follows the window
guides. No old downward-camera solver or global lighting-gain fit was reused.

The corrected native build/save/reopen took 29.86 seconds in Blender 4.3.2.
All 85 camera matrices, lenses and cleaner placements replay exactly. The
three requested window-center controls replay within 0.00004 design pixels.
The visible footprint boundary remains inside the basin, with a maximum
radius fraction of 0.5792. Window rays reach actual glass and corridor
backing; a render-hidden overscan backing is explicitly ignored by that
diagnostic. There are 1,188 mesh and 197 curve objects, zero external images
and zero render calls. These are structural facts, not image-match scores.

See `native_receipt.json` and `camera_parallax_diagnostic.json` for the exact
saved scene/source hashes, initial issue, bounded correction and limitations.

## Actual request

First canaries: **8437, 8456, 8521**. Use `controller_proposal.json` with the
existing controller. For each exact frame `F`, from `gravity`:

```sh
blender -b -t 3 --python-exit-code 1 --python research/chamber_empty_v1/entry.py -- --shot chamber_empty --art-profile native_chamber_empty --start F --end F --out OUT --save-scene
```

Omit `--frames` and use 8437–8521 for the complete continuous scene after the
initial image gate. The 8476 polish/glint peak needs motion review even if
the three first canaries pass. The entry rejects actual rendering outside
GitHub Actions and uses the existing `outputs/volume-<sid16>` archive layout,
with only `.blend` and `F######.json` files. Each actual receipt includes
`external_reference_images: 0` and the complete native source closure.

## Required image review

Review the whole room and floor at identical source frames, including the
vault/window/tally alignment, low view and floor parallax, warm transition,
real reflected-room appearance, footprint shape/grain, glint and head/sill
occlusion. The first view uses a V1 art re-anchor and inferred metric room;
the source camera and hidden room dimensions are not known. The warm
material controls are authored from the observed event, not measured source
lighting. There is no G1, G2 or G3 approval and no final-video claim.
