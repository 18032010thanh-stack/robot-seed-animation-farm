# Mountain landscape R02 — PRE canopy, soil and curved native clouds

**Frozen, build-only, unapproved candidate.** Genuine GitHub canaries **21646 and21713** are the next evidence. G1, G2 and G3 remain false. No local image was rendered.

Source identity: `37e93c29a55f0bd641371204efb3ac9d7026c9d49b08744e3ca03753f4921c20`. Frozen baseline identity: `32aab7909ca6ad2ad568a5730d0a031148a3bcdc4574d4adfcb8dc8877d389aa`. The closure includes **13 runtime files**, including the baseline closure actually read by its identity guard. The proposal has **14 exact dependencies**.

## Source and actual evidence

Privately inspected exact original frames21646,21690 and21713. Runtime and git contain no reference pixels. The original video identity is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

The baseline actual21646 came from GitHub run49239952227, commit`be34ed3a0707a22222eefd365baa12fa3bab7826`, PNG SHA`598feafcdabb7e0328156e44b5ffd9f19f685627470763d276249f059da2fb19`. Its receipt reports7.741s build and81.595s render. The actual is sparse on light grey/brown soil; upper clouds form huge angular almost-closed ribbons and middle clouds form oversized polygon blocks.

Exact source21690/21713 shows that the channels are real bare clearings. They become warm when the point approaches. Removing them would erase a source feature. At21646 they are close to the surrounding dark-blue forest, so the bounded correction changes their unlit base color and retains the existing animated heat mix.

The source cloud family has flattened rounded lobes, separate open wisps, several negative spaces, small scalloped horizon crests and sparse diagonal facets. R02 uses those semantic constructions rather than repeated angular curled bands. This is manually authored geometry, not contour extraction or a traced raster.

## What changes

Only source21646–21713 receives a visual repair.

- **Soil:** the two original base RGB values become`293d66` for forest soil and`2b3f67` for bare gullies during PRE. Existing heat amounts, warm targets, lights, exposure and clearing assignments stay intact. Native constant keys restore the exact original RGB values by21714 and throughout all29 POST frames.
- **Crowns:**18,012 independently seeded, genuine three-tier conifers are added in23 mesh batches. Crown radius is0.323–0.510 world units; the original narrow tree data is untouched. A slow spatial density modulation and jitter create groves. Every accepted centre and eight crown-perimeter probes remain outside the original channel function.182 boundary placements were rejected. New crowns have their own cool-blue pigment and the original shared heat/clearance field.
- **Clouds:**24 finite mesh volumes replace visibility of the seven original PRE cloud objects. They comprise rounded lobe banks,10 open wind strands, a flattened upper-left crown, a scalloped far horizon and restrained diagonal facets. World Y depths range from949.55 to1600 with finite extrusion. No object is parented to the camera. Cubic path outlines are evaluated into native vertices, front/back caps and side walls, so the saved geometry digest includes the actual curves used for rendering.

The new layer adds594,396 crown vertices and5,448 cloud vertices to the2,300,790-vertex baseline, about26.1%. Its summed crown bounding-circle area is11,127.71 world²; this is explicitly **not** union coverage or rendered image coverage. No visual density pass follows from that geometric budget.

## What is protected

All original terrain and old forest vertices, branch tiers, native pigment/radius attributes, cleared-channel material assignments, shape-key coordinates, meteor, camera, fracture, shelves, debris, ring geometry, field timing and compositing remain unchanged. All new objects are hidden throughout POST**21716–21744**. The seven old PRE cloud objects were already hidden there.

The proof compares all original29 POST object states, every original animated material socket, heat/clearance values, exposure values and camera state against the baseline, both before saving and after reopening. Their maximum difference is0.0. The original geometry digest is unchanged. This preserves existing POST construction without approving it.

## Construction validation and limits

One initial full build stopped before save because the broad upper-left hairpin sweep self-crossed. An isolated mathematical sweep check showed that a local curvature width bound could not fix its nonlocal cusp. The method was changed once: a flattened lobe plus separate open strands supplies the same semantic gesture. The subsequent strict contour check found zero proper crossings on all10 paths; no current width bound activates. The rejected log and construction diagnostic remain beside this README. No acceptance threshold was relaxed and no iterative point-push process was used.

The corrected native build completed in30.428s. It saved and reopened with`use_scripts=False`, then compared all97 in-scope states. The maximum replay error was0.0. Live geometry/shape keys/pigment/radius/other attributes and material graphs are byte-hash equal. The verifier also includes existing Bezier handles, radii, tilt and curve settings should such native data be present.

Saved blend SHA: `7dc7179c82198b5ea7816fd5f2471043fb1391e56bba83883a8ae4a0a0327dec`.

Live geometry SHA: `7145568ff53e8531a5dede13847b0873f7c09370664b207edb5cdeba0480fe97`.

Material graph SHA: `fae4d4d9e67c99ecd2a40678d8246ac89f1bace024eb077406c28ced09c8d029`.

The complete native scopes are21646–21713 and21716–21744,97 states. Frames21714/21715 remain rejected by this entry because the two-frame graphic belongs to its independent frozen owner. The revised cloud art has no separately validated cloud motion. Fixed depth and saved camera parallax are preserved; continuous source/native motion remains open.

## GitHub dispatch

`controller_proposal.json` proposes21646 and21713 with180s/image and60s/build budgets. R02 render cost is not yet measured; the original81.595s actual is the benchmark, not an R02 claim.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/mountain_landscape_r02/entry.py -- \
  --start 21646 --end 21646 --out OUTPUT --save-scene
```

Local use requires`--build-only`. Actual render calls require`GITHUB_ACTIONS=true`. Source identity and Blender4.3.2 are checked before construction. The actual artifact folder is`outputs/volume-37e93c29a55f0bd6`, containing the animated blend and F-numbered receipts. Runtime external reference images are0.

## Next appearance decision

Compare actual21646 for dark forest/clearing separation, coverage, tree silhouette and cloud proportions; compare21713 for warm-light response and retained channels. The candidate should be retained only if those actuals improve their scoped causes without new obstruction or silhouette loss. The inherited mountain profile fit, original event light/glow, sky palette, precise cloud edge softness, cloud motion and all POST fracture/shot continuity are still open. A successful native build or actual render is never a visual or final-video pass.
