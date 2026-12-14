# OFFICE R16: source-directed art and environment repair

This isolated Gravity AI V1 route implements the approved Foundation V2.0
and POST_R09 supplement. It preserves the frozen R15 environment source,
camera/three-floor construction, adult staging and C1/RMF arm bundle.
It does not import AI V2 or use reference raster images at runtime.

## Corrections and their observed causes

| Source evidence | R15 defect | R16 implementation |
| --- | --- | --- |
| F313--315 source graphic insert; R15 F315 pair | Regular thin radial lines replace broad uneven brush masses |24 individually authored direction/length/width controls; jagged contiguous masses, secondary splits, sparse tapered accents and paint flecks as native mesh geometry |
| F326 source/R15 comparison | Previous floor slab leaves a black top band after the wipe |Separate existing slab faces from the static architecture and key editorial visibility through F325 and F339; preserve the original slab geometry |
| F330/F332 source/R15 comparison |Right corridor console and its chairs are absent |World-space console fitted to observed F330 worktop bounds, real legs/aprons, two shared native chairs, sparse cup/paper geometry |
| F330/F335 receiver light |Ceiling fan reads as bright uniform gold bars |Muted event pigment and lower native opacity, preserving light onset329/fracture331 and peak receiver colors |
| F316/F354 source pane lines |Many pane lines have the same thickness |Primary/secondary branch widths on the same native window support; preserve original fracture paths and event timing |
| F330 source wall/desk |Flat return-wall and console pigment |Analytic world-surface belt/spill and restrained procedural panel modulation; no image/card covering geometry |

The authored controls are interpretations to be checked against native GitHub
images. No visual improvement or gate pass is claimed by their implementation.

## Runtime

`entry.py` preserves the compatible `--start`, `--end`, `--out`,
`--save-scene`, `--build-only` interface. It builds and bakes all46 source
frames F309--354, installs the unchanged R15 surface bundle, saves/reopens
with scripts disabled, then uses `scene.frame_set` alone. Capture comparison
covers both rigs, arm/cuff/piping surfaces, camera, environment transforms,
shape values, visibility and RGB/value material controls. Source cuts at313
and316 use CONSTANT outgoing keys; motion blur is disabled.

Only a build with `--build-only` may run locally. All actual imagery must
render through the GitHub workflow. The complete19-file runtime closure is
hashed; controller proposals additionally include the closure document.
No existing production file or historical R15 runtime is overwritten.

## Risk review and production gate

The seven-key proposal is F315,316,326,330,332,350,354. Compare exact frames
with source/R15 before selecting the affected range for the next correction.
If major visual regressions are absent, the same entry supports native
continuous F309--354; source cut boundaries must be checked in that clip.

R15 actor pose and head/hand ink ownership, rest-embedded gold piping,
fracture appearance, city/cloud detail and continuous46-frame motion remain
open visual risks. G1/G2/G3 are false. A successful build or workflow is not
a final scene or any portion of the34,015-frame final approval.

All added geometry/pigment is authored project code. Reference frames stay
private; no third-party binary asset is included or newly redistributed.

## Completed native verification

Blender4.3.2 rebuilt the source in26.33seconds, saved/reopened the scene
with scripts disabled, and compared all46 states. Maximum replay difference
was0.0 across rigs, five arm/cuff/piping surfaces, camera, environment,
visibility, shape keys and RGB/value material controls. There are no
external image inputs or image texture nodes. This is a structural/replay
pass only; no local image rendering was performed.

Native source SHA256: `28c51c36e079ae7987e93713b98d5b60246e18e5ab123ce7aa141e37a2795ec2`.
Evidence: `native_build_receipt.json`.
