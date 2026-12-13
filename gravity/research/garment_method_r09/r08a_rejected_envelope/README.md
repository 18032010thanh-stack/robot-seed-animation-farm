# R08 private garment trial — rejected initialization

The one bounded native cloth trial is complete. **Do not queue this garment for render or copy it into active production.** Its topology and cache infrastructure are useful, but the rest-envelope construction adds unjustified material fullness.

## What was implemented

- One 410-vertex / 372-quad cage, four intended openings, Euler−2 and no edges used by more than two faces. Both sleeve ports use regular 30-degree correspondence. The hem stays at the retained pelvis − 0.10 m height.
- Chest-local scoop neckline, semantic spine weights, upper pins and a loose lower panel.
- Native Cloth after Armature, followed by smoothing and constant-normal thickness. Native collision surfaces are the retained R07 pants, shared torso-neck and both arm/hand meshes.
- One 36-frame pre-roll and one native bake for each full shot: 60 rise frames and 41 cup frames. Total bounded run was 61.99 s, including setup/check/save.
- Recorded final local positions as absolute shape keys; removed live Cloth and garment Armature after capture. Binder keys derive from the same cached boundary. Outline was copied only after cache embedding.
- Reverse replay at all six risk frames reproduces cached positions exactly (maximum error 0). All checked evaluated surfaces are finite and have no zero-area faces. All 58 bones/rest matrices and other actor mesh coordinates are unchanged.

## Rejected method

`replace_garment` uses a frontmost anatomical ray envelope to initialize loose material outside the crouched actor. This is not a valid collision correction. Vertex 99 starts outside torso and pants, approximately 297 mm from the nearest pants surface, but is shifted 620.5 mm across a raised thigh. Other recorded front-panel vertices are likewise already outside and move hundreds of millimeters. The recorded maximum initialization shift is 824.1 mm.

A finite bake and low sampled penetration count can result from excess material floating outside the actor. They do not make this garment correct. See `rest_envelope_diagnosis.json` and the qualification in `combined_structural.json`. No local image was rendered.

## Retain and replace

Retain the regular sleeve-port topology, fixed actor integration contract, native full-shot bake, embedded absolute-key replay and boundary-derived binder cache. Replace the current crouched-pattern/outside-envelope initialization with an anatomical-neutral garment construction and exact inverse binding into the retained 58-bone rest rig. The pre-roll then moves the same rig from that neutral pose into the authored shot. Do not lengthen the hem, enlarge the garment to absorb the wrong envelope, or alter authored pose/camera.

The native setup initially logged a point-cache-size warning while a newly added Cloth modifier moved across Subdivision. The subsequent explicit fresh cache bake succeeded, captured 410 vertices at every output frame and replayed exactly. Future setup should keep Cloth disabled while ordering modifiers, then initialize once at the first pre-roll frame.

## Scope

Main production source is untouched. Native Blender 4.3.2 was used for build, simulation and structural inspection only. Neither these two cached blends nor the source-like appearance of the pattern is approved. Six checked frames: cup 7954/7969/7994 and rise 8058/8064/8117. A setup sequencing error before the first physics bake was fixed by setting the scene frame before writing each keyed pose; no main pose setter changed.
