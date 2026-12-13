# Read-only elbow sweep peer

This bounded peer uses the saved CUP solve2 controls and the saved OFFICE
R15 candidate. It does not edit either candidate or the frozen R10E runtime.
It does not render. `peer_receipt.json` records input hashes, all witnesses
and the isolated numerical trials; `peer_probe.py` reproduces them.

## Located failures

CUP F7962 near/right has exactly five arm/arm crossing pairs. Their triangles
202–204 and 283–285 are on ring spans 5–6 and 7–8 of the 13-ring arm. These
are the two sides of the elbow. The wrist remains at the end, ring 12.
The fixed controls give an elbow turn of 89.1685 degrees and a wrist turn
of 35.1631 degrees. A wrist-only repair would target the wrong location.

The saved OFFICE R15 arm produces all 93 reported crossings, distributed
as 16/17/16/4/16/12/12 at F309/311/312/313/346/347/348. Every witness lies
around ring 3–4 against 4–5 or 5–6 of its nine-ring arm. This is also the
elbow region. Its current constructor is a piecewise-linear loft with
independently computed section frames and a blended elbow skinning ring;
it is not the CUP Hermite implementation.

## CUP causal probe

For the actual Hermite centreline, the probe computes analytic first and
second derivatives. It multiplies curvature by the retained ellipse's
support radius in the curvature-normal direction. For a swept volume,
the longitudinal offset factor is `1 - curvature * normal_offset`.
Values at or above one expose an inward offset fold even when the centreline
has continuous tangents. C1 continuity alone is therefore insufficient.

At F7962 right, tension 0.72 gives a maximum sampled product of 1.30086,
including ten samples at or above one. With a single shared tension 0.90,
the five raw crossings disappear without changing rig controls, lengths,
radii, palm/wrist frame, camera or source observations.

| CUP frame / side | Raw pairs at .72 | Sampled maximum curvature × radius at .72 | Raw pairs at .90 | Sampled maximum at .90 |
|---|---:|---:|---:|---:|
| 7962 / L | 0 | 0.46533 | 0 | 0.27447 |
| 7962 / R | 5 | 1.30086 | 0 | 0.82100 |
| 7969 / L | 0 | 1.28674 | 0 | 0.75667 |
| 7969 / R | 0 | 1.39815 | 0 | 0.82354 |
| 7975 / L | 0 | 1.45778 | 0 | 0.85842 |
| 7975 / R | 0 | 1.51613 | 0 | 0.89293 |

The additional 1.0/1.1 trials are retained as sensitivity evidence, not as
new chosen candidates. These are isolated arm buffers. Diagnostic caps are
labelled separately; the five reproduced failures are side-surface pairs.
No revised hand/head/bowl/inter-hand or evaluated-subdivision gate was run.

The original coarse mesh can have zero triangle crossings even when its
underlying smooth sweep has inward offset folds, as several rows show.
Native subdivision passing for one coarse cage does not establish continuous
field injectivity. The curvature values use 101 samples per span and are
not a formal global bound between samples.

## Bounded recommendation

Use a shared C1 centreline and rotation-minimising section frames with an
explicit curvature/radius margin, then gate the actual generated surface.
The .90 trial is evidence for the retained CUP controls, not a universal
anatomical limit or an automatic OFFICE fix. The existing 103-degree elbow
prior is likewise not sufficient to certify construction validity.

For OFFICE, replace the old elbow construction with a coherent sweep from
the posed fixed-length skeleton and its retained section profile. Keep
joint endpoints and source-supported dimensions. Do not shift collision
vertices independently, shrink radii to hide the fold, or move the camera.
Transport alone controls roll; it does not constrain centreline curvature.

Head clearance must then be checked on the actual bowed/swept surface.
A clearance test on capsules centred on straight bone segments can miss
the skin bow; this matters for the still-open OFFICE F319–321 arm/head region.
Recheck the complete hand attachment, contact constraints and native saved
pose sequence before any visual canary. All G1/G2/G3 gates remain open.
