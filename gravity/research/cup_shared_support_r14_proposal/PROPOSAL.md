# CUP R14 proposal — shared native support with explicit visible ownership

**Status: proposal only; no scene build, pose change, ray-flag change or
render.** Keep R12 `04c81eab…` and R13 `e992e108…` frozen. The next actual
R12 images must confirm how the measured camera-art crossings appear before
this proposal becomes a native candidate. R13's historical cap/wrist proof
and its newly measured opaque hand crossing both remain on record.

## Source ownership at the measured regions

The exact original F7962, F7969 and F7975 frames were inspected directly,
including coordinate views of the known crossing regions. The rectangles
below are review locations, not runtime masks or contour-fitting targets.
R/L refer to the existing native near/far naming, not recovered anatomical
digit identities.

| Frame and region | Observed source ownership | Consequence |
|---|---|---|
| F7962, x1275–1295 / y697–803 | The near/right hand base continues into the near forearm. The far arm remains behind it; there is no far-arm contour cutting diagonally through the near forearm interior. | In this arm overlap, near arm R must be in front of far arm L. |
| F7969, x1143–1150 / y834–868 | The near forearm is the continuous foreground surface. The far forearm is left/behind its inner edge. | The same near-arm-over-far-arm order applies. |
| F7969, front grip around the visible near fingers | Near fingers obscure part of the inner far-digit group. This is also stated in the inherited frozen source-observation file. | Near frontal finger/palm artwork owns this actual grip overlap. |
| F7969, x1100–1104 / y755–780, where the new R13 sheets cross | The source still shows the continuing far finger here. The main near-hand inner boundary lies farther right; glow/line softness prevents treating an estimated boundary coordinate as exact. | A blanket forward move of the entire near-hand sheet would be wrong. The near inner-wrap artwork must not steal this far-finger region. |
| F7975, central hand interface approximately x995–1015 / y740–850 | The two visible hand masses are mostly adjacent, with a narrow changing interface. The far wrist enters the diagonal sleeve and the near wrist continues downward. | Preserve each existing projected silhouette and the intended wrist/cuff edges. Do not widen a hand or move cap controls to create a global overlap. |

The first two arm decisions have clear surface/contour evidence. The broad
near-finger-over-far-finger relationship is also clear. The exact boundary
of the inner-wrap region is less certain under the source glow; the
proposal records ownership without inventing hidden palm/thumbnail geometry.

The source is not a physical depth capture. It cannot identify a unique
hidden wrist, MCP chart, palm thickness or head/bowl clearance. These source
observations do not turn the current physical contact failures into passes.

## Confirmed mechanism

The existing layer fields are evaluated in each object's independent
canonical drawing coordinates. The moving left and right art charts then
place those unrelated curved fields over the same camera region. Their
depths can exchange order, even after R12 has corrected fill-versus-stroke
sampling within each individual domain.

The saved native evidence is specific:

- R12 has 155 opaque left/right arm triangle crossings at F7962 and 40 at
  F7969. Many representative points lie on the first camera surface.
- R13 retains those arm intersections. Its F7969 hand change also creates
  97 opaque/opaque inter-hand crossings in the far-finger ownership region,
  in addition to two semitransparent pairs.
- The old construction intersections are separate. Both physical hand
  meshes are hidden from camera rays but remain active for secondary rays.
  Camera-visible hand art does not intersect the actual head or bowl at
  the two inspected keys. Neither result solves physical contact.

The proposal therefore changes the **shared art-support and semantic
ordering model**, rather than adding individual cap offsets, moving MCP
points, adjusting contact penalties or widening the depth escape envelope.

## One systematic correction

Use a shared, nonplanar camera-space support field for each interacting art
family and an explicit order for its semantic parts. Evaluate that support
from the **current projected position**, not from a separate canonical
curvature field for every moving sheet.

### Shared reciprocal-depth field

Let `p=(x,y)` be the existing projected artwork position, `C` the unchanged
camera origin and `r(p)` its ray. Author one smooth support reciprocal depth
`q0(p,f)=1/d0(p,f)` for the active interaction family at source frame `f`.
Each semantic component uses

`q(component,p,f) = q0(p,f) + ordered_offset(component,f)`.

Larger reciprocal depth is closer to the camera. The offsets are centered
around the shared support; they do not advance the whole actor. The support
must stay nonplanar, follow the existing head/bowl/rig camera family, and
remain inside an explicit measured displacement bound from the retained
art. Its initial position comes from existing native support depths and
grasp controls, not reference pixels or a new physical-contact fit.

The practical benefit of reciprocal depth is that it interpolates affinely
over a projected triangle. For a common low-curvature analytic field,
different fill/stroke triangulations have bounded approximation error. The
ordered separation must exceed the sum of the two approximation bounds
plus a small explicit numerical margin. Measure actual projected edge
lengths at the risk keys; the old canonical edge bound alone is insufficient
after a pose warp.

This provides a reasoned ordering margin without repeatedly increasing
depth until a numerical crossing count happens to disappear. If a support
fit would require a large displacement or reverse an existing head/bowl
occlusion, reject that fit and report the incompatible interval. Do not
silently widen the bound. The concrete margin and displacement budget must
be stated in the future candidate receipt after inspecting the actual R12
appearance and the saved depth ranges.

### Semantic order, not a single whole-hand rank

For the arm interaction, near arm R is ahead of far arm L at the two
identified source overlaps. Existing projected contours and UV colors stay
fixed.

For the grasp interaction, the near frontal finger/palm group is ahead of
the partly obscured far-digit group. The near inner-wrap portion is a
different semantic component. Where it would intrude into the visible far
finger region, it belongs behind the far finger. It must not inherit a
blanket near-hand rank.

If the R13 design is subsequently used, separate that inner wrap with a
stable native geometric component boundary. Keep the same outer drawing,
colors and cap controls; do not add an outline along the internal split.
Use actual native geometry and shared support, with overlap hidden by the
owning visible part. Do not use a per-frame raster alpha mask or a separate
mesh bank for every image. This component separation is not permission to
invent a visible thumb where the source does not establish one.

The first implementation should isolate the shared-support change on the
frozen R12 artwork so the actual render can identify its effect. R13's hand
design stays a separate unapproved candidate until its inner-wrap ownership
is represented correctly. One shared support method can then carry the
accepted hand design; this proposal is not a second hand-pose solver.

### Preservation requirements

Move art vertices only along their existing camera rays. Rebind them through
the unchanged native armature in the same way as the existing corrective
surfaces. This preserves each projected vertex and the outer union
silhouette; the intended change is internal visible ownership where the
source establishes it. Carry UV coordinates and materials unchanged.

Keep actual head, bowl, physical hand/arm meshes, every bone matrix, actor
root and camera unchanged. Their contact status stays failed where recorded.
Do not move the bowl or alter the head relief to make a layer test easier.
Check the camera-art/head/bowl relations separately; a new art-only depth
arrangement must not create head/bowl crossings or flip an established
source occlusion.

## Minimal future validation, after actual R12 review

Use the three construction keys F7962/F7969/F7975 for the first candidate.
One native build and saved-scene replay are enough to test this method before
another render. Do not add a new search loop.

The future receipt must show:

1. Protected physical meshes, bones, camera and root are unchanged.
2. Projected art positions and UVs remain unchanged within stated numerical
   tolerance; cap controls are not retargeted.
3. The common support, actual projected edge bounds, approximation margin,
   centered offsets and maximum displacement are recorded.
4. The known intra-domain 47-ray test remains clear, and the identified
   left/right art sheets no longer cross in their active ownership regions.
5. Native camera-ray owner tests agree with the source relationships above,
   including the far-finger region that a blanket near-hand push would harm.
6. Camera art does not acquire new head/bowl intersections; all old physical
   construction failures remain explicitly recorded.
7. Actual GitHub same-frame images show the intended contour improvement.
   Geometry tests alone do not establish G1, G2, G3 or continuous motion.

No candidate code or native scene was authored from this proposal yet.

## Production shadow proxy classification

**The current hidden construction is not an approved production shadow
proxy.** Its proper intersections are established, and it remains active
for shadow, diffuse and glossy rays. The drawn camera artwork itself has
secondary-ray visibility disabled. A clean camera layer therefore does not
prove a coherent shadow or indirect-light result.

A dedicated production shadow proxy is justified as a separate output of
the accepted grasp/support system if the production shot uses these cast
shadows or secondary contributions. It should be derived from the accepted
whole-pose/visible support, use native closed geometry, and have its own
clearance, continuity and actual rendered-shadow checks. It must not inherit
the invalid full-skin mesh merely because that mesh is camera-hidden.

There is not yet actual-render evidence that isolates a visible shadow
defect caused by the current intersections. The material code explicitly
uses authored camera form shading rather than computing cast shadows from
that palette field. Therefore this review classifies the existing shadow
support as **unapproved**, and the dedicated proxy as a justified production
requirement to resolve, rather than claiming that an unseen shadow artifact
has already been observed.

Any future switch must be explicit: name the old diagnostic construction
and new production proxy, record every changed ray flag/collection role,
preserve the old mesh and failed contact receipts, and validate that the new
proxy is the intended shadow/secondary participant. Do not silently disable
old shadow rays, double-cast both systems, or mark the old construction
contact gate as passed. No ray flag or collection role was changed here.

## Evidence files

- `research/cup_construction_r13_review/native_visibility_receipt.json`
- `research/cup_construction_r13_review/native_art_pair_receipt.json`
- `research/cup_construction_r13_review/REVIEW.md`
- `research/cup_7975_canary_r10e/snapshot/source_observations.json`
- `research/cup_r13_hands/source_view_observations.json`
- `research/cup_r11_sequence/WHOLE_GRASP_PROBE.md`
- `research/cup_construction_r10d/CAUSAL_REPORT.md`
- `volumetric/materials.py` and `volumetric/cup_lighting.py`

`source_ownership.json` binds the exact inspected source-frame hashes and
records the source ownership decisions with their limits. It contains no
reference image pixels or private image path.
