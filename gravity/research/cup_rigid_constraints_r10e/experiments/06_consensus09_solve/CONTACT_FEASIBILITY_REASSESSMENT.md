# CUP R10E — contact feasibility before another fit

Status: **solve04 is FAILED_CONTACT**. No further repeat of the same
source-ray initializer is authorized by this report. Runtime, frozen
F7975 canary, anatomical lengths/radii, head relief, vessel ratio, camera
and all control bounds are unchanged. No local rendering was performed.

## What improved, and what did not

The three-ray/winding classifier removes two independently demonstrated
false signed-distance jumps. Shared arm tension 0.90 removes the earlier
elbow fold at the retained risk controls. All six raw hand/arm skins have
zero proper self-crossings. These changes do not solve contact.

| Actual raw gate | F7962 before → after | F7969 before → after | F7975 retained |
|---|---:|---:|---:|
| Far hand / head crossing pairs | 102 → 96 | 136 → 122 | 0 |
| Inter-hand crossing pairs | 58 → 48 | 42 → 30 | 0 |
| Far hand / bowl crossing pairs | 0 → 0 | 6 → 6 | 0 |
| Far two selected contact gaps | 42.66/46.15 → 42.43/46.28 mm | 3.49/11.22 → 3.43/11.03 mm | 3.15/3.99 mm |
| Near two selected contact gaps | 1.93/10.11 → 1.39/9.62 mm | 6.68/43.40 → 6.97/43.42 mm | 2.83/4.03 mm |

The total least-squares cost falls 1701→989. Termination is on relative
step/cost, with first-order optimality still 1141; it is not a feasible
stationary solution. Numeric cost reduction is not the required result.

## Controls and measurement are not the same failure

The wrist and palm controls are not at their bounds. Only one near-hand
finger extension control lies within 2% of a bound at each failed frame.
For the 54 controls of one two-hand pose, the scaled Jacobian has full
rank only after adding regularizing priors. With priors/order removed,
rank is 48 at F7962 and 49 at F7969; the physical residual subset has
rank 30 and 35 respectively, using a relative singular-value cutoff of
1e-6. Inactive clearance hinges and unobserved thumb motion naturally
create null directions. This does not prove a lack of anatomical DOFs,
global infeasibility or a unique solution. The raw singular values are
preserved in the receipt.

An independent double-precision segment/triangle calculation confirms
that the remaining steep visibility term is a real grazing ray through
the opposite hand, not another false sign. A 30 micrometre rigid change
in the far hand changes the chord from 0.747 to 1.100 mm. Float and double
visibility values agree within approximately 1.3 micrometres for the
audited perturbations. The visibility penalty is therefore not removed
or weakened to obtain an apparent improvement.

## Direct rigid contact probes

Each probe translates the entire hand through its wrist control so one
existing pad vertex is 3.2 mm outside its nearest bowl feature. The arm
is re-solved with its fixed 0.62/0.49 m links. No vertex correction, scale
change or expanded bound occurs. All eight probes remain inside the
existing bounds; none produces a valid two-hand contact state.

For example, bringing the F7962 far palm 39.23 mm toward the bowl makes
that pad reach 3.20 mm, but produces 35 bowl crossings and 258 inter-hand
pairs, with a head penetration proxy increasing to 14.82 mm. Bringing the
F7969 near palm 40.22 mm inward puts its palm at 3.20 mm but drives its
thumb 11.24 mm inside the shell, creates 263 bowl pairs and 152 head pairs.
These failures expose incompatible whole-hand orientation/contact routing;
they are not solved by repeatedly changing a depth offset.

The nearest-two-patches objective is also not a grasp definition. It
selects palm/finger1 at F7962 far and thumb/palm at F7969, whereas the
source visibly presents a packed row of long digits over the vessel.
Those nearest patches can be a consequence of the failed pose rather
than the correct contact family. Distal rim hooking, front finger cradle
and opposed thumb support must be explicit alternatives whose actual
surface contacts and clearance are tested before image fitting.

## Fixed support ordering hypothesis

The shared support model remains a shallow approximately 63 mm head
relief plus the fixed elliptical bowl. For manually observed source nail
rays that intersect both solids, the first bowl surface is 104–130 mm
behind the first head surface at F7962/F7969. At F7975 two far native
caps lie 125/109 mm behind an opaque head intersection despite zero
hand/head proper crossings. Thus a collision-free contact alone cannot
approve the visible overlap. The queued actual F7975 canary is required
to assess this directly.

This ray result is a hypothesis about support ordering, not a proof that
all articulated grasps are impossible. Nail/cap points and their contact
pads need not share a ray; a continuous finger can route around the head.
Source silhouette, joint lengths and proper crossings decide whether such
routing is feasible. No head depth/shape or vessel ratio change is adopted
from this numeric report.

## Replacement experiment and before/after criterion

The next isolated initializer starts from an explicit native bowl contact
chart. It places one rigid palm/finger pose by an actual volar pad and
surface normal, tries a small declared set of grasp families, and keeps
all links/radii fixed. It checks a second named pad and the complete skin
before using source observations as soft residuals. This reverses the
failed initialization order; it does not force a source pixel onto a
collision surface or move individual skin vertices.

A useful result must show two declared pad gaps in the 1–6 mm range,
zero proper raw self/head/bowl/inter-hand crossings, zero reach error,
retained link lengths and sampled sweep curvature/radius below 0.95.
Source feature errors, actual visibility and bound rejections are reported
separately. If a physically valid family has unacceptable source residuals,
that tradeoff is evidence for reassessing the shared support model, not
permission to label it a visual pass. Native subdivision/replay and all
three risk poses remain mandatory before any all-41-frame test.

The exact source, before/after gates, Jacobian/bound audit, independent
visibility calculation and ray-ordering data are preserved under
`experiments/06_consensus09_solve/`. G1/G2/G3 remain false.
