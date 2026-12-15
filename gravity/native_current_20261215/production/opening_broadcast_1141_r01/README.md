# City portrait, billboard, bar television, and handheld broadcast phone

Native candidate for exact source frames 1141–1323, inclusive (183 frames), at 1920×1080 / 30 fps. Source geometry is hand-authored Blender meshes and curves with native procedural/emission materials and shader clipping. No reference images, raster texture masks, or generated images enter the renderer.

## Execution

```sh
blender -b -t 2 --python-exit-code 1 --python gravity/production/opening_broadcast_1141_r01/entry.py -- --frames 1141:1323 --out /absolute/output --width 1920 --height 1080 --samples 16 --save-native --no-denoise
```

Frames are global source IDs and outputs are `F%06d.png`. The script builds each shot once per request and preserves its native blend when requested. Backend receipts identify the actual Cloud or GitHub environment. `SOURCE_FREEZE.json` pins every imported source file. Do not modify these files while downstream rendering uses the freeze.

## Actual review and remaining gates

Private review: `broadcast_actual/BROADCAST_LAMP315_ACTUAL_QA.json`. The complete local native motion preview for this scope has been viewed, with full-resolution canaries for geometry and occlusion. Known concrete wrist, eye path, crop and layering defects were corrected. Preview images are private QA evidence, not final frames.

All G1/G2/G3 gates remain **HOLD**. Character likeness, painted detail, environment specificity and exact final motion comparison remain open. A successful renderer or complete file count is not visual approval. Full 1080 production outputs and final assembly still require review.
