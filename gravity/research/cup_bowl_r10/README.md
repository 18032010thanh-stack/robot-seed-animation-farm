# R10 isolated CUP bowl and coupled-pose candidate

**Decision: do not promote the constant 18° tilt or the widened foot as a
source-matched replacement.** The candidate implements a real, reproducible
prop/contact transform, but its measured source silhouette and grip framing
fail. The safe minimal change offered for the next controlled GitHub image
is smooth shading on the two nonplanar transition bands. This does not claim
to solve the missing underside illustration or the hand anatomy.

Production `props.py`, `cup_stage.py`, `camera.py` and `character.py` were
not edited. Their before/after SHA-256 values are in `native_receipt.json`.
The only runtime code in this directory is an opt-in candidate. No image
was rendered locally, and no source pixel is an asset/material input.

## Evidence and causal separation

Source identity is the approved MP4 SHA-256
`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.
The exact F7954/F7994 source images, R09 source pairs, R10 F7954 actual
and corrected-root R10B F7969/F7994 actual were inspected. Existing manual
landmarks and actual-mesh visibility methodology are reused from
`../cup_solver_r06/`; neither rejected R06 optimization result is reused as
an approved pose.

* The old band 7 (outer round-to-octagonal transition) has nonplanar quads
  whose two triangle normals differ by up to **11.997°**. Band 13 on the
  inner return differs by **11.377°**. Both were flat-shaded. Making those
  64 polygons smooth removes the discrete triangle-normal discontinuity;
  the genuinely planar upper lip band stays flat. Actual visual approval
  still requires a GitHub render.
* The unchanged cameras view an upright bowl from **+3.00°, +8.63° and
  +23.59°** at F7954/7969/7994. Its underside normal faces away from them.
  A fixed **18° world tilt away from the first camera**, composed with the
  existing yaw, exposes the underside without changing the bowl centre,
  camera or actor root. The tilt is a reconstruction hypothesis, not a
  measured source rotation.
* The F7954 visible foot ellipse is approximately 148×37 px, with ±15/8 px
  width/height uncertainty and an occluded left edge. Native upright foot
  projection is **107×11 px**. Tilt alone gives **109×22 px**; widening the
  isolated underside ring from .092 to .118 m gives **140×29 px**. However,
  the resulting ellipse remains around **28 px too low**, and the visible
  bowl top becomes **30 px too high**. Matching one ellipse did not solve
  the complete bowl illustration.

The visible mesh comparison includes self-occlusion, the actual head,
both evaluated `ARMATURE → SUBSURF` hands and the bowl. It is not based on
unoccluded world-box corners or wrists.

| Actual native measure | Upright | 18° coupled candidate | Consequence |
|---|---:|---:|---|
| F7954 visible bowl top | 487.3 px | 448.7 px | Source 479 px; tilt worsens the top contour |
| F7969 far finger-cluster proxy error | 19.3 px | 66.7 px | Candidate rejected |
| F7969 near finger-cluster proxy error | 27.1 px | 73.9 px | Candidate rejected |
| F7994 far finger-cluster proxy error | 5.8 px | 37.0 px | Candidate moves an already-centred cluster too high |
| F7994 near finger-cluster proxy error | 31.6 px | 17.0 px | Partial improvement does not pass the other keys |
| F7994 visible bowl top | 697.1 px | 719.9 px | Source 738 px; tilt helps this key only |

Visible bbox centre is only a proxy for the source's manually annotated
nail/finger cluster. Its agreement cannot certify anatomy: at F7994 the
actual far/native finger bbox is about **99.5 px high**, while manual
source inspection gives about **152 px (±16 px across both boundaries)**.
The source proximal crease is partly cuff-occluded. The native palm is
correspondingly too large below the fingers. Raising an entire hand would
not fix that shared proportion error. The native contour profile also
reaches roughly 5–6 px in close views, whereas the packed source fingers
use thinner internal separations. No silhouette proportions or contour
runtime settings are changed in this candidate.

## Implemented APIs

`candidate.apply_geometry(bowl, widen_foot=False)` mutates only an existing
V1 bowl instance. The default changes shading only. The explicit
`widen_foot=True` experiment modifies six underside radii, below Z=-.066,
and the corresponding foot curve. All 320 vertices of the contact wall and
lip at/above that boundary, all local grip anchors, the cavity, material
inputs, root transform and topology remain unchanged. Mesh and outline are
updated together. Both shells are closed and manifold (546 vertices,
576 faces; zero boundary/nonmanifold edges).

```python
from research.cup_bowl_r10.candidate import apply_geometry
apply_geometry(actor['bowl'])  # shading-only controlled probe
```

`candidate.pose_state(frame, tilt_degrees=18.)` returns the original stage,
an updated `staging` copy, bowl quaternion, actor/world rigid deltas and
rotated wrist/palm/dorsal/contact targets. It keeps the original world
centre and camera. The tilt axis is fixed in world space, not camera-facing.

`candidate.apply_coupled_pose(actor, bowl, frame, keyframe=False,
tilt_degrees=18.)` owns the CUP actor/bowl pose for one frame. It reuses the
58-bone V1 pose, rotates wrist, palm, fingers and thumb with the bowl-local
contact frame, then solves the same fixed-length arms to the resulting
wrists. At zero grasp, relaxed hands stay unchanged and below crop. At
partial grasp, the hand-frame rotation blends continuously into contact.
It rejects unreachable arm targets. It keys the staged root before bone
keys, uses explicit desired-parent pose conversion, and updates an existing
kinematic garment if present. It never changes skin topology.

Use the returned `state['staging']` for bowl-dependent FX after this call;
do not subsequently call an upright production pose setter that overwrites
the candidate. Camera, face, room, FX and contours remain caller-owned.
`state['contact_landmarks_world']` contains actual transformed local prop
anchors, not stale upright positions. This is a functional diagnostic API;
the documented 18° choice is **not approved for production**.

## Native proof, limits and replay

`check_candidate.py` builds the genuine V1 actor/bowl and evaluates the
three risk keys, then keys all **41 frames**, saves a native scene and
reloads it. Replay uses only `scene.frame_set` in scrambled and sequential
order. Maximum saved/reloaded matrix/head difference is **zero**. All arm
reach residuals are zero; active prop-local contact landmark invariance is
below **0.00000036 m**. Actual evaluated skin differs from a rigidly
transformed baseline by at most about **0.00078 m** at the checked keys,
including subdivision near the wrist transition.

The actual surfaces are still **not contact-valid**. Both baseline and
candidate retain approximately **10.8–14.9 mm** worst hand penetration at
the active risk keys. Rigid rotation does not repair the old bad grasp;
the widened underside also worsens the far-hand minimum by **1.77 mm** at
F7994 (−13.09 to −14.86 mm). Semantic pad ranges and whole-hand vertex checks are
recorded, not replaced by a favourable pad centroid. The candidate's
largest forearm-roll step is **46.11°**, versus **45.38°** in the upright
baseline; largest wrist step is .4867 m versus .4796 m, both during early
reach. No near-180° candidate branch flip remains. Motion/source quality
therefore remains an open gate.

The saved scene is a scratch-only actor/prop numerical proof, with no room
or final-scene claim:
`cup_bowl_r10_native_coupled_41frames.blend`. Its SHA-256 is preserved in
the receipt; no `.blend`, source screenshot or video is committed here.
The complete build, 41-frame coupling, save and reload took about 2.4 s
for this small numerical scene. That is not an estimate for a real room
render.

```bash
blender -b --threads 2 \
  --python gravity/research/cup_bowl_r10/check_candidate.py -- \
  --output /absolute/scratch/cup_bowl_check --coupled
```

The next common fix is the bowl-local illustrated grasp family identified
by the retained R06 audit: correct finger/palm proportions and packed digit
separations, represent early over-rim and later front-hold phases, then
check complete evaluated surfaces and source occlusion together. The
constant tilt/foot experiment is preserved as a rejected constraint test,
not a third global optimizer trial or a reason to change the calibrated
camera. The exposed F7954 underside art needs a bounded shape/illustration
solution that also preserves its already-close upper contour.
