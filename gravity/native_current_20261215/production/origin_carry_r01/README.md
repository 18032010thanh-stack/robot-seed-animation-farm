# Gravity native chamber entry, F2655–2819

This candidate covers the three source shots in which the adult enters the
vault carrying the child, lowers the child onto the chamber floor, and the dial
sweeps from100 through5 to1. Private source images are visual research only.
The production scene does not load images, video, external fonts or raster data.

| Frames | Shot | Native scene |
| --- | --- | --- |
| 2655–2737 | PART02_016 | Real circular opening and thick open leaf, native hall and window, walking adult and held child, reflected actor geometry |
| 2738–2769 | PART02_017 | Reverse view of the same authored chamber, observation window, wall monitor, pipes and floor rings; source-observed visible hand overlap and lowering |
| 2770–2819 | PART02_018 | Authored dial numerals, ticks, reused native hub emblem, counterclockwise needle and procedural soft number glow |

## Run

```sh
blender -b --python gravity/production/origin_carry_r01/entry.py -- \
  --frames 2655:2819 --out /absolute/output \
  --width 1920 --height 1080 --samples 16 --threads 3
```

The standard CLI emits `F%06d.png`, a compressed native `.blend` snapshot for
the first requested frame, and `native_execution_receipt.json`. `--save-blend`
saves each requested snapshot. Receipts pin the eight Python dependencies,
Blender version, backend, geometry counts, PNG hashes and zero image inputs.
`environment_canary.py` is an authoring-only projection test and is excluded
from the production dependency closure.

## Construction and reuse

`room.py` contains a native world-space mesh chamber, with a clipped circular
opening, a physically thick leaf, native glass marks, fittings and floor rings.
`actors.py` constructs source-specific view contours in world-space planes;
the entry and rear poses are separate authored views. The floor reflection is
a copy of the native actor mesh reflected across world Z=0, rendered as a
separate native pass. It is not a source image or a baked raster reflection.

The child palette, curl and sun-ray recipe are adapted from immutable
`origin_home_r01/people.py` SHA
`814fd8d1a1242c94fa0180449c0a1889ad2c8de503cb3d186bcbc6e1e7d7c19b`.
The held body, worried face, rear head and lowering contours are new authored
poses. The sun's visible back has no invented face. The visible rear hand is
drawn over the source-observed area on the back of the head; the hidden front
contact is not used to assert an unseen anatomical grip.

The immutable primitives are `opening_r01/native.py`,
`origin_drop_r01/support.py`, `origin_drop_r01/art.py` for the hub emblem, and
the generic `Batch` class from the new `opening_officebreach_r01/geometry.py`.
No earlier office audit or EP assets are read. All frozen helpers stay intact.
Native marks are batched into at most eight meshes and nine scene objects in
the reviewed carry frames. No object-per-pixel construction is used.

## Quality and review

**Candidate, zero approved frames. G1 and G2 remain HOLD.** The 165 native
preview frames have been inspected in contiguous contact sheets. Five key
views were also inspected at1080p during final authoring. The exact revisions
and coverage are recorded in `output/origin_carry_r01/visual_review_freeze.json`.

The tested structure includes the open leaf and wheel face, circular aperture,
child/head/hand overlap, rear lowering and floor placement, the two source cuts,
the needle's counterclockwise order, and native soft glow without a rectangular
mask boundary. This does not establish final source likeness. Adult facial
detail, walk anatomy and foot timing, child cloth modeling, painted lighting,
surface wear, perspective nuances, dial type spacing and reflection appearance
remain approximations. Full production1080 temporal review is still required.
