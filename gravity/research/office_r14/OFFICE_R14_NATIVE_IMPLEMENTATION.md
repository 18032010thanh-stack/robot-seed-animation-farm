# OFFICE R14 native implementation — candidate, not visual approval

This continues AI V1 on the approved A+B+C+D foundation. It does not replace the approved specification or reuse AI V2. The production interval remains exact zero-based picture frames 309–354. The original MP4 SHA-256 is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

R13 actual evidence is retained at commit `d7938d74de861c0087e78a716741f8c3048afb87`, GitHub run `49094344014`, with eight actual frame reviews in `gravity/data/office_r13_actual_visual_review.json`. R13 fixed several visibility and source-event problems but failed G1/G2. This R14 revision addresses observed common causes before requesting more actual frames. All local work is build, geometry evaluation, saved-scene replay or source measurement. Local render calls: zero.

## Scope and execution order

1. Retain the R13 source head tracks, genuine articulated adults, wardrobe and native V1 portrait provenance. Root integrates shorter hero hair, a rear head chart and compact source-family leg controls without replacing the adult bind with the CUP child.
2. Correct the near architectural face and corridor return-wall topology. Fit shared room/furniture/camera parameters only to source landmarks that belong to static geometry.
3. Separate the observed moving and broken window assembly from the static room solve. Add actual native pane contours/faces and wider thin-fragment dispersion.
4. Replace common hard lighting and facade-pattern causes across all three storeys. Recalibrate ceiling fixtures on the same real ceiling supports.
5. Solve actor depth and uniform illustration scale together against the revised room; preserve camera projection, geometry occlusion and grip. Validate the baked scene over all 46 frames, then reopen it and use only `scene.frame_set` in sequential and shuffled order.
6. Request GitHub canaries at 309,311,316,319,321,330,335,340,346,350,354. Compare source and actual at the identical frame. Full46-frame motion remains gated by these actual results.

## C: topology and camera correspondence

### Lower near opaque face

The false periodic column added in R13 was a topology inference, not a reliable source correspondence. At350 it occupied the glazing and actor region; source 354 instead shows a very near dark opaque face at the left border. Its exact identity as a column side or wall return remains uncertain.

With the unchanged lower-floor camera, the source 354 floor-edge point(69,1020) unprojects to `(1.315958588,-0.678965183,-9)`. A 3.94m vertical edge at that position projects to approximately(219.9,-7.9) at its top. The same real edge lies outside the left image at 340,346 and350. R14 therefore removes the inferred `i=-1` repeat and authors one opaque near face from this observed corner, with real width/depth and sparse joints. It does not paint over the wrong column.

The saved-scene structural probe hits the distant sky at pixel(75,500) for340/346/350 and the near dark face at 354. At350, pixel(870,336), formerly occupied by the false column, hits the actual window assembly. These are geometry checks, not evidence of final visual matching.

### Floor0 and corridor bundles

The previously isolated floor0 and floor40 shared bundles are now production candidates. Their original fit scripts, measurements, rejected focal/optical-centre hypotheses and residuals remain in the earlier research snapshot; that snapshot is not rewritten to make the results look conclusive.

The source 309/316/321 chair and table correspondence is plausible. The large foreground structure newly visible at 321 is not evidence that the smaller tracked chair changed identity. Its detail remains an open visual item.

Reviewing source 319 exposed a different reason for window-fit residuals: the window assembly is breaking and deforming after the313–315 graphic insert. R14 does not force those moved mullions to be rigid camera landmarks. Window posts and segmented rails now form a separate native mesh with two shared deformation fields measured at 316 and321. The base is anchored; all affected rails and posts follow the same support interpolation. Native shape keys preserve this motion in the saved scene.

The floor40 facade now has a genuine right return wall extending toward the camera. Source330 plaques are reconstructed onto the actual wall and foreground partition supports. The previous isolated40 box left an incorrect open view of desks/sky to the right. No camera-facing reference card is used.

### Fixtures

Each storey's visible full rectangular fixture and the two visible corners of its clipped near neighbour constrain a common physical size, angle, first centre and row pitch on the ceiling. The complete numerical fixture fit is preserved in `native_runtime/r14_fixture_fit.json`. Reported L2 objective residuals are 7.41px at 309,2.69px at 330 and4.29px at 340; these are joint fit norms, not per-corner visual approval. Other banks retain inferred shared spacing and require actual review.

## D: materials, light and effects

The R13 periodic hard yellow mask and opaque diagonal floor/window strips produced the same sharply cut amber error on multiple surfaces. R14 removes the duplicate strip geometry and replaces the shared stencil with a continuous world-coordinate aperture field, spatial falloff and surface-normal weighting. The pigment remains attached to the real room geometry. Ceiling illumination uses source-timed soft fields and feathered ceiling-supported accents; the existing source palette and restrained grid remain editable.

The city window shader now chooses a facade coordinate from the actual surface normal and suppresses lit windows on roof normals. Stable cell occupancy replaces the dense all-roof carpet. The native buildings remain volumes. Cloud contours retain V1 authored vocabulary while broad connected transparent washes replace the many small repeated leaf-like patches. These are candidate art improvements awaiting actual rendering.

Source319/321 large broken panes are separated from the thin wire fragments around the pair. Six native pane contours carry keyed world geometry; the observed selected faces have slate/ochre native pigment. Thin fragments interpolate between measured onset and late source geometry with their own native shape keys. The lower 354 fragments now spread broadly around the pair and over the desk instead of remaining a tiny rigid cluster. Source309 curved incoming traces are native Bezier-based strokes. The source 313–315 graphic insert remains native drawing geometry.

All fragment and graphic foreground geometry is explicitly tagged for audit interpretation. Architecture, slabs, chairs and window frames retain genuine occlusion; they are never excluded to make the visibility audit pass.

## A+B integration and structural gate

Root's R14 actor revision preserves the prior V1 goldface/grip/pocket/helio provenance through native contours on a nonplanar head support. Side and rear portrait sets have distinct keyed visibility. The hero's rear chart is active326–335 with actual head rotation; the revised short crown, toe direction and three source pose families are candidates requiring actual silhouette review.

The revised room/cameras invalidated several R13 depth caps. The first joint proof found 79 structural ray blockers at 309,311,312,318,319,320 and333 despite accurate projected head centres. It also detected a 3.12mm world grip gap at 321. These failures are preserved as negative evidence. A head-centre match alone is insufficient.

The depth solve moves the pair and its uniform illustration scale jointly while retaining the same projection, bind anatomy and real environment. Inward smoothing is restricted to camera families containing new blockers. The already clear lower 346–354 depth track is retained unchanged. Root's bounded, length-preserving clavicle protraction addresses a wrist goal beyond the two-bone reach; no special frame321 patch or limb stretching is used.

The final joint receipt is the authority for the saved-scene result. It includes actual source and dependency hashes, every frame identity, bone replay, side/rear visibility, grip, head projection, environment/effect signatures and complete visibility-ray evidence. The full evidence is stored losslessly compressed with an uncompressed SHA-256. No local native check can mark G1/G2 true.

## Limits and next actual review

- Floor0's newly entering large foreground structure at 321 remains incomplete; measured smaller furniture identity is retained.
- Floor0 and corridor shared solves, the lower 354 window measurements and inferred fixture banks still need actual comparison. Fitted coordinates are not a visual verdict.
- Slab/camera transitions322–325 and336–345 have not had R14 continuous actual review. Sparse canaries cannot establish timing or prevent all popping.
- Pane identity, face color, thickness, fragment interpolation and the354 dispersion require direct actual comparison.
- Soft lighting, cloud wash, skyline density, hero likeness and source-family silhouettes remain unapproved candidates.
- The scene is only 309–354 of the full 34015-picture video. This is not final video completion.

## Source and preservation

Production entry points remain `illustrated_office.build(scene,frame)`, `illustrated_office.set_frame`, `office_actors.build`, `office_actors.set_frame`, and root's GitHub-only `build_office.py --with-actors` driver. Rendering is prohibited outside GitHub Actions by the driver.

The canonical driver dependency manifest includes `build_office.py`, `illustrated_office.py`, `office_actors.py`, both OFFICE data contracts, `volumetric/character.py`, `volumetric/materials.py`, `native_canvas.py`, `rise_head_track.py` and `render_config.json`. The shared rise helper is included even though its active frame interval does not intersect OFFICE.

The `native_runtime` folder preserves numerical measurements, build/check scripts and one-time source patch records. Patch records describe already-applied edits against the prior candidate and must not be blindly rerun on the current tree. Original source frames, crops, reference video and rendered images are not embedded in source files or committed as native textures. Actual image artifacts belong to the GitHub rendering receipts.
