# Gravity native home sequence F2282–2654

Nine authored shots, 373 original frame IDs at30fps. Source code is frozen for GitHub candidate rendering. No raster reference, video texture, or generated image is used. Each frame is rebuilt from native Blender polygons, shaders, curves and separate scene layers.

## Render

`blender -b -t 2 --python gravity/production/origin_home_r01/entry.py -- --frames 2282,2319,2359,2398,2423,2481,2546,2586,2597 --out <directory> --width 1920 --height 1080 --samples 16 --threads 2 --save-native`

`--frames` takes comma-separated exact IDs, not colon ranges. The saved blends are explicitly single-frame checkpoints, one per shot per invocation; the frozen source builds the remaining frames. Use SOURCE_FREEZE.json for the complete eight-file dependency closure.

## Shared child and toy

The native helper `people.py` imports the adjacent `environment.py` as `E`; isolate these module names when importing into a scene that already uses a module called environment. Coordinates are authored at960×540 design units, scaled to1920×1080 native scene units. `H.child(frame, name, orientation='back', toy=True)` returns a native Empty centered on the child head. `H.sun_toy(name)` returns a separate native Empty centered on the sun face. `H.seated_child(frame)` is the seated shoulder-carry view. `H.side_child(frame)` is the side profile. These views are scoped assets, not a universal rig; author new carrying anatomy for new source views.

`entry.place(root, x, y, scale=1, deg=0)` positions an Empty in design units. Toy radius is28 design units. Child back head radius is approximately40 design units, with feet roughly169 units below the head origin. All motion/source assumptions and candidate limitations remain in SOURCE_FREEZE.json. No frame is approved final.
