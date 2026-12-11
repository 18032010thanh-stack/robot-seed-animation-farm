# Independent academy-track reconstruction

This directory contains a camera-specific Blender reconstruction authored directly from the permitted `reference.mp4`. The detailed still targets zero-based source frame **975** (32.5 seconds). Source frames **957** and **993** were also inspected to set the neighboring actor poses.

## Build a native scene and still

```bash
blender -b --threads 4 --python build_scene.py -- \
  --frame 975 \
  --output /absolute/path/still.png \
  --blend /absolute/path/scene.blend \
  --resolution 1920x1080 \
  --samples 24
```

The Python file is self-contained and uses Blender's built-in modules. It accepts source frames **936–1008** and rejects other frames. The source-video frame is zero based; the native Blender timeline uses **source frame + 1**. For example, source frame 975 is Blender frame 976.

`scene.blend` includes the camera, materials, geometry, and animation keys. It can be rendered or played without running the construction script. The scene uses Cycles CPU with emission materials; it needs no external textures, fonts, add-ons, or assets.

## What was built

- Hand-authored contour geometry for the hero's head, hair curl, face, muscle shapes, tank top, pant folds, hands, heavy wrist cuffs, and weighted shoes.
- A separate human coach with jacket, collar, shirt opening, cup, badge, facial details, and tapered legs.
- A school façade with pilasters, cornices, dormers, chimneys, multi-pane windows, cupola, entrance, scoreboard, hurdles, lamps, and equipment.
- Perspective freight cars with corrugation, locks, insignia, wheels, rails, and a gravel bed.
- Track lanes, water cutouts, ripples, droplets, tread-shaped impressions, explicit inverted reflection geometry, and procedural surface variation.
- Keyed actor approach, separate limbs, contact splashes, and the source-observed clenched-teeth and closed-eye expression states.

The geometry is authored in screen coordinates and viewed through an orthographic camera. No reference still, movie, background playback, automatic pixel tracing, or image-based texture is embedded in the scene. Reflections are drawn geometry masked by water shapes, not a video or projected photograph.

## Scope and limitations

The result is **2.5D layered illustration**, intended for the matching camera. Moving the camera away from that view does not produce a fully reconstructed three-dimensional academy or character. Its rendering is cleaner and flatter than the source's painterly animation. Foliage, clouds, track texture, reflection distortion, and the coach's anatomy are simplified.

The short animation is an **approximation**, not an approved reproduction of the source motion. The three inspected source poses guide the approach, scale, limb positions, and expressions. The intervening keys approximate the gait; residual foot sliding, scale interpolation, pose stiffness, and contact timing remain. The background is static, while the original shot contains slight view movement. Some source footprint and water changes are not animated. Frames outside the stated range are unsupported.

## Local review performed

The builder was run with Blender 4.3.2. Full-resolution still iterations were visually checked against the permitted source. The saved native scene was reopened and rendered at Blender frames 958 and 994 to inspect source frames 957 and 993 without rebuilding the scene. The script includes both the legacy action-FCurve accessor and the Blender 5 layered-action accessor; cross-version rendering is a separate verification step.

The still is a reviewable reconstruction, not a claim of pixel equivalence or completed full-video coverage.
