# Wet-stage motion repair: local review and freeze

## Result

The repair is frozen and ready for the remote render/replay gate. The concrete R02 failures were addressed and the resulting native playback was inspected. This is a bounded motion-repair handoff, **not final source-quality or full-film approval**.

The original `src/stage/build_scene.py` was not edited. The new entry point is `src/stage/motion_repair.py`; its saved scene is `src/stage/motion_repair.blend`.

## Technical replay

Blender4.3.2, Cycles CPU,1920×1080,24samples. The saved scene was constructed at source936/native937. Reopening it with no builder import and rendering source972/native973 and source1008/native1009 produced exact equality with independent fresh builds of those frames:

| Source | Different RGB channels | Maximum channel error | Result |
|---:|---:|---:|---|
|972|0|0|Exact|
|1008|0|0|Exact|

Evidence: `native_reproducibility.json`. The scene contains2819objects and zero FILE/MOVIE image datablocks. All temporal geometry, shape-key values, expression switches, visibility, transforms and material fades are native keys. No requested-frame geometry branch or render-time handler is required.

A separate native-only continuous render produced all73frames936–1008 at960×540,30fps,4samples. Every decoded RGB frame is unique, with no consecutive duplicate frames. Evidence: `continuous_replay.json`. This small motion preview is lower quality than the24sample full-resolution stills.

## Actual clip inspection

`preview.mp4` is2.433333333seconds,960×540,30fps, no audio. Video Tool ref: `sediment://file_00000000ae64820686fc8520814c1ad0`.

The actual encoded clip was viewed in a single0–2.433333333s window at10fps,960×540,frames only. All six pages and25sampled frames were inspected, corresponding to source936,939,…,1008. This was compared with the raw-source observations recorded in `source_observations.md`. Full1080p native stills were also inspected at948,972,978,990,1002 and1008.

Observed improvements:

- The ankle weights now alternate between raised and planted positions instead of remaining paired throughout the walk. Screen-left lifts are visible at972,990 and1008. The left contact is distinct at978 and996; passing poses between contacts can still bring the feet near each other.
- The official's approach accelerates into the left-edge exit. At1002 only fragments remain. The figure is absent at1005 and1008.
- Independent crown, ripple and drop events accompany the alternating contacts. The final burst begins1006 and is expanded at1008. Trail footprints fill progressively with short native droplet events.
- The final face has the lowered open eyes and gritted teeth. The observed blink around993 remains brief instead of persisting to the end.

Native evaluated filled-shoe bounds provide an additional reproducible check of asymmetry; Y increases downward in the source screen:

| Source | Left sole maximum Y | Right sole maximum Y | Lower foot |
|---:|---:|---:|---|
|948|571.04|584.51|Right|
|972|595.25|610.22|Right|
|978|615.15|604.17|Left|
|990|601.49|629.87|Right|
|1002|657.49|637.68|Left|
|1008|629.82|661.40|Right|

At1002 the official's evaluated mesh rightmost X is107.22px. At1008 it is−510.73px, wholly left of the camera. These values describe the repaired native scene, not an automatic source tracking measurement.

## Remaining limits

- The hand-authored face, body, clothing and weight shapes remain an approximation. The cuffs are rounder and the arms less finely drawn than in the source.
- Body observations are spaced every three source frames and interpolated. Some individual expression/contact onsets were refined with consecutive raw frames, but this is not a full per-frame annotation or physically solved walk. Subtle foot sliding and body-roll differences may remain.
- Splash crowns are deliberately simple and angular. Droplet spacing, reach, persistence and footprint timing remain approximate, even though the repeated events now exist and follow the observed contact phases.
- The frozen background, track, reflected contours and distant foliage retain their previous flat illustrated finish. The source's soft painted texture, depth variation, moving reflections and subtle framing drift remain unaddressed.
- Only source[936,1009) is supported. No wider coverage or full-film approval is claimed. Blender5 remote reproducibility must be checked in its own environment; local4.3.2 equality does not assert cross-version pixel equality.

## Frozen identities

- `motion_repair.py`: `bf303bfb90e6cc27781afdf1f9f1c1c2581a5d80c59e053765a6aef27a44d265`
- `motion_repair.blend`: `2af4bfddfc666f785743ee83bc1084cbb1d9a620320212bc884caccc2cba3250`
- Untouched `build_scene.py`: `d6c90e9d761cb0ae395e7bb4be0fab8122f8ef37fa31fb1f19b88a5f44012485`
