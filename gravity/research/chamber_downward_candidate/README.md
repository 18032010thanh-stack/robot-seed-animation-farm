# PART05_001 / F8266–8315 — private executable candidate, G1 FAIL

This folder contains an implemented Blender candidate, not an approved shot. No source in the shared repository was edited; no local rendering was performed. `chamber_downward.py` uses the current R07 actor and native chamber/floor. It is deliberately absent from the production driver.

## What is implemented

- One perspective camera with fixed world centre and smooth pitch, focal and filmback controls. The room itself stays fixed. The camera holds after F8302.
- A separate 3D pose path for the existing 58-bone actor, with constant thigh/shin and arm lengths, bilateral fixed world ankle targets, positive-X toe directions and hanging open hands. The existing head, skin, shirt, pants and feet topology is retained.
- Five native head-surface eye/brow states for the observed F8272–8275 eye opening; the same head/face geometry and curl remain attached in 3D.
- A native scalar `100G` stencil shader in the actual shirt's persistent front-panel UV coordinates. It follows cloth deformation, has no image texture, and is not a camera-facing text plane.
- World-space thin sole loops from F8305, expanding floor curves and deterministic dust specks from F8306. No preceding bones/x50 chalk overlay is included.

## Evidence and inspection

The canonical source is SHA256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`, zero-based 1920×1080 at 30 fps. All 50 frames were visually inspected: F8266–8314 with video_view at 30 fps, F8315 as the exact canonical PNG. The private clip decodes 50 frames; its container reports the last timestamp 1.633333s, while the logical 50-frame interval is 1.666667s. The clip and `inspection_frames/` are reference material only and must not be published as native output or loaded by Blender.

`background_observation.json` contains approximate manually selected static landmarks and normalized patch tracking at half resolution. Tracking is quantized to 2px and has compression/occlusion uncertainty. `camera_fit.json` records the bounded shared-camera hypothesis; `actor_fit.json` records sparse 3D joint fit residuals. `candidate_config.json` contains only the world-space/camera controls required at runtime. Neither images nor source pixel measurements enter the shader.

## The one build-only check

Run `build_only_check.py` in Blender 4.3.2 using the gravity repository on Python's path. It builds the chamber and actor once, then checks eight frames and one shuffled revisit. The actual receipt is `build_only_receipt.json`, including exact source/private hashes. Elapsed time was 39.51s, bone count 58, zero external image/movie/sequence inputs, maximum evaluated bone-head error about 1.28e-6m, unchanged actor topology, and deterministic revisit. This is structural validity only.

## Blocking failures — do not dispatch as an approved scene

1. **The camera/room/actor gauge is not resolved.** The bounded camera fit reaches filmback parameter limits (+600px initial X, −400px late Y). Native wall landmarks have about 15.59px coordinate RMS; the final basin centre is about 5.94px from the approximate source target. Tracked static-background key residuals reach 26.43px. Those facts do not identify the original camera or prove the metric room reconstruction.
2. **Sparse pose projection fails late knees.** Actual build F8296 errors: knees 57.8/75.8px and ankles 39.8/41.4px. F8315 knees miss by 121.47/125.43px while the fixed ankle targets project at the chosen final targets. This only rejects the combined bounded hypothesis. It does **not** establish that the R07 shin proportion is wrong. The inferred camera/depth scale can dominate this discrepancy.
3. **Unobserved upper-body interpolation is not a validated motion path.** The first pose key spans F8266→F8280, while source initially holds until approximately F8271. In the build, head centre F8272 already moves to (1162.98,279.61), so the early hold is wrong. Late off-crop upper-body priors can also drift independently; a continuity-constrained solve is required before rendering. No hidden priors are counted as observed joints.
4. **A fixed ankle target is not foot-surface contact approval.** Reorienting the inherited feet produces evaluated minimum Z≈+0.0233m on L and −0.0230m on R. The right foot penetrates nominal z=0 and the left sole is above it. The source's local basin relief and the inherited foot roll remain unresolved. Feet were not deformed or shifted to conceal this.
5. Source-sensitive shirt drape, hand silhouette, exact face staging, stencil shape/placement, floor ring opacity and curve/foot occlusion have no native render evidence in this new shot. There is no audio implementation or actual continuous-motion review.

## Files root may preserve as research/code

`chamber_downward.py`, `candidate_config.json`, `source_observation_receipt.json`, `camera_fit.json`, `actor_fit.json`, `background_observation.json`, `build_only_check.py`, `build_only_receipt.json`, `build_only.log`, this README, and the analytic diagnosis added separately. The fitting scripts are reproducible research helpers. `camera_preliminary_rejected.json` preserves the rejected earlier floor gauge transparently.

Do not copy the source clip or `inspection_frames/` into a native render artifact. No `.blend`, rendered image, native clip or AssetReady claim is supplied by this candidate. Next action: isolate the camera/room depth gauge from anatomical proportions analytically, keep the same rig and planted feet constraints, then repair only the identified cause before any GitHub canary.
