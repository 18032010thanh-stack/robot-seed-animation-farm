# CUP R14 — actual two-key diagnostic review

**The shared arm-support method produces a useful local ownership repair at F7962. It does not solve the visible head intrusion or the broader CUP design. Keep the method as evidence for a bounded repair; keep this revision NON_APPROVED.** F7969 changes much less at normal viewing scale. The frozen R18 full41 motion scene is not changed or merged by this review.

## Actual evidence and scope

The two actual GitHub PNGs are from run `49239952227`, commit `be34ed3a0707a22222eefd365baa12fa3bab7826`, native diagnostic source `f9d08d79af7d858906461547aa47fa8a35a189d9d0c494f5f28f359c6c83b58c`. Native artifact `16734692793` has SHA256 `6ba474d269522b022087aa7e5652bed455824ac93e36c29b558e364651cd125c`. Each PNG hash was checked against its native frame receipt.

Both images were directly compared with the exact source and the actual R12 images from run `49232599805`, commit `35df9100bd61793ad468e539ed245a6084db1cd8`, source `04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4`. The inspection used full frames, unscaled source/R12/R14 crops and enlarged nearest-neighbour native-only crops of the arm boundary and head stroke. Private source pixels and comparison boards are not included in git. No new render or scene build was performed.

## What the images establish

| Key and region | R12 to R14 actual change | Source comparison and decision |
|---|---|---|
| F7962, near forearm below the raised wrist | The interrupted diagonal boundary is replaced by a continuous curved inner forearm boundary reaching the wrist. The crossing arm no longer erases that upper portion of the near-arm contour. | The source gives the near forearm ownership here. This is a visible, source-consistent gain from shared support. The restored dark junction is still heavy and the complete sleeve/forearm silhouette is still different from the source. |
| F7962, lower head around x995/y805 | The upper part of the stray black arm stroke becomes shorter. A substantial black stroke remains plainly visible inside the head. | The exact source has uninterrupted head in this region. The original head-clearance failure is an actual picture defect, not merely hidden-proxy uncertainty. R14 does not solve it. |
| F7969, narrow near/far boundary below the frontal grip | A small part of the near-arm boundary gains coverage. The difference is evident in an enlarged direct comparison but small at native viewing scale. | The direction agrees with the source ownership observation. It does not repair the broad repeated hand shapes, closed wrists, compact pose or sleeve silhouette. No general hand-quality improvement is established. |

The source and both native revisions still differ substantially in arm staging, palm and finger design, wrist continuity, head/neck silhouette, the bowl's form and rim light, warm illumination, and room layout/materials. R14 changes depth ownership of existing arm artwork; it does not author those missing forms. There is no basis for calling either reviewed frame visually approved.

The two images show no broad new appearance regression outside this bounded arm/head treatment. This is a limited observation, not proof about all surfaces, all views or intermediate motion. In particular, the newly revealed wrist junction must still be judged as part of a future coherent arm/hand design.

## Exact native image difference

| Frame | Pixels with any RGBA channel change | Changed-pixel bounding box, exclusive upper coordinates |
|---|---:|---|
| 7962 | 7,459 | `(982,712)–(1471,1080)` |
| 7969 | 688 | `(861,835)–(1322,1057)` |

All native R12/R14 pixels outside the corresponding boxes are byte-identical. A box can contain unchanged pixels. These measurements establish the scope of the actual revision difference; they are not image-similarity or quality scores. The small far-right F7962 changes were also inspected separately and do not demonstrate a meaningful new form change.

## Construction and motion limits retained

The diagnostic native proof removed mutual arm proper crossings at all five sparse keys. At F7962, it retained six far-arm/head crossing pairs, versus seven in R12. The actual shortened-but-present head stroke agrees with the need to keep that failure open. Both actual frame receipts explicitly retain `head_clearance_gate_pass=false`, `physical_construction_gate_pass=false` and `original_strict_R14_gate_pass=false`.

The unchanged native proof protects head, bowl, physical hand geometry, bones, root, camera, materials and ray flags. Its projected-vertex bound and finite ownership probes explain the local change, but they do not establish hand/head/bowl contact or complete surface clearance. Five native sparse states and two actual still images do not validate the intervening 41-frame motion.

**Recommendation:** preserve the shared-support method and these actual gains for a later bounded integration. Do not promote the R14 candidate, change its failed gates, fold it silently into R18, or perform another depth sweep on the basis of these pictures. The visible head stroke requires a coherent head/forearm boundary correction; the larger hand design is being evaluated separately in the already frozen R17 diagnostic. Its actual images remain necessary.

**G1, G2 and G3 remain false.** No final picture, motion, audio or video pass is claimed.
