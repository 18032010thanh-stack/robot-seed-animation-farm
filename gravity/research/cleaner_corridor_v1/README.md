# Cleaner corridor — native scene candidate, actual-image gates open

This candidate covers the elderly cleaner's forward corridor shot,
**PART05_002, F8316–8375**, with the frozen reusable cleaner rig integrated
into one physical corridor. The same environment also has camera keys for
**PART05_004, F8398–8436**, but the reverse cleaner and foreground child
are not staged. Reverse output is restricted to explicitly labelled
environment diagnostics. The intervening frontal child shot, F8376–8397,
belongs to the existing independent chamber-window entry and is excluded.

No native image of this integrated candidate has yet been reviewed. There
is no appearance, interaction, motion or final-delivery pass. **G1, G2 and
G3 are false.** The first actual GitHub canaries are F8316, F8356 and F8371,
including the cleaner. An actorless environment cannot replace these shots.

## Frozen native evidence

Runtime source identity:
`9bc589a84dfc098443411c4bfaf42f1159d522ac6b9bd8c6a525b4970318c104`.
The 18-file closure passed a Blender 4.3.2 build/save/reopen in 80.115 s,
with zero local renders. All 99 native object/bone/camera/visibility states
have zero replay error. Every scene-owned mesh, curve and vertex-group
fingerprint is exactly equal after reopen, including hidden objects. All
evaluated cleaner vertex arrays at the five primary keys are byte-identical;
their maximum coordinate difference is zero. The saved blend SHA256 is
`1eaddb55ffc546b8ba6fe54ae91522ebfc44a6b5681d6a6065558681870c0070`.

The static fingerprint excludes 75 unused construction curves left after
the frozen cleaner converts sewn stitches into retained native meshes.
Blender correctly omits those zero-user curves on save; every live stitch
mesh is included. Ordinary hidden objects use canonical parent/basis
composition to avoid a stale draw-matrix cache. Their visibility is not
changed. Visible objects use their actual evaluated world matrices, and
the geometry hashes retain strict equality gates.

The scene has 373 mesh objects, 62,675 mesh vertices, 35,301 polygons and
1,261 curves. Forty-six camera implementation probes within a one-frame
overscan agree with the frozen perspective construction to 0.000916 px.
Fifteen extreme off-screen probes are reported separately, reaching
0.06864 px at positions over 20,000 px outside the reverse image. None of
these implementation checks removes the source camera residuals below.

The fixed-link rig has zero wrist target clamps and maximum link-length
error 0.244 µm across the 60 staged poses. The actual head remains too
narrow: the maximum lateral bound residual is **31.65 px per side** at
F8356, approximately 63.30 px in total width. The native source-grip
projection residual reaches 14.63 px. Source-clipped later grip heights
use disclosed adjustments up to 35.08 mm along the rigid shaft; these are
authored assumptions, not observed contact passes. The constant shaft is
2.03836 m long in the construction gauge. Its endpoint reaches the glass
plane at F8371, but is still 30.99 mm away at F8367 when the authored
attention cue begins. The cue's timing and interaction remain unapproved.

`native_build_receipt.json` preserves all per-frame diagnostics, exact
hashes and open gates. The runtime, camera and staging are frozen pending
the first actual GitHub images; no further fit or art change is included.

## Source observations and common-world camera

Seven exact private source keys were inspected: 8316, 8341, 8356, 8371,
8398, 8416 and 8436. They establish the circular vault, recessed observation
aperture, visible blue chamber, long corridor, bench, small cup, open bin,
wall display, distant door/light and the cleaner's changing head view.
F8341 adds the intervening turn toward the glass, including the rear hair
band. Source images remain private analysis evidence; the native runtime
has no source-image input.

`camera_fit.json` freezes a bounded sparse fit of a common physical world
and ordinary perspective cameras. `fit_camera.py` records the offline
construction method; it does not load images and is not a runtime
dependency. The first camera height and focal length fix an arbitrary
metre-scale gauge. The world has Z up, the corridor runs along +Y, the left
wall is X=0 and the floor is Z=0. The corridor is approximately 3.227 m
wide, 3.490 m high and 24.936 m to the end wall in this gauge.

The aperture spans Y=0.997–2.582 and Z=1.020–2.228. Its jambs, lintel and
sill have real depth. The glass lies at X=−0.248, within the 0.26 m reveal;
the visible chamber continues to X=−2.0. One pane owns the diagonal
highlight geometry in both camera families. Camera motion changes the
projected wall shapes; the walls do not independently move in image space.

The vault is one physical circle with a fixed wall center, concentric
rings, radial construction, panel seams, rivets and native paint loss.
It retains a **29.34 px maximum primary anchor residual** at 1080p,
concentrated in the first source vault contour. The reverse fit is weaker,
with a **43.14 px maximum residual** and sparse approximate observations.
These discrepancies are explicit open composition risks. No independent
screen ellipse, image warp or per-frame wall distortion conceals them.

| Source key | Primary anchor RMS, px | Primary maximum, px |
|---|---:|---:|
| 8316 | 9.53 | 29.34 |
| 8341 | 8.33 | 24.94 |
| 8356 | 5.20 | 14.40 |
| 8371 | 5.23 | 16.61 |

The existing frontal child entry uses a separate recovered construction
gauge. The observation window's cross-cut dimensions and continuity have
not yet been reconciled. That remains an integration task after actual
forward images, rather than a claimed common-scene validation.

## Native environment and asset reuse

`environment.py` builds connected walls, floor, ceiling, the actual
observation hole and room, the circular vault, bench with two supports,
hollow cup and handle, open bin, secondary leaning shaft, worn paneling,
doors, display and distant light. Native polygons and curves own chips,
grooves, screws, scratches and small floor fragments. Procedural noise
adds world-space material variation without image textures.

Lighting combines actual area/point emitters, a common world-position warm
color field and source-observed stylized pools attached to ceiling-fixture
floor positions. Reflection bands remain on the glass. These are authored
V1 illustration methods, not a recovered optical light solution. Color,
opacity, wear density and the actor's response still require actual images.

The generic 3D mesh/polyline constructors come from the frozen V1 mountain
module. The cleaner is the frozen native asset
`edd8bd1db9d57ddb7a9d1d4a8c13d33fdacf748c0a7aaca1f8716c80ec678c4e`,
with a 45-bone fixed-link rig, actual bald head/rear hair/nose/ears, coat
repairs, articulated hands and a handheld mop. Its source package is not
modified. `actor_staging.py` owns source-specific placement and pose keys.
The adapter's head projection, hand-target clamp and mop/glass diagnostics
are preserved in the native receipt.

The small late glass accent is native curve geometry on the actual pane.
Its Y/Z position follows the real upper mop endpoint. The signed endpoint
distance to the pane is reported; an accent does not certify physical
contact. Gesture timing, exact impact meaning and audio remain open.

## Interfaces

```python
from research.cleaner_corridor_v1 import environment, actor_staging

state = environment.build(scene)
actor, receipts = actor_staging.build_and_bake(scene, state)
```

`state` exposes `collection`, `camera`, `world`, `world_window`, `floor`,
`shell`, `vault`, `props`, `lights`, `ray_to_plane` and `window_point`.
`world_window` includes the glass object, the real plane coordinate,
aperture bounds, frame objects, highlight objects and chamber depth.

`ray_to_plane(frame, u, v, axis='Y', value=2.20)` intersects a **full
1920×1080** design ray with a real world plane. It rejects intersections
behind the camera. It is a sparse stage-placement helper, not a geometry
trace of source pixels. `window_point(u,v,depth=0)` maps normalized
aperture coordinates to the shared world: u runs near-to-far in Y and v
runs bottom-to-top in Z. The actor's frozen API uses Z up and local forward
−Y; its parent owns stage translation, yaw and uniform scale.

`entry.py` bakes all 99 environment keys and all 60 primary actor states
as native animation. Unstaged actors are hidden during the reverse family.
Saved replay uses `use_scripts=False`, without a Python frame handler.

## Build, identity and dispatch

`source_closure.json` pins all native runtime dependencies. `entry.py
--source-id` recomputes that identity in ordinary Python and rejects a
changed dependency. The frozen package's own closure remains intact.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cleaner_corridor_v1/entry.py -- \
  --start 8316 --end 8316 --out /tmp/cleaner-build \
  --save-scene --build-only
```

The build saves the blend, reopens it and checks object/bone transforms,
visibility and camera lens over all 99 states. It also compares native
mesh/curve/weight geometry and evaluated skinned actor geometry at five
primary keys. Aperture ray probes test that opaque shell geometry does not
block the room, and camera projection probes test that Blender implements
the frozen construction. These are implementation checks, not visual gates.

Actual image rendering is allowed only inside GitHub Actions. The same
entry accepts contiguous forward ranges through 8375. A reverse range
additionally requires `--diagnostic-environment-only` and remains labelled
incomplete. `controller_proposal.json` provides the three first canaries;
the root agent alone owns dispatch and publication. Render-time estimates
are conservative and unbenchmarked until the first actual artifact exists.

## Remaining validation

Actual source/native comparison must judge composition, vault ellipse,
aperture reveal, head silhouette, turn, expression, coat deformation, grip,
pole clearance, glass accent, illumination and continuous motion. A fixed
rig length, successful saved replay or completed workflow does not satisfy
those checks. Reverse actor staging, the frontal child cross-cut, audio and
final assembly are outside this bounded candidate's completed work.
