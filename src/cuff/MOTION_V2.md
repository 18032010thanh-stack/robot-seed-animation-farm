# Cuff motion v2 — bounded native motion gate

## Frozen coverage

- Source frames, zero based, half-open interval: **[315, 376)**.
- Inclusive source frames: **315–375**, at 30 fps.
- Native Blender frame range: **316–376**, inclusive.
- Saved current frame: **331**, corresponding to source330.
- Local build: Blender4.3.2, Cycles CPU, 1920×1080,16 samples.

The generator rejects source frames outside this range. This gate does not pad the first or last pose into missing footage.

Direct inspection of source375–392 establishes the next cut at source387. The complete cuff shot therefore still has unimplemented ranges **[308,315)** and **[376,387)**. The tail includes a major camera pullback, hand withdrawal and cuff opening/rotation.

## Files and invocation

`motion_v2.py` is the motion generator. It imports this author's unchanged `build_scene.py` from the same directory. `motion_v2.blend` is self-contained and replays without either Python file or the reference video.

```sh
blender --background --threads 2 --python-exit-code 1 --python motion_v2.py -- \
  --frame 330 --output motion_v2_00330.png --blend motion_v2.blend \
  --resolution 1920x1080 --samples 16
```

The callable interface remains `build_scene(source_frame, output_path, resolution=(1920,1080), samples=8)`.

To replay source frame `f` from the saved file, open the file and render Blender frame `f + 1`. A renderer can iterate source315–375 from this single scene. No Python frame-change handler or source-frame regeneration is required.

## Native construction

The scene contains222 objects,208 curve data blocks and170 animated shape-key data blocks. The directly observed key poses are315,330,345,360 and375. Native shape keys store the manually drawn finger/palm repositioning, thumb movement, latch opening, wrist silhouette and relaxed-hand articulation. Material colors, background parameters, the highlight flash and individual debris transforms are keyed natively.

The plate projection is driven by manually placed source correspondences. New hand and latch poses are separately authored contours; they are not a moving still-image plate. The native scene contains zero image-texture nodes and no external images.

All drawing and code in this version were authored independently from the authorized raw reference and this author's own frozen still generator. No other AI's code, reports or visual results were inspected.

## Checks completed

Five saved-scene poses were rendered and compared directly with the raw source:315,330,345,360 and375. The comparison is `analysis/motion_v2_source_comparison.jpg`.

A separate generator build was run for source315,345 and375 at960×540,16 samples. Each of those renders was compared with the matching frame rendered from the one saved native scene. All three were **pixel-identical**, with maximum channel difference0. The machine-readable result is `analysis/motion_v2_replay_check.json`.

The native dependency/animation audit is `analysis/motion_v2_native_audit.json`.

These checks establish native replay consistency and sparse visual inspection. **They do not approve continuous contact animation, every in-between pose, reference fidelity across the interval, or any other film segment.**

## Known differences

The reference has denser irregular surface weathering, more varied grass/track detail, softer background defocus and subtler hand-shadow boundaries. This version simplifies those details. Cuff curvature is represented by layered shallow contours, and its perspective remains approximate. Some small grip folds and the exact opening contact need review in the complete interval. The source375 background includes blurred field objects that are absent from the procedural approximation.

The frozen frame330 still files remain separate and unchanged.
