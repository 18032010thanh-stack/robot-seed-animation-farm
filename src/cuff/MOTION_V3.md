# Independent cuff motion v3 — complete-shot pilot

## Scope and status

This version reconstructs exactly the cuff close-up at zero-based source frames **[308, 387)**: 79 frames at 30 fps. The native Blender range is **309–387 inclusive**. The saved scene opens at Blender frame **309**, corresponding to source frame 308. The source changes from the preceding face close-up at 307 to the cuff at 308, and changes to the stadium-wide shot at 387. Both cuts were checked directly in the authorized video.

This is an **unapproved animation pilot**. Coverage, native editability, and technical replay are distinct from approval of the motion or reference fidelity. No whole-film QA is claimed.

## Files and use

`motion_v3.blend` is self-contained for native replay. Open it in Blender, select a frame in 309–387, and render. The frame conversion is `native_frame = zero_based_source_frame + 1`.

The generator uses only this author's own `motion_v2.py` and `build_scene.py`. Those frozen earlier versions are unchanged. Generate a specific pose with:

```bash
blender --background --threads 2 --python-exit-code 1 \
  --python motion_v3.py -- \
  --frame 386 \
  --output cuff_00386.png \
  --blend cuff_motion.blend \
  --resolution 1920x1080 \
  --samples 16
```

The compatible Python entry point is `build_scene(source_frame, output_path, resolution=(1920,1080), samples=8)`. `--no-render` saves a scene without rendering it. Out-of-range source frames are rejected. The checked native file uses Cycles CPU, 16 samples, Standard color management, 1920×1080, and 30 fps.

## What is authored

The original frame 330 contour artwork and bounded 315–375 motion are extended with an opening hand at 308, a curled grip by 312, and additional hand, wrist, cuff-shell and lining contours at 376, 377, 378, 379, 380, 381, 382, 383, 384, and 386. The turn through 381–383 uses explicit poses after the first interpolation attempt was found to disconnect the wrist and cross the cuff surfaces. Separate trailing finger regions and a hanging latch retain the overlapping parts during the turn.

The opening hand curls into the latch grip; the existing unlatch/contact keys lead into withdrawal; the weighted hand slides out of the cuff; the front and back shells open and turn; and the hand remains on the top shell during the final pullback. The tail is animated through 386 rather than padded with a hold at 375. The settling shape at 384 is an adjusted version of the directly drawn 386 pose, with 385 interpolated between them.

All motion is stored in native curve shape keys, object transforms, material values, and visibility animation. Replay needs no frame handler or external Python script. The scene contains no image-plane playback, source-texture substitution, packed source raster, or per-pixel vectorization. The foreground consists of editable shallow cel-art contours. The grass, track, crowd, fence, podium, metal variation, and lining shading use native geometry or procedural materials.

## Reference inspection and verification

Only the authorized raw video and this author's own earlier cuff files were used. Other AI source, reports, code, and results were not inspected. The complete source boundary sequences 307–314 and 375–387 were viewed directly. Full-size source exposures were used for the principal new tail poses and the midpoint at 347. The earlier 315, 330, 345, 360, and 375 poses retain their own direct-reference provenance.

The final native audit, replay results, principal comparison sheet, and file hashes are recorded in:

- `analysis/motion_v3_native_audit.json`
- `analysis/motion_v3_replay_check.json`
- `analysis/motion_v3_source_comparison.jpg`
- `analysis/motion_v3_freeze_manifest.json`

The saved native scene was reopened in Blender 4.3.2. Independent generator builds at source 308, 347 and 386 were compared against renders from that one native file at 960×540 and 16 samples. All three were pixel-identical: maximum channel difference 0. The audit records 487 objects, 471 curve objects, 200 animated shape-key datablocks and 3190 shape-key blocks, with 0 image-texture nodes, 0 external images and 0 linked libraries.

Direct source comparisons were inspected for 308, 312, 347, 378, 380, 381, 382, 383, and 386. Additional native transition checks at 309, 310, 311, 376, 377, 379, and 385 were compared with the authorized boundary sequence. Together with the subsequent forearm repair checks at 309–315, these are 19 unique sampled exposures, not a complete frame-by-frame contact review. The additional transition comparison is in `analysis/motion_v3_transition_comparison.jpg`.

The opening-finger transition initially collapsed because closed contours used different starting points and winding directions. Native key point order is now aligned across poses without changing their exact outlines. Stationary 375-only accent drawings are hidden after 375, and the entering fingertips at 376/377/379 have directly authored contours. The final corrected native scene was used for the replay checks.

### Forearm closing-edge repair

The upper-forearm closing edge first observed at source 312 was repaired before the revised freeze. The narrow change keeps the authored offscreen boundary above the camera after the 312 pose projection, for both the filled limb and its ink contour. Native renders at every source frame 309–315 were compared with the authorized source sequence: the closing stroke no longer crosses the limb and the filled surface remains continuous. The comparison and inspection record are `analysis/motion_v3_forearm_repair_comparison.jpg` and `analysis/motion_v3_forearm_repair_check.json`.

## Remaining visual limits

This is shallow 2D/2.5D cel artwork, not a volumetric hand or rigid-body cuff model. Arbitrary viewpoints are not supported. The hand shadows, embossed lettering, bevels, surface wear, and small hinge details are simplified or approximate. The stadium, fence, and podium are manually reconstructed background forms; their defocus and crowd distribution differ from the source.

The source-specific transition drawings repair the gross interpolation failures found in the pilot, but movement between the earlier sparse key poses still needs a complete frame-by-frame contact and silhouette review. Sparse source comparisons and pixel-identical native replay do not establish that approval. These remaining fidelity limits apply even though the file covers the complete shot interval.
