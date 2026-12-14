# CUP R13 — distinct native hands and open wrist outlines

This isolated candidate addresses the duplicated mitten shape and closed
wrist contours observed in the actual GitHub F7975 render. It is layered on
the frozen R12 support repair. It has not received a visual pass, and its
use remains conditional on review of actual GitHub images.

## Bounded design change

The two frontal hands now have separate authored contours, finger widths,
cap-height profiles and palm/wrist proportions. Their outer line paths end
at the sides of the wrist instead of closing across its interior. Selected
finger boundaries continue through the observed finger grouping, while two
subdued palm folds avoid uniformly repeated marks. The thumb-root fold uses
the retained thumb bone; the lower wrist uses the actual forearm bone, and
the palm retains its hand-bone ownership.

Only 24 frontal-hand art objects are replaced. The 32 R12 body, arm and early
far-hook art objects remain, as do all physical hand meshes, fixed links,
rigid palm charts, head, bowl, camera, room, materials outside the hands,
lighting and FX. The retained early far-hook view remains the sole visible
far-hand drawing at F7962. No construction solver or contact gate changed.

The complete artwork still has 56 persistent objects, with 207,471 vertices.
The 24 new hand objects contain 28,131 vertices. They use the same native
curved-support sampling and centered painter ordering as R12. There are no
source images, raster masks, per-frame object banks or local render calls.

## Visible-feature controls and uncertainty

The existing manually recorded nail/cap observations for F7962/F7969/F7975
are reused from the frozen canary data. `source_view_observations.json` adds
only directly inspected cap observations for F7990/F7994. The new cap data
has a stated 10–12 pixel uncertainty. The older data also identifies haze,
partly obscured fingers and uncertainties up to 24 pixels.

Four visible-order cap controls per frontal hand drive a fixed native mesh
topology through sparse pose correctives. Visible order is not a recovered
anatomical digit label. No wrist, hidden MCP, palm or hidden thumb location
is claimed as a source measurement. Those remain authored design choices.

The controls are used to author the candidate and then to verify placement
of actual evaluated mesh vertices. Therefore their agreement is **not an
independent fidelity metric**. Subpixel numerical agreement does not reduce
the uncertainty of the source observations or certify the drawing.

## One native build and saved-scene verification

Frozen source identity:
`e992e108297c5997820d2a554e88d76bfa7746bb09306e1440e0b85936a366b7`.
The exact runtime closure contains 91 files. One build-only invocation used
the existing frozen R12 and full41 caches, built only the new hand art, then
saved and reopened the scene. Startup including verification was
**15.04 seconds**. No base or R12 construction was rebuilt.

| Native check | Result |
|---|---|
| Observed cap controls represented by actual mesh vertices | 36 across five risk states |
| Cap-control placement RMS | 15.632 px before; 0.0105 px after |
| Largest post-build cap-control placement error | 0.0221 px |
| Rays through wrist interiors | 324 |
| Rays hitting the outer wrist-closing line | 63 before; 0 after |
| Saved/reopened cap and wrist measurements | Identical |
| R12's 47 actual F7975 layer-regression rays | Zero order inversions before and after |
| Saved/reopened art, bone, root and camera comparisons | 0.0 error at all five keys |
| Protected head, bowl and both construction hand meshes | All evaluated vertices unchanged: 0.0 m |
| Retained body, arms and hooked far-hand art | Sampled evaluated vertices unchanged: 0.0 m |
| Face/art visibility and component-scene frames | Equal |
| Local render calls | 0 |

The wrist test measures removal of the old contour crossing the wrist
interior. It does not certify the final color transition, sleeve boundary,
anatomical proportions, physical contact or rendered occlusion.

The native scene SHA256 is
`8d01f2d471259606cbee602da8423908042c1e8239cca9300a8df8e9ba02c7be`.
Its exact artifact copy is 21,490,077 bytes. `native_contour_receipt.json`
contains the measured features, source-observation uncertainties, protected
construction checks and replay results. `native_build_receipt.json` retains
the complete report and inherited construction failures.

## Runtime, source and artifacts

The frozen chain is unchanged:

| Layer | Source prefix |
|---|---|
| Native full41 actor/FX | `5bda8a4e99e7adee` |
| Strict base preparation cache | `3b5a6c3904b25ab4` |
| R12 support/layer repair | `04c81eab9a6288c1` |
| R13 distinct hands | `e992e108297c5997` |

R13 validates the R12 closure and the entire inherited runtime chain. The
previously identified import-time numeric target input remains bound:
`research/cup_solver_r06/source_targets.json`, SHA256
`88963b0f86c85348c8755555e8984b2aebd60937397f2f6456fceeff222405e8`.
The new manual observation JSON is also part of the exact runtime identity.

Each cache is tied to source files, Blender 4.3.2 and its build hash, its
parent native scene SHA256, saved native scene SHA256 and all payload hashes.
All scenes are opened with `use_scripts=False`; all component scenes receive
the requested source frame before capture or render. Invalid caches are
rejected. Native preparation remains outside uploaded outputs.

The artifact directory is `outputs/volume-e992e108297c5997`. It contains only
the native `.blend` and `F######.json` receipts. Repeated commands copy the
saved native scene exactly and create no `.blend1` backups. Receipts retain
`external_reference_images: 0` and explicitly distinguish native authoring
verification from visual and physical-contact approval.

## Dispatch and scope

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r13_hands/entry.py -- \
  --start 7975 --end 7975 --out OUTPUT --save-scene
```

Only **F7962, F7969, F7975, F7990 and F7994** are accepted. Intermediate frames
are rejected, and `full_scene_animation_complete` is false. `--build-only`
performs native preparation and verification without rendering.
`--source-id` works in ordinary Python. Optional `--cache-root` must be
outside the Gravity project.

The proposal lists F7975 first and includes all 91 runtime dependencies plus
the published cache-adapter and R13 closure manifests. On a cold runner,
the inherited native scene, R12 art and R13 hands are each prepared once;
later key commands reuse them. Rendering still requires actual GitHub
Actions. The candidate does not dispatch or publish itself.

## Open gates

G1, G2 and G3 remain false. The inherited F7962/F7969 physical construction
intersections remain recorded. New hand art does not resolve or erase them.
Its final hand-to-sleeve appearance, material integration, silhouette and
occlusion need direct rendered comparison. The head-band, face, bowl and
environment differences are outside this bounded change.

**Subsequent read-only inspection found an additional R13 occlusion risk.**
At F7969, R12 has 22 inter-hand art crossings between a semitransparent nail
accent and the opposite outline. R13 has 99 inter-hand art crossings, of
which 97 are opaque/opaque, around source pixels x1100–1104, y755–780.
These include 39 fill/fill pairs and 58 far-fill/near-outline pairs. This is
outside the cap-placement and wrist-interior tests above. First-hit rays
alternate between the two hand surfaces in that region, so the passed
authoring checks do not establish correct near/far occlusion.

The inherited arm art also has 155 left/right crossings at F7962 and 40 at
F7969. The source code remains frozen; these newly measured failures are
preserved in `research/cup_construction_r13_review/`. No additional build,
depth push, gate relaxation or visual-pass claim followed. The candidate
must remain unapproved while actual images determine the visible effect.

The native physical actor/FX still contains the full41 base timeline, but
the new artwork contains only five valid risk states. No full41 motion,
full-shot contact, final-picture or final-video approval is claimed.
