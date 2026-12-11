# Hero approach R06 — focused timing repair and freeze

**Status: frozen for R06 remote motion QA. Final source-match approval: not granted.**

The repaired module is `src/hero_closeup/build_closeups.py`, covering the32-frame approach **[160,192)**. The existing shotB283–307 branches and drawing helpers remain structurally unchanged. Opening and stage modules were not edited.

## What changed

All32 source face-fill centers and heights were measured directly from original raw frames. The new numeric camera keys retain the slow opening approach, small vertical bob, rapid growth around176–182, and near-settled final close framing. The environment retains its existing screen-layout anchor sequence.

Hero shading now transitions at177–180. The yellow rim remains through177, retains an explicit warm color at178, fades at179 and disappears at180. The original background cast-shadow opacity curve was restored after an intermediate check exposed an unmatched retained oval; it is not part of the final lighting change.

Three native white advance streaks first appear182. The solid bar is explicitly hidden through188 and first appears189. Its tip follows approximatelyx285,480,610 at189,190,191 on a960-pixel-wide review, aty322. The bar projects from the left edge instead of exposing a narrow translated wedge early. Streaks have their own independent root. Existing native compositor blur remains in place.

## Actual render and replay evidence

Nine full-HD checks were rendered:164,170,176,178,180,188,189,190,191. Local validation used1920×1080,30fps,8Cycles samples and one CPU thread; the production24-sample default is unchanged. The saved native scene is `renders/hero_r06_local/hero_r06.blend`.

Saved-scene replays at191,164,188 and178 were evaluated out of order and are **RGB exact**, with zero differing channel values. A fresh build from the final production module at188 is also RGB exact against the saved native scene. No external image/movie assets or image-texture nodes are present.

The saved visibility FCurves explicitly read hidden at188 and visible at189 for the solid bar; the white streak changes from hidden181 to visible182. Raw property reads while the Foreground view layer is excluded can be stale, so the native audit records the FCurve evaluation and retains that raw probe separately. The actual188/189 images corroborate the intended boundary.

## Bounded trajectory measurements

These are face-fill ellipse diagnostics on960×540 analysis images, not an overall similarity score. The native drawing remains non-elliptical and somewhat wider than the source.

| Source frame | R04 center error px | Repaired center error px | R04 vertical-radius error px | Repaired vertical-radius error px |
|---|---:|---:|---:|---:|
|164|0.737|0.159|+9.711|+0.100|
|170|7.575|0.119|+27.617|+0.166|
|176|16.243|0.187|+14.198|-0.143|
|178|11.018|0.224|+6.430|-0.150|
|180|1.324|0.029|-0.930|-0.024|
|188|1.129|0.215|-6.702|-0.011|
|189|0.840|0.256|-5.296|+0.053|
|190|3.123|0.249|-3.489|+0.023|
|191|6.221|0.230|-1.308|+0.056|

Across those checks, the largest center error is0.256 review pixels and largest absolute vertical-radius error is0.166. Horizontal-radius error still grows to about4.5 pixels because the existing head drawing is wider/flatter. The targeted178 warm-rim sample isRGB216/198/173 in the source and217/198/173 in the native render; this is one local patch, not a whole-character color match.

## Remaining visual work

- **P1:** Head/body contours, neck/shoulders, tank, hands and cuffs still differ. Matching head trajectory does not correct those drawing differences.
- **P1:** The field, school, mountains, trees and crowd remain simplified, with different texture, shadow/light variation, perspective and depth softness.
- **P1:** The bar edge remains sharper, its highlight wider and its tip more bevelled than the blurred source shape.
- **P2:** Advance-streak brightness along its length is simplified. The late native face palette remains somewhat lighter than the source.

The full32-frame R06 GitHub preview still requires motion review against the raw source, particularly177–180 lighting,181→182 streak appearance,188→189 bar entry, and the191→192 impact join. No full-film, shotB motion, or audio approval is implied by this focused repair.

## Frozen deliverable

SHA256: `ccd9d8af4772ec327bff093be1ee12e2007cf9fb98c0eb23ea525b7c3e33c02b`

Supporting evidence: `hero_r06_repair.json`, `hero_r06_pixel_check.json`, `hero_r06_code_scope_audit.json`, `renders/hero_r06_local/native_audit.json`, and the analysis-only `hero_r06_bar_comparison.jpg`. Source images were used only for analysis and are not production assets.
