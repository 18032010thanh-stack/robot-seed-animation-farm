# CUP construction reassessment R10D

Status: **cause established; frozen R10C is still FAILED_CONTACT.** This diagnosis does not approve image quality, contact, motion or the whole shot. G1/G2/G3 remain false. No local rendering was performed.

## Evidence and distinction

The frozen 41-frame native scene has SHA-256 `181b2518aa2bf0810811bd87943ad9c896f0aef19754e0140acf88b3268166e6`. Its source manifest is `../cup_grasp_r10c/FREEZE_ALLOWLIST.json`; all 35 files stay unchanged. `independent_topology_contact.json` was obtained by reading the saved scene, without posing or geometry edits. `construction_stages_7969.json` instruments a separate build with exactly the same frozen controls and dimensions.

The earlier signed nearest-face value was not a penetration-depth measurement. At F7962 the far-thumb value of −65.10 mm has winding approximately zero and 0/6 inside votes. At F7975 the near-thumb value of −27.63 mm is likewise outside the bowl; the nearest feature is an edge, and its adjacent-face pseudonormal points outward. Both magnitudes must be retained as failed proxy results, not reported as physical penetration. A separate far-finger point at F7962 has 6/6 inside votes and winding approximately one. The latter is a real overlap.

Independent proper triangle crossing detects the construction failures even when the sign proxy is removed. The test uses double-precision plane signs, strict segment straddling and barycentric containment. It excludes shared-vertex triangle pairs in a self-test and records coplanar candidates separately. BVH supplies broad-phase candidates only. Thus closed topology is not confused with an embedded solid.

| Frame | Far-hand self pairs | Near-hand self pairs | Inter-hand/arm pairs | Hand/bowl pairs |
|---|---:|---:|---:|---:|
| 7962 | 451 | 2007 | 1001 | 0 |
| 7969 | 607 | 1426 | 367 | 0 |
| 7975 | 682 | 791 | 0 | 0 |

The F7962 whole-arm scope includes 360 forearm/forearm pairs outside the earlier hand-weight subset. All inspected meshes have zero boundary, nonmanifold, inconsistent winding and degenerate triangle counts. These properties do not eliminate the proper self-crossings.

## First failing stage, F7969

| Construction stage | Far | Near |
|---|---:|---:|
| Raw connected cage | 247 | 284 |
| After subdivision, before dense vertex contact | 562 | 714 |
| After dense vertex contact | 607 | 1426 |

Three shared construction causes are directly measured:

1. The final forearm ring is joined by fixed indices in a different frame from the palm. Its roll in palm coordinates is 132.51° far / 133.29° near. Seven of eight dorsal column steps go in the opposite direction from the palm columns. The short transition twists across itself.
2. Global palm rows at 0, 7.2, 14.7 and 21.9 mm overtake some actual MCP endpoints. The far third root is 4.41 mm behind row 3; the near second root is 3.89 mm behind it. The web valley is farther back. Ordered topology therefore contains a spatially reversed patch.
3. The finger sweep resets its section frame at each straight bone segment and directly joins the sections. The thumb changes direction by 37.70° then 96.41°. Same-thumb and upper-arm/forearm crossings already exist before contact.

The common cause is pose-space patch assembly without consistent port correspondence, monotone patch parameters and a continuous sweep. Subdivision amplifies this invalid input. Applying independent depth shifts to subdivided vertices creates additional folds. A different nearest-distance sign alone cannot repair these meshes.

## Replacement construction scope

The isolated successor in `../cup_construction_r10d/` will keep the V1 58-bone rig, camera/root, anatomy dimensions, digit lengths, palm gauge and shared bowl/head model. It will transport the forearm sections to an exact wrist frame; assign each palm column increasing fractions of its actual root endpoint; and sweep digits through continuous centreline/section frames with stable port order. Dense per-vertex contact will not be used as the primary repair mechanism. Contact must act on coherent controls/sections and preserve a valid patch.

Gates are independent proper self-crossing checks on raw cage, subdivision and contact stages, followed by whole-hand/head/bowl/inter-hand checks. Exact connectivity hashes must be stable across all 41 frames. Native save/reload and source-camera preservation follow. This is not permission to hide intersections, increase depth bounds, use per-key depth patches, change source size or promote to production before proof. Images and motion still require GitHub renders.

## Primary technical references

- [Blender geometry API](https://docs.blender.org/api/main/mathutils.geometry.html) and [official implementation](https://github.com/blender/blender/blob/main/source/blender/python/mathutils/mathutils_geometry.cc): `intersect_ray_tri` tests a ray and rejects negative ray parameters. The browsed source is `main`, not a pinned Blender 4.3.2 source proof. The independent test avoids relying on this implementation for the decisive crossing result.
- [CGAL Side_of_triangle_mesh](https://doc.cgal.org/latest/Polygon_mesh_processing/classCGAL_1_1Side__of__triangle__mesh.html): parity classification assumes a closed mesh without self-intersections. Its documented boundary-hit treatment supports using multiple rays and a separate construction gate.
- [Bærentzen and Aanæs, 2005, author institution](https://www2.imm.dtu.dk/pubdb/pubs/3578-full.html): closest-edge/vertex sign requires a suitable pseudonormal rather than an arbitrary incident face normal.
- [libigl signed-distance tutorial](https://libigl.github.io/tutorial/#signed-distance): the pseudonormal method assumes a closed, non-self-intersecting manifold. Winding provides a distinct diagnostic but does not repair geometry.
- [Blender curve-normal documentation](https://docs.blender.org/manual/en/4.0/modeling/geometry_nodes/curve/write/set_curve_normal.html): minimum-twist transport motivates continuous section orientation. It is not a guarantee against collision.

These references explain the diagnostic and construction choices. The numerical findings above come from the committed native receipts, not from external sources.
