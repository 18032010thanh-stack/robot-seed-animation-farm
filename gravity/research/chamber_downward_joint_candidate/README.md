# PART05_001 — bounded joint room/camera/rig trial

**Status: implemented analytic/runtime candidate; G1 FAIL; AssetReady=false.** This revision is private. The previous rejected candidate remains intact in the sibling `chamber_downward_candidate/` folder. No main source was edited, no Blender build was run for this revision, and no local/native render was produced. The analytic gate failed, so the conditional build was not reached.

## Executable files

- `joint_trial.py`: the bounded joint solve and frozen-result replay. Train F8266/F8280/F8315; F8296 is excluded from optimization.
- `chamber_downward_joint.py`: a concrete runtime stage returning a camera, articulated 58-bone joint targets, fixed foot plants, room/floor parameters and source event states for every frame F8266–8315. It loads only `joint_candidate_controls.json`, has no media input, and blocks building while G1 fails.
- `joint_trial_receipt.json`: fitted parameters, actual residuals, bound hits, uncertainty and held-out results.
- `source_observations.json`: source measurements and uncertainties; no reference pixels.
- `runtime_stage_check.json`: all 50 runtime states checked analytically, including actual fixed chain lengths and exact correspondence with the frozen held-out receipt.
- `arm_branch_check.py` / `arm_branch_diagnosis.json`: one causal arm-depth branch enumeration on the frozen camera.

The original source SHA256 is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`. Source crops used to inspect the floor tray are kept outside this text/code candidate directory at `private_qa/chamber_downward_joint_reference_crops/`; they must not be copied into native render artifacts.

## Joint hypothesis

The trial fixes filmback X/Y to zero, preserves head radius0.57m, upper arm0.62m, forearm0.49m, thigh0.84m, shin0.72m and the 58-bone contract. It jointly infers metric stance, one static floor, vertical wall planes, three camera poses, a constant lens and the sparse rig controls. Camera translation is permitted: the visible top face of the small floor tray becomes substantially shallower while its width remains similar, so a fixed-centre rotation was not assumed.

The entire visible basin rim is constrained by a projected world circle, with approximately10px observation uncertainty. Circularity itself is an inferred hypothesis. Floor-tray edge correspondences constrain the floor direction and camera movement. The other broad floor marks are curved artwork; no unsupported orthogonal rectangular-grid or vanishing-point assumption is imposed. Initial head radii and body joints constrain the actor-to-room metric gauge. Upper-body controls are continuous; final unobserved upper body is carried from the middle pose by pelvis displacement.

The optimizer received one family of observations, one seed and fixed bounds with140 evaluations. A numerical metric defect was corrected: an arbitrary SVD conic sign and a singular implicit-distance gradient caused an initial false numerical stop. Those initial outputs are preserved with `numerical_defect_` prefixes and **are not evidence of visual or model failure**. The corrected distance is the shortest distance to a projected96-segment circle; `metric_self_check.json` records the targeted metric check. No alternate camera family or additional gauge-fit search was run.

## What improved

After the corrected bounded trial:

| Constraint | Observed residual |
|---|---:|
| F8266 training body joints | ≤0.6px |
| F8280 training body joints | ≤3.5px |
| F8315 training knees | about0.2px each |
| F8315 training ankles | 21.4 /16.5px |
| Training static-wall landmarks | maximum9.71px |
| Full final basin rim | maximum13.21px |
| Training fixed limb lengths | maximum0.0000106m error |

The same proportions can therefore fit the sparse knee and initial body observations in a different camera/stance gauge. This further rejects the earlier inference that a failed knee fit alone proves the shin proportion is wrong.

The camera remains a candidate. The solver exhausted140 evaluations, and lens28mm, final camera height0.55m, both wall offsets5m and basin centre Y0.5m reached bounds. The metric stance is approximately0.38848m. These are **not recovered original camera or room dimensions**. The existing native pigment has not been rebound to these new static planes; that operation is deliberately deferred until the analytic gate passes.

## Held-out frame and causal path correction

With no further gauge fit, F8296 initially had wrist errors152.5/154.4px while its ankles were about12px and static wall landmarks about9–17px. That separates a major actor-path error from a wholesale rejection of the useful camera/background fit.

The source body settles around F8303–8304, but the implementation kept interpolating body poses until F8315. The implemented correction moves the body endpoint to F8304. Arms now interpolate articulated segment directions and reconstruct their exact0.62/0.49m lengths; elbow and wrist positions are not independently interpolated. The fitted final knee itself defines the knee pole, removing an arbitrary pole offset from the runtime interface. None of these changes fits new gauge parameters or adds held-out targets to training.

The one frozen held-out replay after the source motion-end correction gives:

| F8296 target | Before motion-end correction | After correction |
|---|---:|---:|
| Wrist L |152.5px|118.0px|
| Wrist R |154.4px|92.8px|
| Knee L |55.3px|36.1px|
| Knee R |88.3px|81.6px|
| Ankle L |11.9px|11.9px|
| Ankle R |11.7px|11.7px|

The remaining wrist errors exceed their estimated14/25px source uncertainty. The source shoulder and elbow centres are above the crop at this frame; they were not invented as measured landmarks. Runtime projections of the whole candidate arm chain are included in `runtime_stage_check.json`. The source forearm entry/crop context and upper-body articulation/depth branch remain the next unresolved actor constraints.

## Arm branch diagnosis, not an adopted fix

The F8280 least-squares solution folded the elbows by68.6°/93.9° in depth. Exact ray–sphere intersections admit four chain branches per side. Choosing the least-bent downward branch based only on the training key gives22.8°/14.7° elbows. It improves held-out L wrist152.5→37.9px but worsens R154.4→173.4px. Therefore that universal branch rule was **not** adopted. It proves depth ambiguity and a need for coupled articulated source staging; it does not prove the hidden original arm pose.

## Runtime and gate

All50 states have arm-length error≤1.2e−16m, leg-length error≤3.4e−16m, zero reach clamping, and ankle-coordinate variation≤5.6e−17m. The runtime's held-out wrist pixels match the frozen analysis within3e−13px. These are analytic structural checks only.

`require_build_gate()` blocks this revision. There is no Blender build, shader/garment/hand render review, continuous native-motion review or audio approval. Native `100G`/surface-face/ring component routes remain preserved in the previous implemented candidate; they have not been claimed visually correct in this new camera gauge. Do not dispatch this as an accepted canary until the remaining coupled actor path and static native-art binding are resolved.
