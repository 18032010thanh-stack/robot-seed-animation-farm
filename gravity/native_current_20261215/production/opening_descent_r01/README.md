# OPEN_016–019 descent candidate — frames 355–428

Four native authored camera views cover distant wall descent, a close pair, the high-angle courtyard and frontal dialogue. The same authored contour/pigment system is reused, with separate profile and frontal head anatomy and explicit contact constraints. No source frame, source texture, image generation or raster-to-mesh enters the production scene.

## Run

```sh
blender --background --factory-startup --python gravity/production/opening_descent_r01/entry.py -- --frames 355:428 --out /absolute/output --width 1920 --height 1080 --samples 16 --threads 3
```

The dependency closure is the four local Python files and frozen `opening_r01/native.py`. `face_reuse_provenance.json` records the origin of the independently copied profile head. Frontal details are locally authored.

Each invocation writes F%06d.png, native_execution_receipt.json and a first-frame Blender snapshot. The snapshots are explicitly single-frame evidence; the deterministic Python source rebuilds every requested global source frame. Geometry is batched into two meshes plus a camera normally; two translucent native meshes appear briefly at source cuts.

## Actual QA and limits

All eight source shot boundary frames were actually viewed at full HD. The native key views were rendered and inspected; full HD F355/F383/F413/F428 and latest reduced F396/F412 are retained. The canary pass fixed high-angle hand contact, receiver leg depth, facade convergence, front receiver body lean and face details. G1 remains HOLD. No full74 motion pass or audio review has occurred.

Known differences include facial and garment anatomy, stone panel layout, debris/smoke density, glow softness and far-city lighting. This source freeze is a reviewable candidate, with zero final-approved frames. Detailed evidence is in `output/opening_descent_r01/visual_review_freeze.json`; the source closure hashes are in `source_freeze.json`.
