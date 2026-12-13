# Native thumb port repair — rest gate only

The single shared construction candidate passes proper nonadjacent triangle intersection checks for both hands, at the base cage and after the actual Blender 4.3.2 limit SUBSURF modifier. It has **not** passed a posed grasp, source-image comparison or animation gate.

| Native rest check | Left | Right |
|---|---:|---:|
| Original base crossings | 44 | 41 |
| Original limit-SUBSURF crossings | 74 | 47 |
| Repaired base crossings | 0 | 0 |
| Repaired limit-SUBSURF crossings | 0 | 0 |
| Changed thumb vertices | 121 | 121 |
| Maximum changed-vertex displacement | 31.35 mm | 29.97 mm |
| Displacement of retained port and all other vertices | 0 | 0 |

The hand remains the same 947-vertex, 937-face mesh per side. The polygon indices, all deform and diagnostic weights, native 58 bones, and every bone length are unchanged. Each skin remains closed with Euler characteristic 2. These facts are structural evidence; they do not establish a matching source silhouette.

## Cause and construction rule

The original side port is an irregular loop in the palm surface. Its tube builder used a circular-mean phase to connect that loop to uniformly spaced rings, started the first ring at an unrelated skeletal station, and recomputed a frame separately for each thumb segment. A manifold mesh can still fold through itself under this construction.

`repair_existing_thumb(obj, rig, hand_basis)` recovers the exact bijective port-to-ring topology from native polygons. It preserves all eight port vertices, retains their cyclic order, and starts the skin spine at the actual port centroid. A smooth Hermite spine passes through the three retained thumb joint tails. Cross-sections are parallel transported along that spine, and the irregular port angles gradually become regular without changing correspondence. A curvature-based radius limit provides a local tube margin. The actual native intersection gate remains decisive; the margin is not a substitute for that gate.

The repair changes rest-space thumb skin coordinates only. It takes no camera, source image, source frame, contact target or per-frame vertex offset. Original semantic thumb-pad weights are retained; future contact work must qualify those regions against the new actual surface and its normals.

## Reproducible files

- `thumb_port.py`: the shared repair rule and its single API.
- `check_thumb_port.py`: native REST validation, with no render or optimization call.
- `geometry_checks.py`: evaluated-mesh and proper triangle-crossing checks.
- `candidate_geometry.json`: explicit text coordinates of every changed vertex, relative to the immutable source anatomy.
- `rest_geometry_receipt.json`: full gates, ring construction measurements and source hashes.
- `freeze_manifest.json`: the immutable source/receipt snapshot used by the next private grasp trial.

Shared input is `../bowl_grasp_r06/anatomy.json`, exported from the actual R06 checkpoint with SHA-256 `9a19a9dd55e9a28f03f69c61137ded615dd9799aade78cd3d2452bffcd0003ec`. The source code identity is `ffd5074c7a3f2b8b150f957ad7de42adab17f6d57bf0608e1623870e0ffde9b2` at commit `3cb81775b1f949fffda1f785333ddb038d2770d9`.

For reproduction in a different workspace, use a disposable copy of the shared anatomy JSON to set `native_path` to that exact, hash-verified checkpoint. Run Blender 4.3.2 in background mode with `check_thumb_port.py`. The checker never writes the source blend and never renders an image. The native archive is documented by the project’s `gravity/qa/volume_r06_native_archive.json`.

No production file has been changed. Any integration must still pass posed self-collision, complete bowl-shell contact, nail attachment, source view and motion checks.
