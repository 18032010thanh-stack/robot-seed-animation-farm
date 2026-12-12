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

## Source timeline index

`analysis/shotmap_index.json` links16 frozen source maps and the three actual shots at8058–8265. It verifies coverage of all34015 frames by892 editorial segments, with12 seams continuing the same shot. The indexed records explicitly identify7563 viewed source frames; unsampled motion, blur and audio limitations remain. This index is a production specification, not a finished-scene count or a visual PASS.

## Native background cache

The current room W5 contains 1,274 native background meshes. Its chalk implementation also binds `head_native.py` into the cache producer and workflow cache key. Cycles renders them into a scene-linear EXR; a verified native emission plane applies the observed camera transform behind native foreground geometry. Direct mode has zero image inputs. Cached mode accepts only the native EXR whose bytes, producer, Blender runtime and camera projection pass the recorded guards. Source-video images are never scene inputs. The editable contact bank in `contact_native.py` remains outside the room cache.

The current room uses 36 low-order illumination coefficients fitted to QA measurements, with an authored coordinate field that follows the room through camera movement. These are native shader parameters, not source-image textures. Current W5 cache identity, strict producer guards and canonical direct/cached comparison are recorded in `qa/cache_room_w5_r11.json`: layout was reviewed at actual frames8058/8089/8098/8117; edge filtering differences remain recorded. The previous M producer/cache is preserved in `qa/cache_room_m_r10.json`. The previous room C cache remains preserved in `qa/cache_room_c_r08.json`. The earlier contact-only cache transition was pixel-identical, but that finding does **not** apply to the subsequent room revision.

R07's complete 60-frame GitHub clip remains a documented visual FAIL in `qa/github_motion_r07.json`. R08's complete 60-frame motion run is preserved in `qa/github_motion_r08.json` at frozen commit `02051e808a63094492298965686afcac018d6f44`. All 60 frame pairs have now been reviewed (`qa/rise_r08_motion_actual_review.json`): coupled impacts/contact continuity improve; particles, chalk joins, pressure, character shading and environment still fail the visual gate. HandD, FXR09d, roomM and contactC are now integrated with three actual key frames, recorded in `qa/wide_r10_integration_gate.json`. They are not covered by the R08 cloud run. R10 (`49026649120`, source `1e70c5a`) is now downloaded and all60 pairs reviewed: `qa/wide_r10_overall_actual_review.json`, body and FX detail reviews. Native receipts/cache/source/coverage pass technical checks; wrist-cap interpolation and late plume still fail visually. R11 integrates ankleF/contactD/HandF, FXK and W5 after four actual source-aligned keys8058/8089/8098/8117. Root reviewed full pairs, endpoint contacts and canonical direct/cache maximum-difference crop; no new missing layer or displaced background was observed. See `qa/wide_r11_integration_gate.json`. The complete60-frame GitHub request now verifies intermediate motion, particle appearance/handback and impacts. Body/chalk contours, local ridge material, abrasion and floor/contact detail remain visibly different; no scene approval. InsertL/M two-key repairs are preserved, with M fixing early bone/C occlusion while retaining all8137 pixels; N is addressing hand/forearm/wrist geometry independently. See `CHECKPOINT.json` for the latest observed run state.


Isolated HeadB now has three actual source-aligned keys8058/8098/8117 showing improved lower-face field; HeadA is retained with its observed local regression. FissureE has two actual keys improving the contact crack contour. These are frozen candidates, not changes to the running R11 source. See `qa/head_r11b_actual_review.json` and `qa/contact_r11_fissure_e_actual_review.json`; remaining details and full-motion gates stay open.

## Retrieving native checkpoints

The native archive records below contain exact file IDs, SHA256, source commits and retrieval instructions. They preserve editable scenes, actual PNGs and receipts; the applicable room EXR is included or explicitly linked. Reference media is not redistributed.

- `qa/github_motion_r07.json`: complete R07 GitHub frames, scene, cache and synchronous comparison.
- `qa/native_outputs_checkpoint_r08.json`: earlier R08 body/FX/contact and insert R01–R04 evidence.
- `qa/native_outputs_checkpoint_r08_foot_room.json`: six far-foot and direct room A/B/C frames.
- `qa/native_outputs_checkpoint_r08_cloth_r05.json`: five cached cloth frames, seven insert R05 frames, six saved scenes and the previous room C cache.

- `qa/native_outputs_checkpoint_r08_hand.json`: five hand48d actual frames and editable scenes; cache dependency recorded.
- `qa/github_motion_r08.json`: all60 cloud R08 PNGs/receipts, native scene/cache, MP4 and synchronized full-interval comparison.
- `qa/native_outputs_checkpoint_r08_r09_repairs.json`:20actual HandB/contactB/basinD/E/insertR06/FXR09 frames,20editable scenes and exact source overrides; no new visual approval.

- `qa/native_outputs_checkpoint_basin_f_g.json`: two isolated basin F/G native frames and editable scenes, retained as unapproved method evidence.
- `qa/native_outputs_checkpoint_guarded_repairs.json`:25native R06b/R06c/R09b/basinH/HandC/R09c frames with25editable scenes, committed source bindings and the existing cache dependency.

- `qa/native_outputs_checkpoint_d_e_basin_m.json`:17native R06d/R06e/basinI–M/HandD/FXR09d frames with17editable scenes; exact source bindings are preserved, including rejected methods.

- `qa/native_outputs_checkpoint_r10_integrated.json`:three integrated R10 actual keys, three editable scenes and the new native room M EXR, with producer provenance.
- `qa/native_outputs_checkpoint_insert_f_head.json`:four insert F actual keys and editable scenes; corrected head contour/timing retained, other defects remain open.

- `qa/native_outputs_checkpoint_vault_n.json`:one rejected vault-projection native frame and editable scene; retain the observed regression and source bindings.

Local key-frame archives are created by `tools/archive_native_keys.py --spec PATH`. It verifies every PNG receipt, saved scene, committed source bundle and native-cache dependency before packaging. The supplied `control/tools/artifact_manager.py` remains responsible for Actions downloads. An archive is evidence preservation, never visual approval.

- `qa/native_outputs_checkpoint_r10_github.json`:complete R10 cloud native archive, editable first-frame scene, verified room EXR,60-frame MP4 and synchronized comparison with durable retrieval IDs.

- `qa/native_outputs_checkpoint_o_w2_g.json`:seven retained native key scenes: G4, vaultO1, wallW2 1 and rejectedW1 1; all source/PNG/receipt/blend bytes verified and durably stored.
- `qa/room_r10p_actual_review.json`:same8098 integrated O/W2 background plus corrected window geometry, blue metal and reflection ribbons. Component gain only; depth-edge/material defects remain.

- `qa/native_outputs_checkpoint_pqr_ef_h.json`:12 native P/Q/R, HandE, FXE/F and H key scenes, including rejected material behavior; editable scenes/receipts/PNG and exact source/cache retrieval bindings preserved.

- `qa/native_outputs_checkpoint_f_ghi_ij_st.json`:11 native HandF, FXG/H/I, insertI/J and roomS/T key scenes; source bindings, editable scenes, actual receipts and linked M-cache retrieval verified. Rejected outcomes remain preserved as such.

- `qa/native_outputs_checkpoint_abd_jk_k_uvw3.json`:12 native ankleA/B/B+contactD, FXJ/K, insertK and roomU/V/W3 key scenes. Editable scenes and exact source/cache retrieval are preserved; contactC build failure remains a separate no-render record.

- `qa/native_outputs_checkpoint_ed_lm_w45.json`:10 native E4/L2/M2/W4/W5 scenes, exact committed source, editable blends, actual PNGs/receipts and linked M-cache retrieval; includes rejected early material behavior.

- `qa/native_outputs_checkpoint_ankle_f.json`:four loaded/endpoint ankleF+contactD native scenes, exact old-M dependency bindings and linked cache retrieval.
- `qa/native_outputs_checkpoint_r11_integrated.json`:four integratedR11 native scenes plus the new W5EXR/provenance, bound to source`a1adb472`; full60GitHub motion review remains pending.
