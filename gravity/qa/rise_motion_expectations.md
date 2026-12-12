# Motion gate: source 8058–8117

Status: **source expectations only; no rendered-motion or scene PASS**.
Scope: 60 consecutive frames at 30 fps; local frame = source frame − 8058.
Use the same source frame on both sides, without offset or playback-speed changes.
All coordinates below are in the 960×540 design view (native pixels ÷ 2).

## Existing evidence to reuse

- `rise_keyposes.json`: five measured source poses and uncertainty. Anatomical joints hidden by cloth remain inferred, not measured.
- `rise_timing.md`: already inspected adjacent-frame expression and chalk events. Its corrected late sweat observation supersedes the initial empty sweat list in the 8117 keypose.
- `body_r07_visual_review.json`: actual R07 critical-body check at8058/8098/8117 only. It does not certify their intervening frames.
- Private source clip: `private_reference/qa/source_8058_8117.mkv`,60 decoded frames. Decoded RGB at local0,40,59 was checked against the cached exact8058/8098/8117 source PNGs and is identical. Thus the bounded inspection below uses the established frame mapping.

## Body, camera and contact checklist

| Source frame (local) | Head center | Near shoulder apex | Lowest garment point | Window top-left |
|---|---|---|---|---|
|8058 (0)|(526.5,181.5)|(459,228)|(449,321)|(347,108.5)|
|8074 (16)|(534.75,198)|(459,238.5)|(450,328.5)|(347,109.5)|
|8087 (29)|(537.5,211.25)|(461,250)|(450,330.5)|(347,110)|
|8098 (40)|(539.5,217.5)|(463,255.5)|(450,332)|(347,111)|
|8117 (59)|(543.5,221.75)|(465,260.5)|(451,337.5)|(349,115)|

These are reused estimates, not newly solved coordinates: head uncertainty about2px, visible shoulder/hem about3px, window about3px.

- Check the complete descent into a deeper crouch. This interval does not contain the subsequent upward rise. Head and shoulders descend while the near fist stays loaded beside the knee.
- At8074 and8087, inspect the neck/front-to-far-arm connection and near elbow continuously. The new shared contact must not open, swap depth, create an isolated dark spur, or flatten the near arm while its shoulder descends. Check neighboring frames as well as the anchors.
- Preserve the broad front/hem and U cloth fold without a suddenly exposed separate pelvis band. The small near-shoulder hook remains a known appearance residual; determine whether it pops or stretches in motion before revising it.
- Feet remain partly occluded by the depressed floor. No step, large foot lift, or newly exposed complete shoe is observed. Judge contact relative to the floor and room; the late screen-space shift includes camera drift/push-in.
- Compare the window, panel edges and floor together. Do not interpret the roughly10px increase in foot-contact screen y over the interval as automatic foot sliding. The source is still the same wide view at8117; this gate does not establish a cut at8118.

## Newly inspected temporal details

Inspection was limited to source gaps useful for the pending motion gate: body/foot region8100–8117, face8105–8117, and full head8106–8108. No source or render implementation was changed.

| Evidence | Bounded expectation |
|---|---|
|Whole head8106,8107,8108|8106–8107 are nearly held, followed by a small downward strain/vibration movement at8108. The curl, rim and face move together; the room changes much less. A perfectly smooth monotonic head interpolation can miss this beat.|
|Mouth diagnostic for the same source frames|Source dark-mouth bounds at1920×1080:8106=[1103,468,1149,488],8107=[1103,467,1150,488],8108=[1104,473,1151,494]. The latter center shifts down3 design px versus8107. Thresholded bounds support the visual finding; they are not a head/rig solve or an exact tolerance.|
|Pale vertical pressure streaks|Streaks move downward from the front/leg region into the floor. They first enter the inspected lower-leg/foot crop at8103, build through8105–8106, and reach a prominent floor group at8107–8109. They then fade through8113–8114 and are absent by8115 in this region.|
|Onset caution|Faint streaks are already visible higher in the body region around8100. **8103 is the foot-region arrival, not the global effect onset.** The earlier timing note's absence at8100 applies to the foot vicinity, not the entire character.|
|Late eye relaxation|By8112 the lids are clearly flatter while teeth remain;8114–8115 show the drooping/half-lidded lead into the8116 mouth change. This inspection does not assign an exact first frame to the continuous eyelid relaxation.|

The low-contrast floor haze/depression persists. These crops do not establish a separate new dust burst with a measured particle lifetime. Do not treat the thin white pressure streaks as interchangeable with dust or with the earlier chalk cloud.

Private inspection sheets are under `private_reference/body_qa/`: `SOURCE_ONLY_FEET_F8100_F8117.png`, `SOURCE_ONLY_FACE_F8105_F8117.png`, `SOURCE_ONLY_TICK_ONSET_F8100_F8105.png`, and `SOURCE_ONLY_HEAD_HOLD_F8106_F8108.png`. They are source-analysis evidence, never render inputs.

## Exact event checks already established in rise_timing.md

- 8068–8069: eye change leads the mouth;8069 still open-mouth pant.
- 8070 (local12): first clenched teeth/angry brows and small red vein onset. By8072 the vein is formed, and the early cheeks/large sweat are gone.
- 8074 (local16): particle phase, without complete bone contours.8084 is still mainly separate particles;8085 (local27) begins recognizable bone pieces.
- 8087 (local29): partial accumulating bones. By8092 they are essentially connected.
- 8090 (local32): first x stroke; x completes by8092. The5 draws8093–8095, the0 completes by8097–8098. Arrow shafts precede arrowheads, which finish8097–8098.
- 8098–8117: completed porous chalk remains while the character settles beneath it. Check its relationship to camera/body movement instead of accepting a static overlay solely because the final shape is right.
- 8115 (local57) still has teeth.8116 (local58) is the first late pant, with flat brows and a tiny residual sweat drop; the red vein persists through8117.

## Required actual-render gate

Review all60 native frames and the synchronized2s source/native clip. Check the continuous body connection, near-arm bend, garment silhouette, planted contact, pressure-streak descent, small late head vibration, face-state order, particle-to-contour chalk formation and camera drift. Use exact-frame crops for discovered defects, without shifting time. This preflight is frame-sequence source analysis, **not normal-speed playback QA, audio QA, or final scene approval**.
