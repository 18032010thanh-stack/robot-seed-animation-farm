# CUP R11 actual F7975 review — G1 fails

This review uses the actual GitHub PNG, the exact original source frame,
and the earlier frozen F7975 decoded proof. No image was rendered locally.
No reference pixels are included in this repository report.

## Evidence identity

| Item | Identity |
|---|---|
| GitHub run / artifact | `49229227503` / `16724682208` |
| Commit | `cddfb224bb267519d2b0996040e02d45a57f024f` |
| Native source | `5bda8a4e99e7adee3c7fafc7ca0dc72e90ec125dc5b9809e0f10da0057e9e126` |
| Native ZIP SHA256 | `d215d15e96f9e1c390bd4958c63ddb3e7ed2c0a1a62672d1f6ac944e74f9d030` |
| Native PNG SHA256 | `d37fdc495c466bc7d5aae03c55418ab339e9cd4859b0a451bcca5160d7037a66` |
| Native `.blend` SHA256 | `a4dca7769f80e00d7af531167fb67bc2e4ad244237c57e85770abe03cb5912ac` |
| Exact reference-frame SHA256 | `affb76ad6b9a8a05002b3e0c741abab4eec095267591a7becb3093c5eb33586d` |
| Comparison | Zero-based F7975, 265.833333… s, no temporal offset or rescale |
| Actual native timing | Build 79.42 s; render 19.74 s; Blender 4.3.2, Cycles CPU, 16 samples |

The archive publication step's 403 is a separate delivery issue. The
downloaded render artifact and native receipt were verified; the observed
image is usable evidence, but it is not an accepted picture.

## What improved and what remains wrong

| Area | Actual observation | Classification |
|---|---|---|
| Head shading | The large staircase/facet bands in the prior proof are gone. The boundary is now continuous. Its diagonal position and shape still differ from the source's curved upper band. | Clear improvement; inherited light-field mismatch remains. |
| Fingers | The long separated comb-like prongs have become packed finger masses in approximately the intended region. | Clear improvement in grouping. |
| Hand drawing | Both hands now read as nearly duplicated rounded rectangular mittens. Their closed lower outlines sever the wrist-to-forearm flow. Source finger heights, hand overlap and wrist taper are more asymmetric and continuous. | New artwork limitation/regression; the old geometry-valid pose did not certify this drawing. |
| Neck/collar | A black horizontal shirt-top closure is visible through the neck fill. It is absent from the source. The general shoulder mass is broader and closer to the intended action than the detached old sleeve caps. | New layer-order defect, despite a useful silhouette improvement. |
| Arm contours | The far forearm has broken or doubled diagonal borders; the near shoulder shows similar visible line breakup. These are not the source's few intentional folds. | New surface/contour integration defect. Neck and far-arm depth reversals were independently confirmed below. |
| Bowl | The retained bowl still exposes a broad brown planar-looking face beside/between the hands. Its curved rim and warm integration remain weaker than the source. | Predominantly retained prop/light mismatch; changed hand occlusion also affects its appearance. |
| Face | Eyelid/bar angle and small eye glints do not match the source exactly. | Retained face-system mismatch. |
| Palette and light | The left face and neck are too light/warm at sampled locations; the source has more cool form shading. Native artwork uses static emission gradients, so it does not automatically inherit all of the skin/bowl light field. | Retained head-field issue plus a new artwork/material integration limit. |
| Environment | Gray wall palette, panel proportions, major seams, hatch perspective/scale and right-wall detail differ substantially. | Retained room/camera-family mismatch; not caused by this art pass. |

The source chest mark also needs deliberate typography rather than three
similar zero-shaped loops. It is a lower-priority authoring correction.

Single-pixel statistics are not a visual score. As a reproducible palette
check, 5×5 median RGB around native/source pixel `(740,400)` is respectively
`(138,121,132)` / `(105,101,120)`; at the neck `(840,750)` it is
`(154,148,162)` / `(129,118,130)`. These samples support the observed excess
brightness/warmth at those locations; they do not describe every surface.

## Confirmed common cause to fix first

**The native artwork's curved support is approximated differently by coarse
filled triangles and denser stroked triangles. Its tiny painter offsets do
not preserve intended layer order.** This is an actual depth-order failure,
not simply an inference from a jagged raster edge.

`inspect_art_layers.py` opened the verified GitHub `.blend` with scripts
disabled, set every scene to F7975, and queried evaluated native triangles
at 47 points around the neck, far forearm and near shoulder. It made no
build or render call. `native_layer_diagnostic.json` records 15 queried
points with same-domain painter-order inversions, up to **24.20 mm**.

At pixel `(760,730)`, shirt stroke order 2 lies **10.605 mm in front of** neck
fill order 3, even though the later neck fill should cover it. At `(820,920)`,
far-arm stroke order 21 also precedes later fill order 22. The old artwork
uses only **0.018 mm per painter step**. Its nonlinear depth field and coarse
triangle interpolation therefore overwhelm the intended ordering.

The inspection proves the geometry-order problem for the sampled neck and
forearm points. The similar near-shoulder image symptom is not independently
proven by this particular point set. The test is neither a raster-coverage
metric nor a hand-contact gate.

## Bounded next revision

Fix the shared native support approximation and semantic layer order in a
separate candidate. Preserve the frozen rig, head, bowl, camera, materials,
art paths and source pose. Refine long art triangles before lifting onto the
same curved support, and use centered ordering offsets within each semantic
domain. Their absolute displacement must stay bounded to a few millimetres;
do not move all artwork globally forward to hide other geometry.

Use the actual 47 ray locations as a regression set. Save/reopen and compare
the risk-key states; render F7975 first, then the other construction keys.
This change can remove false joins and line breakup without a new contact
solver. It will **not** by itself fix the duplicate mitten silhouettes,
head-band design, palette, bowl or environment. Those remain explicitly
unresolved after this bounded repair.

Only F7975 has been visually reviewed here. F7962/F7969 native construction
failures are already recorded in the frozen sequence receipt. No continuous
motion, full-shot contact, G1, G2, G3 or FINAL approval is granted.
