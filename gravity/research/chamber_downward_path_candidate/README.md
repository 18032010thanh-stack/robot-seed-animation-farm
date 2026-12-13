# PART05_001: bounded articulated animation-path trial

**Status: FAIL / private research candidate. No Blender scene build and no render were performed for this trial.**

Scope is exactly source F8266–8315, 50 frames at30fps. This implements a real runtime path, rather than only a plan, but it is not ready to produce a native proof. The source canonical SHA256 is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

## Implemented method

`path_model.py` provides a fixed-camera, hierarchical 3D pose. Seven semantic pose keys control pelvis, torso orientation/span, a fixed-width shoulder axis, neck orientation, upper-arm and forearm directions, knee poles, and hanging-hand frames. A monotone piecewise cubic Hermite path joins the controls, holds the initial body until F8271, and holds the settled pose from F8304. It reconstructs every limb with unchanged bone lengths rather than interpolating three independent joint positions. Ankles stay fixed in the world throughout.

`chamber_downward_path.py` is the actual Blender adapter: it poses the existing58-bone actor, persistent hands/fingers and meshes, uses the existing explicit-parent matrix conversion, checks rigid bone lengths/topology, and exposes `camera_state`, `downward_state`, `set_camera`, `apply_pose` and `require_analytic_gate`. It has no render command and opens no reference images. The adapter compiled successfully but was not executed in Blender because the combined analytic gate failed.

The frozen camera/spatial stage is copied exactly from the previous joint trial. **This task fitted zero camera, lens, filmback, room, basin or stance parameters.** An all50-frame numerical comparison with the previous camera implementation returned an absolute difference of0.0. This is an inferred, bound-hitting candidate camera, not a recovered original camera.

Native upper arm/forearm lengths remain.62/.49m; thigh/shin remain.84/.72m; spine remains.45/.47m. Clavicle and neck lengths are.441985569/.717361518m, derived from an already-existing native rest-rig receipt recorded in `native_rig_contract.json`. The main repository and its actor, face, geometry, materials, floor and camera modules were not changed.

## Source controls and the one trial budget

Train keys: **F8266,8275,8280,8286,8290,8296,8304**. All observations are semantic point/axis estimates with explicit pixel tolerances, not source contours. The right palm is often occluded by the thigh; no hidden palm landmark was invented.

**F8292 is the independent numeric holdout.** The entire source interval had already been viewed during earlier video review. For this trial, F8292 was not separately measured, supplied to the optimizer or used to select control values before the fitted controls were frozen. It was opened and measured only after the controls SHA was saved. The source observation metadata was later clarified to state this numerical, rather than globally unseen-visual, independence; no fitting coordinates were changed.

A single least-squares trial used its complete120-evaluation budget in48.84seconds and did not converge within that budget. There was no second solve, no holdout fitting and no camera change. Both the controls and the solver's non-convergence are retained.

## What improved, and what still fails

Errors below are pixel distances to uncertain semantic source points, **not image-quality scores**.

| F8292 independent holdout | Old sparse path | New articulated path |
|---|---:|---:|
| Left wrist |204.7|9.1|
| Right wrist |168.8|3.7|
| Left knee |153.5|10.5|
| Right knee |185.0|18.0|
| Left elbow |182.4|86.4|
| Right elbow |122.0|40.4|
| Left ankle |69.5|69.5|
| Right ankle |75.2|75.2|

The held-out palm centre is1.9px from its estimate; the middle-finger-tip proxy is2.2px; the knuckle line is27.5px away. Forearm-axis errors are0.51°/5.12°. These improve hand placement but do not excuse the incorrect left elbow/forearm projected length. Full details are in `frozen_path_evaluation.json`.

Most training upper-body and knee points now lie within their stated uncertainty; the largest non-ankle training ratio is about1.45times its tolerance. But fixed ankle errors at F8290 are91.3/95.6px, and the holdout still has a86.4px left-elbow miss. The maximum training/holdout normalized ratios are6.37/5.37 against the proposed2.5 limit. The combined gate is therefore **FAIL**.

The pure analytic50-frame check gives a maximum limb-length error of3.33e−16m, zero IK reach clamp, and zero ankle displacement. Those are arithmetic/structural properties of the equations, not a native Blender result or visual motion PASS. Exact foot soles and basin-lip contact are not verified.

## Two isolated causes

### 1. Frozen camera timing still misses the source between keys

The fixed room landmarks expose a shared displacement that cannot be attributed to the actor. At F8290, six already-tracked static landmarks project approximately73–85px too low; their total errors reach85.9px. At F8292 their vertical residuals are approximately58–66px. By F8296 the maximum is16.7px, and after settling it is9.7px. Tracker correlation and per-landmark vectors are retained in the evaluation receipt.

The planted ankles are correspondingly too low at those intermediate frames. Their errors remain exactly unchanged between old and new actor paths because the camera and world ankle coordinates are frozen. Moving knees, changing shin length or sliding feet would hide this camera-time error rather than fix it. The dense source evidence invalidates the earlier assumption that matching three spatial camera keys plus a generic smootherstep also matches the camera motion.

This is **not proof that only time remapping is sufficient**. The frozen spatial path may still have residual errors; no new camera solve was allowed or performed here. A bounded evaluation of time along that same path is a justified next causal test, with lens/filmback/gauge/room geometry held constant.

### 2. Smooth angular interpolation still traverses uncertain depth branches

The path is continuous and has fixed bone lengths, but some controls change depth too quickly. Between F8277 and8278, the analytic right elbow and wrist move.310/.303m in the candidate's world gauge. This is roughly9.3/9.1m/s at30fps; the exact metric gauge is inferred, but the large excursion still flags weakly constrained hidden-depth motion. Pelvis/head also move approximately.113/.119m in a late frame interval. Active late torso/shoulder bounds and the failed holdout elbow show that the extra keys did not resolve the entire articulation.

The method has not proven a physically or visually correct actor path. Also, several pose controls partly compensate for the wrong camera timing. **A corrected camera time curve cannot simply be combined with these controls and declared solved**; the actor path would need one causal re-evaluation under the corrected projection, with consistent depth-branch/velocity constraints.

## Integration and preservation

The authoritative no-build status is `analytic_gate.json`, and `require_analytic_gate()` rejects this candidate. Keep the earlier rejected camera/pose candidate, the failed three-key joint path and the rejected least-bend arm rule; this trial supersedes none of them as a production-ready scene. Their documents remain in the sibling candidate directories.

If a later authorized bounded test resolves the two causes, the existing native100G stencil, head-eye events and world-space ring component routes from the earlier private candidate can be reused after checking current garment UV topology and floor placement. They are not rebound or rendered here. The root's main source has progressed independently; never silently assume the old front-panel index contract still matches a revised garment.

Only text, Python and JSON/log evidence belongs in this candidate package. Exact reference PNGs remain in the sibling `chamber_downward_path_reference` folder and are never Blender image inputs. `source_extraction_identity.json` records the canonical source identity and pixel-exact verification against previously extracted keys. There are no source-media, image, video or Blender binaries in this preservation package.
