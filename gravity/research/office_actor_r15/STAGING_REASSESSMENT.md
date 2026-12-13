# OFFICE R15: pose and depth constraints after the C1 arm diagnosis

This supplements the approved Gravity V1 Foundation V2.0. It does not replace
that specification or promote an unreviewed actor into production.

## What the native checks establish

The fixed-endpoint C1 transported arm eliminates the old piecewise skin's
self-crossings. With the original R15 staging, actual triangles still cross
the protagonist head at F319–321, and slightly at F334–335. Therefore the
remaining obstruction cannot be repaired solely by changing the sweep.

`elbow_orbit_study.json` samples the complete fixed-link elbow orbit without
changing the scene. F318 and F319 have feasible capsule positions beyond the
old exploratory 80-degree bound. F320 and F321 have no capsule position with
the required 3 mm margin anywhere on that orbit. Enlarging the pole range
alone is consequently insufficient. These capsules are a diagnostic, not
an independent approval of the curved native arm surface.

## Coupled staging candidate

The previous assembly assumed identical camera depth for both actor head
centres. The source projections do not establish that metric relation.
`relative_depth_study.json` tests one camera-centred uniform transform of
the whole hero. Before contact IK, his projection is preserved to below
0.0001 pixels, while the relative depth changes. Local bind anatomy, bone
lengths and radius charts remain fixed. A 1.015 factor provides feasible
capsule poses at F319–321 within the retained pole range.

An initial application to the broad `first` family cleared those frames but
introduced a head crossing at F311. That family actually spans three source
shots, including cuts at F313 and F316. The rejected trial is preserved in
`../office_actor_r15_staging/experiments/01_all_first_family`. The next
candidate limits the shared relation to the actual window-pan shot
F316–321 and its hidden tail F322–325. It does not add an exception for an
individual failed frame.

For the corridor, the identified weak source elbow region at F330 is
(583,432) +/-6 pixels. The previous minimum-angle pole places the joint
about16 pixels away. A single 32-degree pole prior for the whole corridor
family brings the diagnostic projection within the stated uncertainty;
it also provides more head clearance. The new C+D camera must be checked
jointly rather than assuming the old projected value is unchanged.

## Source observations and limits

The source hand regions and sleeve-to-hand transitions are uncertain
visible drawing features, not automatically wrist bones or contact points.
F316 does not identify an elbow. F350's possible elbow is partly covered by
effect lines. No hard joint fit uses those uncertain labels. A lower-family
arm/hand silhouette comparison remains necessary in the actual render.

The candidate is being built against the frozen R15 C+D environment. It
still requires the common C1 skin, correctly bound cuff/piping, exact
hand/head and arm/head triangle checks, real architecture visibility,
saved-scene replay, and actual same-frame image/motion review. There are no
local Blender renders. G1, G2 and G3 remain false.
