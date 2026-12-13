# CUP R10E — measured residual discontinuities

Status: measurement defect identified and corrected in the isolated
candidate. Geometry and contact remain unapproved. G1/G2/G3 are false.
The frozen F7975 canary and the prior preserved experiments are unchanged.

## Two independent failures

The failed bounded solve with thumb opposition made almost no progress.
Before attempting another fit, finite changes of the actual controls were
compared with skin displacement and individual objective terms. The
adaptive digit-port branch did not change at any tested risk control;
there was no evidence for modifying that construction.

At F7969 L, a palm rotation of 0.0002 rad moves the relevant query point
1.477 micrometres. Its distance to the closed thumb is approximately
10.459 mm. The nearest-feature sign changes from positive to negative
when a barycentric coordinate passes a face/edge threshold. Independent
solid-angle winding is approximately zero and all three rays classify
both states as outside. The closed target has zero proper self-crossings.
The resulting 20.918 mm signed jump is a classifier error.

Replacing that sign with a single Blender BVH parity ray exposes a second
failure at F7962 L. An MCP splay step of 0.0002 rad leaves the query point
on finger 3 stationary while finger 2 moves slightly. One ray changes
from two hits to three near a grazing triangle edge. The other two rays
remain outside; double-precision winding stays approximately zero. The
closed target again has zero proper self-crossings. The spurious signed
jump is 25.476 mm. These values are not physical penetration depths.

## Candidate correction and its limits

The robust classifier keeps the existing nearest-surface distance
magnitude. A target AABB excludes definitely exterior points. For the
remaining queries, three non-axis-aligned rays must agree; a disagreement
is resolved by double-precision oriented solid-angle winding. The target
cap is a centre fan at the same digit attachment boundary. It is a closed
classification surface and never becomes visible render geometry.

Repeating the exact F7962 perturbation removes the 25.476 mm sign jump.
The original query changes by only approximately 0.021 mm; the largest
signed-distance change over all self queries is 0.0264 mm, consistent
with the largest actual skin displacement of 0.0263 mm. This is a focused
regression check, not a claim of global solver smoothness or solid validity.

No render vertex, camera, head or bowl shape, finger length, anatomical
radius, control bound, physical margin or source observation was changed
to obtain this result. Proper triangle crossing, native subdivision,
source-image comparison and replay remain independent mandatory gates.
Self-intersecting solids can have a winding value; the classifier must
never be substituted for the construction gate.

The supporting JSON, exact classifier source and diagnostic script are
preserved in `experiments/05_ray_winding_classification/`. The preceding
non-improving solve and its code are preserved separately in
`experiments/04_dynamic_patch_opposition/`.

## Primary references retained from the construction reassessment

- [CGAL Side_of_triangle_mesh](https://doc.cgal.org/latest/Polygon_mesh_processing/classCGAL_1_1Side__of__triangle__mesh.html): a closed mesh without self-intersections is a precondition; boundary ray hits require special handling.
- [libigl signed distance and winding tutorial](https://libigl.github.io/tutorial/#signed-distance): distinct sign methods have different geometric assumptions; winding classification does not repair a mesh.
- [Bærentzen and Aanæs, 2005](https://www2.imm.dtu.dk/pubdb/pubs/3578-full.html): the closest-edge/vertex sign requires a suitable pseudonormal.

These references motivate the distinction. All numerical findings above
come from our native construction and independently recorded queries.
