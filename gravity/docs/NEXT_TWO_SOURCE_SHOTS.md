# Next two real Gravity shots — bounded implementation tasks

**Status: implementation specification only. Neither shot is implemented or approved by this document.** Current R05 motion and R06 surface candidates keep their own gates. Use the exact source SHA256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`, zero-based frames, 1920×1080 at30fps. No V2, reference-image rendering or local Blender rendering.

## Selected route

| Order | Real source shot | Scope | Why it is the next useful test |
| --- | --- | --- | --- |
| 1 | PART05_001: head/chest to feet in chamber | F8266–8315;50frames;1.666667s | Reuses the current actor, garment, chamber and damaged floor while exposing the entire body through a continuous camera move, changing leg extension, hanging hands, bare feet and surface-bound shirt lettering. Less new architecture than the pullback. |
| 2 | PART04_012: reclining actor and chamber pullback | F6807–6892;86frames;2.866667s | Tests a genuinely different anatomical pose, pad/support contact, head/hand orientation, room parallax and a high wide camera. It must contain the reclining actor; the old standing/orbit placeholder is excluded. |

Evidence: `gravity/analysis/shotmap_08266_10499.json#/shots/0`, `gravity/analysis/shotmap_06300_08057.json#/shots/11`, the same IDs in `gravity/production_manifest.json`, and `gravity/docs/FOUNDATION_SPEC.md`. The full manifest remains892 editorial/index records covering34015frames, not892 completed scenes. Coarse block resource labels such as protagonist_adult do not override the observed shot-specific round-head design.

## Task1 — PART05_001, F8266–8315

### Observed content and bounded evidence

New direct inspection in this planning task: exact canonical source8266/8280/8296/8311/8315, extracted by full-stream FFmpeg `select=eq(n,global_frame)`. Private evidence is in `private_qa/next_proof_source/`; it is not a production asset. Existing V1 source-map inspection densely covers8280–8297 and records no cut in that camera move.

F8266 shows tired half-lidded eyes, sweat, broad neckline/short sleeves and the100G chest stencil. Eyes are open by8280. The camera travels downward through torso and hands to the legs;8296 still has bent knees, whereas8311/8315 show greater leg extension. Bare feet occupy the cracked depression and thin pale rings surround them late in the shot. This is **camera movement plus body articulation**, not a pan over one held pose. Exact onset of the eye change/rings and any foot lift remain to be checked in the50-frame source clip during implementation.

### Implementation contract

1. Add one explicit `chamber_downward` shot route, valid only8266–8315. Do not extend the existing rise range and accidentally invoke an older contour driver. Preserve current cup/rise routes and their dependency identities.
2. Reuse one frozen native actor/58-bone rig and the surface candidate that has passed the preceding canary review. Derive the initial bent stance from actual8265/8266 continuity, then author skeletal torso/leg extension and hanging-hand pose. Do not resize limb mesh or rebuild its silhouette per frame.
3. Solve one camera path using static vault, wall-tally, baseboard and floor landmarks before adjusting anatomy. Camera tilt, translation, focal length and shift are candidate parameters; existing imagery does not uniquely recover the original camera. Keep one physical floor/contact basin and room. Do not animate room pigment in screen space to follow the camera.
4. Add100G as editable native surface-bound glyph geometry on the same garment, with its distortion driven by the garment. Reuse sweat/eyes/outline vocabulary; remove preceding chalk bones/x50 if the source cut no longer shows them. Preserve bare feet/cuffs/toe marks and the asymmetric floor cracks.
5. Give the late pale foot rings a declared native geometry/FX space and source-frame lifecycle. Define support/contact from observed foot-to-basin motion; do not assume rigid planting or levitation without the clip evidence. No automatic physics or generic evenly spaced crack spokes.
6. Keep pose, camera, contact and FX state separately callable and deterministic. Save the complete50-frame editable scene; receipt must name the full scene/FX scope, actual source hash and all new dependencies.

### Gates and deliverables

First GitHub risk keys:8266,8280,8296,8315. G1 compares full frames and crops for head/neck/garment, hand silhouette, knees/cuffs/feet, floor depression/cracks, vault perspective, material and rim. All required elements must be present; a good face does not compensate for wrong legs/floor. Before rendering, record target landmarks with uncertainty; projected residuals must fit that uncertainty and cannot replace visual review.

Then render all50frames. G2 requires an actual30fps native clip with exactly50 unique source identities, no cut inside the shot, no duplicate/held replacement frames, matching camera-motion direction/acceleration and body-extension timing. Compare the source at normal speed, then inspect only flagged frames. Check foot/contact/cloth/ink stability, no tearing or bone-length drift, stencil attachment and exact ring/eye events. No graphics or motion PASS follows from encoding/decode alone.

Technical completion: source/dependency-bound PNG receipts, full animated `.blend`, decoded50-frame clip and explicit G1/G2 review. Audio is a separate unresolved production gate; a silent proof must be labelled silent.

## Task2 — PART04_012, F6807–6892

### Existing evidence and blocker

The source shows the actor lying on a gold pad/gray slab, one arm extended and one bent near the face. Forearm bone light is bright around6825, reduced by6840. The camera accelerates upward/back and changes direction, revealing the damaged chamber and REGEN1.0s monitor. V1 dense6848–6878 evidence establishes a continuous move, not a hidden cut.

Reuse `gravity/qa/chamber_pullback_camera_targets.json`, `chamber_pullback_pose_targets.json` and `gravity/research/pullback_candidate/`. The preserved candidate supports only6857–6892 and explicitly has `rig_pose_ready=False`. F6807 calibration failed; the rejected10mm/below-pad branch cannot be used. The held mid-frame actor mapping misses final wrist/elbow/hip/toe by roughly15–24px, exceeding the small final actor's annotation uncertainty. Camera/support fitting has not solved the actor.

### Implementation contract

1. Implement dedicated `reclining_targets(frame)` on the shared rig. Keep both arms and legs, even when occluded. Solve hidden joints with retained lengths; do not rotate the standing actor82degrees and call it lying. Neck, garment, near curled hand and far relaxed hand need genuine reclining deformation.
2. Use one fixed world gauge and shared slab/pad mesh with thickness. The preserved mid/final seed uses head radius.57m, slab2.7839×6.6997m, pad topZ.31m and lens24.7014mm. These are an inferred gauge, not original dimensions. Keep the explicit contact correction and residuals; do not pretend the current seed is a solved room.
3. Resolve the initial cropped pad correspondence jointly with head, torso and static room edges, using the actual6807–6857 clip. Bound this to one calibration hypothesis set. If initial and final geometry cannot agree within recorded uncertainties, report which constraint fails and reconsider pose/depth/art direction; do not invent a cut, fill early frames from another shot, or enter another focal-length search spiral.
4. Preserve one fixed room for the camera path. Add only the revealed source vault, shelf, towel, wall tallies, monitor and floor target/light pool; adapt existing V1 native assets. Camera must remain in a coherent room and its path must not pass through visible walls. Full-room coverage/parallax must be evaluated, not inferred from a camera-only fit.
5. Forearm bone glow is native diagram/FX content with explicit attachment and fade timing. Do not treat it as a skin texture or infer anatomical x-ray alignment solely from bone names. The text REGEN1.0s must match the source and remain on its real monitor surface.

### Gates and deliverables

First GitHub keys:6807,6825,6857,6892. G1 requires reclining identity, visible/hidden-limb logic, pad support, near/far hand shape, cloth, face/curl orientation, room architecture and monitor. Compare head/slab/environment errors against their documented per-landmark uncertainties; F6807's cropped head radius uncertainty is not permission to ignore pad correspondence. No key is replaced by a standing turntable.

Then render all86frames. G2 requires86 unique source identities at30fps, continuous camera and correct acceleration without an invented cut, coherent parallax/occlusion, source-matched residual actor motion, stable head/pad and body/support contact, and the measured glow lifecycle. Do not count partial6857–6892 as completion of this shot or as proof that the actor works from a third angle.

Technical completion is a full animated native scene, verified PNG/clip coverage and separate graphics/motion review. If initial-view calibration remains blocked, preserve the partial scene and report exactly6807–6856 unresolved; do not bulk-render substitutes.

## Execution boundaries and full-film closure

This two-shot route extends capability; it does not remove the outstanding rise insert8118–8143 or rise return8144–8265. Those remain required to complete the contiguous8058–8315 chamber sequence, including its exact8118/8144/8266 cuts. Do not concatenate the selected two disjoint proof clips as though the intervening source content were produced.

Use one structural check and one risk-key batch per new representation, followed by the contiguous clip only when severe G1 failures are resolved. After two non-improving repairs to the same cause, preserve the evidence and change that method/asset assumption. Do not expand into city/crowd/medical assets during these bounded tasks. Once the shared family passes, reuse it through the existing content-block/resource graph; the rest of34015frames remains mandatory. G3 still requires complete-film coverage, continuity, authorized audio/tail and full playback after all shots pass G1/G2.
