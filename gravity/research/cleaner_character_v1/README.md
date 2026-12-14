# Reusable elderly cleaner — native asset, gates open

Frozen source:
`edd8bd1db9d57ddb7a9d1d4a8c13d33fdacf748c0a7aaca1f8716c80ec678c4e`.
The complete runtime closure contains ten files, including the existing V1
native vector emitter, NPR materials and analytic fixed-link IK helpers.
The old hero's geometry is not used as the cleaner.

This is a source-specific asset ready for scene integration and actual
GitHub risk renders. It has not received an appearance, contact or continuous
motion pass. The six verified poses are rig demonstrations, not fitted
reference poses. **G1, G2 and G3 remain false.**

## Interfaces and world convention

```python
import research.cleaner_character_v1 as cleaner

actor = cleaner.build(
    scene, collection,
    root_transform=None,  # translation/rotation placement matrix
    scale=1.0,            # uniform actor scale
    head_radius=0.22,     # local half-height of bald cranium
)
receipt = cleaner.pose(actor, controls, frame=8316)
```

The actor uses metres, Z up and local front −Y. `actor['root']` owns scene
placement and uniform scale. Pose controls and returned joint coordinates
are in actor-local coordinates; use `root.matrix_world @ joint` for world
coordinates. The nominal head top is about1.70m in the default pose; this is
an authored starting scale for camera fitting, not recovered source anatomy.

The returned mapping includes `root`, `rig`, `joints`, `parts`, `head`,
`mop_root`, `mop`, `rest_lengths` and the asset collection. `parts` contains
coat, sleeves, hands, details, legs, head and mop groups.

| Pose control | Meaning / default |
|---|---|
| `lean` | Fixed-length spine/neck forward angle in radians; .18 |
| `mop_bottom` | Mop-root local position; (−.15,−.40,.025) |
| `mop_direction` | Pole-axis direction; (0,0,1), normalized |
| `grip_upper` | R-hand grip distance in metres along the pole;1.08 |
| `grip_lower` | L-hand grip distance in metres along the pole;.82 |
| `grip` | Finger joint-angle interpolation from open0 to curled1 |
| `head_view` | `front`, `source_front`, `profile_left`, `profile_right` |
| `head_yaw`, `head_pitch`, `head_roll` | Optional local head angles in radians |
| `blink` | Current discrete native eye state: open below.5, closed otherwise |

`pose` returns maximum actual bone-head error, maximum actual link-length
error and per-wrist target-clamp distance. Unreachable wrist targets are
clamped by the existing V1 analytic IK helper and reported; bones are never
stretched. All finger phalanx lengths and MCP offsets are fixed. The palm
surface has rigid ownership of its actual hand bone.

The pose API places the head at the actual neck-tail target and bakes its
native transform when a frame is supplied. Arbitrary later edits to bones
outside this API do not automatically refit the head or the mop sockets.

## Standalone head

```python
head = cleaner.build_head(scene, collection=None, radius=.22,
                          root_transform=None, view='front', style=None)
cleaner.set_head_view(head, view='profile_left', frame=8316)
```

`head['root']` is placement; `head['orientation']` is the local view control.
The mapping also exposes its objects, skull, nose, hair, materials and
expression controls. Profile-left rotates local front by−90° aroundZ.
The optional style dictionary accepts `palettes` and `light_direction`.
The frontal peek can reuse the complete head behind a real sill so physical
occlusion hides the lower face.

The head is a native three-dimensional bald skull and tapered jaw with a
protruding nose, forward/outward-facing ears and a rear horseshoe hair band.
White brows, eyes, age spots and wrinkles use the existing V1 native vector
emitter, subdivided and lifted onto a common curved skin support. Ear detail
follows its actual curved ear surface. There is no source texture, raster
mask, compositor character card, generated image or external model.

## Coat, hands and mop

The olive work coat uses a closed, shaped torso and continuous two-link
sleeves. It includes lapels, a rolled dark turtleneck, blue underlayer,
buttons, pockets and distinct sewn repairs: a large ochre elbow patch,
smaller frayed cuff repair, and dark blue outer shoulder patch. Patches and
stitches follow curved cloth support and their actual bone owner.

Each hand has a rigid palm, four three-link fingers and a two-link thumb,
with native skin surfaces and small nails. Finger curl changes link
directions while preserving length. The pole and the two grip frames share
one configurable axis. This defines an interaction system; it does not
certify skin/pole contact or absence of all interpenetration. Those checks
and the source-specific gesture still need the integrated scene evidence.

## Native verification

Blender4.3.2 built, posed, saved and reopened this exact source with
`use_scripts=False`. Six demonstration keys exercised forward lean, grip
height, head view, finger curl and eye-state changes. All evaluated native
geometry/transform hashes, all45 bone matrices and visibility states were
exactly equal after reverse-order saved replay.

The maximum bone-head target error is below0.67µm; the maximum link-length
error is below0.21µm. Both wrists have zero target-clamp distance in all six
demonstrations. There are45 bones and276 listed part objects, including127
head objects. The runtime has zero image inputs and made zero local render
calls. `native_build_receipt.json` records exact values, source closure and
saved-scene SHA256. The native blend remains outside git.

`verify_native.py` is a build-only fixture; it has no camera or render call.
`source_identity.py` works in ordinary Python. Do not add new Python files
or edit this frozen folder while an integrated render binds its identity;
use a separate revision for later changes.

## Remaining work

The corridor owner must fit root placement, uniform scale, actual native
head bounds, shoulders, hands and mop to the source camera. Current default
controls are not source tracking. A complete60-pose forward performance,
the reverse shot, continuous eyelid deformation, gesture and contact checks,
source-specific light response and direct visual comparison remain open.
The intended coarse facial states exist; no continuous blink is claimed.

The six original source frames remain private. Their hashes and observed
features are recorded in `source_observations.json`; they are never opened
by the runtime asset builder.
