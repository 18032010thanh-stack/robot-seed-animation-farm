# Independently authored hero closeups

`build_closeups.py` reconstructs two short shots using native Blender contour geometry. It uses this author's own geometry helpers in `../stage/build_scene.py`; that earlier file is a required sibling dependency and was left unchanged during this work. No reference image, movie, projected background, or automatic pixel tracing is used in either scene.

## Exact supported ranges

| Shot | Zero-based source frames | Native Blender frames | Target review still |
|---|---:|---:|---:|
| A: field approach and shaded face | 160–191 inclusive | 161–192 | 180 |
| B: close face, chipped neck, foreground pole and hand | 283–307 inclusive | 284–308 | 300 |

The cuts were checked directly in the permitted raw video. Frame159 is the preceding lifter view, frame 192 begins the impact graphic, frame 282 is the preceding lifter view, and frame 308 begins the wrist-weight closeup. The builder rejects source frames outside these two ranges. Each invocation builds **one shot**, with every pose and camera key for that shot.

## Build commands

```bash
blender -b --threads 4 --python build_closeups.py -- \
  --frame 180 --output /absolute/path/still_180.png \
  --blend /absolute/path/shot_160_191.blend \
  --resolution 1920x1080 --samples 24

blender -b --threads 4 --python build_closeups.py -- \
  --frame 300 --output /absolute/path/still_300.png \
  --blend /absolute/path/shot_283_307.blend \
  --resolution 1920x1080 --samples 24
```

Source frame N is native Blender frame N+1. A scene constructed at the first frame contains the same objects, materials, and keys as one constructed at the review frame. Within a shot, `--frame` only selects the saved/rendered time; it does not choose alternate geometry.

## Native contents

The foreground character has authored facial contours, angry brows and eyes, eyelid highlights, hair curl, lavender cel shading, neck tendons, collarbones, arms, a worn ochre tank, patches, sash, trousers, hands, and wrist/ankle weights. The complete body remains present when the first shot's camera pulls back. The second shot adds a chipped neck band, drifting debris, and a separate foreground hand and pole.

The school field includes a Georgian façade, roof and dormers, cupola, windows, scoreboard, goalposts, mountains, trees, stadium seating, spectator cells, banners, grass, and field markings. Three native view layers separate the background, hero, and nearer props for focus control.

The orthographic camera position and scale are animated. The field background has separate parallax keys, the first shot has sunlight-to-shadow material keys, and the incoming bar and debris have native motion keys. The source-observed angry eye/neck pose is explicitly keyed as a held pose; no unobserved blink is invented.

## Verification and limitations

The target stills at source 180 and 300 were rendered at 1920×1080 and visually inspected against the raw source. Native `.blend` replay was also inspected at the beginning and end of both shots. Local rendering uses Blender 4.3.2. The builder contains compatibility paths for Blender 5 layered animation actions and the Blender 5 compositor API; remote Blender 5 verification is still required.

These are **camera-specific 2.5D illustrations**, not freely orbitable three-dimensional reconstructions. The background is cleaner and flatter than the source's painted environment. Foliage, crowd, grass shading, material wear, full-body anatomy, and foreground hand details remain simplified. Camera paths and color transitions interpolate the inspected poses; motion is **not approved as source-equivalent**. The first shot's full-body opening is less faithful than its main closeup. The scenes contain no audio and do not cover the remainder of the source video.

Only the permitted raw video and this author's own prior artwork informed the reconstruction. Official Blender documentation was consulted solely for software API compatibility, including the 5.0 compositor migration.

- [Blender 5.0 compositor migration](https://developer.blender.org/docs/release_notes/5.0/migration/compositor_migration/)
- [Blender 5.0 compositor changes](https://developer.blender.org/docs/release_notes/5.0/compositor/)

## Native reproducibility result

Both local checks passed with **zero differing RGB pixels** at 1920×1080 and 24 samples. The scene built at source 160 was reopened and rendered at source 180; the scene built at source 283 was reopened and rendered at source 300. Both outputs exactly matched their independently built review stills after PNG decoding. This checks native replay consistency, not visual equivalence to the source video. The structured result is in `analysis/hero_closeup/native_reproducibility.json`.
