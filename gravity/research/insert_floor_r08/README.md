# Gravity V1 insert floor marks — bounded candidate

The actual R07 F8137 source comparison shows very thin low-contrast crack cores and hard interior worn arcs. This candidate changes the native coverage mechanism: the retained gap polygons keep a0.85-design-pixel soft bank, and the two existing interior arcs use continuous transverse-alpha ribbons instead of constant hard strokes. No new marks are invented.

The eleven gap centerlines/widths, floor light coefficients, basin shape, actor, camera, contact shadows and chalk are retained. Existing room/floor artwork remains imperfect; this candidate does not claim to repair position, all wear marks, or basin likeness. It is independent of the R08 cloth candidate so their actual image effects can be assessed separately.

One native F8137 build completed in3.82seconds:198 meshes,0 external images and0 render calls. A saved single-frame scene exists. First GitHub canary8137; G1/G2/G3 remain false.

Runtime: `blender -b -t 3 --python-exit-code 1 --python research/insert_floor_r08/entry.py -- --start 8137 --end 8137 --out OUTPUT --save-scene`. Local use requires `--build-only`.
