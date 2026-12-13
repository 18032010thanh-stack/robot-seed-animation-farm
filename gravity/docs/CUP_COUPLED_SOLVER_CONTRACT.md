# Cup scene contact solver contract — bounded proposal after R06 review

**Status:** PROPOSED; no solver run, source change, render or visual approval. R06 commit `3cb8177` remains frozen. This document defines one coupled scene solve, not another independently chosen bowl depth or wrist offset.

## 1. Evidence and the corrected feasibility domain

The companion receipt is `private_qa/cup_depth_feasibility_r05.json`, with `active_grasp_qualification` defining the revised statistics. Its geometry comes from the frozen R05 native scene `private_qa/volume_r05_b001/outputs/volume-e679e999e91b171e/cup_7969_7969_animated.blend`; it does not certify R06 hand-cage surfaces. Source SHA256 is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

The requested predicate `cup_state(frame)['bowl']['grasp_weight'] > 0.7` selects **F7960–F7994, 35 frames**. F7960 has weight 0.70304. F7954–7959 are excluded from sustained-grasp statistics. This is the existing staging activation curve, not a separately measured source contact onset. Direct source annotations within this domain exist at five keys: 7964, 7969, 7974, 7984 and 7994.

| Tested construction, with its original anchor assumptions | Maximum shoulder–wrist distance | Existing arm length | Reach failures | Maximum residual to inferred staging wrist cue |
|---|---:|---:|---:|---:|
| Same bowl size, minimum forward ray translation for head clearance | 1.2961 m, F7962 near | 1.11 m | 22/70 hand samples; F7960–7971 | 260.79 px, F7960 near |
| One constant 0.70 bowl scale, projection-preserving camera homothety | 1.5773 m, F7994 far | 1.11 m | 70/70 hand samples | 218.37 px, F7960 near |

These wrist residuals are **not errors against directly observed wrist joints**. They compare the tested construction to `_GRIPS`' inferred/interpolated staging cues. Both constructions also retain a restrictive 25 mm palm standoff and 105 mm world-vertical wrist offset. Their failure does not rule out other actual surface contacts, wrist orientations or articulated hands. The reported palm-point-to-shell distance likewise is not hand-skin clearance.

The complete R05 cup clip is available at `private_qa/r05m_motion/G_CUP_VOLUME_R05_MOTION/proof.mp4` (41 frames, SHA256 `fb20753b6583fbc15b53703b1dc1f9c858a12ca9de52480afa7a644d5393c216`). The parent reviewed the complete motion; this contract's author directly compared the exact F7994 source and decoded R05M key. In the source, a forearm enters diagonally from the lower left and the elbow extents continue out of the crop. The candidate exposes both bent elbows across the lower image. Matching wrist projection alone therefore does not recover the source arm pose. This image observation does not establish that the limb lengths are wrong: camera depth, shoulder position, elbow swivel/pole and forearm orientation remain coupled.

F7954 has no defensible source finger, palm or wrist target: all corresponding source fields are null. Its offscreen staging wrists cannot be hard constraints. Its visible bowl/head ordering remains useful: the head obscures the left bowl portion. The 0.70 front construction changes this ordering despite preserving the mathematical projection of every bowl vertex. F7959's visible fingers remain valid reach/partial-contact evidence even though weight 0.6 excludes that frame from the sustained-grasp summary.

The existing full-size shell penetrates the sphere-head model in 16 active frames, F7960–7975; maximum penetration is 0.2723 m at F7969. This is a scene placement conflict that a local finger correction cannot remove. Neither the two tested constructions nor a future unsuccessful local optimizer prove that the whole reconstruction is impossible.

## 2. Immutable inputs and typed observations

Freeze hashes for the native scene, `cup_stage.py`, `props.py`, `character.py`, the source annotations and the solver. Export actual rest/bind transforms, evaluated mesh ownership and the hand FK convention once. Preserve one coordinate system and the current 30 FPS source frame numbers.

Initially hold fixed the current camera trajectory, lens/sensor, fixed hatch rectangle, head pose/shape, shoulder/body staging, bone lengths, and bowl shell profile. They are **tested hypotheses**, not recovered ground truth: the lens/metric gauge is nonunique, the sphere is an approximation, shoulder centres are inferred and physical bowl dimensions were not measured from the source. Record these assumptions in every residual receipt.

Use `gravity/qa/cup_projection_targets.json` as typed evidence:

| Observation class | Treatment |
|---|---|
| Head outer-ink outline/centre | 8 px annotation uncertainty; account for the separate ink shell. Do not use curl or completed hidden silhouette as exact boundary samples. |
| Visible finger-cluster centres | 15 px uncertainty. Compare to the visible corresponding finger surface group, not a wrist or palm marker. Visibility-dependent cluster membership must be explicit. |
| Forearm axis, contour direction and crop entry | Annotate the visible segment and its tangent, crop intersection and uncertainty. Source elbows extending out of the crop provide visibility/inequality evidence, not a fabricated exact elbow joint point. |
| Estimated palms | 30 px uncertainty, weak prior. Far palms at F7959/F7964 are null and contribute no residual. |
| Inferred full-bowl centre | 40 px early, 25 px at F7984/F7994, weak prior. Hidden full-box edges are not measured visible contours. |
| Bowl bottom | Use the per-key 15/35 px uncertainty and visibility qualification. |
| Visible bowl edges and source occlusion | Add a small, identified set of visible edge segments/occlusion witnesses with uncertainty recorded before solving. The existing 40 px centre uncertainty does not license 40 px drift of every visible edge. |
| Hatch/background | Preserve source-key edge/corner constraints and their recorded uncertainty when testing camera assumptions. |
| `_GRIPS` wrists | Initialization or weak diagnostic prior only. No independent depth constraint. |
| Null/absent feature | Omit it; never replace null by a guessed pixel or world point. |

The current source labels near/far hands by screen position. Anatomical left/right is a model convention and must not be silently inferred from occluded frames. Finger identity and contact modes need a small explicit mapping, not an automatic equality between every source cluster and the same named fingertip.

## 3. Shared variables and the contact-derived wrist

Use one bowl mesh with one physical size for all 41 frames. The initial problem fixes the existing 0.420 × 0.420 × 0.270 m shell. A later size hypothesis may expose **one global uniform scale**, never per-frame scaling. Bowl pitch/roll are unknown in the hidden early view and may vary through a small smooth pose curve within declared bounds; they cannot be repaired by screen contour reshaping.

Parameterize bowl world pose with at most five SE(3) knots at F7954, F7964, F7969, F7974 and F7994. Interpolate translation smoothly and rotation with a continuous shortest-arc quaternion curve. Evaluate all 41 frames. The knot curve is a single trajectory; each frame does not receive its own free depth.

For each hand, use up to four phase knots for actual wrist orientation, elbow swivel and a small set of real finger-joint synergies: grouped flexion plus index/little adjustment and thumb opposition. Synergies expand to the existing articulated finger/hand bones and preserve phalanx lengths. Use explicit joint-angle bounds derived from this rig, with the bounds recorded. Do not assume the current per-digit radial tip-gap calculation proves mesh contact or valid thumb opposition.

The elbow swivel/pole is an explicit part of this shared solve. A fixed arbitrary pole can put both elbows across the lower frame even with plausible hand positions. Constrain the projected forearm direction, visible contour and entry at the lower crop together with elbow visibility. Where the joint itself is outside the image or hidden, constrain that admissible region rather than guessing its centre. This can change the arm's plane without changing bone length; reach is evaluated only after the camera-depth and pole hypotheses are stated.

Define contact patches on the **actual bowl outer wall/lip** using facet plus barycentric coordinates, or continuous profile azimuth/height mapped onto the facet. Define the matching pad/palm patches on the deformed hand mesh. A contact has a stable identity through its held phase; only a small bounded slide or an explicit release/regrasp is allowed. The old two front anchors are starting hypotheses, not mandatory anatomy. Source dorsal nails support the visible hand orientation but do not by themselves locate all hidden contacts.

For a designated contact pad, let `c_b` be its bowl-local contact point, `h(q)` the corresponding articulated hand-surface point relative to the wrist, `T_b` the bowl transform and `R_w` the wrist orientation. Derive wrist translation as:

`W = T_b(c_b) - R_w h(q)`

Thus the wrist follows the same bowl, contact patch and finger pose. It has no independent `bowl_depth - 0.17` controller and no fixed world-vertical palm offset. Other pads impose shared contact residuals on that same wrist. Arm IK must realize `W` and `R_w` with the existing shoulder, upper arm, forearm, twist and wrist chain; unreachable targets or invalid joint rotations stay explicit failures. Before contact, derive the hand pose from a bounded reach motion of that same arm chain, not an offscreen wrist anchor treated as an observation.

## 4. Constraint groups and validation

**Contact.** At active patches, target hand-surface gaps of 0–3 mm and opposing outward normals. These millimetre limits are proposed numerical gates, not measured source tolerances. All other hand surfaces must avoid the bowl solid, including rim thickness and inner wall. A contact point on an analytic radius is insufficient if the actual skinned surface penetrates or floats. Do not demand that every digit or palm touch when the source supports only a subset.

**Volumes.** Use a 5 mm bowl/head clearance target initially and report signed physical clearance separately from the ink hull. Check bowl against head, neck, torso, other hand, hatch frame and wall. Check fingers against head/bowl/other fingers, allowing only the designated contact pairs. Hollow bowl interior must be distinguished from its solid shell. No correction is certified by an enclosing bound if that bound is inconclusive; evaluate the actual triangles before acceptance.

**Occlusion.** At source witness rays, require the correct first visible surface and depth ordering. F7954 head-in-front-of-left-bowl evidence is retained even though no hands are observed. Later hand/bowl ordering must use the visible clusters rather than a guessed full bowl rectangle. Projection equality alone cannot pass this group. Native foreground steam is an intentional graphic layer and is excluded from all collision/contact approval.

**Image evidence.** Normalize residuals by their own annotation uncertainty. Use a robust loss for inferred centres and palms. Visible edge and visibility constraints receive their explicit uncertainty and confidence. Do not interpolate seven annotations into 41 falsely independent source measurements. The intervening frames are constrained by the shared motion, contact and volume checks.

**Arm composition.** Add projected forearm-axis/tangent residuals and crop-entry constraints; include source-supported elbow visibility regions as inequalities. These share the same shoulder/elbow/wrist chain and actual pole variables used by contact. Reject a result that improves finger centres while leaving both elbows visibly spanning a region where the source limbs continue outside the crop. Report whether a conflict disappears by changing the pole at fixed length or persists under the stated camera/body assumptions; do not diagnose short arms from the image alone.

**Motion.** Keep bone and bowl dimensions constant. Penalize unnecessary acceleration and contact slip, retain phase continuity and inspect all integer frames plus midpoint/swept checks around closest approaches. A behind-to-front branch cannot pass through a collision interval just because its endpoint renders look correct. The 0.70 camera-homothety example is a geometric construction, not automatically a credible held-bowl trajectory.

**Light and FX.** Before any eventual stage replacement, freeze the already observed source-time lighting controls or supply a separate documented source-time illumination parameter. Preserve the complete per-frame authored field state: key/rim directions, broad band boundary, shadow/lit colours and transfer, not just a scalar brightness. Moving bowl depth currently changes withdrawal-driven transfer and would undo the observed early shadow hold. At F7994 the source also has a broad cool upper/left field and warmer lower/right field; the reviewed R05 candidate remains too spatially uniform. Preserving its current keys prevents a regression but does not approve that spatial map. Any refinement is a separate source-image-driven lighting task. Do not refit lighting silently as a side effect of contact solving. Steam follows the chosen bowl motion but does not validate that motion.

## 5. Bounded solve proposal, not executed

One practical implementation is a constrained trust-region solve with variable bounds and named nonlinear constraint blocks. SciPy's official `trust-constr` API reports maximum constraint violation, and `NonlinearConstraint` accepts interval/equality constraints. Pin the actual runtime version before implementation; no dependency has been installed for this proposal.

Use one deterministic initial state and the same small variable set. First minimize explicit feasibility slacks to expose conflicting groups, then improve the source objective without sacrificing achieved geometric constraints. These two phases share one total budget: at most 100 iterations, 1,000 objective/constraint evaluations and 10 minutes, whichever limit is reached first. At most one contact-patch active-set refresh is allowed; no random restarts, parameter grid, or open-ended search. The budget is a proposed stop rule, not a prediction of convergence.

Smooth analytic collision/contact proxies can make the numerical problem manageable, but acceptance uses the actual evaluated mesh and rig. Export a reduced FK/mesh representation for the solve; do not invoke a Blender render or rebuild the whole scene during each objective call. Log evaluations, bounds, contact identities, all residual groups and stop reason. A solver `success` flag is not source/visual approval, and a budget exhaustion is not proof of infeasibility.

Official implementation references:

- https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.NonlinearConstraint.html

## 6. How a conflict is attributed

The initial hypothesis H0 is fixed camera/hatch + sphere head + current body/arm dimensions + fixed bowl profile. If the bounded solve leaves source, occlusion, collision and contact residuals incompatible, return the offending frame, surface pair, observation, magnitude, active bound and slack. Do not classify a head/bowl conflict as a finger-detail problem.

The existing evidence already separates three issues: current stage depths collide with the sphere head; moving a full-size bowl forward changes projection; shrinking and moving it forward preserves projection but loses early head/bowl occlusion and fails the tested crude wrist construction. It does **not** yet establish which alternative global model will satisfy all constraints.

Any later diagnostic relaxation changes one assumption block at a time and keeps the same evidence. Record the result conditionally:

| Assumption block | Bounded diagnostic and required retained evidence |
|---|---|
| Bowl dimensions/orientation | One global scale or profile-depth adjustment and shared pose curve; preserve visible lip/body proportions, closed shell, source occlusion and all active contacts. |
| Sphere head | One persistent volumetric shape/depth hypothesis for the character; preserve source silhouettes/face attachment and require an alternate-view proof. No frame-specific camera-facing flattening. |
| Camera/lens trajectory | One shared camera model refit together with the same fixed hatch rectangle and source head/background observations. Do not let a hand solve independently change the lens. |
| Shoulder/arm/body hypotheses | Source-supported global anatomy or shoulder trajectory bounds, preserving body silhouettes and fixed bone lengths. Do not stretch the arm to hide wrong prop depth. |

Only a successful conditional comparison supports wording such as “within these tested bounds, the sphere-head assumption causes the residual conflict.” A failed local nonconvex solve supports only “no feasible result found in this trial.” It cannot establish global impossibility or prove the original production used a particular spatial trick.

## 7. Output and promotion contract

Return a private candidate bundle containing the source/asset hashes, variable definition and bounds, a 41-frame bowl transform curve, actual joint poses, stable surface-contact assignments, lighting-phase preservation, and per-frame residual tables. Keep observed, inferred, absent and simulated evidence separately labelled. Include the largest source residual and minimum clearance for each constraint group, including unresolved assumptions.

No staging file changes are part of this proposal. After the R06 actual review, a subsequent implementation can consume the candidate only if build evaluation and actual GitHub-rendered same-frame comparisons demonstrate the contact, source occlusion and motion together. All G1/G2/G3 status remains unapproved until those checks are actually passed.
