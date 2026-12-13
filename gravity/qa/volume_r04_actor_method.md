# R04 actor: connected skin and garment candidate

Status: **ready for a small GitHub image review; not a visual or contact PASS**.
The immutable R03 commit/snapshot remains the comparison baseline. This change uses only V1 authored geometry, source observations and native Blender operations.

## Why the R03 close view failed

The actual F7954/F7969/F7994 renders showed independently capped palm and digit volumes, separate outline shells, rigid sleeve cylinders and a pointed neckline. Those choices produced visible root seams and armor-like shoulders. The earlier contact metric proved a generic opposing grip; the reference instead shows the dorsal/nail side of both hands across the near bowl hemisphere. A small contact gap was therefore not sufficient evidence of the correct action.

## Method implemented

`volumetric/character.py` now builds an open neutral arm/hand bind while retaining the existing body/leg bind and all authored rise joint targets. `volumetric/hand_skin.py` performs a native Blender voxel union once per arm at voxel size 0.0045, transfers source skin weights barycentrically, and smooths their transition over three small neighbor steps. Animation does not remesh or recreate the actor. Four distal finger branches remain distinct, with relative digit lengths and an independently articulated thumb.

Each continuous arm/hand receives one outline shell. `GravityOutlineWeight` tapers normal inflation from arm to fingers through the hook owned by the root agent. Eight small skinned dorsal nail ribbons are excluded from outlines; they establish hand facing and are not screen-space images.

The 54 original controls are retained, with four auxiliary forearm roll controls added to distribute pronation. The explicit-parent pose conversion, evaluated target assertion, rig-object parenting and local/world landmark separation remain in place. No arm or leg length is stretched to reach a grip.

The garment is one connected surface from the body through both shoulder/sleeve transitions. Its four boundaries are the curved neck, open hem and two cuffs. Clavicle/upper-arm weights and a full anatomical chest frame replace the translation-only shoulder behavior. Sleeve subdivision and one shared neckline binding replace disconnected caps. Neck skin now has a modest flared base; cup body/head staging is consumed from the separately owned R04 stage module.

Cup contact position and dorsal orientation are separate fields. The actor consumes source-constrained wrist rays plus `contact_normal_actor`; both hand normals remain on the near camera hemisphere. It no longer moves one hand to the far side solely to satisfy a generic opposing-grip model.

## Bounded correction evidence

The initial neutral-finger-only union exposed two concrete defects. A wrist transfer condition applied to the entire bent arm, unintentionally assigning hand ownership to some upper-arm vertices; restricting the transfer to existing forearm ownership reduced the F7994 right-arm normal flags from 5,869 to 405. A folded source-pose arm was also a poor union bind, so the arm itself is now open during asset creation. F7994 final flags are 85 left and 72 right, without broken components or zero-area faces. These counts are a heuristic, not image approval.

The final native Blender check is `qa/volume_r04_actor_bounded_check.json`. It covers only F7954/F7969/F7994/F8058/F8117 and contains source hashes. Final structure: 58 bones, 34 mesh objects, 132,352 vertices and 131,952 faces before outlines. Both arm/hand meshes are single closed manifold components; the garment has one component and exactly four boundary loops. Build plus all five checks took about 7.3 seconds in the local build-only environment. Final arm target clamps are zero and maximum evaluated bone-head residual is 1.46e-6 model units. Rise head targets remain unchanged to numerical precision.

## Residuals to inspect in real GitHub images

- Native union reports Euler characteristic 0 on each hand/arm despite one closed manifold component. A small bind bridge/handle remains possible. Topology is a candidate, not anatomically approved.
- At F7969, normal proxy flags occur around the left elbow (466 cells) and right elbow/hand transitions (219). At F7994 they reduce to 85/72, mostly wrist/web/thumb areas. At rise F8117 the far elbow still has 537 flags. Individual rest cells are roughly 0.0045 units across; pixel size and visibility must be judged in actual renders.
- Garment proxy flags are 0 at F7954, 6 at F7969, 4 at F7994 and 2 at each rise key, concentrated in clavicle/axilla/sleeve transitions. No tested mesh has zero-area faces. Do not equate these proxy results with visible holes or absence of defects.
- Source-shaped grip contact remains incomplete: left outer digit surface can stand about 0.068 units from the bowl, and some left digit vertices penetrate the profile up to 0.033. All-finger contact has not passed. Thumb/palm collision and source occlusion still require inspection.
- The inferred F7994 nail clusters remain approximately 15–35 pixels low, with the right cluster also about 20 pixels right. Source wrist inference itself is uncertain and some digits are occluded at F7969; no per-frame contour patch was added.
- The body/garment proportions, compression, silhouette, nail appearance and shared style across cup and rise require the real key images. This change is not a final actor or an animation approval.

No local image was rendered. No reference imagery or AI imagery enters the Blender scene. Stop numerical micro-corrections here and inspect the real GitHub outputs before deciding whether another method change is justified.
