# CUP F7975 — frozen native diagnostic in the production scene

**Scope: one authored source frame, 7975. G1/G2/G3 remain false.**

This entry exposes the first rigid-palm frame that passed raw/subdivision
triangle-crossing checks and saved Blender replay. It does not render or
approve the still-invalid frames 7962/7969, and it does not create a
41-frame animation claim.

## Exact retained geometry

The `snapshot` directory contains byte-exact copies of the geometry/native
bridge used for the preserved F7975 proof, plus its original parameter and
native receipts. The prior isolated scene has SHA-256
`dc6e975ea7f1cbf4d1102e2d8b60cd58c8c0e6e73b3f2f6d004a0337da3f335a`.
Its model has 23 controls per hand, a rigid MCP chart, fixed digit lengths,
fixed 0.62/0.49 m arm links, and the original 0.72 arm-sweep tension.

`load_snapshot.py` resolves both absolute and relative candidate imports
to these preserved bytes. It never executes the current mutable CUP
constraint-study modules. `source_closure.json` checks the complete V1
production and retained candidate source closure before a build starts.

The entry rebuilds the isolated frozen anatomy, then constructs the real
production CUP room through `build_volume.build_scene`. It applies the same
frozen controller/skin to that scene and compares **all evaluated vertices
and exact polygon topology** of the head, two hands/arms and bowl, all pose
bone matrices, the actor root and camera. It refuses rendering when any
protected numerical difference exceeds 0.01 mm. The full scene is saved,
reopened and compared again. No reference image or raster mask enters the
scene.

## Production integration

The real chamber, hatch/aperture, kinematic garment, native contours,
materials, lighting, steam and haze are present. Two isolated process
adapters apply the already-preserved bowl geometry before FX construction
and select the frozen full-parent FX implementation. They do not edit
production source files. Bowl-dependent light/FX controls are keyed after
the final bowl pose. The head keeps the existing pre-relief artistic normal
field for camera-color shading while its physical geometry stays unchanged.

After baking, the entry uses native frame evaluation and saved replay only;
it does not call the ordinary pose driver over the frozen controls. All
scenes, including the native foreground steam scene, use Cycles CPU,
16 samples, 1920 × 1080, 30 fps.

## Output and controller

The script supports the existing render controller and native checkpoint
archive conventions:

```bash
blender -b -t 3 --python-exit-code 1 --python research/cup_7975_canary_r10e/entry.py -- --start 7975 --end 7975 --out PATH --save-scene
```

Rendering is allowed only when `GITHUB_ACTIONS=true`. The local native
check adds `--build-only` and does not call a render operator.

Outputs are `frame_007975.png` in the controller output folder and
`outputs/volume-<source-id-prefix>/F007975.json` plus
`cup_7975_7975_animated.blend`. The receipt explicitly marks the one-frame
scope and new visual review requirement. `controller_proposal.json` and
`request_proposal.json` are concrete opt-in proposals; they do not replace
the currently running render request.

## Limits to retain during review

- A successful native render is not a source-similarity or motion pass.
- The head is the shared approximately 63 mm illustrative relief profile,
  not an approved generic 3D head.
- The two middle finger pads in the saved F7975 mesh have minimum native
  bowl gaps of 3.72–4.81 mm; only 38–50 evaluated vertices per patch lie
  within 6 mm. This is measured support coverage, not a claim that the
  complete hand pose matches the source drawing.
- Peer analysis found the retained 0.72 sweep field can have offset-fold
  risk between coarse sections even though this specific rendered native
  subdivision mesh has no proper crossings. The alternative 0.90 sweep
  is a separate candidate and is not silently substituted here.
- F7962/F7969 and continuous CUP motion remain blocked. No other part of
  the full 34,015-frame final is approved by this diagnostic.
