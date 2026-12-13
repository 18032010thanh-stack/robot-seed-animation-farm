# R04 — connected surfaces, calibrated corner, and cup illumination

## Evidence that required a representation change

R03 produced six genuine GitHub-rendered keys, at source frames 7954, 7969, 7994, 8058, 8098 and 8117. All six fail source-likeness review. The restored rise floor markings and corrected head placement are useful retained improvements; they do not certify the character or scene. The close cup view exposed disconnected sleeve, forearm and finger surfaces, an armor-like neckline, an uncovered black room region, incompatible hatch perspective, and lighting that did not change with the withdrawing bowl. See `qa/volume_r03_actual_review.json` and run 49069546521.

These are grouped representation failures. R04 replaces the relevant surface and staging assumptions instead of adding more independent screen-space outlines. Original V1 modules and all earlier evidence are preserved. No V2 source or method is used.

## Changes and verification contracts

| System | R04 change | Scope and remaining test |
|---|---|---|
| Arms and hands | Build one connected rest-pose skin per arm and hand, transfer anatomical weights, retain explicit finger bones and add forearm roll helpers. Remeshing occurs only at build time. | Same actor in rise and cup. Topology and pose evaluation are checked; elbow folds, digit separation, and real grip must pass actual images and motion. |
| Shirt | One connected torso/shoulder/sleeve surface with neck, hem and cuff openings. | Replaces disconnected armor-like pieces. Axilla and sleeve deformation remain open, as do source silhouette and folds. |
| Cup camera and hatch | Fit a fixed rectangular hatch and perspective camera together. Use full camera right/up/forward basis, with shared actor and bowl coordinates. | Selected lens/depth gauge is an inferred candidate, not recovered original intrinsics. Mathematical landmark agreement does not prove visual likeness. |
| Room coverage | Add fixed thick hatch wall, perpendicular return wall and floor around the complete 41-frame camera scope. Carve the true hatch aperture. | Coverage rays pass; architecture placement, color and pattern remain subject to actual source comparison. Rise retains its previous environment path. |
| Face | Keep the 3D spherical head and immutable glyph construction. Cup uses bounded surface controls for independent eye, brow and mouth placement during the turn. | Cup-only adjustment; rise geometry remains unchanged. Far brow and foreshortening remain uncertain. |
| Cup illumination | Broad upper directional field plus a true bowl-position field; transfer their strengths with bowl withdrawal from the fixed hatch. All shader inputs are baked. | Explicit NPR lighting, not a recovered physical lighting solution. No pixel mask or reference texture. Steam/glow, occlusion and final rendering still need validation. |
| Outline | Support a garment/skin vertex weight for outline thickness, allowing thinner finger contours within the same connected mesh. | No separate disconnected finger outline shells used as a repair. Actual finger readability remains open. |

## Bounded technical evidence

The actor uses 58 bones, including four forearm roll helpers. Connected geometry is generated once; the full 41-frame cup or 60-frame rise action is baked into the saved Blender scene. Proxy deformation checks still flag folds in some elbows, far arm and axilla regions. They are disclosed in `qa/volume_r04_actor_bounded_check.json`; they are not silently relabeled PASS.

Cup lighting underwent one bounded method revision after the static point-light hypothesis failed. On the original 17 color probes, average sRGB component residual improves from 19.25 to approximately 8.34 and maximum from 81.21 to 21.94. With six additional F7974 probes, the 23-probe mean is 8.02. Four parameters reach bounds. These are sparse numerical probes, not a whole-image similarity score. The Blender node test checks 41 frames, 22 F-curves and 902 LINEAR keys, with maximum input error approximately 1.09e-7; source images are absent from the scene.

The R04 risk request contains cup F7954/F7969/F7974/F7994 and rise F8058/F8117. All are 1920×1080, 30-fps source identities, rendered using Blender 4.3.2 on GitHub. Six stills are not a motion clip. After integration and visual checks, contiguous source-aligned intervals are required to test deformation, contact, camera motion and consistency.

## Status

R04 is a candidate. Its source identity and integrated build receipt are recorded separately. No frame has final approval, no new foundation interval has passed continuous-motion review, and no complete-film QA round has passed. The full production manifest remains authoritative: unimplemented editorial segments must not be hidden behind repeated frames or placeholder renders.
