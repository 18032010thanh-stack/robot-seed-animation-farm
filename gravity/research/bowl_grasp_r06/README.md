# Bowl-local grasp diagnostics on the actual R06 hand

These private experiments are **rejected grasp candidates**, not approved poses or production routes. No local image was rendered and no production source was edited. There was no third global H0/H1 scene trial. The scope here is one front-hold contact hypothesis in bowl coordinates, with actual ARMATURE → limit-SUBSURF skins and the complete native closed bowl.

## Preserved causal sequence

| Evaluation | Objective calls | Time | Interpretation |
|---|---:|---:|---|
| Original implementation | 351 | 35.11 s | Invalid objective sign; preserved in `invalid_sign_trial` |
| Corrected parity and roll sign | 800 | 193.51 s | Budget reached; rejected actual-surface gates; later bind-frame issue qualified independently |

Both runs used the same initialization, 48 parameters, fixed phalanx lengths, fixed bowl size, bounds, 800-call/240-second/18-main-step budget and one front-hold hypothesis. Middle/ring distal patches plus palm-or-thumb support were inferred contact identities. Source frames do not directly identify every hidden pad, wrist depth or thumb contact.

The closest-face-normal sign in the first implementation incorrectly labeled a point 427 mm outside the bowl as being inside. The corrected evaluator uses closed-shell three-ray parity, with an exact outside-bounds shortcut; nearest surface distance supplies magnitude and local contact normal only. The causal known-outside and known-inside probes pass before the corrected optimizer starts.

A forearm roll sign was also wrong. More generally, a hand anatomical frame must not replace a native bone’s absolute rest rotation: the native forearm bone-X differs by about 179.158 degrees from the projected hand anatomical-X. `bind_frame_correction.py` preserves that offset using `new_frame @ old_frame.T @ rest_rotation`. This correction was evaluated deterministically on the selected pose, without another optimization in this directory.

The corrected-sign trial still placed 50 left and 55 right thumb skin vertices inside the bowl shell, at maximum measured depths of 12.07 and 11.01 mm. Complete hand surfaces failed even when a few selected distal contacts were close. Those local contacts are not counted as approval or usable progress.

## Actual native construction defect

Independent `Armature.pose_position = REST` evaluation confirms self-crossings already present in the original skin. Pre-SUBSURF coordinates match the original mesh within 0.24 micrometres, so this result does not rely on the private FK code. The original base cage has 44/41 proper nonadjacent crossings, increasing to 74/47 after native limit SUBSURF. They concentrate at the thumb tube and palm port.

The construction repair is preserved separately in `../thumb_port_r06`. Its single shared loft rule passes the same rest intersection gate with zero crossings while preserving all bones, weights and polygon indices. The next authorized trial using that repair and full bind-frame mapping is isolated in `../bowl_grasp_thumb_r06`; it is not silently substituted for the rejected results here.

## Evidence and scope

- `anatomy.json` contains the exact rest matrices, base vertices, polygons, sparse weights, native nail meshes and complete bowl shell as text. No NPZ is required to read this anatomy.
- `front_hold_pose.json` and `front_hold_evaluated_surfaces.json` preserve the selected rejected pose and actual evaluated mesh arrays.
- `front_hold_receipt.json` preserves actual budget, source hashes, hard failures and native metrics.
- `corrected_candidate_diagnosis.json` separates native rest, selected pose and bind-only correction, with region-specific crossing examples.
- `direct_native_rest_check.json` independently verifies the native rest defect without FK target matrices.
- `method_decision.json` records the causal interpretation and limits.
- `invalid_sign_trial` retains the exact original implementation, outputs and evidence. Its scripts are historical source snapshots; reproduce them in a disposable sibling layout with the shared anatomy input, not by treating them as current approved code.

The arm shoulders are explicitly virtual support coordinates, not recovered scene anatomy. Canonical nail-facing and synthetic 41-sample transport checks are not source-camera or source-motion approval. No result proves that the reference camera, head sphere, limb lengths or source pose is impossible.

The exact native checkpoint SHA-256 is `9a19a9dd55e9a28f03f69c61137ded615dd9799aade78cd3d2452bffcd0003ec`; its draft archive is documented in `gravity/qa/volume_r06_native_archive.json`. In another workspace, set the native path only in a disposable anatomy copy and preserve the input hash. The source-time lighting boundary remains `../cup_light_timeline/cup_light_timeline.py`; future bowl movement must not silently re-author that timeline.
