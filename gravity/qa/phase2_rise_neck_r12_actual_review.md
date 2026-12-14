# RISE R12 neck ownership — actual8098 and8117, gates remain open

The two exact GitHub stills were compared directly with their source frames.
F8098 was also compared with the exact R11 native still. This review does not
have an R11 actual at8117; no same-revision delta is claimed for that frame.
The R13 floor batch inherits R11 actor art and is not the R12 neck candidate.

Runtime source is `067c68c1438982c1c1e38a643cb68d4b89c5a6014d3ec4fd02196a7855c9ed42`.
Run49237047838 / commit8da4175a18efa79fa912720bf4b4ac64819158a6,
artifact16731329634, archiveSHA256
`593c3f0653ed0902b7bb1af3c6252997c7b563f3c3805488530e84a6346b0af8`.
Root verified native/source/commit/CRC bindings. The two local PNG hashes
were independently compared with their F receipts and agree.

## Observed result

At8098 the erroneous gold U beneath the chin in R11 is gone. The far
neck/shoulder now has a dark overlap connected to the head rather than an
unsupported warm interior rim. The source-correct warm outer shoulder edge
is retained. This is a concrete local ownership improvement in the actual
image, with the pose, face, chalk bone graphic and knee plant retained.
At8117 the same interior gold U is absent and the overlap remains stable in
the open-mouth state. These two stills do not establish temporal stability.

The dark notch is still a simplified, comparatively broad teardrop. The source
has a narrower, irregular descending seam connected to the inner shoulder.
The source's warm shoulder highlight also turns up nearer the head, whereas
the retained native highlight is a straighter band. This is remaining contour
fidelity work, not evidence for another exposure or per-frame gain adjustment.

The dominant whole-image differences remain the inherited room/floor:
gray centered light pool, dark uniform foreground, differently placed wear,
tally/room details and the late camera/perspective residual at8117. R12 did
not claim to fix them. The source/native wide comparisons retain these
visible differences rather than cropping them away for approval.

## Decision and next work

**NOT_PROMOTED as a scene. G1=false, G2=false, G3=false; approved frames=0.**
Retain R12 as the better bounded neck-ownership candidate. The failed R11
source and actual stay preserved. Do not spend another isolated lighting
iteration on this junction. A later shared contour revision should author the
inner neck/shoulder seam as one anatomical boundary and preserve the proven
removal of the U. Full60 RISE motion and early contact keys still require
actual review before any temporal gate. Pending floor8098/8117 should be
reviewed independently before integrating either candidate.

Private analysis crops are `rise_private_qa/neck_r12_actual/NECK_8098_SOURCE_R11_R12.png`
and `NECK_8117_SOURCE_R12.png`; source-containing boards are not distributed.
