# Gravity V1 RISE R11 — shared neck and shoulder section

This is an isolated continuation of the integrated R10E V1 illustration,
not AI V2 and not a new character system. The baseline production files
remain unchanged. The candidate preserves the R10D head track, all limb
controls, the R10E front hem and finite underside return, camera, contact
bank, floor and room. `validate_native.py` verifies the protected source
regions and compares the complete 60-pose hem/return geometry to R10E.

## Why this change

The actual POST_R09 comparison and private original MP4 show two related
problems. The upper neck inset lacks the source's substantial dark outer
edge. The lower shoulder return stays exposed as a bright U at F8066 and
F8070, although the source compresses it into a short weak seam. In R10E
the front/neck and far return also use different anatomical depth domains.

The candidate adds the dark edge using the existing inset contour, then
puts a bounded warm field inside the same native surface. The lower return
compresses using the retained head pose and the actual section's available
height. A common fold-orientation proxy controls its material field and
visible curve length. It is authored view-aware shading, **not** a physical
cloth simulation or a measured hidden surface normal. There is no table of
frame-specific light intensities. The neck, front and far cloth return use
one body support domain; the far sleeve keeps its separate arm support and
owns its visible occlusion edge.

## Execute through the retained controller

Use `entry.py` in place of `build_volume.py`. The command-line contract is
unchanged. Always include `--shot rise --art-profile hybrid_rise`:

```text
blender -b --python research/rise_r11_art/entry.py -- --shot rise --art-profile hybrid_rise --start {start} --end {end} --out {out} --save-scene
```

`entry.source_id()` supplies the native source hash. `entry.source_closure()`
lists the complete retained runtime plus the isolated candidate and entry.
The controller must include those paths in its frozen dependencies. Only
actual rendering in GitHub Actions is allowed; `--build-only` remains
available for local geometry/animation checking.

First risk request: **8058, 8066, 8070, 8098, 8099, 8107, 8108**. Compare
them at identical source frame numbers against R10E and the private source.
The sparse proof is not full motion. If the visual repair improves those
keys without regression, render the continuous range **8058–8117** using
this exact candidate and review facial timing, return occlusion, contact,
chalk/bones, x50 and particles. Late F8117 must be included in that review.

## Validation and limits

`validate_native.py` checks all 60 section states, unchanged hem geometry,
native skin binding and saved `.blend` pose/visibility replay at the seven
risk keys. It makes zero render calls. R10E has a retained covered crossing
in its neck closing cap; the contour comparison reports that baseline
condition and rejects additional crossings instead of calling every
polygon clean. Actual rendered ownership remains a visual QA requirement.

No G1, G2 or G3 approval is conferred by this folder. No source images,
source audio, font or external asset is a render input. The 60-frame RISE
shot remains only one validation route within the required 34,015-frame film.
