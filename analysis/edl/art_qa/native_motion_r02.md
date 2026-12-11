# Independent visual motion QA — GitHub R02

## Verdict

**Opening: FAIL source match. Stage: FAIL source match.** These verdicts concern the actual native render clips, not whether their files play successfully. Neither clip is approved for final source similarity, and neither establishes full-film completion.

The review used Video Tool `video_view`, frames only. Opening source `[0,62)` was inspected in separate manageable windows at5fps, then the last approach at15fps. Stage source `[936,1009)` was inspected in two5fps windows. All returned pages for those windows were viewed. No soundtrack was heard or assessed. This is bounded sampled motion review, not exhaustive consecutive-frame flicker inspection.

The source is the allowed original `input/reference.mp4`. The clips were exactly the authorized `/tmp/pip_weights_independent/github_r02/opening/preview.mp4` and `/tmp/pip_weights_independent/github_r02/stage/preview.mp4`. No other experiment's assets or reports were used.

## Opening — source frames0–61

### Decisive motion failures

**P0 — The approach starts too early.** The reference holds the plate/hub near its mid-shot composition much longer, then closes rapidly in the final frames. Native placement is already substantially left and enlarged by1.633–1.833s. At source55, the native hub is approximately70pixels left of the source when both are displayed at960×540. This is a manual screen-space estimate, not a fitted similarity metric. Both reach a large final closeup at61, so a single end-frame check masks the timing error.

**P0 — Background traversal and late stadium reveal are wrong.** At1.0s, the source's dark structure has moved far up-left while the native dark oval is still in the left-middle. By1.833s, the source shows pale sky and dense gray stadium streaks; native still has broad blue sky, the dark oval and a simple cream strip. At1.8667s/source56, source crowd, rails and flags briefly resolve. Native has no equivalent detailed stadium or source-timed change in blur.

**P1 — Secondary motion lacks the source's phase and layering.** Native white curves are too uniform and looping. Small particles appear to travel too little independently. Late source strokes cross the plate and shaft; the native long strokes mostly remain behind the plate. Rebuild direction/density/length and front-versus-back streak layers from the source; animate particle travel separately.

**P1 — Material and light phase remain visibly different.** The source plate has broad uneven painted values, wear and pitting; native is smoother and more regularly concentric. Native bright yellow-white stack rims persist late when the source stack is largely darker with broken highlights. These need finishing after the primary timing and background corrections.

### Opening repair order

1. Measure shaft exit, hub centre and plate outline at0/30/49/54/55/56/58/60/61; preserve the longer source hold and match the late acceleration.
2. Reconstruct separate wall/ground/stand traversal and the late pale stadium background. Match the brief detail/blur change around56.
3. Match the front/back speed-stroke field and independent particle trajectories.
4. Refine wear, face values and changing rim highlights.

Recognizable subject/composition and continuous sampled object motion are useful foundations. They do not overcome the trajectory and environment failures.

## Stage — source frames936–1008

### Decisive motion failures

**P0 — The weighted gait is not matched.** Native motion is mainly growth/bob with smaller limb changes. In the source, alternating weighted foot lifts and plants, arm swings, body roll and water contacts carry the shot. At source972/local1.2s and990/local1.8s, source step/contact poses are asymmetric; native cuffs remain much closer to a paired ground stance. At1008/local2.4s, the source ends in an active step and splash while native ends with both feet together.

**P0 — The official fails to exit on time.** His early approach is recognizable, but the final lateral pass is too slow. At source1002/local2.2s, the source official is almost completely off the left edge. At1008/local2.4s he is gone. Native still shows a large portion of his torso and legs on the left in the final frame.

**P1 — Contact water is missing or underdeveloped.** Source footfalls create repeated splash silhouettes, droplet bursts and ripples. The trail changes through the shot. Native white footprint/puddle elements stay largely locked in place and do not provide equivalent timed contact events. Clear source examples occur at948/0.4s,978/1.4s,990/1.8s and1008/2.4s local time.

**P1 — Facial performance timing is wrong.** Native eyes stay closed through much of the late interval while the mouth remains rounded. Source alternates different eyelid, brow and mouth states. At1008, source eyes are open with gritted teeth; native eyes are closed with a rounded open mouth.

**P1 — Environment remains too flat and static.** The train-left/school-right/track layout is source-specific, but the source has subtle background/ground framing change, rougher track texture, softer disturbed reflections and moving contact overlays. Native remains cleaner and more diagrammatic, with fixed reflection/puddle shapes.

### Stage repair order

1. Author actual source-timed foot plant/lift/transfer poses and arm counter-motion; establish contact points before changing overall scale/bob.
2. Match the official's final accelerated pass and exit using990/996/1002/1008 bounds.
3. Tie splash, droplets, ripple expansion and wet-print appearance to verified contact frames.
4. Key observed face states and holds.
5. Match background/ground drift, then texture and reflection finish.

The broad setting and approximate early approach are recognizable. They are insufficient for a moving-source pass.

## Review limits and handoff

No claim is made that every frame was inspected for flicker, or that every facial state has been enumerated. No source-match percentage is assigned. Sampling is already sufficient to establish the two failures above.

The parent subsequently authorized a focused repair of this experiment's `src/opening_plate.py` and `src/opening_pose.json`. That repair follows this report and does not change the R02 verdict. Stage code remains untouched. Selected source0/30/55/61 checks are required before the next opening freeze; an end still alone must not be used as motion approval.
