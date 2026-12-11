# Cuff close-up: independently authored still gate

Validated source frame: **330**, zero based (11.0 s at 30 fps). The saved Blender scene opens at **331**, Blender's one-based frame corresponding to that source frame. This version deliberately rejects any other source frame and does not advertise motion coverage.

## Run

```sh
blender --background --threads 2 --python-exit-code 1 --python build_scene.py -- \
  --frame 330 --output cuff_00330.png --blend scene.blend \
  --resolution 1920x1080 --samples 16
```

The importable entry point is `build_scene(source_frame: int, output_path: str, resolution=(1920,1080), samples=8)`.

Reopen `scene.blend` and render frame 331 to replay the native scene. The renderer uses Cycles CPU with denoising disabled, because the local Blender build has no OpenImageDenoise support.

## Construction

This is original, manually authored cel artwork reconstructed from the authorized raw video. The native scene contains 173 editable curve data blocks, 175 objects, and 50 materials. Hand outlines, cel shadow regions, nails, cuff panels, bevels, raised numerals, latch pieces, scratches, and individual oxide flecks are separately editable. Background colors and blur-like grass variation are procedural shaders.

No reference frame, reference texture, image-plane playback, image texture node, or automatic pixel-vectorization output is included. No other AI's source, report, code, or result was inspected during this task.

## Verification and limits

Seven local still iterations were rendered and visually inspected, including the final 1920×1080 result. The saved scene was independently reopened with Blender 4.3.2: it contains zero image texture nodes, zero external image dependencies, and a single-frame range of 331–331. The zero-based source frame is preserved in scene metadata.

`analysis/source_vs_reconstruction_330.png` is an analysis-only comparison sheet made from the original reference frame and the independently rendered result. It is not a scene asset. The raw extracted references remain confined to the analysis folder.

The large hand/cuff silhouette, overlapping fingers, raised 1000 inscription, latch placement, palette, and diagonal running-track composition were manually matched. Material patina, the blurred background, tiny serial marks, and some minor hand folds remain approximations. The native representation is shallow 2D/2.5D contour geometry, not a volumetric arm rig. No other source frame and no all-film or contact-animation QA has been claimed.
