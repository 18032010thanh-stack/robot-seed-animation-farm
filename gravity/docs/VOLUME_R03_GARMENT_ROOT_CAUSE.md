# R03 actor correction — evidence and limits

This is a bounded structural correction, not an image or scene approval. Only `gravity/volumetric/character.py` was changed. The frozen R02 and R02b snapshots remain intact. R03 source SHA-256 is `f641f844a5a049b7f8720fdf3556f7163f6ab8d319dfaa096b78fd89caadbcef`.

## Observed defect

The actual GitHub R02b F8117 render showed a pointed garment hem extending to approximately image Y703 and displaced to the right of the source's rounded low front. The reference hem is near Y671–675. The near shin and fist were substantially better placed than R01, so these systems were retained.

R02 used one cross-section frame perpendicular to the inclined pelvis-to-chest centerline for the entire garment. That tilted the low hem around the body: its right side acquired a much lower world Z. The internal spine bend then changed the shirt's front into a pointed fold. This was an anatomical-frame and deformation-field error, not a missing camera-space contour point.

The head also retained the R01 linear image-Y/world-Z approximation. At F8117 its projected center was approximately 8.74 pixels right and 10.53 pixels down from the measured source target.

## Retained systems

- The same native mesh actor, head radius, face attachment, articulated hands, planted rise leg stance, source motion timing, and fixed limb lengths.
- Explicit desired-parent conversion to local pose matrices, including the evaluated joint-head assertion at `1e-4` model units.
- Actor mesh parenting to the armature object for correct whole-actor turns and translations.
- Cup staging, actor-local head yaw, physical wrist retargeting, bowl-profile finger flexion and its uncertainty metadata.
- No images are used as geometry, texture, or final render input.

## Final R03 method

1. **Head fit:** interpret positive source load as downward image motion; remove the measured V1 camera shift/scale with `_source_point`, then intersect the calibrated perspective ray with the head depth plane `Y=0`. Head yaw and pitch are unchanged.
2. **Cross-sections:** the garment's lower section follows the pelvis and gravity, while upper section axes blend into the actual shoulder line. Section orientation is independent of the oblique body centerline. The skin trunk uses the same anatomical section frames.
3. **Garment pattern:** retain a real open U neck, two armholes, two shoulder bridges and an open hem. The neck cut is located in the 3D pattern toward the chest/neck axis. There is no per-frame screen contour.
4. **Hem control:** one new `garment.hem` bone carries a bounded gravity-direction sag as the trunk compresses, plus the existing V1 scalar hem-impact channel. The model now has54 bones; topology remains constant across frames.
5. **Garment deformation:** the loose cloth follows the hem/chest controls with a common weight field based on actual rig-space height. This gives a stable compression of the lower panels while the collar and straps follow the chest. It does not inherit the deeply bent internal spine's full surface deformation.

## Rejected intermediate methods

The first neckline change laterally warped interior panel rows toward the neck axis. Evaluated Blender meshes revealed5–6 reversed front-panel face normals in loaded rise poses. Changing only the blend from spine weights to panel-column-relative hem/chest weights did not solve this: those weights varied across adjacent columns, causing shear beside the deep U cut. These attempts were rejected before GitHub rendering.

The final pattern changes the neckline boundary instead of laterally warping the panel interior. The final deformation uses a shared rig-height weight field rather than column-relative weights. The same bounded actual-Blender check then found no reversed faces or zero-area faces in the inspected garment, torso, neck and arms. This check resolved a concrete observed deformation defect; it is not a substitute for visual review.

## Actual Blender 4.3.2 check

The check built the actor without rendering and evaluated F8058, F8098, F8117 and cup F7994. It did not save a `.blend` or write an image.

| Measurement | F8058 | F8098 | F8117 | Cup F7994 |
|---|---:|---:|---:|---:|
| Projected rise head center |1053.000,363.000|1079.000,435.000|1087.000,443.500|Not a rise target|
| Garment lowest projected Y |642.698|663.245|675.960|Below the close crop|
| Minimum garment face-area ratio |1.000|0.560|0.556|0.635|
| Strong normal reversal flags |0|0|0|0|
| Zero-area face flags |0|0|0|0|
| Arm reach clamp |0|0|0|0|

The garment retains4 boundary loops and no edge used by more than2 faces. Actor counts are54 bones and43 meshes. Maximum evaluated bone-head residual among these poses is below`9.7e-7` model units. Cup head world-position error remains below`4.7e-7` units.

The full numerical record is `qa/volume_r03_actor_bounded_check.json`; the bounded reproduction script is `qa/check_volume_r03_actor.py`.

## Remaining gates

- Actual GitHub renders must establish whether the new garment silhouette, neck opening, skin exposure and line treatment resemble the source.
- Cloth thickness, local folds, muscle shapes, sleeve bands and elbow contours remain stylized reconstruction candidates.
- Cup near-arm compression at F7994 remains a visual risk: its minimum local face-area ratio is approximately0.170 and minimum diagnostic normal dot is about−0.057. No stronger-than−0.1 reversal was flagged, but this does not certify a pleasing elbow shape.
- Numerical finger proximity to the bowl wall does not establish the visible quality of a grasp, thumb placement, or absence of every possible mesh collision.
- No scene or motion-quality PASS is claimed by this report.
