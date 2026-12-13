# Cup steam and warm rim — private native candidate

**Status:** a standalone implementation for source frames7954–7994. It is not part of frozen R04 and has no render or motion approval. No project source file was changed.

## Source evidence

The41-frame,30fps clip `private_qa/gravity_cup_reference.mp4` was decoded. Nine synchronized bowl crops were inspected at7954,7958,7962,7966,7970,7974,7980,7986,7994; the contact sheet is `source_temporal_crops.jpg`. These are private source evidence, never renderer inputs or claimed render results.

| Source interval | Visible observation | Implementation consequence |
|---|---|---|
|7954|No clear bowl steam or bright mouth glow.|All steam/rim opacity is exactly zero at7954.|
|By7958|Warm bright upper/right bowl edge and faint pale upward streaks emerge.|Smooth onset to an emerging state at7958; exact onset7955–7957 remains uncertain.|
|7962–7974|About2–4 thin, nearly vertical pale streaks of differing height; very little curl.|Four small native3D curve streams. No fluid/smoke simulation or broad cloud.|
|7974–7994|Streak visibility/height varies while the bowl is lowered toward the chest; soft warmth spreads across hands/lower face.|Keep stream phases deterministic and bind them to the real bowl. Broad haze is a separate optional effect, disabled initially.|

The observations do not identify the original authoring tool or prove physical steam dynamics. Stream phases, exact opacity, widths and hidden emitter positions are reconstruction choices. Source compression and changing occlusion prevent exact line tracking from these sparse crops.

## Default candidate

Five rendered curve objects only: four tapered steam wisps and one warm mouth-rim highlight. A single empty parents them to the actual bowl root. The existing bowl, materials, camera and compositor are not modified.

- Steam base locations use the bowl's real `steam_origin` landmark. Their small horizontal offsets are within the open mouth.
- Wisps rise along worldZ. Bowl tilt is compensated in their local control points; there is no camera-facing basis or image-coordinate mask.
- Heights are approximately0.26–0.36m, plus a short rising offset; maximum radius is about0.0016m. These dimensions target the observed thin line language and require render comparison.
- Each stream fades to zero before its rising cycle wraps, preventing a visible line from jumping down. Slight side wander is only0.0028m.
- The rim path is derived from the actual highest vertex ring of the bowl mesh, inset0.004m and raised0.0015m. It follows the native faceted mouth rather than a traced screen contour.
- Surface materials use camera-only transparent/emission mixing and native geometry. Their warm colors are converted once to scene-linear RGB.
- Opacity is exactly zero at7954 and has an authored emerging envelope at7958. Intermediate onset and peak alpha are not claimed as measured source values.

This reuses the retained V1 primitive construction used by native curves and transparent analytic graphics. It does not reuse an unsupported screen-coordinate anatomy method.

## Optional local haze

`haze_enabled=False` by default, as requested for the first proof. The optional implementation is one closed, soft emission-volume ellipsoid around the actual bowl, with a radial field that reaches zero at its boundary. It has no scattering, absorption, fluid cache or reference texture, and emits only along camera paths. It is an intentional NPR additive haze, not recovered photometry.

The default leaves this disabled because CPU16-sample volume cost/noise needs an actual benchmark and broad haze could obscure unresolved hand geometry. The candidate makes no speed or image-quality claim for this optional volume.

Blender's4.3 manual documents emission into the Material Output Volume socket and the need for closed outward-facing manifold volume boundaries:

- [Emission shader](https://docs.blender.org/manual/fi/4.3/render/shader_nodes/shader/emission.html)
- [Mesh volumes](https://docs.blender.org/manual/nl/4.3/render/materials/components/volume.html)
- [Cycles volume settings](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/volumes.html)

## API and integration boundary

```python
from cup_fx import build_cup_fx, set_frame, bake_cup_fx

fx = build_cup_fx(scene, bowl)  # bowl is the real build_bowl() return value
bake_cup_fx(fx, cup_state)      # always full7954--7994 scope

# Optional when driving the scene procedurally:
set_frame(fx, cup_state(frame), frame, keyframe=False)
```

The scene driver remains responsible for baking the external bowl parent's poses across41frames. The FX module does not mutate that parent. `bake_cup_fx` rejects partial key ranges, keys all41FX states, and hides its own objects outside7954–7994. It does not claim that the rest of the scene is fully animated.

Root should integrate only after reviewing the R04 actual frames, then render a small risk set7954/7958/7969/7974/7994 before a full41-frame motion clip. Preserve the same candidate parameters and completeFX bake for every chunk.

## Gates

1. **Structural:** no image nodes; five default rendered objects; parent binding correct; full41-frame curves/material inputs; zero initial opacity; hidden outside scope; no key-wrap jump at nonzero opacity. `check_build.py` verifies these without rendering.
2. **Image:** compare real renders against source. Check thinness, visible stream count, no opaque tubes, rim seated on the bowl and no glow concealing hand defects. Optional haze stays off for this gate.
3. **Motion:** inspect the complete41-frame clip for line pulsing, attachment, slope during camera/bowl motion and restart popping. Current deterministic phases are candidates, not approval.

`cup_fx_build_only.blend` is an editable bowl/FX test fixture only. It contains no actor, source backdrop or final-film result and was never locally rendered.
