# Downward shot: validated floor observations and plane consistency

**Source evidence recovered; camera and native appearance remain unapproved.**
This package adds independently checked observations for F8290–8315, with
earlier visible tray evidence. It performs no new camera-parameter fit and
changes no frozen camera, room, actor, bone length or render source.

## Exact source recovery

The canonical video SHA-256 is
`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.
Fifty consecutive1920×1080 source PNGs were decoded for F8266–8315.
Decoded8266,8290 and8315 are pixel-exact against the separately restored
original frames, maximum RGB delta0. `source_extraction_receipt.json` records
all50 PNG hashes. Reference images and annotated boards remain private and
are never native render inputs or repository media.

## Recovered features and uncertainty

Eighteen initial seeds were declared at F8302, before the late floor waves
and dots complicate tracking. The offline tracker uses full-resolution
41×41 normalized correlation patches, subpixel peak estimates, an independent
reverse-step check, measured peak-aperture ambiguity and fixed stop thresholds.
It retains every failed/ambiguous step and its reason. No coordinates are
silently filled after occlusion or a lost track.

The final source-observation set contains **11 ground-feature tracks** plus
**1 raised-tray reference**. The ground marks are actual crack kinks, a broad
crack branch and thin-outline vertices/local marks. Their shapes are not
assumed rectangular or orthogonal. Each record retains a measured engineering
uncertainty from manual placement, reverse disagreement, peak aperture and a
1px compression/interpolation floor. These are not statistical confidence
intervals or visual-quality scores.

| Frame | Valid ground features | Horizontal span | Vertical span | Point uncertainty range |
|---|---:|---:|---:|---:|
|8290|7|1250.8px|213.3px|2.48–3.34px|
|8292|8|1273.3px|358.2px|2.48–4.24px|
|8296|9|1323.5px|442.1px|2.45–5.80px|
|8299|11|1348.8px|410.0px|2.45–6.48px|
|8302|11|1360.0px|398.0px|2.00–4.00px|
|8315|8|1360.6px|304.0px|2.45–4.50px|

At8266 and8280 these same wide ground features are outside the crop. Their
coordinates are not invented. The validated right tray corner is visible and
tracked at both early keys, but one raised-object point cannot identify a
floor plane or a metric camera.

## Identity failures that were caught

High NCC or reversible local motion alone did not establish feature identity:

- The original thin left-outline track drifted approximately50px along an
  adjacent long edge by8290. Its complete raw sequence is excluded from
  ground inference. A separate21×21 sequence was independently seeded on the
  visible8290 vertex at(417,899). Its8302 endpoint agrees with an independently
  read vertex within2.001px. It stops at8312;8315 is a separate manual
  observation with4.5px uncertainty, not a fabricated continuous track.
- The left tray patch follows bright wall wear above the tray in the early
  frames. It is rejected as tray/floor geometry. This is a correspondence
  failure, not evidence that the tray moves nonphysically.
- The pale floor mark has excessive aperture ambiguity and later effect
  interference, so it supplies no long-baseline metric constraint.
- Depression hatches are repetitive, and the soft rim is not a unique material
  point. Their separate diagnostic tracks remain available, but they are
  excluded from the validated rigid-ground set. Late wave/dot interference
  and the possible real depression relief are explicitly unresolved.

Direct-reference patch checks are also retained. Long-baseline unwarped
patches can select another edge when perspective changes; that failure is
not automatically interpreted as feature movement. For the five stable
rear/middle crack tracks, direct8302→8315 checks agree with sequential tracks
within0.36–2.67px. Manual key boards confirm their identities. The same-floor
conclusion does not rely on the rejected left-outline or left-tray tracks.

## Does a shared floor explain the observations?

The necessary projective-plane consequence is tested without recovering a
camera. Three predefined subsets produce normalized weighted-DLT image
homographies: rear cracks only, mixed ground with the independently anchored
left vertex, and a later deep-ground subset. No RANSAC or residual-based
feature deletion is used. Excluded features are numeric cross-checks on
historically seen source frames. These per-frame diagnostic matrices are
**not runtime animation or background warps**.

The mixed-ground subset predicts the other visible ground features as follows:

| Frame | Independent ground check |
|---|---|
|8290|Excluded crack elbow5.12px; right outline5.59px. Both approximately within combined point uncertainty.|
|8292|Near crack branch14.64px; projection sensitivity under declared input bounds is about11.89px, in addition to point uncertainty. Other ground checks are1.88–3.24px.|
|8296|Independent cracks0.59–8.59px and right outline3.31px; maximum combined-uncertainty ratio1.21.|
|8299–8310|Later deep-ground subset gives independent ground maxima about3.7–7.2px, within combined measured uncertainty.|
|8315|Mixed-ground independent points1.72–6.59px; the near-outline extrapolation has a20.36px perturbation envelope.|

This supports a **common projective floor** for the validated static marks.
It is not exact metric recovery or proof of physical rigidity in an absolute
world frame. A shared floor is not falsified by this bounded evidence, and
independent moving floor layers are not justified.

The rear-cracks-only subset is too shallow in image depth. Small declared
point perturbations can move near-floor predictions by40–57px. Its apparent
23px late outline mismatch is therefore not trustworthy evidence of a second
background layer. The wider independent vertex and near-floor points resolve
much of that extrapolation instability.

Some depression-hatch residuals are17–32px early. These are kept as evidence
of an unresolved sub-surface/identity problem, not proof of nonmetric source:
repeating hatch phase, curved relief, changing foot/contact shading and
occlusion remain possible. The raised tray also is not forced onto the floor.
No camera family is accepted on the basis of these diagnostic homographies.

## What this adds against the rejected camera

The existing frozen translation/orientation camera was evaluated, without
refitting, by embedding the new ground reference points on its existing Z=0
plane at8302. Its predictions give:

| Frame | Number of ground observations | RMS distance | Maximum |
|---|---:|---:|---:|
|8290|7|24.21px|44.37px|
|8296|9|25.04px|39.96px|
|8315|8|3.53px|5.59px|

Thus the rejected camera misses independently validated **near-floor
parallax during the move**, even where its settled endpoint is close. A new
actor depth fit under that projection would still compensate camera error.
The data now constrain this failure beyond the old small, distant tray.
No new camera parameters or actor path were fitted here.

## Bounded native construction supported by this evidence

Use one static native ground surface for the validated cracks and thin
outline. Preserve a fixed native depression relief/contact surface and its
separate animated waves/dust. Retain authored Hybrid/NPR room dimensions and
painted geometry where absolute metric depth is unidentifiable; do not label
that choice recovery of the original camera.

A subsequent single camera construction can use these spread floor
correspondences together with preserved wall tracks, source head/body scale
and fixed-length actor/plant constraints. It must be judged by native actual
images and continuity. No per-frame mark motion, reference-image texture or
photographic background warp is needed or justified. Neither another scalar
retime of the rejected spatial path nor arbitrary shin/stance changes resolves
the observed parallax failure.

`native_construction_recommendation.json` records this architecture only.
It is not an implemented or approved camera, and build_ready remains false.
The existing failed analytic gates remain intact.

## Files and reproduction

`validated_ground_tracks.json` is the useful numerical handoff. Raw
observations, identity validation, plane-consistency results and all failure
limits are separately preserved. The three Python scripts read a supplied
private source directory and write numeric diagnostics only. They import no
Blender renderer or image-generation tool. The plane checker evaluates an
already frozen camera analytically; it never changes that camera.

G1=false, G2=false, G3=false. No approved video frames, Blender build,
local render or new production runtime are claimed by this observation work.
