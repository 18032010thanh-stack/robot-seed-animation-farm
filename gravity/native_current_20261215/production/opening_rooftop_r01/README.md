# Native rooftop opening candidate

This module covers source-global frames **71–78** (OPEN_004) and **89–112**
(OPEN_006). It is a diagnostic candidate, with **visual quality HOLD**.

## Invocation

```sh
blender -b -t 3 --python-exit-code 1 --python gravity/production/opening_rooftop_r01/entry.py -- --frames 71,72,73,74,75,76,77,78,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112 --out /absolute/output --width 1920 --height 1080 --samples 16 --save-native --no-denoise
```

Output names are `F000071.png` etc. The source accepts comma-separated global
IDs and an inclusive colon range. It refuses frames outside the two routes.
Each view builds once per process. The PNGs, a native animated `.blend` per
view when requested, and `ROOFTOP_EXECUTION.json` are written under `--out`.

Dependencies are Blender 4.3.2's bundled `bpy`, `mathutils`, Python standard
library, and Bfont. There are no external assets, fonts, images, audio, videos,
runtime downloads, or source-reference dependencies.

## Native construction

All visible imagery comes from authored Blender curves and batched polygon
meshes. Hero anatomy, cape, clothing panels, the contact hand, and halo have
native point animation. Dust lobes expand, stone fragments fall, and a shader
gradient raises the warm light over frames71–78. The broadcast view reuses the
semantic cast with a new camera-plane layout and native text graphics.
Blur is applied to rendered object-index passes in Blender's compositor.
Procedural Noise nodes supply subtle painted grain on authored surfaces.

Reference images are used only for private visual review outside this folder.
No reference frame, raster contour extraction, vectorization, or AI imagery is
loaded or used by the production source.

## Evidence and limits

Viewed r02 native Cloud frames71/78/89 at960×540. Viewed r03 native frame71 at
1920×1080, then also viewed r03 frames78/89/112 after their successful renders.
All four full-resolution canaries were inspected before GitHub dispatch.
That inspection exposed a stroke-depth defect: native beveled outlines could
protrude through later fills. It was fixed by flattening stroke depth only.
The moving dust pass also received horizontal compositor softness.

After this corrective revision, full-resolution r04 canaries71/78/89 were
rendered and directly viewed with denoising disabled. The character contour
bleed is resolved. Material colors and ink remain coherent without denoising;
the halo has a slight fine-grain edge. Cloud sample timings at two threads were
29.95,28.95,16.79 seconds, respectively. The runtime should preserve the
explicit `--no-denoise` setting in its receipt and command.
The r02 execution receipt recorded752 objects for the impact view and794 for
the broadcast view; r03 adds procedural material detail and moving debris.

The observed improvements are contact placement, silhouette transition from
the horizontal flight pose to upright hover, an open crescent of dust, and
correct broadcast character scale. Residuals remain visible: dust is too
regular and has hard layered edges, city perspective/detail is approximate,
surface reflections are simplified, and character contour/shading detail is
below source fidelity. Continuous motion is pending full32-frame artifact
review. Render completion is not a visual approval.

The receipt backend label detects `GITHUB_ACTIONS=true` and records denoising.

Quality status must remain **HOLD** until the full native sequence has been
viewed and these source-comparison residuals have been resolved.
