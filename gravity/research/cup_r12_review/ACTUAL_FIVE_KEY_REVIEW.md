# CUP R12 actual five-key review

**Retain the bounded R12 layer repair. All five frames still fail overall
source appearance.** Actual GitHub renders were inspected directly against
the exact source frames at F7962, F7969, F7975, F7990 and F7994. F7975 was
also compared with the actual preceding R11 full41 render. This review
does not promote a build receipt or five still images to motion approval.

## Actual evidence

The R12 frames are from run **49232599805**, commit
`35df9100bd61793ad468e539ed245a6084db1cd8`, source
`04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4`.
All five 1920×1080 PNG hashes match their native receipts. The uploaded
native scene SHA256 is
`645e8109b95694b260c6cb7dc51203dea5f30da27d47943adf9f10652134af00`.
The artifact and exact per-frame/source hashes are in
`actual_provenance.json`. Private source pixels are not included here.

The R11 F7975 comparator is the actual source-5bda render from run
49229227503. A private comparison board of these two actual native renders
was inspected at native pixel scale. That board is an inspection aid, not a
new render or a source-derived result, and is kept outside git.

## What is visibly improved

At F7975 the dark horizontal shirt contour that previously crossed the
neck is gone. The diagonal forearm's broken, scraped-looking boundaries
become continuous. The corresponding near-arm contour also reads more
cleanly. These are the visible manifestations predicted by the 47 native
ray checks, and the actual images support keeping this scoped change.

The broad hand shapes, head lighting, bowl, room and camera remain familiar
from the R11 comparator. R12 has not visually solved their source
mismatch. Only F7975 has an actual R11 image in this review; claims about
retained construction at the other keys rest on the unchanged native
source and preservation evidence, not an invented before/after render.

## Per-key findings

| Key | Actual observation | Current implication |
|---|---|---|
| F7962 | The hooked far fingertips and upright near hand are present, but their soft, uniformly rounded shapes and thin grey lines read as separate pieces. The bowl reads as a brown angular surface, missing the source's curved bright rim and compressed contact appearance. A short dark arm stroke visibly intrudes into the lower head near x995/y805; the exact source is uninterrupted head there. The forearm/shoulder silhouette differs substantially from the source. | The inherited far-arm/head crossing is an actual visible defect. It cannot be dismissed as hidden construction. The grip still requires source-specific form and integrated contact/light styling. |
| F7969 | The transition to two frontal hands is present. Their broad palms and nearly repeated finger-height pattern create two mitten-like boards. Closed wrist contours divide hand from forearm. The near/far arm boundary and the source's compact wrist arrangement do not match. | The semantic transition is represented, but hand identity, wrist ownership and pose shape remain unapproved. The image alone does not establish that every hidden physical-proxy intersection is visible. |
| F7975 | The neck-line and fractured-contour repair is clearly visible relative to actual R11. Both hands still repeat the same board-like silhouette; the wrist closures remain. The head's shadow band is more diagonal and cuts lower on the left than the source's curved upper band. The bowl lacks the source's luminous rim and volume cues. | Keep the layer fix. G1 remains failed for design, lighting and source similarity. R13's actual F7975 image is the next useful evidence for its separate hand design. |
| F7990 | The lowered grip and half-closed smiling expression are present. The source has staggered fingertips and distinct palm/forearm continuation; the actual hands retain two broad closed shapes. Warm light is much weaker on the hands, neck and clothing than in the source. | Single-frame expression state is plausible; hand anatomy, material/light integration and pose silhouette are not approved. |
| F7994 | The eyes close and the smile remains, consistent with the source's broad expression progression. The same hand, wrist, bowl and light-integration issues persist. | The semantic end state exists. This is not evidence for smooth timing or all intermediate frames. |

## Shared causes and priorities

The present hand issue is primarily an authored form and ownership issue:
near/far fingers, thumb/palm width, open wrist continuation and source
staggering need distinct design. Further numerical separation alone cannot
provide these shapes. R13 is already a separate hand experiment; its actual
F7975 result should be judged before redesigning the same hands again. Its
known F7969 crossing remains a failure regardless of how F7975 looks.

The head is smooth, but the position and curvature of its shadow band do
not match the reference, especially at F7975–F7994. The face/hand/clothing
palette and their response to the cup's warm light are not integrated.
Sparse vertical steam marks also lack the softer source treatment. The
bowl's angular silhouette, flat dark body and absent bright rim are a
separate styling and contact-reading problem.

The torso, shoulder, sleeve and forearm shapes still differ from the source;
the F7962/F7969 silhouettes make that especially apparent. The room also
retains substantial differences in perspective, panel size, blue/grey
balance, wear pattern and window placement. These large visible differences
matter more to overall similarity than additional hidden-proxy penalties.

## R14 relation and gate status

The frozen R14 target comparison addresses only the two arm supports. It
removes their mutual proper crossings at the five keys and gives the near
arm consistent ownership at the original overlap queries. It retains six
far-arm/head pairs at F7962 versus seven in R12; the original strict R14
clearance and head-precedence gate remains failed.

Its observed head-owner changes occur inside uninterrupted source head and
move the far-arm stroke behind the head. That direction is consistent with
the exact source and the actual R12 defect, but an actual R14 image is still
needed. A separately labelled **NON_APPROVED** two-key diagnostic may test
that restricted gain. It must preserve the original failed gate, physical
contact failures, and limited five-key scope in its receipts.

**G1, G2 and G3 remain false.** No continuous motion, 41-frame completion,
audio, final picture or final-video pass is claimed. No local render was
performed for this review.
