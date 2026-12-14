# Final plaza environment V1

**Frozen environment diagnostic, not a complete scene or approved image.**

The existing source map identifies three different ending shots:

| Source frames | Existing shot | Actual content | This module |
|---|---|---|---|
| 33774–33853 | PART16_046 | Portrait facades, rising broadcast static, fountain | Not implemented |
| 33854–33893 | PART16_047 | Injured Daybreak, protagonist passing in foreground | Not implemented |
| 33894–34014 | PART16_048 | Rear climb and final plaza pullback | Native environment diagnostic only |

The original MP4 identity is
`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.
Source observations were made at33894,33915,33930,33945,33960,33990 and34014,
using the already established shot map. The actual final picture remains34014;
no endcard, invented final picture or range beyond that frame is implemented.

## Native construction

`environment.py` reuses the frozen V1 OFFICE mesh/material/contour vocabulary.
It builds finite facade shells in the observed layout: one broad front office,
one short distant upper block, a folded illuminated right tower, the densely
gridded cropped right tower and a small left-edge building. Window openings,
sills, beams and the small source-visible background silhouettes are geometry.

The crater has a closed dark earth bank, branching fracture surfaces and
nineteen separately owned closed concrete solids. The left tan tree uses the
observed forked trunk and six irregular authored crown lobes with native marks.
The discarded laughing sun emblem has native rays and facial detail. The small
aircraft, red indicator and white lamp are geometry; Blender's compositor
derives optical glow/rays only from the native rendered lamps. Sparse falling
rain and a physical perspective camera are baked on the global source timeline.
Cloud masses and sky have finite world geometry. No image texture, reference
pixel, AI image, raster backdrop or custom image renderer is present.

All art is a first construction candidate. Native geometry does not establish
similarity, graphical quality, acceptable movement or a scene pass.

## Exact build evidence

| Property | Verified result |
|---|---|
| Native source SHA256 | `2d7cac21b6882a311b8ebce87bd058722220140575c1a245d01215e9ca5eae6a` |
| Source closure | `source_closure.json`,9 declared dependency files |
| Blender | 4.3.2 |
| Build / save / reopen duration | 1.2661 seconds |
| Baked / replayed source frames | 121,33894–34014 inclusive |
| Save/reopen maximum transform/lens error | 0.0 |
| Native mesh digest after reopen | Unchanged |
| Mesh objects / vertices / polygons | 87 / 54,075 / 13,994 |
| External image inputs / image texture nodes | 0 / 0 |
| Local render calls | 0 |
| G1 / G2 / G3 | All false |

The exact build receipt is `native_build_receipt.json`. The native scene is
stored outside tracked source in
`outputs/volume-2d7cac21b6882a31/city_plaza_34014_34014_animated.blend`.

## Diagnostic boundary and open work

F34014 is the first useful environment render target. F33960 is a second
optional diagnostic after reviewing34014. Their manually defined camera
anchors have maximum residuals of0 and7.83 pixels respectively; zero at the
construction view follows directly from the construction and is not quality
evidence. The early close view33894 has maximum residual188.53 pixels and RMS
136.20 pixels. **It is not acceptable as a matched camera.** No further camera
refit is proposed before actual native images are reviewed.

The protagonist, climb/contact effects, precise final occlusion and the
intermittent inset corners remain missing. The preceding Daybreak, fountain
and broadcast events remain completely outside this implementation. Source
geometry, windows, crown art, fracture topology, color and glare all require
actual image comparison. An environment render cannot be substituted for the
full scene or included as approved final-film coverage.

## Entry and proposed dispatch

Local build only:

```bash
blender -b -t 2 --python-exit-code 1 --python research/city_plaza_v1/entry.py -- --start 34014 --end 34014 --out /tmp/plaza-build --save-scene --build-only
```

The equivalent GitHub runner command omits `--build-only`. Rendering is guarded
by the real `GITHUB_ACTIONS=true` execution environment. Native playback after
save/reopen uses only `scene.frame_set`, never a live construction/render-time
pose callback. Output images use `frame_034014.png`; receipts retain the global
source frame and the environment-only diagnostic label.

`controller_proposal.json` is a standalone proposal for one34014 key. It is not
installed into the shared controller, dispatched, or a claim of a measured
render duration. The root agent owns queue selection and dispatch.
