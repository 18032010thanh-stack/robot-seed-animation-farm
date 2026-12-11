# Bar-break interaction and lifter reaction

This module authors two bounded, camera-specific native 2.5D Blender shots from direct viewing of the permitted raw reference. All visible art is manually authored curve geometry, native meshes, or procedural materials. No raw frame, movie, bitmap texture, image plane, automated pixel tracing, or unrelated experiment asset is used. The current team's `lifter_closeup.py` contour/material helpers and `stadium/build_environment.py` procedural material/batch helpers are dependencies.

| Shot | Supported source frames | Native Blender frames | Saved scene |
| --- | --- | --- | --- |
| Interaction | 195–261 inclusive | 196–262 | `interaction.blend` |
| Broken-bar reaction | 262–282 inclusive | 263–283 | `reaction.blend` |

Source frame N is Blender frame N+1. The builder rejects frames outside195–282. It builds one of the two shots, with all temporal state saved as native keys. The impact flash192–194 and subsequent hero closeup283–307 belong to other modules.

## Render

```bash
blender -b --threads 4 --python src/bar_break/build_bar_break.py -- \
  --frame 225 --output /absolute/path/frame225.png \
  --blend /absolute/path/interaction.blend \
  --resolution 1920x1080 --samples 24
```

Use `--frame 272` for the reaction. The same CLI accepts any supported source frame. Rendering is Cycles CPU, Standard view transform, no denoising,30fps. Blender4.3 and the5.0 action-layer API are accommodated.

## Native animation

The interaction includes torso advance, separately deformed shoulder/forearm contours, changing grips and gold cuffs, a bending shaft, a right broken shaft falling against the hero's shoulder, eight independently projected and rotating plate objects, chalk, chips, fading impact rays, field shock rays, dust, and two deforming torn pennants. The hero's angry stance remains near-static as observed; a small measured screen drift is keyed. The lifter's blink/squint timing is approximate.

The reaction includes a native camera push, explicit lowered-head and raised-head contours, eye and eyebrow changes, mouth and teeth shape changes, forearm/hand shifts, changing bent-shaft silhouettes, chipped lower ends, folded airborne scraps, deforming pennants, and chalk granules. The raised-head change is keyed across source269→270; the lowered gaze returns across276→277. No per-frame rebuild or Python frame handler is required for playback.

## Source inspection

Video Tool bounded frames-only review used the raw source reference `sediment://file_0000000032fc8206a4feff07fe2a6916`. The interaction195–261 was reviewed at12fps across the full window; no internal cut was found in those samples. The261→262 boundary and every reaction frame262–282 were inspected at30fps. Source225 and272 were also inspected at full1920×1080. Audio was neither requested nor assessed.

## Scope and limits

This is a manually reconstructed fixed-camera illustration, not a freely orbitable 3D reconstruction or a source-equivalent finished sequence. The actor silhouette, expressions, hands, bar, and plate paths were drawn from observed source poses, with interpolation between those poses. Plate thickness, projection, debris paths, background parallax, facial likeness, chalk sheen, painterly foliage, fine grass and crowd texture remain approximate. The stadium is intentionally modeled as a dense native contour/cell field. The native action is authored across the entire two ranges, but no claim of pixel matching or approved motion fidelity is made.

Full1080p comparison stills are `analysis/bar_break/still_225_final.png` and `still_272_final.png`. Native replay verification is recorded separately in `analysis/bar_break/native_reproducibility.json`.

## Verification completed

Both saved scenes were freshly built at their first source frame. Reopening `interaction.blend` and rendering source225 produced exactly the same raw RGB image as a separate source225 build. Reopening `reaction.blend` and rendering source272 likewise matched a separate source272 build. Both comparisons used1920×1080,24 samples, Blender4.3.2 Cycles CPU, and returned zero differing pixels. The interaction has1,747 objects and the reaction712; both have zero FILE/MOVIE image datablocks.

Full-resolution start frames195 and262 were also inspected. Native-only midpoint/end checks210,235,261 and269,277,282 were rendered at50% resolution and inspected. They confirm that poses, plate positions, facial changes, camera scale, flags, and debris do change from the saved scenes. These checks establish native reproducibility, not source-equivalent motion quality. The opening effect rays are stylized and over-broad, plate-edge thickness and release spacing remain simplified, and the foreground pennant paths differ from the source.
