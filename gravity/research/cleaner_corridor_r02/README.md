# Cleaner corridor R02 — actual-driven shared shape repair

## Frozen candidate

| Item | Identity |
|---|---|
| Forward runtime source | `ad08fd061e835ea9382fa750485284891dfd8edebd58b4bb1b2ee503bc677839` |
| Shared cleaner art | `24ee0a256d85740e80e4ae6161c5d3dcbc20a6afd4eda3d939a12abf741d5bb2` |
| Native Blender | `outputs/volume-ad08fd061e835ea9/cleaner_corridor_r02_8356_8356_animated.blend` |
| Native SHA256 | `9e1d4a0242686d8cb356236b0aee782dd1b76fe5dc04163b70e9c56942426af4` |
| Blender |4.3.2, Cycles CPU16,1920×1080,30fps|
| Primary staged scope |8316–8375,60 frames|
| Reverse environment only |8398–8436,39 frames; cleaner hidden|
| Excluded independent cut |8376–8397|

G1, G2 and G3 remain false. No R02 image has been viewed. No local render was performed. The native build is proof of construction/replay, not visual acceptance or completion of the60-frame performance.

## Actual evidence and common cause

All three source/native pairs8316,8356,8371 were viewed. Native PNG hashes independently match their receipts from run49245535131, commit8a648374444ad30181489bb07b29ce8bfb6a7c69, artifact16733476652/archive SHA6a313265851015b6dc33f77f3c1f2a457a6e97d8867463ff6af1b755ea96c279. `actual_baseline_review.json` records the exact PNG hashes. The private source MP4 and decoded pixels are never runtime inputs.

The failure is shared morphology and art support: a profile depth of.73r made the head too narrow, a long isolated ellipsoid made the nose protrude, and the.5316 head-only scale left a full-size capped collar exposed below it. Smooth round coat/sleeve support compounded the mismatch. These defects would also affect the frozen reverse adapter.

| Owner | Bounded repair |
|---|---|
| Skull, face, hair | One closed authored cross-section support, wider cranium/cheek/jaw, coherent native ink and posterior hair mapping, connected hooked nasal volume |
| Collar and coat | Collar surface sized from the actual constant head gauge, buried upper cap, tapered coat/back yoke and cloth sleeves with native matte fields;45 bone links unchanged |
| Shaft | Constant-radius cylinder with rounded cap, one dark grip/8 native curved marks, independent axial and radial gauge |
| Pane/wear | Two finite reflections attached to the same real glass plane; fine paint loss clustered around real chamber seams; retained vault chip centres with smaller flake size |

Camera and physical shell stay unchanged. All99 saved camera matrix/lens values differ from the actualV1 native file by at most3.5763e−7, a numerical rebuild difference. The underlying source camera error is still **29.34px** at the first vault and is not a source likeness pass. The legacy reverse environment error43.14px remains explicit; the separate frozen reverse adapter's updated camera is not imported here.

## Preserved rig and shared reverse API

`skeleton`, `_rig`, `_hand` and `pose` are syntax-tree identical to the frozen45-bone V1 asset. `rig_preservation.json` records that check. Head size is a configurable constant; call `cleaner.configure_head_scale(actor, scale)` once before pose baking so the collar follows the actual scaled jaw support. The new prop already contains the sleeve/marks; a later reverseR02 must omit its old extra `build_source_grip` call. Details are in `research/cleaner_character_r02/README.md`.

The canonical shaft candidate is1.0659124005m with0.03203135m wood diameter, inherited from the disclosed reverse gesture-plane/floor gauge. That is **not a uniquely observed absolute length**. Forward visible early grips and late caps/lines are preserved; hidden bottom height ranges 0.683623–0.716162m. Floor contact remains false. The old2.03836m floor pin is not restored. The new source scope does not identify a lower cotton mop head; no unobserved mop-head shape is added to this candidate.

## Rejected depth assumption and correction

The first repair sourceb079dbe7 passed native replay but overconstrained the entire late shaft to the glass X plane. It shifted the unobserved near grip296.5mm and exposed a hand at(578,1050) in8371, absent from the source. `rejected_coplanar_shaft` preserves that adapter/closure/proof and is excluded from runtime.

The corrected candidate retains the actualV1 world-space shaft directions for8356 and8371 while keeping the new constant length and capped prop. Only the staging file changed. This restores the source-matching depth hypothesis without an angle sweep or a camera change. The saved-scene diagnosis now places both late hands outside the picture:8371 R≈(642,1379), L≈(594,1133). Maximum hidden along-shaft adjustment is25.92mm. This is a projection check, not a full hand/shaft contact pass.

## Native evidence

- Build time69.43s; all99 object/bone/visibility states save/reopen with maximum error0.0.
- Every scene-owned raw mesh/curve/weight digest is byte-equal after reopening. Five primary-key evaluated actor geometry digests are also byte-equal; maximum coordinate difference0.0.
- Maximum fixed link error0.237µm.
- Read-only checks of all60 evaluated collar upper caps find0 cap vertices outside the actual saved skull; minimum signed nearest-surface margin is0.06829m in unscaled head coordinates. The silhouette/lower overlap still requires actual images.
-386 meshes,75800 vertices,39913 polygons and1282 curves.0 source images,0 Python frame handlers.

## Open visual and motion gates

The new head boundary remains approximately10–13px too wide per side at the main profile keys. The previous head was31.65px too narrow per side at8356. This records a bounded geometric change, **not a visual PASS**. Exact nose, eyes, collar silhouette, coat mass, source stylization, hand ownership and motion remain to be compared.

Frame8355 has a **7.39mm L-wrist target clamp** during the transition. The joints retain fixed lengths, but the target-contact state is unresolved and G2 remains false. The sparse keys and8375 hold do not certify intermediate timing. No further pose sweep is made before actual canaries.

The source warm wall band, detailed ceiling/floor/bench, exact vault art and full source lighting are still open. The pane/wear correction is bounded; it does not claim the corridor has passed likeness review. Reverse character/child integration remains separate and immutable in its frozenV1 folder.

## Next actual canaries

`controller_proposal.json` lists8356 first (profile anatomy, collar and cloth),8316 second (whole silhouette and visible grips), then8371 (capped tip/glass interaction and cropped-hand regression). Root controls publishing and scheduling. After those actuals,8341 turn and8355 transition are necessary motion risks before accepting the full60.

CLI remains `--start`, `--end`, `--out`, `--save-scene`, `--build-only`. Rendering is guarded by `GITHUB_ACTIONS=true`; reverse renders require an explicit environment-diagnostic flag and cannot substitute a full actor scene.
