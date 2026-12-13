# What the failed knee fit does—and does not—identify

The implemented candidate remains **G1 FAIL**. A separate analytic check shows that the current knee failure does **not** establish an anatomical proportion error.

## Current bounded camera gauge is impossible for the chosen knee pixels

At F8315, hold the candidate's world ankle targets and camera fixed. A knee must lie on the sphere of radius 0.72m around its ankle. The source knee pixel defines a camera ray. The shortest distance from that ray to the ankle is:

| Side | Source knee estimate | Required radius | Existing shin | Reachable screen Y at that knee X |
|---|---:|---:|---:|---:|
| L | (922, 240) px | 1.0493m | 0.72m | 365.31–866.62px |
| R | (1145, 230) px | 1.0540m | 0.72m | 357.38–877.95px |

Thus no pose refinement inside this fixed camera/plant gauge can place the knees at those source estimates. Allowing ±20px knee and ±12px ankle observation boxes still requires at least about 0.9683m / 0.9798m under the same inferred floor/depth gauge. These are deterministic uncertainty-box calculations, not statistical confidence intervals.

This explains why more sparse IK fitting did not converge to the image. It only identifies an incompatible **combination** of camera, metric stance, floor depth and rig scale. Enlarging the shin would be an unjustified way to absorb it.

## A zero-filmback counterexample with the same proportions

A diagnostic alternative uses a 35mm lens, zero X/Y filmback shift, 12° optical downward pitch and camera position approximately (−0.00886, −3.20682, 0.95929)m. Set two planted ankle targets at (−0.225, 0, 0.14)m and (+0.225, 0, 0.14)m. Those targets project to the same chosen source ankle pixels (838,616)/(1092,616).

Both source knee rays then intersect the unchanged 0.72m shin spheres. There is also one common pelvis satisfying both unchanged 0.84m thighs and the existing ±0.12m hip offsets. One exact constructive solution is:

- Knee L: (−0.06907, −0.21478, 0.80929)m.
- Knee R: (+0.28404, −0.21404, 0.82491)m.
- Pelvis: (−0.00712, −0.21516, 1.64729)m.

The four computed segment lengths are 0.72, 0.72, 0.84, 0.84m to numerical precision. Modest 28mm and 45mm lenses also admit examples at 0.40–0.45m planted stance widths. The original candidate inferred a much wider 0.6930m stance from its bound-hitting camera and floor plane.

This is an **existence counterexample**, not a replacement production camera. It does not fit the original room art, full basin ellipse, source foot silhouettes, initial head size, garment, or all 50 frames. The metric stance is recalibrated once in this diagnostic; no foot slides within a shot. A uniform rescale of the entire scene and camera alone would leave image ratios unchanged and would not resolve the issue.

## What remains underdetermined

The source is monocular; its original wall and floor depths in metres are not provided. The existing V1→volume chamber planes are reconstruction hypotheses. The final pelvis joint is outside crop, and an earlier visible cloth hem cannot be treated as an exact hip centre. Therefore neither source pixels nor the current on-bound optimizer distinguish limb proportion from room/camera metric gauge uniquely.

## One bounded next action

Keep the 58-bone rig and its proportions. Solve one shared camera/metric stance and static room gauge jointly against three actual keys (F8266, F8280, F8315), with F8296 held out. Use the **entire final basin ellipse and floor grid/step directions**, not just its centre; include initial head radius, both ankle pixels, knee intervals and static wall landmarks. Permit the already-inferred room depths and camera distance to change, use a modest lens range and zero or tightly bounded filmback, and carry unobserved upper-body controls by explicit temporal continuity.

Reject that solve if no common solution meets the uncertainty intervals. Only then decide whether a missing articulated pelvis/depth control or the shared proportions require a redesign. Do not render this candidate before the sparse joint and background constraints are consistent. The analytic script and JSON preserve all assumptions and values; no second Blender build or render was performed.
