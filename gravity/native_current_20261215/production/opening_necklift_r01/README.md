# Native reach, grip and grin candidate

This source implements global source frames **179–230**, a52-frame diagnostic
candidate. Visual quality is **HOLD**, and no full-film approval is implied.

| Route | Global frames | Native action |
|---|---:|---|
| OPEN_008 |179–196| Chest contact holds, then the shoulder/elbow/hand reach the neck while the view pushes closer. |
| OPEN_009 |197–211| Four fingers move from an open hand to a firm grip; nails, knuckle shadows and tendons move with them. Five compression marks appear at207; the outer four and bead appear at210. |
| OPEN_010 |212–230| The closer two-shot holds the neck grip and changes the hero's grin. |

## Runtime contract

```sh
blender -b -t 3 --python-exit-code 1 --python gravity/production/opening_necklift_r01/entry.py -- --frames 179:230 --out /absolute/output --width 1920 --height 1080 --samples 16 --no-denoise --save-native
```

The adapter may pass an ascending comma-separated `--frames` list. PNG names
are `F000179.png` etc. Each shot builds once per process. Optional native
files are `OPEN008_NATIVE.blend`, `OPEN009_NATIVE.blend` and
`OPEN010_NATIVE.blend`; `NECKLIFT_EXECUTION.json` records execution provenance,
source IDs, source dependency hashes and actual denoising settings.

The only code dependency is `../opening_rooftop_r01/entry.py`. Its freeze hash
is `bb75524fa4b1a32b84deca5dc08776abb58460c15933fae8249f735cc05e831e`.
The remaining dependencies are Blender4.3.2's bundled Python, `bpy`,
`mathutils` and Bfont. No external images, footage, fonts, audio or networks
are used by the production renderer.

## Construction and corrections

The backdrop uses native polygon facades, authored cloud contours, a shader
sky gradient and a slab fracture layout. Characters use native filled curves
and curve-point animation. The reach uses distinct shoulder/elbow contours;
the large grip uses separate finger, nail, palm and shadow components with
authored states197/200/205/211. It is not a static illustration stretched
across the shot. Native parent animation handles the camera-relative change
of body scale and location. Object-index compositor passes control lens
softness from the scene's own render.

Actual canary review identified and corrected stroke-depth protrusion,
head/collar attachment, a foreground shading-plane depth error, and the
visibility of the compression mark's outline before its intended appearance.
All reference material remains private QA evidence outside production code.

## Actual review and residuals

Seven r03 full1920×1080,16-sample Cloud canaries were directly viewed:
179,196,197,205,211,212,230. They rendered in approximately9–13seconds at
two CPU threads with denoising disabled. The final expression revision fills
the hero's eyelid/iris shape; r04 full-resolution212/230 verify that revision.
The scene retains readable contour edges without denoising.

The source and candidate differ in the hero's facial character, body volume,
cloth folds, sky-cloud silhouettes, skyline detail, and the fine anatomical
shape of the hand's knuckles. These are visible fidelity residuals, so the
candidate remains **HOLD**.

Every frame of a52-frame960×540 continuous native render was reviewed in
three labeled contact sheets. The authored arm/finger contours remain
connected through interpolation, and the two cuts occur at the intended
global boundaries196→197 and211→212. This review found an early halo move
during the179–184 body hold. The halo received the matching184 hold key, and
all18 affected reach frames were re-rendered and reviewed.

An exact private source extraction206–210 also resolved the pressure-mark
timing. The corrected206–211 native render was directly inspected: no marks
at206, five from207, and nine plus the bead from210. These are timing
corrections, with no additional style revision. Full-resolution continuous
GitHub output still requires its own artifact review; the current motion
evidence does not change the visual quality HOLD.
