# Opening hand light — native candidate R05

Scope: global frames 600–678, 1920×1080, 30 fps. Three shots cover the frontal laugh-to-severe expression, the low-angle hand charge/discharge/follow-through, and a rear view of light striking the plaza crater. No reference media, AI imagery or raster rendering inputs are loaded.

`face_frontal`, `front_actor`, `face_low_angle`, `wide_actor` and `rear_hero` contain authored anatomy and clothing. `parent_objects` shifts object coordinates rather than point-key data, keeping animated facial and arm drawings attached under nonzero pivots. Procedural UV shaders provide soft light and smoke. The shared plaza geometry is imported read-only with exact dependency hashes. The rear view omits whole nearby decorative assemblies in its private module instance because the current shared monument/tree spacing intersects the bowl at this camera scale. Shared source and other shots remain unchanged.

All 79 consecutive native preview frames were viewed at 640×360. Full1080 keys cover all shots, with corrected627/668/673 viewed in the final revision. Charge begins652, grows653–657, the elbow cocks664–667, discharge is668 and full extension669. Rear flare672–673 gives way to smoke674–678.

This is a HOLD candidate. Face/body likeness, muscle/cloth/hand detail, camera and city correspondence, crater depth/rim structure, plaza layout, smoke and exact source motion remain unapproved. G1/G2/G3 are false. A complete native render is not visual approval. Private comparisons and QA remain outside the repository.

CLI: `blender -b -t 2 --python gravity/production/opening_beam_r01/entry.py -- --frames 600:678 --out ABS --width 1920 --height 1080 --samples 16 --save-native --no-denoise`. Outputs are `F%06d.png`, native per-shot blends and an actual-backend receipt. Exact source closure is in `SOURCE_FREEZE.json`; do not mutate this source or dependencies during a batch.
