# Nếm thử — original voxel canyon scene

## Scene authored for this video

- Python source creates all meshes and sixteen-pixel textures from deterministic seed `120612`.
- No Minecraft textures, game recording, imported usernames, watermarks, external character assets, or static generated image is used.
- A terraced canyon contains 34 landing platforms and 33 jumps. Platforms change from oak planks to jade bounce blocks, ivory lanternstone, rock and back to jade/oak. Ivy, rocky shelves, four bridges, canopy trees and the end gateway establish depth.
- Final scene is 16 objects / approximately 360,312 mesh vertices, batched by material. Only one primary shadow sun and one shadowless fill sun are used.
- Materials use original nearest-filtered pixel textures, physically shaded surfaces and a restrained glow compositor. Jade blocks have an opaque frosted appearance with luminous edge geometry; they are not physically refractive transparent glass.

## Motion contract

- All frame calculations use global time `frame / fps`; duration comes from the completed narration manifest.
- Frames are zero based. At 36.2333333333 seconds and 30 fps the requested range is 0 through 1086, inclusive.
- The camera follows cubic curves through the landing centres, with a 1.55 m eye height and parabolic jumps. Landing camera height matches platform surface plus eye height exactly. Camera direction blends between route tangents, with a modest downward pitch and no intentional rolling or shake.
- Each jump lasts about 1.10 seconds at the current narration length, with jade take-offs slightly higher. A static world seed and analytical time prevent seams when different render jobs process different frame ranges.
- `route_validation.json` checks every global frame against a conservative canyon corridor and verifies every landing centre/height. This is analytic route QA, not a rigid-body simulation. Visual inspection of the actual 2-second proof remains required for edge shimmer, perceived motion and obstruction.

## CLI

```bash
blender -b -t 4 --python scene/render_scene.py -- \
  --output-dir output/proof \
  --frames 0,196,326,446,576,674,804,924,1022,1086 \
  --duration 36.233333333333 --fps 30 \
  --width 1080 --height 1920 --samples 8 --engine BLENDER_EEVEE_NEXT
```

Contiguous ranges use `--start-frame N --end-frame M` inclusive. Aliases `--out`, `--start`, `--end` are supported. Output files are named `frame_000000.png` etc. The renderer also writes `render_progress.json`, `route_validation.json` and `scene_receipt.json`.

Blender 4.3.2 is verified locally. GitHub is responsible for checking its pinned runtime before production. The renderer accepts the supported Eevee engine ID when Blender versions rename `BLENDER_EEVEE_NEXT` to `BLENDER_EEVEE`; it does not silently switch to another type of renderer.

## Local proof evidence

- `canary_v1` established geometry and camera layout.
- `canary_v3` is the revised visual direction: warmer rock, long-grain plank boards, calmer orange lava and paler jade.
- `canary_v3/frame_000004.png`, `frame_000292.png`, `frame_000527.png`, `frame_000816.png`, `frame_001055.png` are native 1080×1920 at 16 samples.
- `canary_8samples/frame_000292.png` through `frame_000294.png` compare adjacent native 1080 frames at 8 samples before the GitHub 2-second motion proof.
- Local 1080×1920 Eevee 16-sample renders varied from about 11 to 17 seconds per frame. Eight-sample warm-frame timing was approximately 8 seconds on this shared host. These are observed local times; cloud runtime must be measured independently.

## Limits and remaining gate

There is no filmed human performance, no lip sync and no hospital reconstruction because the reference visual is a parkour background behind a narrated text card. The 3D scene can render all frames independently and reproducibly. A contiguous 2-second GitHub render, typography composite and final native-resolution risk frames must be reviewed before expanding to full production.


## Blender 5.0 compositor migration patch

The initial GitHub preview run `48741430231` reached the pinned Blender 5.0.1 runtime and failed before its first frame because `Scene.node_tree` was removed in Blender 5.0. This was a deterministic compatibility issue, so the fix requires a new source identity and a fresh preview gate.

`setup_compositor()` now uses a separate `CompositorNodeTree`, assigns it to `scene.compositing_node_group`, creates an Image output socket, and connects the effect to `NodeGroupOutput` on Blender 5. The Blender 4.3 branch retains the existing scene tree and Composite output. Compositing remains enabled in both branches.

Blender 5 also removed deprecated Glare properties. The new branch writes exact socket identifiers from the official v5.0.1 source: Type, Quality, Highlights Threshold, Highlights Smoothness, Clamp Highlights, Strength, Size, Saturation and Tint. Threshold remains 1.25, mode Fog Glow and quality Low. The old mix −0.92 maps to strength 0.08, and the old size 6 maps to `(2**6 + 1) / max(width, height)`, following Blender's official migration implementation. At native 1080×1920 this is 65/1920. Smoothness is set to 0 and highlight clamping is disabled to retain the legacy highlight extraction intent.

No scene geometry, material, lighting, camera, resolution or sample-count setting is changed by this patch. Blender 5 itself revised the fog-glow algorithm, so the fresh pinned-runtime proof is still required; this patch does not assert cross-version pixel identity or silently remove glow.

Primary references checked:

- https://developer.blender.org/docs/release_notes/5.0/migration/compositor_migration/
- https://developer.blender.org/docs/release_notes/5.0/compositor/
- https://github.com/blender/blender/blob/v5.0.1/source/blender/nodes/composite/nodes/node_composite_glare.cc
- https://github.com/blender/blender/blob/v4.4.0/source/blender/blenloader/intern/versioning_400.cc


### Actual Blender 5.0.1 menu enum correction

GitHub preview run `48742099977` successfully created the new compositor node group, then returned an exact runtime error showing that `NodeSocketMenu.default_value` accepts display enum labels such as `Fog Glow`, not the internal C++ identifier `FOG_GLOW`. The previous source-based assumption about Python menu values was incorrect. The script now assigns `Fog Glow` and `Low`, with only their equivalent uppercase aliases as compatibility fallbacks. If both equivalent representations fail, it raises an error containing the socket identifier, socket type, attempted values and Blender's actual enum errors. It never substitutes another glare type or disables compositing.

This patch changes only the modern menu-value assignment. The Blender 4.3 branch and all material, geometry, motion, resolution, sample and glow-intensity parameters remain unchanged. The next pinned 5.0.1 preview still has to prove successful image rendering; creation of a node tree alone is not a render-success claim.
