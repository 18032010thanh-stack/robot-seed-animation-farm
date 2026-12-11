# R04 wide shot — independent visual QA

**Decision: retain as an unapproved native-motion pilot. The inspected animation does not pass a source-matching art or motion gate.** The strongest blockers are the bar/plate projection and alignment during the turn, followed by the late pose timing, hand construction, and cloth paths. These are visible in the rendered output and are independent of the reported successful native replay checks.

## Scope and evidence

- Native preview: `/tmp/pip_weights_independent/github_r04/wide/preview.mp4` — 1920 × 1080, 30 fps, 68 frames, 2.266667 seconds. Video Tool reference: `sediment://file_00000000c56c8206b5bfec497655c17b`.
- Authorized raw source: `/workspace/scratch/2d1fcf148e37/independent_weights/input/reference.mp4`. Video Tool reference: `sediment://file_0000000032fc8206a4feff07fe2a6916`.
- Exact comparison range: source **[92, 160)**. Preview frame `p` corresponds to source frame `92 + p`; source seconds are `frame / 30` and preview seconds are `(frame − 92) / 30`.
- Review method: direct, aligned, bounded, **frames-only** Video Tool inspection. Overview frames used 480-pixel image height; consecutive exposure windows used 360; plate/hand detail used 720. No audio analysis, source-code inspection, external-AI artifacts, or code edits.
- Paired source/native exposures actually inspected: **92, 104, 106–113, 116, 122, 128, 130–134, 140, 146, 152–159** — 28 of 68 native exposures. Additional raw-source exposures 93, 135, 136, and 138 were inspected for source pose/visibility detail. This is a bounded visual review, not a claim that all 68 frames were visually approved.
- Parent-reported native replay at 92/122/159 and lossless coverage of all 68 frames passed. Those technical checks were not repeated here and do not establish visual fidelity.

The overall shot is recognizable: the low-angle stadium, blue-clad lifter, barbell, cropped foreground figure, and airborne yellow/blue cloth are present. Early body/foot placement and the broad background framing are close enough to support repairs to this pilot. The observations below concern the remaining visible discrepancies.

## Priority findings

### W01 — P0: shaft, hubs, and plate projection do not form a coherent barbell during the turn

**Evidence:** aligned source/native 128, 130–134, 140, and 146; especially the 720-high detail at 146 (source 4.866667 s, preview 1.800000 s).

At 134 the source near plate is still almost face-on. Only a thin far-plate rim has emerged on its right. In the native preview the near stack is already substantially edge-on, the far plate is fully separated, and that far plate is a tall, narrow oval above the shaft. At 140 and 146 the native shaft crosses the far plate's lower portion rather than its center. Its connection to the near stack also fails to read as one continuous hub-to-hub axis. The source at 140 has a nearly circular far face centered on the shaft and a broad near face. At 146 the source near front face still has much more width than the native front face.

This is the first repair priority because the central action depends on a rigid, connected object. Re-establish the source's visible near hub, far hub, face orientation, and exposure/occlusion timing together. A smooth trajectory alone will not correct the wrong projection. Hidden hubs must remain treated as hidden evidence; do not force the numeric table below into a claim about unobserved geometry.

**Acceptance:** inspect every exposure through the occlusion and re-emergence, with a shaft passing through the visible plate hubs, the source-like near-face aspect, and correct foreground masking. Recheck 133–140 and 146 at detail resolution.

### W02 — P1: the late body and bar turn is mistimed and under-articulated

**Evidence:** all paired exposures 130–133 and 152–159, plus 134/140/146.

The preview starts separating and narrowing the plates earlier than the source. The opposite problem appears at the end: over 152–159 the source continues a substantial upward turn of the shaft, changes the near stack's projected face, and shifts the athlete's head and shoulders left. The preview changes only slightly from its pose at 152. By 159 its head sits visibly to the right of the source head, its front shoulder/arm silhouette is displaced, and its shaft remains too shallow.

The source also exposes body/bar drawings in pairs in the checked 130–133 and 152–159 windows; the preview changes continuously through the early window and nearly holds through the last one. The source cloth can change during a held body drawing, so body exposure and cloth motion should not be conflated.

**Acceptance:** match the source's body/bar poses at 130/132/134 and 152/154/156/158, then verify the intervening exposures. Preserve the changing front shoulder, head position, stack orientation, wrist position, and final shaft slope as one coordinated turn.

### W03 — P1: near/far grip silhouettes and arm occlusion are materially different

**Evidence:** 92, 122, 128, 134, 140, 146, and 159; highest-confidence detail at 146.

The native hands read as repeated narrow white finger loops. They lack the source's closed palm/knuckle masses, different wrist orientations, and changing thumb silhouettes. The native far hand is exposed as a separate finger cluster through poses where the source far grip is substantially hidden. At 134 only one source grip can be confidently observed around the near hub; a second independently visible source hand should not be invented from that frame.

At 140–146 the native foreground forearm continues across the upper face of the near stack. The source stack covers much more of that arm; the grips sit at its right/shaft side. The native far grip also sits too high with the displaced shaft. The glove outlines intersect the rendered shaft, so this review does **not** claim a proven frame-by-frame hand/shaft air gap. The visible failure is the wrong palm volume, pose, orientation, and occlusion relationship, which prevents contact fidelity from being approved.

**Acceptance:** author distinct near/far palm, fingers, thumb and cuff silhouettes for the changing views. Recheck the visible grip centers in the table and the occluded grip at 134. Use the source's overlap order rather than drawing every finger in front in every pose.

### W04 — P1: shoe pivot and support shape do not follow the source turn

**Evidence:** 122, 128, 130–134, 140, 146, and 152–159.

The screen-left source shoe changes from a side view to a strongly foreshortened view during 128–134 and then resolves into the front-facing stance by 140. The native screen-left shoe remains a broad, sideways slipper-like silhouette. At the end, the opposite lifted/angled shoe has a simplified rounded outline and lacks the source's toe, sole and heel planes. The source calves/knees also change their front/side contours during the pivot; the native limbs retain more of the earlier shape.

The broad screen-space foot trajectories are closer than the upper-body/plate motion, so this review does **not** classify the whole shot as gross foot sliding or detachment. The concrete defect is the missing perspective change and ankle/sole articulation, which weakens the support and turn.

**Acceptance:** compare the foot silhouettes and ankle angles at 122, 128, 134, 140, 146 and 158, including which sole edge contacts the turf and which foot is angled/lifted. Keep this separate from any background/camera vertical motion.

### W05 — P1: cloth identity, entry path, and deformation differ

**Evidence:** consecutive 106–113; 116/122/128/134/140/146; consecutive 152–159.

The raw source already contains a small **blue** strip at 106. The native preview has no visible strip at 106–107; a small **yellow** piece enters at the right edge at 108 and travels left through 113. This is a color/identity and trajectory mismatch, not merely a one-frame timing offset. By 122 the broad two-color grouping is recognizable, but the source strips hang, curl, bend, and change orientation much more strongly. The native large yellow/blue pieces remain broad, comparatively rigid flat polygons. At 134–146 the ordering, silhouettes, and trajectories of the secondary pieces also diverge. At 152–159 the source continues pronounced cloth deformation while the native cloth changes much less.

This review does not establish the very first raw-source appearance before 106; it establishes the mismatch at the explicitly inspected exposures.

**Acceptance:** track each source strip by color and path, beginning with the blue strip already visible at 106. Match its emergence from behind the foreground figure only where the source shows that relationship. Add contour changes at the tail and fold/stripe orientation, rather than only translating or scaling the same silhouette.

### W06 — P1: foreground figure proportions and motion are too static and simplified

**Evidence:** 92/122/140/146/159 and the consecutive late window.

The foreground glove, hanging burgundy panels, blue lower garment, white shin and dark ankle block are recognizable, but their proportions and surface shapes diverge. The native left hanging panel is narrower; the glove has a different palm/thumb/finger silhouette and simplified purple shading; the blue garment edge and hem differ; the ankle block lacks the source's bevel, bright edge accents and detailed planes.

The source glove/panel/hem boundaries shift over the shot with the framing/figure, while the native foreground silhouette is effectively fixed in the checked samples. This affects the important occlusion of the shaft, far plate, and cloth near the right edge. The review does not attribute those source changes to a particular rig or camera mechanism; only the visible result is judged.

**Acceptance:** re-match the foreground contour at 92, 122, 146 and 159, including the moving occlusion boundary at the shaft's exit. Validate both the top glove and bottom ankle/shin, not only the robe edge.

### W07 — P1: the athlete's anatomy and cel drawing remain a loose approximation

**Evidence:** early 92/104/122 and front-turn 140/146/159.

The native athlete has long, narrow arm shapes and a flatter chest/shoulder treatment. The source has fuller shoulder/upper-arm masses, different underarm and chest planes, and stronger changing overlap through the turn. The source thigh/knee/calf contours, shorts openings and folds are also more specific. The belt buckle is visible in later source poses but absent from the native belt. Face shape, brow/eyes, teeth, beard contour, skin shadow shapes and sweat/highlight distribution remain visibly different. These drawing differences persist even where screen-space body placement is roughly aligned.

**Acceptance:** prioritize shoulder/arm/torso silhouette and clothing opening geometry before small face and surface marks. Recheck both the initial side view and late front view; a single matched still cannot establish consistency through the turn.

### W08 — P2: field and stadium finish reduce depth and source likeness

**Evidence:** 92/122/146/159.

The preview captures the wall, stands, posts, sky and track at broad compositional level. Its grass is a dense field of thin, crisp repeated blades; the source has stronger foreground blade scale, broader depth variation, irregular tufts and more visible shading/occlusion around feet and the foreground ankle. The wall, stand crowd, structural details and sky are flatter and more schematic. The source's foreground light/shadow and atmospheric gradients give stronger depth than the native image.

**Acceptance:** repair this after the action/contact priorities. Match the turf scale and occlusion at both feet and the foreground ankle first, then refine the wall/stands/sky values and structural perspective. Do not use additional detail to conceal incorrect silhouettes or contact.

## Approximate source measurements for the bar repair

Coordinates below are **image pixels in the original 1920 × 1080 frame**, origin at top-left. They were manually read from directly viewed 1280 × 720 Video Tool frames and scaled ×1.5. Treat centers as approximately **±15 px**, face aspect estimates as approximately **±0.05**. These are drafting landmarks, not a calibrated reconstruction. “Face aspect” is the visible front plate face width/height, excluding the stack depth where separable.

| Source frame | Visible near hub | Near face W/H | Visible far hub | Far face W/H | Visible near grip center | Visible far grip center | Visible shaft evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 134 | ≈(1103, 311) | ≈0.98–1.00 | **Occluded**; only right rim arc visible | Not measurable as a full face | One visible grip ≈(1127, 294) | **Occluded / not independently observable** | Short visible spindle at near hub; full axis is not observable |
| 140 | ≈(1085, 306) | ≈0.95 | ≈(1323, 284) | ≈1.00 | ≈(1161, 293) | ≈(1206, 293) | Hub-to-hub axis ≈(1085, 306) → (1323, 284) |
| 146 | ≈(1032, 315) | ≈0.85 | **Occluded by foreground figure** | Clipped; do not treat visible arc width as full face aspect | ≈(1178, 290) | ≈(1275, 285) | Shaft visible to ≈(1540, 254), where the foreground masks it; this endpoint is **not a measured far-hub center** |

### Far-plate visibility boundary

The far plate is already visible at the beginning, source 92. The useful boundary during the later outward turn is its **re-emergence to the right of the near stack**:

- Source 132 and 133: no distinct right-side far-plate rim observed; the near face covers that region.
- Source **134 and 135**: a thin right-side far rim is visible; the far hub remains hidden.
- Source **136**: a partially exposed disk is visible at the right, still overlapping the near stack.
- Source **138**: a nearly complete disk is visible with the hub/shaft relationship readable.
- Source **140**: the complete far face is clearly visible and centered on the shaft.
- Source **146**: the foreground figure clips the far plate and hides the hub region.

This boundary is established from directly viewed raw exposures, including detail checks at 132–136/138/140/146. It must not be replaced with the preview's earlier, fully separated oval.

## Recommended repair sequence and review gate

1. Correct W01 shaft/hub alignment, plate face projection, and far-plate visibility timing. Check the full turn, especially 133–146.
2. Rebuild the coordinated body/bar/grip poses and late exposure timing in W02/W03. Check every exposure 152–159, not just the endpoints.
3. Repair the foot pivot and foreground occlusion contours, then the individual cloth paths and deformation.
4. Refine anatomy, clothing, face/surface drawing and background depth after the central action matches.

A subsequent successful native replay is still required after edits, but visual approval additionally needs an aligned review of the corrected range. This report approves no unseen exposure, no full-film result, and no hand/bar contact inferred only from a passing technical test.

Authorship: independent cuff-art agent, reviewing only the expressly authorized current-team R04 rendered wide preview against the raw reference. No wide source code or external experiment artifacts were consulted, and no scene/code files were changed.
