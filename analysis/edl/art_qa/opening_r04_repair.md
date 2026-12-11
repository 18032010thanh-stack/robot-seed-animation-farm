# Opening R04 — focused trajectory and background repair

## Handoff status

**Frozen for the GitHub R04 rerender. Full source-match approval is still withheld.**

The owned production files changed are `src/opening_plate.py` and `src/opening_pose.json`. Stage code was not modified. The earlier `native_motion_r02.md/json` remain a record of the pre-repair R02 clips: both opening and stage failed source-match QA.

This repair addresses the opening's early approach, incorrect background traversal, and missing late stadium reveal. It retains native editable geometry, procedural materials and native animation. No source image is loaded by the renderer.

## What changed and why

### 1. The plate stays near the source composition longer

The R02 controls drove the nominal hub from x387 at source30 down to x335.33 at55 in the640×360 art coordinate system. The raw source retains a substantially more rightward hub through55. That error produced an obvious early approach/left shift even though the last frame looked broadly similar.

The corrected nominal source55 hub is **(380.51,231.33)**. Source0–30 controls are retained. The later controls now follow separately observed49,54,55,56,58,60 and61 anchors. The55/56 vertical change is preserved instead of smoothing it into the early approach. Scale and translation develop into the large closeup over the final frames. Late60/61 scale/position were refined against the visible socket and shaft boundaries.

Source-only socket-edge registration supplied candidate measurements, followed by direct inspection of the exact source frames. Late low-confidence registration was not accepted automatically. `opening_r04_reference/socket_registration_candidates.json` preserves those analysis candidates; the production pose file contains only numeric geometry controls, never image data.

### 2. Shaft projection follows the revised source poses

Source-timed shaft shape anchors were added at49,54,55,56,58 and60, with30/61 adjusted from the observed visible boundaries. The reflected strip is constrained inside the changed shaft polygon so the trajectory correction does not leave a light patch outside the bar silhouette. This is a geometric containment correction; the exact reflected-light pattern still needs finishing.

### 3. The background has independent source-driven movement

The old background was one slowly translating/rotating group. Its dark oval lingered in the middle-left and broad blue sky survived almost unchanged through the late shot.

The repair separates the wall/ground projection from the travelling streaks and dark structure. Native wall and grass boundary shapes follow the observed changing wedge. The dark structure traverses up-left much faster, with an extended diagonal motion tail so it does not reduce to a tiny isolated oval at30. The red track clears the view. A native crowd/rail/concourse/flag continuation and changing pale sky create the late stadium reveal.

The source's brief clear stadium appearance at56 is represented by an explicit background blur change. The late concourse height is separately keyed so it does not cover the observed green boundary at56–61. This is still a source-specific2.5D reconstruction rather than a solved physical camera/environment.

The existing plate/wear/trail random sequence was isolated and preserved. Adding background detail therefore does not regenerate unrelated surface marks.

## Rendered verification

The requested **0,30,55 and61 checks were rendered at1920×1080**. They are in `renders/opening_r04_local/` as `F000000.png`, `F000030.png`, `F000055.png` and `F000061.png`. The editable animated scene is `opening_r04.blend`; source frame maps to Blender frame+1, with native frame range1–62.

Exact-source comparisons are saved as:

- `analysis/edl/art_qa/opening_r04_check00.jpg`
- `analysis/edl/art_qa/opening_r04_check30.jpg`
- `analysis/edl/art_qa/opening_r04_check55.jpg`
- `analysis/edl/art_qa/opening_r04_check61.jpg`

The saved scene has **no external image files and no image-texture nodes**, recorded in `renders/opening_r04_local/native_check_audit.json`. The source halves of comparison images are analysis evidence only.

### Frame55 position evidence

At640×360, a limited colour-region check finds the visible source socket region centred at **(377.32,229.24)** and the actual rendered region at **(378.07,227.03)**. Their centres differ by about2.4pixels, compared with the large R02 leftward error. The source and native bounding regions are not identical: source `[344,201,402,260]`, native `[351,200,399,258]`.

Different ink, illumination, antialiasing and shaft occlusion affect these masks. This is evidence that the selected socket position is much closer; it is **not** a full-image similarity score or approval of its projected shape/material.

### Background boundary evidence

The first strongly green pixel in a clear left column, x5 at640×360, gives the following rough source/native checks:

| Source frame | Source y | Native y |
|---:|---:|---:|
|0|262|262|
|30|229|230|
|55|197|198|
|61|177|178|

Additional columns20/40/60/80 are recorded in `opening_r04_repair.json`; differences reach several pixels because grass streaks, blur and foreground overlays make this an approximate boundary observation. It is not a global quality metric. The review caught a late concourse overlay hiding this boundary at61; its height was corrected and61 rendered again.

## Remaining gaps

- The plate face still has overly regular concentric bands and a different distribution of broad painted wear and pitting.
- Stack-rim highlights remain too bright and continuous late in the shot. Lighting and material phase have not been fully matched.
- Speed strokes are too uniformly looping, and their front/back layering differs from the source. Long late strokes crossing the shaft and plate still need a dedicated foreground pass.
- Fine particles do not yet have the source's independent travel and birth/lifetime timing.
- The new stadium continuation has approximate crowd and rail detail. Its motion, silhouette, colour patches and blur phase need continuous comparison, especially49–58. A correct green boundary does not establish that the whole background matches.
- Socket shape, shaft highlight and exact surface-spin phase remain imperfect even where the selected trajectory is closer.

## Required next check

Render the complete native source0–61 interval on GitHub R04 and compare the actual clip to the original source. Give special attention to the extended hold,55/56 vertical change, rapid58–61 approach, stadium reveal and56 blur change. The selected stills cannot establish smoothness, absence of temporal artifacts, or correct timing between all observations.

**The focused corrections are ready for that rerender. The opening shot and the full film are not yet visually approved.** Freeze hashes and the numeric checks are in `opening_r04_repair.json`.
