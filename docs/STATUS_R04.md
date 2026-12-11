# Independent reconstruction: pre-R04 status

## Isolation and input

Repository: `18032010thanh-stack/robot-seed-animation-farm`.
Independent branch: `pip/weights-independent-20261212`.
The user-confirmed old reference contains26754 video frames at30fps, lasting
891.800seconds (14minutes51.8seconds). Its SHA256 is
`5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04`.

Only that raw reference and the original GitHub render guide are permitted
external project inputs. Current-team source inspection, newly authored code,
and newly rendered checks are shared internally. The separate AI experiment's
documents, source, assets and renders are excluded. Prior exposure before the
user's isolation instruction cannot be undone and was disclosed in the source
identity record; no claim of historically zero exposure is made.

## What the completed remote runs establish

| Run | Native sequence | Frames | Technical result | Visual status |
|---|---|---:|---|---|
|48842558995|Opening[0,62)|62|Fresh-scene replay probes exact; lossless sequence RGB verified|Fail: early late-shot approach and incorrect background traversal|
|48842558995|Academy[936,1009)|73|Fresh-scene replay probes exact; lossless sequence RGB verified|Fail: gait/contact, splash timing, official exit and face changes|
|48844367991|Athlete[62,92)|30|Fresh-scene replay probes exact; lossless sequence RGB verified|Not accepted: facial proportions, shaped shadows, grip and background differences|
|48844367991|Cuff[315,376)|61|Fresh-scene replay probes exact; lossless sequence RGB verified|Inner portion only; whole shot and continuous similarity unapproved|

These disjoint sequences total226 source frames, or7.533seconds. They are
technical evidence, not approved coverage of the finished film. The complete
film has not been assembled. No full-film QA round has passed.

## New shot work selected for R04

| Source interval | Native authoring | Purpose of next render |
|---|---|---|
|[92,160)|Athlete full-body pose changes, moving plates/shaft, chalked grip, four cloth fragments, foreground hero and stadium|Check all68frames and independent replay at92/122/159|
|[160,192)|Hero field approach and shaded face|Verify Blender5 native compatibility and32-frame camera/prop motion|
|[192,195)|Impact silhouette graphic with exact two-dark/one-inverted cadence|Verify all3frames and native material-polarity keys|
|[283,308)|Hero close face with damaged neck band, foreground hand/bar and debris|Verify25-frame native shot and compositor compatibility|

These are native camera-specific2.5D scenes using authored curves/meshes and
material shaders. No source image, movie surface, video projection, or source
pixel substitution is used. They are not freely orbitable3D character assets.

## Local review and repairs in this revision

The wide shot's first render used a temporary local background while its
stadium component was still being written. The production builder now requires
the authored environment and fails if it is absent. Six environment groups have
separate source-relative parallax keys; they do not share a single flat pan.

The combined wide-shot reviews corrected an inappropriate frontal face by
authoring a separate three-quarter face, foreground trouser/cuff rounding,
plate-outline depth overlaps, thigh/shorts occlusion, and missing chalk/gold
details. The three initial generic cloth shapes were replaced with four
source-shaped torn banners, separate folds, woven stripes and loose threads.
An intermediate build caught a mismatched five-point wrist pose; its point
counts were corrected before producing the next candidate.

The impact graphic's first render exposed plate outlines drawing through the
front plate and a mirrored right-side ellipse tilt. Depth spacing and the
projection signs were corrected. The inverted third frame was actually rendered
and inspected. Source rays, silhouette curvature and linework still differ.

Two hero scenes passed a local fresh-scene replay check at full1920x1080 and
24samples, with zero differing decoded RGB pixels at180 and300. This does not
establish visual equivalence. Their background, full-body anatomy and some hand
details remain less faithful than the reference.

## Material unfinished work

The source analysis currently has568 contiguous reviewed segments and541
verified hard-cut boundaries including the black tail;18 later flash/dust
transition edges remain unresolved. Most segments have no authored scene.
The source-specific characters, cottage/fire/rescue, training, competition,
guards, destruction and locker-room sequences still require production work.

The opening trajectory/background repair and full[308,387)cuff extension are
being developed separately. The broken-bar shots[195,262) and[262,283) are being
drawn from the raw source. They must not be represented by held frames or by
repeating another clip.

Soundtrack stream-copy is prepared locally but semantic audio listening was
not supported in this session. The silent remote checks have no assembled
soundtrack. Three complete film-level image, motion and audio review/repair
rounds remain required. This document is a checkpoint, not a completion report.
