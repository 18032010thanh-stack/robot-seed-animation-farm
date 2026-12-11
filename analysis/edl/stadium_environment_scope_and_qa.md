# Source 92–159 stadium environment: scope and local QA

## Delivered scope

`src/stadium/build_environment.py` is an independent native 2.5D environment, authored from direct inspection of the allowed reference MP4. Its primary layout target is zero-based source frame **122**. Source frames **92, 105, 112, 122, 140, 152, and 159** informed the first parallax keys. The only imported project code is the explicitly permitted helper module `src/lifter_closeup.py` from this new experiment; it was not modified.

The scene contains procedural blue sky and haze, native white cloud lobes, distant trees and stadium structures, the cropped left scoreboard and its support, a blue fixed banner and pole, a cream perimeter wall, the blue lifting rack, a dark lifting platform, the crowded right grandstand and its rails/uprights/lamps, red track and pale lane edges, and native foreground grass.

**There are no bodybuilder or foreground-hero objects in this environment deliverable.** Flying cloth is disabled by default because `src/lifter_wide.py` owns those props. This module's optional static frame122 cloth shapes are retained only behind an explicit `include_airborne_flags=True` argument; they must remain off in the combined shot.

The delivered PNG is an **opaque environment-only 1920×1080 RGB render**, not a transparent character overlay. Its empty character areas reveal reasonable background continuation where the reference characters obscure the environment. Those hidden areas are inferred and cannot be treated as verified source detail.

## Files and integration API

- `src/stadium/build_environment.py`
- `renders/stadium_environment/F000122_environment_only.png`
- `renders/stadium_environment/source122_environment.blend`
- `renders/stadium_environment/native_scene_audit.json`
- `analysis/edl/art_qa/environment122_review_r1.jpg`
- `analysis/edl/art_qa/environment122_review_r2.jpg`
- `analysis/edl/art_qa/environment122_review_r3.jpg`

```python
from stadium.build_environment import build_environment, apply_source_motion

environment_root = build_environment()  # no flying cloth by default
apply_source_motion(environment_root)  # optional first-pass per-plane keys
bpy.context.scene.frame_set(source_frame)
```

`build_environment()` adds art to the existing scene and returns the empty **ENV_WIDE_092_160_ROOT**. It does not clear the scene, create a camera, change render settings, or edit actor objects. The standalone CLI alone creates a review camera and render settings.

Coordinates are image `(x,y)` → world `(x,540-y,z*10)`. Intended camera: `(480,270,1300)`, orthographic scale960. Environment layers run from art z=-2 to1.81 by default; optional static cloth extends to2.04. Native foreground grass is at1.75–1.81. Characters drawn entirely above these layers will need a local shoe/grass overlap pass.

Named child groups are SKY, DISTANT_ARENA, SCOREBOARD, WALL_RACK, PLATFORM, FIELD, TRACK, and AIRBORNE_CLOTH_STATIC122, each prefixed ENV_WIDE_092_160_. The last group is empty by default. The root itself stays at identity; six independently keyed child groups provide approximate parallax. SKY stays fixed.

## Source observations and current motion limits

At source122, the cream wall's lower edge is near image y399; the cropped scoreboard's upper right corner is near `(64,197)`; the blue rack top is near `(314,255)`; the first clearly visible grandstand upper corner is near `(510,305)`; and the platform's left edge is near `(201,403)`. These observed positions anchored the geometry.

From92 to122, the principal environment features rise by about20–21 image pixels. From122 to152/159, different features shift by different horizontal amounts. The rack/wall, far stands, left scoreboard, near platform, and track therefore receive separate image-plane translations. The platform's later horizontal shift is substantially larger than the wall/rack shift.

These keys are **approximate landmark interpolation**, not a solved source camera or a full nonrigid reconstruction. Changes in perspective, scale, local shape, cloud motion, grass motion, flag flutter, and source animation holds have not all been matched. Frame92 and159 composites have not been approved. A single frame122 environment render does not verify the moving shot.

## Three local art revision reviews

| Review | Evidence inspected | Finding and action |
|---|---|---|
| R1 | Native frame122 against exact source122 | Principal landmark placement was usable. Sky was too pale through the center, grass too thin/uniform, crowd too grey, and some native wall tile geometry extended beyond the wall silhouette. Corrected those issues. |
| R2 | Revised native frame122 against exact source122 and sampled clear-sky colours | The wall boundary was repaired and flying-cloth ownership separated. Sky glare still spread too far left and too little down the right; foreground grass needed broader blades. Refined procedural haze, sky colour stops, foreground blade shape, wall courses and small weather marks. |
| R3 | Final environment-only frame122 against exact source122 | Basic source-specific composition is useful for actor integration. Grass and crowd remain procedural approximations, the wall remains cleaner/flatter, and haze lacks some source irregularity. No high-similarity or moving-shot sign-off. |

These are **three local environment revision reviews**, not three completed quality rounds for the whole film. The source/reference halves in the review JPEGs are analysis evidence only and are never loaded by the production scene.

## Remaining material differences

1. Grass colour, blade placement, soft edges, clump density and fine horizontal ground texture do not match the source individually. The native grass currently reads sharper and more uniform in structure.
2. The grandstand uses native randomly distributed shirt/head marks. It approximates density and colour, but does not reproduce individual spectators, exact coloured patches, detailed signage, or all structural marks.
3. The cream wall has approximate panel layout and fine geometry weathering. The original's painterly shading, soft variation and precise marks still need refinement.
4. Sky and haze are procedural approximations. Their overall blue/bright-right arrangement is closer after the revisions, but source texture and exact light streaks remain unmatched.
5. Occluded background is inferred. No claims can be made about the exact environment hidden by the two characters.
6. Character foot contact, actor/grass occlusion and cloth/stand overlap must be checked in the combined shot.
7. Endpoint and full source92–159 motion require source-aligned sequence review. The module's presence does not establish finished coverage of that shot or any other film segment.

## Native asset audit

The separately saved `native_scene_audit.json` records the actual scene camera, frame, render dimensions, object types, image-texture nodes and external image datablocks. Its checks are technical asset checks only. They cannot establish visual similarity, animation quality, provenance of unrelated assets, or whole-film completion.

## Verdict

**Ready as a clearly labelled environment component for combined-shot iteration. Not ready for final source-match approval.** The rendered scope is one environment-only frame of the 891.8-second film. Actor integration, motion verification, remaining environment finishing and the rest of the film remain separate work.
