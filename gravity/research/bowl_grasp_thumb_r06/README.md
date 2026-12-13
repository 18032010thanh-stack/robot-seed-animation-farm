# One front-hold trial with repaired native thumb skin

**Result: rejected.** The repaired hand has a clean native rest surface, but the selected articulated pose still violates bowl contact and self-collision gates. No early over-lip mode, whole-scene trajectory, image render or production edit was performed.

This directory contains one candidate, one initialization and no random restart. All three causal corrections were active before its optimizer started: the frozen thumb-port transport loft, complete native rest-bind frame mapping, and closed-shell parity distance sign. It retains the same front-hold parameterization, bounds and maximum 800 objective evaluations / 240 seconds / 18 main steps as the preceding bounded experiment.

## Actual result

The run used **786 native objective evaluations in 195.13 seconds**, plus initial/final detail checks. It stopped at the 18-main-step limit, with 16 Jacobian evaluations. Evaluation 768 is the preserved selected candidate. The maximum absolute native matrix-entry residual is 8.71e-7; this mixed rotation/translation matrix residual is not a distance measurement.

| Complete actual surface metric | Left | Right |
|---|---:|---:|
| Thumb vertices inside closed bowl shell | 51 | 57 |
| Deepest true bowl penetration | 11.768 mm | 11.271 mm |
| Other-hand clearance | 56.759 mm | 56.759 mm |
| Proper self-triangle crossings | 148 | 182 |

Both thumb IP parameters reached the declared 1.4-radian upper bound. The source does not justify extending that bound. The actual complete skin failed even though some selected distal pad samples were close to the bowl.

The left self-crossings are thumb/thumb 14, palm/thumb 76, finger1/thumb 23, palm/palm 2, and the virtual elbow region 33. The right has thumb/thumb 14, palm/thumb 59, finger4/thumb 22, forearm/palm 47, palm/palm 5 and the virtual elbow region 35. Region names use dominant native skin weights. They do not identify directly observed source thumb contacts.

Additional hard failures include contact-normal gates and the right first nail’s canonical-facing/visibility gate. The nails remain attached to the actual skin. That canonical view is a proxy test, not the reference camera.

## Method decision

The zero-crossing rest thumb construction is reusable. The selected grasp is not. This result separates a fixed rest construction defect from an unresolved articulated contact problem.

The current optimizer uses actual complete surfaces for shell and other-hand distances, but self-collision remains a hard **post-check**, not an optimizer constraint. Its inferred nearest palm-or-thumb support union can also change contact identity. A proper next solver must use explicit actual contact patches and self-collision constraints, and qualify the native thumb/wrist skin through a bounded articulated range. Joint-driven volume corrections may be needed where the skin folds; per-frame vertex patches and camera changes are not supported by this result.

Shoulders and arm poles in this asset test are explicitly virtual support values. Therefore the failure does not establish that the source camera, head sphere, limb lengths or source pose is impossible. No source elbow crop-entry or all-41-frame trajectory claim is made.

## Reproducible evidence

- `front_hold_pose.json` and `front_hold_evaluated_surfaces.json`: selected native bone matrices and complete evaluated skin arrays as text.
- `front_hold_receipt.json`: declared/raw budgets, native input hashes, gates, source files and parameter bounds.
- `selected_region_diagnosis.json`: one post-run native classification, with crossing pairs, coordinates and active-bound evidence.
- `method_decision.json`: machine-readable outcome and limits.
- `fk.py`, `bind_frame_correction.py`, `native_server.py`, `solve_front_hold.py`, `transport.py`: the exact bounded executable prototype.

Shared immutable inputs are `../bowl_grasp_r06/anatomy.json` and `../thumb_port_r06/thumb_port.py`. The latter is bound by `../thumb_port_r06/freeze_manifest.json`; no binary checkpoint is duplicated in this folder. Use the hash-verified R06 archive documented in `gravity/qa/volume_r06_native_archive.json` and set its path only in a disposable anatomy copy when reproducing elsewhere. No script here renders an image.

Future staging must preserve `../cup_light_timeline/cup_light_timeline.py` independently of revised bowl geometry. This rejected candidate must not become a production or FINAL route.
