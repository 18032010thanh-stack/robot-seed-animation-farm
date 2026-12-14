# OFFICE R18 actual F326/F330 — local gains, ceiling event regression

**The combined R17/R18 environment improves furniture spacing, support
detail and receiving light coverage, but it introduces a clear ceiling
event regression relative to actual R16. The whole scene remains
unapproved. G1, G2 and G3 are false.** This is a partial review of two
verified still images. Request03 F316 and F332 have not yet been reviewed;
no new lighting revision was started during this review.

## Exact evidence

The reviewer inspected the exact private reference, prior actual R16 and
new actual R18 at each of F326 and F330. Full-frame source/native boards
and a three-column ceiling comparison were viewed. R17 has no independent
actual image in this evidence set: observations establish the combined
R17/R18 change relative to R16, rather than an isolated R18-only experiment.

| Binding | Value |
|---|---|
| Repository | `18032010thanh-stack/robot-seed-animation-farm` |
| Branch | `gravity-full-native-20261213` |
| Actual run | `49237047838` |
| Actual commit | `8da4175a18efa79fa912720bf4b4ac64819158a6` |
| Artifact | `16730468638` |
| Artifact SHA256 | `4ddb781fe6aabf7352ab8680bc0fc35feb5b7ce1b5b1fd72be9bfbd9b288d86f` |
| Native source SHA256 | `83956cae86058cbe21d3b97425bfab26ee75d43547949d60a5136e6a0d6bd72a` |
| Previous actual R16 run | `49229697652` |
| Previous actual commit | `e8b557e92ddd8cf9f492cca1a764bec72ff5b7aa` |
| Previous native source | `28c51c36e079ae7987e93713b98d5b60246e18e5ab123ce7aa141e37a2795ec2` |
| Original MP4 SHA256 | `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b` |

Root verified the archive, CRC and per-shot native bindings. This reviewer
independently checked both decoded native PNG hashes against their native
frame receipts. The exact PNG hashes are:

| Frame | Actual R18 PNG SHA256 |
|---|---|
| 326 | `d6e6e551e046b210daf17100b45de3e4bfc1858c7cea99196805721b543e864a` |
| 330 | `351fead0244c5cb4fd5b5445389a3d68139282639a245252378143f9e83cec00` |

The companion JSON records reference and prior PNG hashes, native blend
hashes and all evidence paths. The comparison images stay private under
`office_evidence/r18_actual_326_330`; no reference pixels were added to the
repository or the production runtime.

## Visible gains worth preserving

The station layout is less dense. Fewer, larger groups and wider gaps
reduce the prior repeated rows of narrow furniture. The established
foreground table, central partition and right-counter composition remain
recognizable, so there is no evidence here for discarding the retained
camera. The source still has more varied station orientation, spacing and
small props than the new native scene.

Star bases, casters and chair support details are now visible. This helps
the furniture read as office chairs, while the repeated rectangular backs,
pale seats and uniform construction remain too boxy and similar to one
another. The new plant has narrower pointed/folded leaves in place of the
old broad polygon paddles. Its overall silhouette and pot are still an
approximation. These are bounded form improvements, not a furniture pass.

The source-observed warm desktop-lamp pool is now a distinct local feature.
Warm far-window apertures and cast floor patterns also exist, where the
previous actual scene was largely unlit. The right counter apron receives
warm patches, showing that the corrected direction can reach real receiving
surfaces. Nonzero transport is useful implementation evidence, but the
patch shape, placement and timing must still be judged from images.

At F326 the previous top-left triangular blue ceiling gap is gone. The
room stays visible after removal of the incorrect broad slab, and the
extension closes the uncovered shell. This structural coverage correction
should be retained independently of the lighting changes.

## New regression: ceiling event ownership and timing

At F326 the source ceiling is dominated by its fixtures and their local
soft pools. The prior actual R16 has the same broad absence of a strong
window fan. R18 introduces conspicuous long warm stripes across the
ceiling, concentrated toward the right and the far room. Those stripes
are not a source match at this key.

At F330 the reference changes substantially: a broad diagonal fan spreads
from the actor event, with wide wedges and several narrow rays. Prior R16
is imperfect, but retains that event direction and broad silhouette. R18
replaces it with shallow, nearly parallel aperture bands. The new ceiling
looks too similar between F326 and F330 and loses a major source event.
This is the clearest new visual regression in the two-key evidence.

The new right-apron highlights also appear conspicuously at F326, where
the source apron is predominantly subdued. Their existence is a useful
geometry/transport gain, but it is not a temporal lighting pass. At F330
the source has substantial angular apron and wall highlights; the native
coverage only partially recovers that arrangement.

## Code-grounded cause, without a new build

Read-only inspection of the frozen source identifies a concrete ownership
change. `office_r17/illustrated_office.py` sets the inherited `Office event
ceiling amount` to zero and hides the Floor1 slash geometry. Its replacement
room-ceiling receiver shares the general aperture/floor event level:
0.78 through F324–328 and 0.90 at F330.

`office_r18/illustrated_office.py` deliberately retains R17's `LIGHT_ORIGIN`
for the room ceiling in both directional states. Other receivers use the
new pre/peak origins. The angular phase is still zero through F330, becomes
one at F331–333 and returns to zero at F334. This source structure explains
why adding valid floor/apron transport did not preserve the earlier
ceiling fan and its source-specific transition.

The resulting inference is that the ceiling event and ordinary window
illumination need independent direction and timing ownership. Reducing a
global light amount would weaken the useful floor/apron changes while
leaving the wrong fan geometry. The next decision must wait for actual
F316 and F332, including the peak fracture state. Any correction must keep
real emitters/finite aperture construction and native receiving surfaces;
a screen mask would not resolve ownership or scene depth.

## Remaining deficits and review limits

The foreground cool worktop remains too broadly uniform. Its
source-specific cool pool and shadow boundary are not recovered merely
by adding valid fixture weights. The right wall also lacks the source
F330 angular illumination; its blue band remains broad and flat.

The station furniture, monitor backs, distant props, city window pattern
and corridor wear remain more regular and less varied than the source.
The sign and poster art still have proportion, tone and line differences.
These are continuing visual defects; they should not be treated as new
proof that the preserved camera is wrong.

This R18 environment still uses the earlier actor setup. The separate
actor R16 art candidate is not integrated here. Existing halo, anatomy,
hand contact, clothing and pose deficits remain, but these two images do
not establish a new actor regression caused by R18 environment work.

Only two still keys were evaluated. There is no continuous-motion pass,
full46 continuity pass, fracture-effect pass or audio review. No source or
production file was modified as part of this QA. The immediate next step
is to inspect the pending F316/F332 actual images and consolidate the
lighting correction around the common cause while preserving the visible
layout, shell, chair-support, plant and local-lamp gains.
