# Gravity native opening: office breach and flyaway, F1835–1944

This is a new native Blender candidate for the six observed source shots. It is
not an earlier office audit or an EP asset. The source video and exact private
reference PNGs are used for visual inspection only; production does not open
them. No image generation, raster conversion or source textures are used.

| Source frames | Shot | Native construction |
| --- | --- | --- |
| 1835–1862 | OPEN_079 | New perspective office world; batched desks, rolling chairs, brass lamps, ceiling tiles, windows; rising shaft and deterministic debris |
| 1863–1884 | OPEN_080 | New low camera in the same office material family; feet and ceiling opening use one projected world anchor |
| 1885–1902 | OPEN_081 | View-specific hero contours with corresponding expression paths, tracking halo and attached collar/badge |
| 1903–1905 | OPEN_082 | Source-observed upper-body impact silhouette and inverted radial graphic |
| 1906–1918 | OPEN_083 | Perspective facade drawing; arched, receding and frontal actor views; shaft ridges and concrete block orbit |
| 1919–1944 | OPEN_084 | Source-specific protagonist face, eyelids, curl, smirk and camera push; native rooftop and storm shapes |

## Run

```sh
blender -b --python gravity/production/opening_officebreach_r01/entry.py -- \
  --frames 1835:1944 --out /absolute/output \
  --width 1920 --height 1080 --samples 16 --threads 3
```

The standard CLI emits `F%06d.png`, a native `.blend` snapshot for the first
requested frame, and `native_execution_receipt.json`. `--save-blend` preserves a
snapshot for every requested frame. The receipt records source hashes, Blender
version, execution backend, PNG hashes, geometry counts and zero external image
inputs. The exact source dependency closure is in `source_freeze.json` after QA.

## Reuse and provenance

The four local Python files are new. They use the immutable native drawing
primitives from `opening_r01/native.py` and the immutable transform, interpolation
and projection helpers from `origin_drop_r01/support.py`. Actor anatomy and
facial landmarks were authored for these camera views. No frozen actor scope was
edited and no earlier office implementation was imported.

The environment uses a few batched meshes, vertex pigment and native procedural
noise. Actors use native tessellated paths and ink ribbons. Per-frame scene
construction regenerates these small batches from reusable functions; it does
not create objects for each mark or pixel. The view drawings remain native mesh
surfaces in the saved Blender scene.

## Quality status

**Candidate; zero approved frames.** G1/source likeness remains HOLD. The new
office has source-directed perspective and furnishings, but its spatial rhythm,
painted lighting, window reflections and damage details are not an exact match.
Hero anatomy, facial likeness, cloth shading and the rapid camera orbit remain
HOLD. No final full-110 temporal acceptance is claimed from canaries.

Actual native review evidence and its exact coverage are recorded under
`output/opening_officebreach_r01/visual_review_freeze.json`. The two camera spaces,
separate stroke subpaths, shoulder rim attachment, source impact contour and
ceiling/feet anchor were checked from rendered images during authoring.
