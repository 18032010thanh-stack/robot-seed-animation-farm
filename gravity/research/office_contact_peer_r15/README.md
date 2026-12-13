# OFFICE R15 contact-semantics peer correction

This short review reads the original source at zero-based frames 316, 330 and 350. The numeric landmarks are in the original 1920 × 1080 image. No source crop is included in the repository. No runtime file was modified and no image was rendered.

The earlier arm-width peer report used the word **wrist** too loosely. The points (947,670), (606,436), and (839,385) identify distal hand/overlap regions; they are not verified wrist joints. F316's old elbow estimate (919,656) is also withdrawn because it lies at the distal sleeve/cuff neighborhood without a separable elbow bend. The frozen report is preserved; this sibling record explicitly corrects its semantic labels.

| Frame | Sleeve-end/cuff region | Visible hand-mass anchor | Apparent elbow evidence |
|---|---|---|---|
| 316 | (923,659), ±6 px | (937,671), ±4 px | No reliably identifiable joint center |
| 330 | (599,433), ±3 px | (609,438), ±3 px | (583,432), ±6 px; inferred contour bend |
| 350 | (823,375), ±5 px | (841,381), ±4 px | (814,369), ±8 px; broad region, crossed by wire |

These cuff-region points identify the visible transition from white/lavender sleeve to the distal gold/hand region. A material boundary is not a skeletal joint. The hand-mass anchors agree with the root review; no compromise average with the old mislabeled points is appropriate.

F316 and F350 show a mostly blank rear/side head and wires across the hand. They do not establish whether hidden fingers grip the nape, neck, or lower jaw. F330 shows a face and supports a clearer occlusion requirement: the eye and mouth remain readable above the hand, and the proximal forearm must not cross the central face. The distal hand overlaps the lower-left head/upper-neck region, but its finger contacts and normal are still ambiguous.

Only F330 offers a relatively useful projected elbow-bend constraint. The three views are insufficient to recover unique 3D elbow-pole or roll values. Source contour envelopes, fixed bone lengths, and collision constraints remain necessary, and hidden anatomy must stay an assumption. Individual fingertip points are not asserted.

The C+D candidate freeze remains unchanged. The JSON records hashes of the source frames and the frozen peer report, uncertainty, withdrawn labels, and the limits of this interpretation.
