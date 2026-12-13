# R07: connected trousers, bounded thickness and retained floor pigment

## Why this change is necessary

The R05 continuous motion run exposed one-frame shirt spikes that the selected
still gates missed. Read-only ray tests of the actual saved GitHub blends hit
GravityShirt and its outline at cup F7990 and rise F8064. Modifier-stage tests
isolated SOLIDIFY even-offset angle compensation: an 8 mm shirt acquired
644.28 mm and 1,043.16 mm displacements at folded sleeve surfaces. The outline
offset remained 18 mm; it enlarged and inked an already malformed garment.
No missing skin weight was found in the inspected culprit vertices.

The same full 60-frame rise review also confirmed persistent pelvis/upper-leg
seams and excessive thigh volume hiding the front shirt. Each old leg was a
continuous knee loft, but its proximal opening remained separate from the
pelvis and the opposite leg. Adding a crease cannot repair that topology.

## Implementation and retained systems

All cloth builders now use constant-normal thickness with even-offset disabled.
The shirt retains its 8 mm shell centered on the authored surface. The new
trousers use 8 mm inward-only thickness. This is one shared modifier policy,
not keyframe-specific vertex clamping or an outline-only concealment.

`volumetric/pants_cage.py` authors one rest-space waist, seat, crotch gusset and
two leg/cuff regions. It replaces the pelvis and both leg/cuff pairs together.
The base has 526 vertices, 498 quads, one connected component and exactly three
boundary loops: waist 26 and cuffs 16/16. There are no hidden internal hip caps.
Semantic weights bind to the preserved 58-bone armature, followed by one
subdivision and bounded thickness. Cross sections and weights are inferred
candidates, not recovered ground-truth anatomy.

Character AST comparison confirms only `_loft`, `_tank_garment` and
`build_actor` change. Existing pose functions, hand bones, feet, camera, room/floor geometry,
source-time lighting, steam and facial tracks remain as in R06. This
scope preserves the ability to attribute the next visual result to the cloth
change; existing failures in those systems remain open.

## Build evidence and its limits

`control/tools/check_connected_cloth.py` builds the integrated source without
rendering. At cup7954/7990 and rise8058/8064/8099/8117 it compares coordinates
immediately before and after SOLIDIFY, verifies finite/nonzero surfaces, and
requires displacement within the constant thickness bound. The observed shirt
maximum is approximately 4.00012 mm and trouser maximum 8.00006 mm. The exact
source identity and values are in `qa/volume_r07_integrated_cloth_build.json`.

The earlier private pants ray study used a different even-offset setting. Its
106 remaining occluded front-shirt probes at8058 are evidence of an unresolved
shirt/trouser relationship, not a metric to reuse as this revision's result.
Neither topology nor thickness checks establish source likeness, all-surface
collision freedom, dynamic stability or visual approval.

## GitHub gate

Render exact source frames cup7990 and rise8058/8064/8117 at1920×1080,30fps
scene timing,CyclesCPU16. Save editable baked scenes and provenance receipts.
The two former spike frames must have no stretched shirt triangle/line.
Clear F8058 must show a connected waist/leg silhouette without internal root
rims, while retaining foot/cuff location and exposing no new garment holes.
F8117 checks compressed cloth under the existing x-ray illustration.
The former black rear-bank band must recover its retained native pigment,
without moving the feet or basin edges.

Directly compare every output with its exact reference frame and R05/R06.
Report improvements and regressions separately. A successful four-key gate
still needs adjacent-frame and complete continuous-motion review after the
remaining pose/contact fixes; it cannot approve the film. Full Gravity scope
remains34,015frames with zero final-approved frames at this checkpoint.

## Parallel unresolved work

The cup grasp is being solved as coupled bowl pose, hand contact/articulation,
arm reach/pole and source occlusion. Steam placement must follow that accepted
staging, rather than being moved independently to hide interaction errors.
The black floor band was independently diagnosed from exact R06 camera rays:
all six black probes at8058/8117 hit basin_rear_connected_01267. Its material
reads BasinPigment, but room transfer had discarded that native corner-color
attribute. R07 preserves/interpolates POINT/CORNER colors during existing
clipping, alongside UVs. One chamber build confirms136,236 native color
values are retained exactly; geometry/UV/depth hashes of the rear bank and
two floor meshes match actualR06. See qa/volume_r07_floor_attribute_build.json.
This is data preservation, not a palette or contact-geometry redesign.
Ground-contact shape and shirt coverage remain separate investigations.

R05 motion and R06 native frames/blends are retained in separately verified
draft GitHub checkpoint releases; see their QA archive receipts. No source
image or reference audio is a render input or a public checkpoint asset.
