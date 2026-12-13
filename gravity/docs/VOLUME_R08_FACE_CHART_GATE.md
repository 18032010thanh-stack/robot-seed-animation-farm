# R08: one fixed local metric for the rise facial glyphs

## Diagnosis and hypothesis

The R05 actual8080–8090 sequence has a persistently narrow and steep far angry
brow. The head world rotation is constant throughout that interval. Rotating
the whole head widens that feature only partly while displacing the near face.
The retained V1 glyphs explicitly encode a turned face: the far eye/brow is
already narrower and differently sloped than the near one. Mapping those
authored contours through an uncorrected spherical tangent chart applies
additional projection foreshortening. This is a plausible shared cause of
feature distortion; the fixed-chart test is not a claim of recovered original
software or unique head anatomy.

## Implementation

At one native calibration pose, source frame8087, compute the2×2 projection
Jacobian of each eye/brow/mouth tangent chart. Invert that metric relative to
the projected head/design-radius scale. Store the resulting matrices as fixed
asset coefficients. Apply them once when building the existing curved glyph
geometry. Keep semantic anchors, sphere head, rig pose and camera unchanged.
No per-frame image fitting, camera-facing billboard, reference raster input or
contour regeneration is introduced. Other camera views still see and occlude
the same head-local surface geometry and must be separately reviewed.

This applies to rise-family groups. Cup controls/geometry and chronology are
unchanged. A private script also explored one-frame threshold edits, but they
were excluded from integration because eye/brow/mouth timing should be checked
as independent tracks, rather than replacing a whole facial state by timing
alone. The private calibration and integrated-code hashes are distinguished
in qa/volume_r08_face_chart_build.json.

## Build evidence

One actual saved R05 scene was used to build the private face and compare
projected bounds without rendering. Far-brow width changed16.44→33.79px;
the earlier source ink-component observation was about29px. These are different
measurement types and the candidate may still over-widen the visible brow.
Near-feature centres moved less than0.4px; far-brow centre moved3.57px and
far-eye centre0.85px. No visual approval follows from those numbers.

## Required actual gate

Render8058(pant),8087(grit) and8117(late pant) onGitHub at1920×1080.
Compare source/actual eyes, brows, mouth, stroke weight, feature spacing and
head-edge occlusion. The far brow must improve without merging with its eye
or introducing a near-face regression. Mouth shape and teeth must retain
their source design. Require every key, then source-timed motion and an
alternate view before promoting the shared face as production-ready.

AllR07cloth, floor, scene, pose and lighting remain frozen for attribution.
R07actual gains are retained, but cloth coverage, grasp, silhouette, shading
and source environment still fail. This three-key experiment does not reduce
the mandatory full Gravity scope or count as one of the three full-film QA
rounds. Zero frames have final approval.
