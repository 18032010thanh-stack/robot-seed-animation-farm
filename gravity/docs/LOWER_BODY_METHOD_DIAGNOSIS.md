# Lower-body diagnosis after actual R04 rise

**Status: read-only diagnosis and restorative design. No implementation, source edit, local render or saved blend. Wait for actual R05 motion review before choosing the next change.** Scope is source/actual R04 F8058 and F8117, current `character.py`, and one saved actual F8058 geometry/ray inspection.

## Evidence and precise correction to the initial hypothesis

The actual R04 legs look segmented and capped, but the code does **not** contain separate capped thigh and shin capsules. Each `GravityTrouserLeg.L/R` is already one hip→knee→cuff loft with `caps=False`. The structural discontinuity is elsewhere: each leg is an open tube disconnected from a separately capped pelvis, and each cuff is another open annulus. Solidify closes the thickness around every open tube boundary, including the hip root; outline shells are then inflated from that whole evaluated surface.

The canonical source SHA is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`. R04 actual source ID is `0899265de76aada838038c99e5dde3974b9dbdb3a02c0cada6e96c850e4f72be`, run49071672584, commit `a67af449d139628f23dd1364f27f2e6f7bd2c2d6`. The private exact comparison is `private_qa/LOWER_BODY_R04_SOURCE_DIAGNOSIS.jpg`; it contains reference pixels and must not become a render texture or public media artifact.

### What is directly visible

At F8058 the source shirt/pants form an integrated clothed crouch: the low front shirt drapes across the pelvis and proximal thigh area, while the trouser knees/cuffs provide asymmetric, restrained contours. The candidate exposes a large tube-like proximal thigh edge and a separate central pelvis mass. Its shin/upper-leg sections have smooth inflated-volume highlights and broad rounded ends rather than the source's cloth-shaped flow. Foot exposure in this wide view is small; neither frame can approve the complete toe model.

F8117 retains this visible separation while the upper body compresses. The source chalk overlay hides part of the crotch/thigh region, so the unoccluded8058 image is the stronger evidence for that junction. The overlay must not be used as permission to leave a cap or hole underneath.

## Actual geometry and ray receipt

`actual_r04_geometry.json` comes from the saved GitHub `rise_8058_8058_animated.blend`, evaluated without rendering or modifying it.

| Asset | Actual base geometry | Consequence |
| --- | --- | --- |
| Pelvis trousers |60vertices,42faces,2ngon caps, closed; armature only | Separate rigidly pelvis-weighted volume, not a shared waist/seat/crotch surface. |
| Each trouser leg |260vertices,240quads,40boundary edges; Armature→Solidify(.012m, rim enabled) | One continuous knee tube, but its proximal opening is a real rendered thickness boundary. |
| Each cuff |40vertices,20quads,40boundary edges; separate Solidify(.012m) | Duplicates a hem/rim layer beside the leg's own open end. |
| Each foot |90vertices,74faces,2caps | A separate heel/instep/ball loft. |
| Each of5toes per foot |40vertices,32faces,2caps | Overlapping closed digit pieces, not a shared forefoot/skin junction. |

Selected actual dark-pixel rays establish the central ink ownership:

| Pixel in actual F8058 | First camera-visible actor surface | Without outline | Depth difference |
| --- | --- | --- | ---: |
|908,602|`GravityTrouserLeg.R_outline`|`GravityPelvisTrousers`|outline26.52mm in front|
|909,627|`GravityTrouserLeg.R_outline`|`GravityPelvisTrousers`|outline3.80mm in front|
|1080,561|`GravityTrouserLeg.R_outline`|no actor hit on that ray|silhouette fringe; no underlying actor surface verified|
|846,629|`GravityTrouserLeg.L_outline`|`GravityTrouserLeg.L`|outline0.694mm in front|

These rays separate the trouser-root ink from a missing drawn crease. They do **not** prove every lower-body outline is inverted as the R04 wrist hull was; no such universal claim is made. Two sampled ground-band pixels have no actor hit in the restricted ray set. Their environment/contact object was not identified, so changing pants cannot be claimed to fix that separate dark ground band.

## Grouped causes: surface, layering, pose, and contact

1. **Shared pants surface is absent.** Two open proximal tube boundaries and a capped pelvis have no common seam tangent or weight field. Outline and Solidify faithfully expose their separation. More radius knots, hiding the root with an opaque patch, or adding another crease line will not create a waist/crotch junction.
2. **The rest shape is a generalized limb loft.** `_chain_loft` interpolates almost circular radii and adds sinusoidal fullness along each segment. This produces a rounded tubular cloth form. Connectivity through a knee does not provide a designed seat, crotch gusset, flattened cloth facets, source-shaped knee folds or an asymmetric drape.
3. **Shirt/pants ordering has its own anatomical-depth contract.** Source upper thigh roots are covered by garment flow. The candidate's proximal thigh surface can lie in front of the shirt, depending on root depth and radius. A new connected pants cage removes artificial openings but does not automatically solve that over/under relationship. It must be checked on evaluated geometry with the retained shirt, rather than pushing either object by frame or altering the camera.
4. **Pose is not recovered by matching an outer contour landmark.** `_rise_legs()` keeps the same fitted stance across8058–8117; two stills do not determine hidden hip/knee depth. Preserve those targets for the first surface-only comparison. If the source silhouette still fails afterwards, solve internal joint depth/pole/foot orientation with retained lengths and actual support constraints, separately from the surface change.
5. **Feet contain independent shape and orientation risks.** The model is a capped foot plus five capped toe pieces, and every piece can own an outline. The skeleton chooses oppositely splayed toe directions for low headZ, but switches to forward directions when headZ exceeds2. That head-height branch is a blocking convenience, not evidence of a source foot action. Existing V1 insert evidence says both visible forefeet point predominantly screen-right. Do not automatically transplant the current splay or threshold switch into insert/return/downward shots.
6. **Cuff/contact/basin are separate systems.** Cuff offsets−.065/−.025m hide much of the foot in the current wide frame; that is not proof of correct ankle anatomy. Floor occlusion, support and the dark ground band need their own actual-scene diagnosis. A pants rebuild cannot certify them.

## Proposed restorative construction, if R05 motion supports this priority

### One pants garment, with an anatomical bifurcation

Author one low-resolution quad cage with an open waistband, a seat/crotch patch and two leg branches. Each branch continues through the existing knee and ends at its true cuff. The base surface has **one connected component and three intended boundary loops**: waist, left cuff, right cuff. For a genus-zero base garment this means Euler characteristic−1; do not incorrectly require the open cloth cage to be a closed genus-zero solid. Thickness is a later garment operation.

Construct the seat and fork from explicit shared vertices/ports. Keep the existing pelvis/thigh/shin bone identities and fixed lengths. In anatomical bind coordinates, blend broad pelvis/seat sections into two hip openings through a shaped crotch gusset; there must be no visible leg-root rim or cap. Author lateral/anterior/posterior section differences and controlled concave cloth transitions. Do not voxel-union two tubes and a pelvis and expect the original tube shape to disappear.

Use a canonical anatomical construction frame, then map it once into the retained crouched bind. Do not change the58rest bones merely to make mesh construction convenient. Assign semantic weights from pelvis/seat to thigh roots, then knee-support strips to shin. No nearest-primitive transfer at the crotch and no per-frame rebuilding. One post-armature subdivision is a reasonable initial candidate; thin Solidify follows it if needed. Cuffs belong to the same garment boundary, with native surface-bound stitch/crease detail rather than a second overlapping annulus.

The shirt remains a separate garment with an explicit waist/upper-thigh clearance relationship. Borrow the successful policy from the neck interface: check an old baseline and actual visibility, then use a coherent rest attachment/weight field where required. Do not assume nearest-normal signs alone establish a visible collision, and do not disguise a gap with a collar/hem overlay.

### Foot follow-up kept separate

Use a continuous heel/ankle/instep/ball/forefoot cage with a small source-appropriate toe separation pattern and shared toe-root topology. Retain the present foot/toes bones initially. Add or change toe articulation only if actual motion requires it. Foot direction and roll should be explicit pose/support controls, not a branch on head height. Preserve the source's actual paired footprint relationship; do not mirror two generic feet outward by default.

This is a proposed next asset method, not authority to implement it now. Pants, feet and floor should not all change in the same first causal canary.

## Bounded validation sequence after the R05 motion decision

1. First review the actual R05 rise clip at normal speed: determine whether the tube-root boundary is persistent, whether knee silhouette/contact drift occurs, and whether any new contour change affects this diagnosis. Do not reuse R04 stills as R05 motion approval.
2. If pants are next, keep pose/camera/head/feet/floor fixed and change only the waist–crotch–legs surface plus its necessary contour ownership. Check intended boundary loops, normalized weights, constant topology, no hip-root cap, evaluated shirt clearance and fixed bone lengths in a bounded set of loaded/standing poses. Keep any unresolved visibility flags explicit.
3. GitHub keys8058 and8117 compare the same source poses before/after. Include one actual larger leg view when the new shot route exists; a synthetic turntable cannot approve the source insert.
4. Render the complete60-frame rise interval only after severe still failures are resolved. Validate cloth flow/contour stability, knee bends, ankle/cuff contact and support at30fps. Then extend the same asset into the real insert/downward camera route; do not create an independently redrawn lower body for that view.

No scene has a new graphics/motion/final approval from this diagnosis. All implementation remains deferred until the actual R05 motion review.
