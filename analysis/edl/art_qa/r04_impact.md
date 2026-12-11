# R04 impact — independent visual QA

**Overall verdict: FAIL_SOURCE_MATCH for final art. Event and polarity timing: PASS.** This three-frame insert is a recognizable and useful reconstruction. It has materially fewer timing problems than the hero approach, but the burst artwork and silhouettes remain visibly simplified.

## Review scope

All three actual GitHub R04 impact frames were compared with raw-source192,193,194 using Video Tool at30fps and540-pixel image height, frames only. Local0 maps to source192. No production code was read or changed; audio was not reviewed. The parent reports exact native replay for all three frames. No full-resolution pixel registration or adjacent-shot continuity approval is claimed.

## What passes

The source and native both hold the dark background with light burst rays for192–193, then invert the background/rays at194. The large left lifter, stacked plates, bar crossing the hero neck, neck impact star, pale circular hero head, and angled right plate stack are broadly well placed. There is no observed unwanted pop between the two held dark frames and no obvious gross plate-depth inversion in this delivered clip.

## Required art corrections

| Priority | Finding | Specific fix |
|---|---|---|
| P1 | Native ray geometry is too sparse, clean and regular. Source has more fine splinters, irregular jagged pieces and small flecks around the center/left and lower-right; broad upper-right/lower-left wedges also differ. | Match ray endpoints, widths, irregular contours and interleaving fine pieces to source192. Apply the existing194 inversion to the same corrected geometry. |
| P1 | Native lifter shoulder, forearm, face/chin and gripping hands are faceted; source contours and hand lobes are smoother. The source pale edge is less uniformly clean. | Refine those silhouette curves while retaining the useful broad composition. |
| P2 | Native horizontal bar end to the right of the neck is square; source end is rounded. Right plate stack is slightly farther right with overly regular ring contours. | Round the exposed end and compare the plate silhouette/tilt/position at full resolution. |

The correct two-dark/one-light event timing should be retained. After art refinement, compare all three stills at full resolution and review the assembled191→195 passage to validate the incoming bar, impact insert and following cut together. This report approves neither the full shot artwork nor the full film.

Inputs: `/tmp/pip_weights_independent/github_r04/impact/preview.mp4` and original `/workspace/scratch/2d1fcf148e37/independent_weights/input/reference.mp4`. Exact refs and evidence are recorded in `r04_impact.json`.
