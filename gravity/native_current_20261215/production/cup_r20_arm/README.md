# CUP R20 native arm repair

This directory contains bounded structural experiments on the frozen R19
native checkpoint. It does not rebuild the scene or insert source images.
Source frame IDs are 7954–7994 at 30 fps. All actual canaries use Blender 4.3.2,
Cycles CPU, 16 samples, 1920×1080 and 2 threads.

## Current status

| Revision | Native state | Actual output and review |
| --- | --- | --- |
| Trial1 blended charts | Canary correction on old topology | F7962 rejected: torn elbow and winding changes |
| Trial2 single contour | F7962 only | Closed sleeve improvement, but left shoulder incorrectly joined to right wrist; unsuitable for41-frame propagation |
| V3 separate segments | 20 persistent meshes, 3218 vertices, 41 correctives | F7962/7969/7975 rendered; black forearm cap strokes inside elbow overlap are a visible failure |
| V4 union outline depth | Same 20 meshes and 41 poses; only 4 outline objects changed | F7962 rendered and improved; folded-pose checks and continuous41 render still pending |

The complete R19 clip remains the retained rendered motion checkpoint.
G1/G2/G3 remain false. Native 41 coverage is not an actual 41-frame render or a
source-match approval.

## Native provenance

| Asset | SHA256 |
| --- | --- |
| R19 head correction parent |`ec15ee97db863d81803292ea38d15d41fb8a6caac56bc42f3efe5efc9b4a851e`|
| V3 separate two-arm native41 |`0daee7987a8d8ca0508b94630cd526265fa157995273c29d4dc4bcad14d5907e`|
| V4 native union-outline41 |`8b82c816f1be77e52a48a1578b57ad48c95d557ba671dc9b9aa20bb47fbad33a`|

The native binaries are externally managed artifacts. Each saved build
receipt binds the exact parent asset, source closure and cloud execution.
The working-tree source base is recorded separately from the actual source
hashes; cloud renders have no fabricated GitHub run ID or commit status.

## Construction and scope

`sleeve_motion.py` defines two independent source-view S/E/W chains. S follows
the inherited native BODY track with authored key-pose residuals; E is an
authored silhouette control; W is the exact unchanged hand control. They
are not claimed to be recovered anatomical or native bone-joint centers.
`SOURCE_LANDMARKS_V3.json` records the inspected source-key observations and
uncertainty, with no source raster content.

`repair_sequence.py` opens R19 and creates tapered upper-arm and forearm
segments. Each segment has a simple closed contour and fixed triangulation.
The elbow caps overlap in native depth, which supports deep flexion without
a singular single-ribbon bend. Existing rig bones and inverse binding place
the curved surfaces; fill and fold materials are inherited. The original 44
unmodified art objects and protected head, hands, bowl, camera, FX and rig
are checked at every frame.

`repair_occlusion.py` opens the exact V3 asset. A point-in-polygon test against
the authored upper-arm fill identifies forearm outline parts inside the
joint overlap. Those line vertices move backward along their camera rays,
then inverse-bind to their original forearm owner. Fills, silhouettes, pose
controls, materials and 16 other new sleeve parts remain unchanged. The
outside-union rest coordinates remain exact. This is native geometry depth
occlusion, with no reference image, texture, alpha mask or mesh bank.

## Actual replay and controller integration

The V4 entry supports `--resume-native` with an existing build receipt. It
checks the saved native hash and the complete source closure before render.
It reuses an actual frame only when its native hash, source closure and PNG
hash all match. It never overwrites a conflicting output.

The per-frame outputs are `R20U_F######.png` and
`R20U_F######.receipt.json`. `controller_proposal_v4.json` describes the exact
range, profile and receipt fields. Main coverage, cache ingestion and video
assembly belong to the existing render controller; this directory does not
implement a competing cache or encoder.

The expected final diagnostic must contain all 41 exact source frame IDs,
encoded in ascending order at 30 fps. Actual F7962, F7969 and F7975 are pose
checks, not a substitute for that continuous diagnostic. The hand-entry,
far-hand drawing change and late facial expression remain inherited events
that must be inspected in the actual sequence.

## Known visual limits

The cap-only F7962 result joins the sleeve masses more clearly. Tone
boundaries, rectangular light regions, rigid shoulder/chest edges and
simplified folds still differ from the private source. Hands, grasp, bowl
volume/interior, glow and room discrepancies remain unchanged. At deep
flexion the union test can also hide a longer internal forearm edge, so the
two folded-pose canaries are required before the full diagnostic.

Keep private source images and synchronized comparison sheets outside the
public source package. Public evidence may include numeric controls,
receipts, hashes and generated native outputs.
