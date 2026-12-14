# CUP F7962/F7969 — construction versus camera-art failure scope

This is a read-only inspection of saved R12/R13 native scenes. It does not
pose, build, save, fit, render, change a material or relax a gate. The
physical crossing counts remain failed construction. The new evidence
separates those genuine 3D failures from the camera artwork that is actually
shown, and identifies an additional artwork occlusion risk.

## Exact inputs and method

| Input | SHA256 |
|---|---|
| Frozen R12 source | `04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4` |
| Saved R12 scene | `d3797f03b3033da05ac4b63bcd414901e6ef57d9958eb00be72bedb6f75315f6` |
| Frozen R13 source | `e992e108297c5997820d2a554e88d76bfa7746bb09306e1440e0b85936a366b7` |
| Saved R13 scene | `8d01f2d471259606cbee602da8423908042c1e8239cca9300a8df8e9ba02c7be` |
| Original source video | `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b` |

`inspect_saved.py` opens each scene with scripts disabled and sets every
component scene to the source frame. It reproduces the original proper
triangle-crossing test in actor coordinates, using the unchanged 2 μm
plane-distance epsilon. Coplanar candidates remain separate. Vertex-group
weights provide approximate semantic labels for the intersecting regions.
They are construction labels, not a claim about the source's hidden anatomy.

Each proper triangle pair supplies one representative point on its actual
intersection segment. Camera rays to those points are compared against the
opaque native artwork, head and bowl. Semitransparent lines/glow are excluded
from the opaque-support set by inspecting their actual material alpha input.
This is a geometric first-hit test, not a raster or shader evaluation.

`inspect_art_pairs.py` separately checks camera-visible left/right arm and
hand sheets. Both scripts are read-only. The two receipts preserve raw
counts, semantic labels, representative positions, native flags and limits.

## 1. The physical failures are real crossings, not camera overlap

The saved R12 scene exactly reproduces the previous counts:

| Frame | L/R arm-hand | L/head | R/head | L/bowl | R/bowl | Head/bowl |
|---:|---:|---:|---:|---:|---:|---:|
| 7962 | 1398 | 290 | 342 | 0 | 222 | 0 |
| 7969 | 675 | 0 | 556 | 338 | 292 | 0 |

No count is downgraded to mere projection overlap. These proper intersections
are different from the old nearest-face-sign ambiguity documented in
`research/cup_contact_reassessment_r10d/REASSESSMENT.md`.

The current R13 build receipt already compares all evaluated head, bowl and
construction-hand vertices, all pose bones, root and camera against R12 at
five keys, with exactly zero change. Its artwork update did not repair these
physical intersections.

The semantic breakdown shows that these counts should not all be called
finger contact failures:

| Frame / pair | Current native regions |
|---|---|
| 7962 L/R | 1124 finger/thumb pairs, 225 forearm/forearm, 49 upper-arm/forearm |
| 7962 L/head | 123 finger1, 106 palm, 7 thumb, 54 forearm |
| 7962 R/head | 186 finger4 and 156 finger3 |
| 7962 R/bowl | 151 finger3 and 71 finger2 |
| 7969 L/R | 368 forearm/forearm and 307 finger1/finger3 |
| 7969 R/head | 160 finger2, 164 finger3, 192 finger4 and 40 finger1 |
| 7969 L/bowl | 176 finger3 and 162 finger2 |
| 7969 R/bowl | 144 finger3 and 148 finger2 |

The previous causal report established why independent MCP displacement and
per-vertex depth fitting are unsuitable repairs. The retained R11 trajectory
preserves rigid palm charts and fixed link lengths but does not establish
joint two-hand/head/bowl clearance. The failed whole-grasp transport probe in
`research/cup_r11_sequence/WHOLE_GRASP_PROBE.md` is also retained; this review
does not repeat it or start another penalty search.

## 2. Camera visibility does not turn failed construction into passing contact

Both `GravityArmHand.L` and `GravityArmHand.R` have:

| Native property | Value |
|---|---|
| `hide_render` | false |
| `visible_camera` | false |
| `visible_shadow` | true |
| `visible_diffuse` | true |
| `visible_glossy` | true |
| Construction role | Retained native pose/shadow support, camera-hidden |

Therefore these construction surfaces cannot themselves produce primary
camera silhouettes. They still participate in secondary rays and can remain
bad shadow/indirect support. Camera invisibility is not evidence that their
physical contact is correct or that their lighting consequences are harmless.
The NPR material code also distinguishes authored camera form shading from
actual cast-shadow evaluation; a simple visibility flag cannot certify the
rendered lighting.

Examples from the exact R12 saved geometry:

- At F7962, all 290 far-hand/head and all 342 near-hand/head representative
  crossing points lie behind opaque camera artwork. Of the 222 near-hand/bowl
  witnesses, 219 are covered by the far hooked-cap drawing and three by the
  head.
- At F7969, all 338 far-hand/bowl and 292 near-hand/bowl witnesses lie behind
  the visible head. Their projected representative bounds are approximately
  x1075–1137/y604–632 and x1157–1216/y609–629 respectively.
- Some inter-arm/hand witnesses lie ahead of the sampled camera artwork or
  have no hit in this limited set. The physical meshes are still camera-hidden
  there. The receipt does not infer visible pixels or safe secondary rays
  from either case.

The head is the inherited approximately 63 mm illustrative relief and the
bowl has the inherited shallow depth metric. Their unseen thickness is
authored, not recovered from the video. That limits claims about reference
anatomy, but it does **not** invalidate intersections in the chosen current
model or justify turning the construction gate green.

## 3. Relation to exact source observations

The existing frozen observations explicitly distinguish the source phases:

| Frame | Directly supported source observation |
|---:|---|
| 7962 | Far fingertips curl down over the rim; their palm is hidden. Near fingers point upward in the front hold. |
| 7969 | Both front-facing groups are visible; inner far digits are partly obscured by the near hand. |

For F7962, the recorded far nail centers are near y503–512 and their lower
caps near y527–540. The near caps are near y538–593. The physical near-hand/
bowl crossings project near x1285–1340, y515–533, in the strip currently owned
by the far-hook drawing. This identifies a genuine disagreement between
physical construction occupancy and the separately authored visible hold.
It does not identify a correct hidden palm location from the source.

For F7969, the visible-source observations and the restored frame establish
near-over-far drawing order, while the physical hand/head/bowl witnesses are
mostly behind camera artwork or the head. A source overlap alone cannot
determine the missing depth clearance.

The source frames were inspected directly from the restored exact PNGs;
no reference pixels are included in this report or the repository. The
numeric observation files retain uncertainty and do not claim hidden wrist,
palm, thumb or MCP measurements.

## 4. Separate camera-art crossings are a real additional risk

The visible hand/hooked-cap artwork has **zero proper crossings with the
actual head or bowl** at both inspected keys in R12 and R13. This narrow
result does not apply to left/right art against each other.

The separate left/right test found:

| Candidate | Frame | Arm L/R crossings | Frontal hand L/R crossings |
|---|---:|---:|---:|
| R12 | 7962 | 155 | 0 |
| R12 | 7969 | 40 | 22 |
| R13 | 7962 | 155 | 0 |
| R13 | 7969 | 40 | 99 |

The arm pairs are opaque fill/outline sheets. Their representative points
occupy approximately **x1275–1295, y697–803 at F7962**, and
**x1143–1150, y834–868 at F7969**. Many lie at the geometric camera first
surface, rather than behind another opaque layer. These are appropriate
regions for immediate inspection in the actual R12 render.

R12's 22 frontal-hand pairs are a semitransparent nail accent crossing an
opposite outline, in a tiny region near x1110/y657. R13's 99 frontal-hand
pairs include **97 opaque/opaque pairs**: 39 fill/fill and 58 far-fill/
near-outline, plus two semitransparent line pairs. They occupy approximately
**x1100–1104, y755–780**. Camera first-hit ownership changes between the two
hand surfaces in that region.

This is an additional R13 geometry/occlusion regression, outside its passed
cap-placement and open-wrist probes. Its source remains frozen and unapproved.
The count is not presented as a final pixel defect or a visual score, but
the new opaque intersections prevent assuming correct near/far layering.
R13's longer wrist art also covers more of the inherited arm intersection
region; changed coverage does not repair those intersections.

## 5. Action boundary

No new physical pose, bowl, camera or depth change is proposed from the
construction counts alone. The current evidence does not establish a
rendered source mismatch caused by those hidden physical crossings. Shadow
and indirect-light effects also remain unverified.

The additional camera-art intersections are now explicit diagnostic risks.
Review the actual R12 images at the specified arm regions before choosing a
bounded shared near/far ownership correction. Do not respond with another
local physical-contact penalty loop, a global depth push or a hidden gate
relaxation. R13 must retain its new F7969 risk alongside the cap/wrist
improvements; it has not earned a visual pass.

No further scene build or solver invocation was performed during this review.
G1/G2/G3 and the failed construction gates remain unchanged.
