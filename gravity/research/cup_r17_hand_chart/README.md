# CUP R17 — frozen coherent hand chart, strict gate remains FAIL

The normal entry remains rejected at all five sparse source keys. A separate,
explicitly NON_APPROVED adapter in `research/cup_r17_diagnostic` may inspect
actual images at7975 and7969 only. It does not promote this source to an
approved revision, a construction pass or a full41 motion pass.

Source SHA: `021f405f1650f0d580abaad4a66c8b090a25fd323e48e263f827bff9fd7a1a9a`;95 runtime inputs.
Saved native scene SHA: `9d5a678f08de22cc477dae2c2a19c6da777c4656a0ab8aab1527789a0a645e7d`.
One build/save/reopen preparation took22.931s, with total
command startup25.942s. No local render was made.

## Coherent change and native preservation

The source-guided design connects finger caps, visible crease terminations,
palm and wrist in one canonical chart. It keeps separate near/far outlines,
uses the existing fixed bone links, and covers finite skin closure and lower
outline ends with the actual retained sleeve fill. Sparse visible crease
observations have uncertainty labels; hidden guides are explicitly marked.
Their agreement with the authored chart is not an independent fidelity score.

R17 conforms native fill and ink triangles to224 shared triangular cells per
hand before the inherited refinement. The ideal piecewise-affine chart has
zero inverted triangles at all five keys. The resulting56 art objects contain
221,556 vertices, including24 replacement hand objects with42,216 vertices.
The original32 body/arm/hook objects, head, bowl, construction hands, bones,
root and camera are unchanged. Every sampled native state, explicit feature
record and crossing record replays exactly after saving and reopening.
The inherited47-ray F7975 layer check has zero ordering inversions.

All96 finite closure vertices and939 lower outline vertices,
counted across visible hand states, are covered by the selected actual opaque
sleeve fill. Their minimum gaps are1.511mm and1.099mm. The declared local
wrist-tail transition runs from chart row80 to92 and ends1.5mm beneath the
existing sleeve support; total support displacement reaches57.913mm. Cap
and palm support is unchanged. This local artwork transition is not a
physical contact repair or a global depth push. Native ray flags are unchanged.
The old324 wrist probes still record63 prior hits and5 new hits; that legacy
probe is not marked passed or substituted for the explicit coverage checks.

## Preserved rejection and numerical localization

| Frame | Original projected-fill flips | Float64 native flips | Ideal affine flips | Largest actual inverted triangle, px² | Opaque opposing arm/hand crossings |
|---|---:|---:|---:|---:|---:|
| 7962 | 17 | 17 | 0 | 0.010052211 | 73 |
| 7969 | 7 | 7 | 0 | 0.000362308 | 0 |
| 7975 | 9 | 7 | 0 | 0.038246237 | 0 |
| 7990 | 10 | 10 | 0 | 0.017316200 | 0 |
| 7994 | 10 | 10 | 0 | 0.014146569 | 0 |

The float64 check composes camera/object matrices from the actual evaluated
mesh coordinates. It does not move vertices or alter the original orientation
thresholds. Native vertex positions differ from their ideal chart projections
by at most0.029816px. The inverted native faces are extremely thin; the
largest area is0.038247px². Most inversions persist with float64 projection,
so they are actual evaluated slivers rather than only viewport rounding.
Finite inverse-skin/deformation error is a plausible cause of the remaining
native-to-ideal difference; this is an inference, not a measured solver proof.
Their visible effect is still unverified. The strict chart check stays FAIL.

At7962,73 proper opaque far-arm/near-hand crossings remain. They cannot be
classified collectively as an intentionally covered sleeve join. The earlier
R16 localization found both covered witnesses and10 ownership changes;
that historical result is preserved, not asserted as a new R17 first-hit test.
R17's exact crossing witnesses are in the build receipt. Frame7962 is excluded
from the separate diagnostic adapter. At7969 the opposing-hand crossings are
zero while40 inherited arm/arm crossings remain. No new head/bowl artwork
crossings occur at any of the five keys. Physical hand/head/bowl construction
and source likeness are not passed.

`native_build_receipt.json`, `projection_precision_diagnostic.json` and
`source_closure.json` preserve the exact result. AllG1/G2/G3 remain false.
The frozen normal entry refuses failed image keys. No further remeshing or
native build loop followed this read-only diagnosis.
