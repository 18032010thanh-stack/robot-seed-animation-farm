# Gravity — full reference reconstruction

**Status: IN PROGRESS. No scene is visually approved. No final film exists.**

This project reconstructs the entire supplied *What If You Grew Up in 100x Gravity* reference in native Blender. Target: 1920×1080, 30 fps, approximately 18:53.9 including the source audio tail. The reference file is private user input and is not redistributed in this public repository.

Start with `CHECKPOINT.json`, then `docs/PRODUCTION.md`, `analysis/source.json`, and `qa/issues.json`. The supplied controller is preserved in `control/`; read its `MASTER.md`. All frame identities use zero-based reference video frame numbers; source time is `frame / 30`. Blender's timeline can use those same integers.

## Active volumetric reconstruction checkpoint

The active result is **VOLUME_R09**, GitHub run49078740594 at commit0252d50a. Seven1920×1080 native keys and the common full-shot garment bake are preserved. **All seven scenes remain visually unapproved.** The exact cache adapter passed; the garment pattern/support failed actual image and native geometry checks. Head color improved locally while the source shadow boundary remains wrong. Read `qa/volume_r09_actual_review.json` and `qa/volume_r09_native_archive.json`. Later sections also preserve earlier V1 history; they are not current scene approvals.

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

R11 (`49035705925`, source `a1adb472`) is downloaded, technically verified and visually reviewed over all60 exact frame pairs8058–8117. HandF return, coupled load and ankle/contact continuity are retained. Graphic defects in cloth, local head fields, particles and ground detail remain; no scene is approved. See `qa/github_motion_r11.json` and its three linked visual reviews. The comparison has zero time offset; subjective normal-speed playback and listening remain unverified.

Frozen repairs retain bounded gains: HeadD includes B shading and C curl repairs, with four actual keys; FissureE2 and frontG2 remain separately verified. SleeveH4 retains contour/rim/seam gains at three keys. TrouserI3 restores the low ankle glint lost by I2. R12a is an exact source-only G2/H4/I3 composition, still awaiting combined visual QA. ParticleL2 fixes coplanar islands; M/N improve plume/zero assembly but need further work. InsertN6 retains wrist/palm-band gains, while N7late and N8early expose local topology regressions and are held. N3 head/label and F fissure now have actual bounded gains; their combined motion is still pending. R12b exposed a real late cloth gap/spur; O/O2 and N9 regressions remain recorded before their replacements. These candidates are separate from R11 cloud footage and are not final approvals. `CHECKPOINT.json` identifies active work; each actual review records residuals and limitations.

The shared workspace filled during QA. Only local ZIP wrappers with matching durable archive hashes were evicted; native source, PNGs, saved scenes and room caches remain. `qa/storage_recovery_20261213.json` records recovery and partial-output handling.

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
- `qa/native_outputs_checkpoint_r11_integrated.json`:four integratedR11 native scenes plus the new W5EXR/provenance, bound to source`a1adb472`; the later cloud60 review is recorded separately below.

- `qa/native_outputs_checkpoint_r11_github.json`:complete R11 cloud60 native frames/receipts, scene/W5EXR, 2-second MP4 and exact synchronized comparison, all durably stored and reviewed.
- `qa/native_outputs_checkpoint_head_ab_fissure_e.json`:six native HeadA1/HeadB3/FissureE2 scenes, exact source bindings and W5 cache retrieval.

- `qa/native_outputs_checkpoint_g_h_n123.json`:nine native G/G2/H and N/N2/N3 scenes, exact source bindings and linked W5 cache.

- `qa/native_outputs_checkpoint_h234_n456_ll2_i.json`:seventeen native H2/H3/H4, N4/N5/N6, K-control/L/L2 and I scenes, including rejected regressions, bound to source64c778c and the W5 cache.

- `qa/native_outputs_checkpoint_cd_i23_mn_n78.json`:seventeen new native HeadC/D, I2/I3, FXM/labelN and rejected insertN7/N8 scenes; source104cb1b, exact images/receipts/editable scenes and W5 cache retrieval.

The N3 head producer has a newly rendered native cache, recorded in `qa/cache_head_n3_r12.json`. Its linear RGBA pixels are exactly the previous W5 pixels; unchanged projection evidence is retained, with new source provenance. `qa/storage_recovery_r12.json` records eviction only of verified durable ZIP duplicates.
