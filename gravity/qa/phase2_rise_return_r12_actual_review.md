# Phase 2 — RISE return R12 actual review

**None of the four actual keys is promoted.** The renders establish that
the new return shot can be produced as native Blender geometry, but the
character construction still differs substantially from the source.
Source identity is `7b70e01cda8b3c3b9554bcc9aeca716d61c7d26d65c59abb51992d239d728402`.
The reviewed images come from run `49232599805`, artifact `16727994087`.
Per-image and receipt hashes are in the accompanying JSON.

## What can be retained

The approximate head placement, round head/curl, chamber reuse and broad
crouch → rising strain → knee-collapse sequence provide a usable starting
point. Native bone/force graphics and the saved 122-frame control structure
also exist. This is new scene coverage; there is no previous actual return
render here that would justify claiming a measured revision-quality gain.

## Actual findings

| Key | Main visual finding | Priority |
|---|---|---|
| F8144 | The crouch is recognizable, but straight limb bands, box-like sleeve caps and a plain broad neck/chest lose the source's rounded anatomy and cloth folds. Hands, bone joints and arrow tips also differ. | P0 body construction; P1 FX detail |
| F8220 | The source eyes are tightly squeezed; the native eyes remain open. Arms, shoulders, neckline and pants retain the same angular construction. The 100G stencil is too faint and thin. | P0 expression and body; P1 stencil/bone detail |
| F8240 | The down-knee event is present, but the knee/trouser turn is a rigid right angle. The hand/forearm contours and neckline remain unlike the source. The native floor ring is much larger than the compact source ring. | P0 body/contact silhouette; P1 ring and fracture detail |
| F8265 | The left foot stays laid back while the source plants the toe/foot vertically during recovery. The repeated limb/neck construction remains unresolved. The red anger mark is too prominent for this source state. | P0 recovery contact and body; P1 facial detail |

P0 means the finding blocks production promotion of the shown character or
event. P1 means a material likeness/detail issue still needs correction.
The inherited floor pool, mark layout, room wear and late background
registration remain visible across this set. The independent R13 floor
candidate does not address the body construction or source-state timing.

## Shared cause and next repair

The actual angular limbs have a direct implementation cause. In
`rise_return_r12/art.py`, `_ribbon` places both cubic-control chains on
linear mixtures of their segment endpoints. They therefore remain straight
segments, with a mitered joint between them. Calling the paths cubic does
not supply the curved bicep, elbow, knee, cuff and garment contours visible
in the source. The sleeve and neck/body drawings are separate simplified
return-shot approximations; the actual images now show that they are not
sufficient for the established V1 art quality.

The next shared repair should construct one source-led contour/profile
family for loaded standing and kneeling poses, using the retained V1
neck, arm, garment and foot art conventions on the shared native support.
It should preserve useful head/camera controls and the event structure.
This is a construction repair; another highlight or illumination sweep
would not resolve it.

Two state defects are independently visible. `expression` selects open
grit eyes through F8220, despite the exact source key being squeezed. The
neighboring source frames must establish the corrected interval. The
`collapse` value saturates after F8240, and `_foot` keeps using its laid-back
foot whenever that value exceeds .75. Recovery needs a separate toe/foot
pitch control rather than treating knee collapse as permanent foot pose.

No frozen runtime file was changed for this review. G1 remains open; four
stills cannot close G2 continuous motion or G3 final-video/audio review.
Approved final frames added: **0**.
