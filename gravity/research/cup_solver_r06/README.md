# Private R06 coupled cup solver: two completed trials, both rejected

**Status: diagnostic only. Do not integrate either pose as approved production.** No production source changed, no third trial was run and no image was rendered locally. The two candidate pose files are retained so the failures can be reproduced and studied.

## What was implemented

The prototype uses the actual R06 hand cages, 58 native rest-bone transforms and skin weights. It couples one world-space bowl trajectory, one bowl size for the whole clip, bowl-local surface contact patches, actual finger-chain forward kinematics, wrist orientation and arm pole controls. Wrists are derived from a real skin patch/contact pair; they are not independent screen-depth offsets. Fixed-length arm IK clamps unreachable targets and records the clamp as failure.

Five shared bowl pose knots cover F7954–7994. Finger/bowl image targets at **F7959 and F7984 were withheld from the optimization objective**. Camera/head/body staging and contact-onset priors already existed and used source chronology, so this is not an independent held-out camera reconstruction. The source's absent F7954 hands are never converted into hard wrist targets.

The native R06 checkpoint downloaded from GitHub was used for final validation. Its hand rest vertices match the exported model exactly; maximum rest-matrix difference is `1.49e-7`. Pure NumPy LBS reproduces native pre-subdivision hand positions over all 41 frames to less than `0.8e-6 m`. Acceptance checks use the actual `ARMATURE → SUBSURF` surfaces, including the closed bowl shell and current hatch geometry.

## Raw budgets and results

| | H0: fixed bowl size | H1: one global scale |
|---|---:|---:|
| Initializations | 1 | 1 |
| Unique optimization model evaluations | 900 | 900 |
| Optimization time | 62.52 s | 61.30 s |
| Size multiplier | 1.00000 | 0.85241 |
| Native integer frames evaluated | 41 | 41 |
| Minimum bowl/head gap | −7.08 mm | +18.55 mm |
| Active frames failing real pad contact | 35/35, each hand | 35/35, each hand |
| Active frames with hand/bowl intersections | 35/35, each hand | 35/35, each hand |
| Maximum actual pad gap | 8.52 mm | 9.66 mm |
| Worst actual selected hand vertex penetration into bowl | 17.71 mm | 13.85 mm |
| Bowl/current hatch-frame crossing frames | 12 | 9 |
| Bowl/current recessed-pane crossing frames | 9 | 5 |

Each trial allowed 900 evaluations and 150 seconds, with a feasibility phase capped at eight least-squares steps and a constrained SLSQP phase capped at 12 iterations. Both reached the shared evaluation cap before convergence. Best selected states were evaluations 447 and 453. No extra initialization or parameter scan followed. Native validation of both candidates took 19.99 seconds. Input export and non-search structural checks are separate from those optimizer counts.

At the two held-out keys, actual visible finger-cluster centre errors remain large:

| Held-out frame | H0 far / near | H1 far / near |
|---|---:|---:|
| F7959 | 215.5 / 192.3 px | 273.9 / 273.7 px |
| F7984 | 187.6 / 161.5 px | 61.8 / 64.3 px |

The source annotations allow about 15 px for visible finger clusters. The actual visibility calculation uses a visible bounding-box centre as a proxy, which is not exactly the same semantic feature; this qualification does not rescue these large errors. At F7969, H1's fitting proxy already misses by 132/202 px; native visible centres miss by 157/218 px. Most of that mismatch is the whole-hand pose.

**Initial occlusion correction:** a narrow analytic left-flank witness failed, but the complete actual head mesh still hides **48 H0 / 21 H1 bowl vertices at F7954**. The earlier witness failure must not be described as loss of all initial source occlusion. H1 also clears the head at every tested integer frame. These results do not establish that a sphere head or this camera is impossible.

**Motion also fails.** The prototype creates roll-frame branch jumps of 179.3°/176.5°. Large jumps also occur during active grasp: 177.7°/172.8°. A smooth bowl spline is insufficient when forearm frames are rebuilt independently each frame. Maximum hand-root frame steps are about 0.56 m. These are implementation/parameterization failures; neither candidate is suitable for a motion render or production replacement.

## Distinguish the failure causes

### Contact and optimization representation

A three-vertex distal-pad centroid can sit about 2 mm from the bowl while another phalanx or palm crosses its thick shell. The reduced model did not include full hand/arm mutual-intersection constraints or actual hatch-shell constraints inside the optimizer; native validation exposed these omissions. Mutual crossing counts refer to the complete arm-plus-hand meshes, so they do not prove every crossing is between fingers.

The two trials also use a restricted articulation model: one flexion scalar per digit with fixed joint ratios, four distal pads contacting the outer wall and one held contact mode. The source early far fingertips curl over the rim while the palm is hidden; later both hand fronts are visible. That phase change was not represented. These shortcomings invalidate a claim that the fixed camera, sphere or limb length is the unique cause of failure.

### Scene assumptions

H0 retains two head/bowl failures and large bowl-edge residuals. H1 removes head/bowl collision but still fails source pose, reach at four active samples, actual contacts, arm composition and hatch clearance. Both are finite, nonconverged trials. The hatch collisions are real against the current meshes; the pane depth and delivery mechanics themselves remain inferred source assumptions.

## Recommended continuation — proposal only, not trial three

Build a **bowl-local articulated grasp asset** before solving another shared trajectory. Keep the actual R06 skin, subdivision, bowl wall thickness and bone lengths. Solve actual joint rotations and stable contact patches against the complete evaluated hand surfaces, including palm, intermediate phalanges, thumb, bowl inner/outer shell and the other hand. Centroids may guide the solve but cannot certify contact.

Represent the source-supported phases explicitly: early far fingertips over the lip with a near wrapping hand, then the later two-hand front hold. Missing palms remain absent image constraints. Export a small set of validated bowl-local hand poses and bounded contact-preserving transition controls, with wrist transforms derived from those same surfaces. Interpolated transitions need surface checks; successful endpoints alone are insufficient.

The subsequent scene solve should move that bowl and both hands together. It may vary bounded grip controls while enforcing fixed-length arm IK, pole/forearm directions, crop entry, head/body/hatch clearance, observed bowl edges and source occlusion. Use continuous transported forearm frames and explicit joint-angle continuity rather than rebuilding roll from a reference vector that can become parallel to the arm. Source feature tracking should follow actual visible nails/finger patches, not equate a wrist or an all-finger centroid with every observed cluster.

Only after that intrinsic grasp family passes should a conditional camera/head/gauge change be tested. Name the constraint group that improves or remains incompatible. A failed bounded solve does not prove global impossibility.

**Lighting boundary:** `source_time_lighting.json` freezes frame-indexed source-time illumination states separately from geometry. Reuse its complete field state/configuration, including directions, broad band, colours and rim, rather than recomputing transfer from the changed withdrawal distance. This preserves the tested temporal evidence; it does not approve the current late spatial illumination map.

## Files and replay

| File | Purpose |
|---|---|
| `input_manifest.json` | R06 source hashes and source-video identity |
| `frozen/volumetric/` | Immutable local copies of the reused R06 modules |
| `export_inputs.py` | Build-only native anatomy export; no render call |
| `anatomy_inputs.npz`, `scene_inputs.json` | Actual rest geometry, weights and fixed source camera/body states |
| `r06_anatomy.blend` | Private native anatomy checkpoint; no room/face/final-scene claim |
| `solver_model.py`, `run_solver.py` | Coupled reduced model and exactly two bounded hypotheses |
| `H*_pose.npz` | All 41 proposed world bone/bowl poses, including failed states |
| `H*_result.json` | Raw optimizer budgets, bounds, parameters and per-frame residuals |
| `validate_native.py` | Read-only evaluation on the downloaded R06 checkpoint |
| `H*_native_validation.json` | Actual surface, reach, visibility and crossing evidence |
| `summarize_results.py`, `diagnosis.json` | Failure taxonomy, temporal checks and next method proposal |
| `source_time_lighting.json` | Frame-indexed illumination boundary preserved independently |
| `SOURCE_HELDOUT_*.png` | Private source evidence only; never material input or render output |

The optimization runtime used NumPy 2.3.5 and SciPy 1.17.0; native export/validation used Blender 4.3.2. Scripts resolve their private root from `__file__`. `validate_native.py` identifies the exact downloaded R06 `.blend` path in this workspace and verifies its geometry against the export before applying any candidate poses in memory. It never overwrites that input. Preserve the current receipts before rerunning anything: another optimization execution is outside the two completed trials documented here.

```sh
blender --background --factory-startup --python private_qa/cup_solver_r06/export_inputs.py
python private_qa/cup_solver_r06/run_solver.py
blender --background --factory-startup --python private_qa/cup_solver_r06/validate_native.py
python private_qa/cup_solver_r06/summarize_results.py
```

All actual image comparisons for a future candidate must still be rendered on GitHub. No mathematical, native-build or contact receipt in this package grants visual or motion approval.
