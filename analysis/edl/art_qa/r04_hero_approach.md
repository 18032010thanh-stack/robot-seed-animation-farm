# R04 hero approach — independent visual QA

**Verdict: FAIL_SOURCE_MATCH.** The shot is recognizable and several late composition anchors are useful, but its enlargement, lighting transition, and incoming bar happen at the wrong times. Exact native replay does not establish visual similarity.

## Scope and evidence

Reviewed the actual GitHub R04 `hero_approach/preview.mp4`, mapped local frames0–31 to raw-source frames **[160,192)** at30fps. Video Tool was used in bounded windows, frames only, at540-pixel image height. Overview sampling was7.5/15fps; source177–179 and source/native189–191 were inspected at30fps. No production code was read or changed during this review. Audio was not reviewed. The parent reports exact replay and all32 lossless RGB frames; those technical checks were not repeated here.

Coordinates below are approximate visual estimates on the960×540 review images, not numerical registration measurements. This is a sampled visual review, not an all-frame flicker certification.

## Decisive failures and fixes

| Priority | Source frames | Observed difference | Required change |
|---|---|---|---|
| P0 |164–176 | Native feet leave the frame by164 while the source remains full body. Native head is much larger through168–176; at176 the source still includes the sash/wrist area. Source accelerates strongly toward180, where sizes become close. | Measure head/neck anchors at164,170,176,178,180,184,191. Hold the earlier slower approach, accelerate at the correct moment, then settle the late framing. |
| P0 |164–180 | Native loses the warm rim much too soon and is fully lavender/shaded by168. Source remains strongly rim-lit through177, reduces the rim at178, becomes largely shaded179, and reaches the dark state180. | Preserve bright face/neck/arm/tank lighting until the measured177–180 transition. Match background shadow separately. |
| P0 |184–191 | Source184/186/188 shows thin white incoming streaks with no solid bar. Native188 already has a solid wedge. Source189 has the first observed solid bar, its tip aroundx285;190 aroundx480;191 aroundx610. Native tips at189/190/191 are roughlyx340/470/600. | Hide the solid bar through188, introduce it189, and key the measured189–191 travel. Add the preceding white streaks and source-like moving edge softness. **Do not move first visibility to190; source189 already contains the bar.** |
| P1 | Whole shot | Native field has regular flat stripes; source has dense irregular blades and richer value/shadow detail. Mountain, school, trees, and crowd remain simplified, with overly crisp depth. The native bar is a sharp polygon. | After timing, refine native environment texture/detail, shadow shape, depth softness, and bar motion blur. |
| P2 | Whole shot | Hands, toes, cuffs, shoulder/tank contours and line weight are simplified. | Refine character drawing after the motion is accepted; preserve useful late placement anchors. |

## What is usable

The right-of-center weighted hero, school/field/stands arrangement, stern face and final close framing are recognizable. Hero size and location at180 and near191 are useful anchors. The bar reaches approximately the correct neck-side target by191. Sampled frames contain no obvious mesh explosion or missing hero, but successful playback is separate from the source-match result.

## Next acceptance check

Compare exact164,170,176,177,178,179,180,184,188,189,190,191, then watch all32 native frames in motion after replay validation. Check the source188-to189 bar boundary explicitly. Correct timing will still leave material/background and contour work; this report does not approve the shot or full film for final delivery.

Inputs: raw `/workspace/scratch/2d1fcf148e37/independent_weights/input/reference.mp4`; actual rendered `/tmp/pip_weights_independent/github_r04/hero_approach/preview.mp4`. Machine-readable evidence and limitations are in `r04_hero_approach.json`.
