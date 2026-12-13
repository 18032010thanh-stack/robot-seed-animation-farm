# V1 RISE hybrid candidate — R10 branch of the approved foundation

This is an isolated implementation candidate for the approved specification's
hybrid representation. It does not change the current volumetric runtime.
The checked implementation is `gravity/volumetric/illustration.py`; the local
`rise_hybrid.py` is a research import shim. The production driver now provides
the explicit opt-in `--art-profile hybrid_rise`; its default remains `volume`.
Importing the module does not activate it. `--art-frames` accepts a comma-
separated list of native illustration states and defaults to the requested
render range. The driver rejects render frames without a corresponding art
state and rejects using `hybrid_rise` for CUP.
The source lineage is **V1 R11 + R10C authored art corrections** in
`character_native.py` and `head_native.py`, using the retained V1
`native_canvas.py`. R10C repairs the shared neck/sleeve closing contour,
cloth force marks and lower-left head shadow boundary. Baseline source and
the scoped correction receipt are retained in `../rise_art_r10c/`.
No reference frame is sampled as a texture or output.

## What the 3D construction actually does

The existing 58-bone actor supplies the pose, world-space head/limb locations,
anatomical front depth and semantic skin weights. The actual rig's projected
delta from its authored pose is applied to the drawing before binding.
Each artwork vertex is then inverse-bound to the current pose and receives
an actual Armature modifier. Editing the forearm or head bone deforms the
visible illustration without rebuilding it. Parent attachment alone would
not satisfy this contract.

The existing R11 semantic drawing domains determine skin ownership. A hand
does not acquire a projected knee's weights merely because their drawings
overlap. An opposing-bone blend below determinant 0.08 receives a dominant
anatomical owner at the corrective seam before inversion. The three risk
poses retain maximum absolute bind coordinates below 2.461 m; an 8 cm
forearm edit moves no art vertex more than 7.96 cm.

A shared nonplanar support surface is sampled in the calibrated perspective
camera. The drawing triangles are clipped to its common facets. This keeps
the original native painter order while lifting different character regions
to different depths. The original UV layers, including the guarded unsigned
distance fields, remain attached to the same art. Small camera translations
produce differential parallax. Native room geometry and the foreground bank
can occlude these surfaces in the same scene and depth pass.

The construction actor is hidden only from camera rays. Its rig and available
shadow/contact support remain. The native illustration materials retain V1's
authored shading and line hierarchy. This is a bounded illustrated 3D
representation for the known RISE view, not a newly inferred all-angle body.
Large new camera rotations require corresponding authored drawings.

## Preserving motion and the handoff artifact

R11's source-specific clean-up corrections vary over F8058–8117. The candidate
embeds each native vector state with constant visibility keys; the 58-bone
rig retains its native animation. No geometry is rebuilt during playback.
All states are bound to that rig rather than parented as an inert overlay.

`build_candidate.py` explicitly keys the root transform before pose evaluation
and subsequently checks the world root matrix and world head at every source
frame by calling only `scene.frame_set`. With `--save-scene`, it reopens the
saved `.blend` and repeats the checks without any pose or drawing callback.
This covers the root/action evaluation issue found in the first R10 CUP run.

## Commands

Production driver example for one actual risk frame while retaining all
three risk states in the native artifact:

```bash
blender -b --python gravity/build_volume.py -- \
  --shot rise --start 8058 --end 8058 \
  --art-profile hybrid_rise --art-frames 8058,8087,8117 \
  --out outputs/rise-hybrid-risk --build-only --save-scene
```

Remove `--build-only` only on GitHub Actions. A three-key native art artifact
does not constitute complete 60-frame illustration or full-scene animation.
The retained R11 source is the baseline; the two drawing files now include
the recorded R10C corrections. The lifting/binding system retains those
authored contours instead of changing them during projection.

Geometry, area/UV preservation, genuine forearm-edit and camera-parallax
proof at three source poses, with **no image rendering**:

```bash
blender -b --python gravity/research/rise_hybrid_r10/check_candidate.py -- \
  --out outputs/rise-hybrid-native-proof --frames 8058,8087,8117 --save-scene
```

Actual chamber native build and saved-scene animation check:

```bash
blender -b --python gravity/research/rise_hybrid_r10/build_candidate.py -- \
  --start 8058 --end 8117 --frames 8058,8087,8117 \
  --out outputs/rise-hybrid-keys --build-only --save-scene
```

On GitHub Actions only, remove `--build-only` to render the three source keys.
After source comparison, omit `--frames` to render all 60 contiguous frames.
The script refuses image rendering outside GitHub Actions.

## Driver API and checked resource cost

After the driver's existing native rig/camera bake:

```python
from volumetric.illustration import bake_illustration, verify_native_animation

state = bake_illustration(
    scene, camera, actor, frames=[8058, 8087, 8117],
    pose_callback=lambda f: existing_scene_setter(f, keyframe=False),
)
verify_native_animation(state, scene)
receipt = state['receipt']
```

The callback receives a source frame and must finish the actual rig pose.
It may reuse the existing scene/face/camera setter. If omitted, the module
sets the preserved RISE actor pose itself. It hides only the construction
actor, its face meshes and owned outline shells from camera rays. Room,
foreground bank and chalk FX remain visible. Freestyle is disabled to avoid
drawing the hidden construction hands over the retained R11 illustration.

The initial R11-baseline three risk art states contained **290 objects, 263,742 vertices and 87,914
triangles**. A native API run measured **11.18 s** for those states and a
**305 MiB process peak** without the room. Baking all 60 rig frames, building
the three art states, saving and reopening the native scene took **13.58 s**.
The reopened artifact passed all 60 root-matrix/world-head checks; only the
three requested art states are visible. These are geometry/animation checks,
not image or motion-quality approval.

`native_geometry_receipt.json` records direct contour-area conservation,
evaluated reprojection, armature-edit response and camera-parallax proofs for
the three actual source poses. `risk_bake_native_receipt.json` records the
production API and saved-artifact checks. No local image was rendered.

For a risk request the receipt says `RISK_KEYS_ONLY`,
`full_art_animation_complete=false`, and
`full_scene_animation_complete=false`. All 60 illustration states should be
built only after the actual source-image gate. Approximately 5.3 million
vertices were expected for 60 baseline art states from the measured risk frames;
actual full-shot memory and time have not yet been measured.

R10C geometry counts, final source identities and zero-render checks are
recorded in `../rise_art_r10c/native_geometry_receipt.json`. Its main lineage
and art-fit limitations are in `../rise_art_r10c/candidate_receipt.json`.
These supersede the baseline counts for the corrected candidate and do not
constitute an image or motion-quality PASS.

## Required visual gate

Native rig/projection checks are not visual approval. Review the actual GitHub
F8058/F8087/F8117 images against the exact original source and R11/R10 evidence.
Check silhouette, garment/leg/hand overlap, neckline, line hierarchy, face,
world/ground occlusion and illumination together. Then review the complete
60-frame motion, including the observed load beats and all frame transitions.
Choose between this hybrid candidate and R10 using that evidence.

The depth field, hidden anatomy and cast-shadow support remain estimates.
Perspective interpolation of native UVs over shallow support facets can
introduce small shading differences; the authored contours and UV data are
preserved, but source-image comparison must establish whether they are visible.
