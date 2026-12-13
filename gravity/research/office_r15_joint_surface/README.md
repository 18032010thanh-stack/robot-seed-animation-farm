# OFFICE R15 stage2 joint surface candidate

This is an isolated V1 continuation on the root's saved stage2 scene with
SHA-256 `f207fadceb043c4b81e68f75cd195682d24385068c0a7998fb254f5a8151a8c3`.
It preserves that scene's skeleton, root staging, camera, hand approach,
materials, section radii, actor timing and visibility. The earlier scene
`635ebc…` and its full46 proof remain in their separate study folder.

## Runtime integration

After the existing OFFICE actor/camera/root Actions have been baked, call:

```python
from research.office_r15_joint_surface import surface
receipt = surface.bake(scene, range(309, 355))
```

`bake` reads the saved poses through `scene.frame_set`. It writes native
shape states for the 31 source-visible frames, then returns a construction
receipt. It does not call pose setters, save, render, read reference images,
change camera/root/bones or alter the old source radius profile. The 15
source-hidden frames retain a finite Basis and their existing visibility;
their inverse-skin state is not solved. Pass the complete interval for
motion output. Sparse frame input is only an exact-frame diagnostic scope.

The runtime closure is exactly five local Python files: `surface.py`,
`field.py`, `construction.py`, `geometry.py` and `bindings.py`, plus Blender's
Python/mathutils/numpy dependencies. The extraction receipt verifies that
the mathematical function ASTs are unchanged from the tested V1 pilot.
No CUP solver or QA module is imported by this runtime bundle.

The same C1 Hermite and rotation-minimising section field preserves the
arm's complete nine oblique cross-section charts, including their shear.
The shared envelope bound is 0.85; no key-specific radius or vertex push is
introduced. Both arm and cuff inverted hulls receive the same new base
coordinates as their owner. Original hull winding, material and normal
inflation are retained.

## Gold binding and ownership

Each complete cuff or piping section receives one fixed rest arm triangle
chart. Every vertex in that section shares one rotation and translation.
This preserves the full authored section shape and thickness; the rejected
per-vertex binder in the previous study applied different rotations within
one tiny piping section and produced self intersections.

The new binder keeps the old section centre's barycentric coordinates and
metric signed offset. It does not move buried gold outside the suit to
manufacture visibility. The old piping placement remains mostly inside
the arm: the old rest study records 79 of 98 samples inside and a median
vertex offset of −37.04 mm. The current study reports signed ray-parity,
section normal/coordinates and camera order explicitly. This authored
placement still needs source/actual-render review. Cuff skin intersections
are an embedded-band contact, not automatically a failure or a visual pass.

## Native joint evidence

| Check | Result |
|---|---:|
| Source-visible frames | 31 |
| Preserved source-hidden Basis frames | 15 |
| Arm self / arm–head proper triangle pairs | 0 / 0 |
| Cuff and piping self / head pairs | 0 / 0 |
| Minimum arm–head analytic margin, head-local units | +5.805 mm |
| Visible architecture sample rays / unexpected blockers | 913 / 0 |
| Maximum retained endpoint-ring discrepancy | 1.633e−6 m |
| Maximum complete gold-section shape discrepancy | 1.081e−6 m |
| Maximum raw native skin read error, rig coordinates | 1.743e−5 m |
| Non-target meshes preserved | 790 |
| Saved/reloaded shuffled mesh and pose replay | 0 |

The numerical read error comes from native float32 transformation at small
staging scales. The 3e−5 m read budget is separate from physical clearance
and the unchanged triangle-crossing test. No geometry is displaced to meet
that numerical budget.

All native visible key surfaces are clear at the formerly failing319–321
and334–335. F330's unchanged stage2 elbow projects to (580.625, 428.473),
4.252 px from the weak source estimate (583, 432) ±6 px. That weak estimate
was checked, not fitted by this surface module.

The runtime-only bundle is compared against the already audited native
scene across all 46 frames and five corrected base/outline objects. The
bundle comparison reopens its saved scene and repeats the shuffled check;
it does not repeat the collision/visibility diagnostics after an import-only
change. The final exact result and file hashes are in
`bundle_native_comparison.json` and `FREEZE_ALLOWLIST.json`.

## Remaining limits before visual approval

Half-frame self pairs are zero. The half-frame arm/head test reports 42
pairs only at F315.5, across the source cut at316; all other checked visible
intervals are clear. This does not approve motion blur or interpolation
across that edit. Render the exact source frame sequence with its cut.

The retained inverted arm hull intersects the head at309,313,314,318–321,
347 and348. These are ink-hull intersections, reported separately from the
clear base arm and gold geometry. The original backface material/culling
and actual source-facing outline need review in GitHub canaries; a native
base-surface clearance is not an ink-ownership pass.

The candidate is ready for the parent's bounded GitHub diagnostic, not for
production expansion or final video approval. No local render occurred.
All G1/G2/G3 flags remain false until actual source comparisons and the
relevant motion/style checks have passed.
