# Gravity — full reference reconstruction

**Status: IN PROGRESS. No scene is visually approved. No final film exists.**

This project reconstructs the entire supplied *What If You Grew Up in 100x Gravity* reference in native Blender. Target: 1920×1080, 30 fps, approximately 18:53.9 including the source audio tail. The reference file is private user input and is not redistributed in this public repository.

Start with `CHECKPOINT.json`, then `docs/PRODUCTION.md`, `analysis/source.json`, and `qa/issues.json`. The supplied controller is preserved in `control/`; read its `MASTER.md`. All frame identities use zero-based reference video frame numbers; source time is `frame / 30`. Blender's timeline can use those same integers.

## Current production decision

Observed: outlined drawn characters, cel shadow shapes, expressive faces and hands, perspective environments, atmosphere, bloom and extensive action. The original authoring software is unknown. The recreation will use actual Blender geometry/curves/materials and camera rendering. The old `staging/` custom Cairo/PIL render engine is preserved as prior work and is not a native-render quality baseline.

An existing authored contour library may be ported into native geometry after inspection. Reference pixels and AI-generated images are forbidden as scene/render substitutes. Reference images may only appear in clearly labeled QA comparisons.

## Work and render order

1. Analyze the full reference and record verified cut/action intervals.
2. Validate the difficult real timeline interval 268.6–275.6 s, gravity rise.
3. Fix character, room, camera and interaction defects before applying the foundation to dependent shots.
4. Complete each actual shot, synchronized still/sequence comparison and visual gates.
5. Assemble only after full reference coverage and per-shot gates pass.
6. Perform graphics, motion and full-cut QA; deliver final film and full synchronized comparison.

Run manifests, receipts and cache keys bind source/asset/runtime/settings to output. Workflow success never means visual success. Native outputs are stored as Actions artifacts with hashes and expiry in `qa/artifacts.json`; media binaries are not committed to git.

## Reuse and provenance

- Control toolkit: uploaded `GITHUB_RENDER_CONTROL_OPTIMIZED(5).zip`, unmodified initial copy; all supplied checksum entries verified.
- Prior authored contours: original project branch `gravity-staging-r2-fa3e`, commit `5476a23a159a685a83b78c3fbafa16f09a6e36bb`; no original source assets from the reference filmmaker are present.
- This work uses isolated branch `gravity-full-native-20261213` in the user's existing public animation farm. Other project branches remain unchanged.

## Native background cache

The R07 motion request uses a background rendered by Cycles from607 native room meshes, saved as a scene-linear EXR and placed behind native foreground geometry with the observed camera transform. This is one image-backed **native render cache**, not a source-video image. Direct mode has zero image inputs. Cache bytes, producer code, runtime and camera projection are checked; see `qa/native_room_cache_transition.json` and `qa/cache_integration_r07.json`. Original origin metadata remains unchanged. The old compositor approach was rejected after endpoint comparison and is not used.

R07's complete60-frame GitHub clip and native archive are downloaded and preserved; retrieval IDs and the actual visual FAIL are in `qa/github_motion_r07.json`. R08 has rendered body/FX/contact riskframes, not a new complete motion pass. Its editable foreground bank lives in `contact_native.py`, independently of the unchanged room producer. A fresh cache after that dependency split decodes to exactly the same float pixels as the prior room cache; see `qa/cache_contact_r08.json`. Subsequent contact-only edits do not invalidate that background cache. Current wide and insert failures are in `qa/rise_r08_risk_review.json` and `qa/insert_r04_gate.json`.

Later R08 work corrects the far foot and the room itself. See `qa/foot_r08_gate.json` and `qa/room_r08_review.json`; neither grants a final scene pass. Room changes were checked with direct native renders, so they have not reused an obsolete room cache. The 36 illumination coefficients are low-order native shader controls fitted to QA measurements, not source-image textures. Historical room A/B source patches and exact hashes are retained. Native scenes/frames are preserved in the two checkpoint archives recorded by `qa/native_outputs_checkpoint_r08.json` and `qa/native_outputs_checkpoint_r08_foot_room.json`.
