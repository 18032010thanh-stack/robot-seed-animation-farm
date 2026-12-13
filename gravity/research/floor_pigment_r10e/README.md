# R10E isolated floor-pigment composition

The R10D exact-frame comparison shows grain in the floor's broad thin marks.
The retained implementation uses twenty overlapping surfaces with very low
alpha, sampled by Cycles16. The proposed correction composes those pigments
in native shader RGB on their existing floor-supported mesh strips. It keeps
the actual 3D room, authored curves, width/alpha families, paint order, UVs,
camera, broad illumination, R10D contact field and local AO policy. The five
faint floor divisions are included under the opaque strips at crossings.

This candidate combines the already preserved R10E seam distribution with
one isolated floor change. `prepare_candidate.py` reconstructs it from the
hash-locked seam candidate and `pigment.py`. No reference raster, fitted mask,
image texture or image-generation output is used. Only GitHub may render it.

## Evidence

The native build/save/reload proof preserves all1,272 actual R10D room
meshes,456,156 finite vertices,152,052 polygons, UVs, homogeneous depths and
draw order exactly. Twenty existing strip objects receive the shared opaque
floor-pigment material. Geometry and silhouettes are not replaced by a
screen image. The group contains1,913 native shader nodes; its real render
cost must be measured by the canary.

The three authored open curves use13,49 and19 bounded flat segments with
0.06-design-pixel flatten tolerance. Round caps follow the existing strip
geometry. A0.12-design-pixel boundary shoulder avoids an abrupt internal
threshold; this is a small known difference from hard alpha-layer bounds.

Peer review found that first-order ellipse distance could drift by about
0.393 design pixels near the outer tips. The frozen candidate replaces it
with four nearest-point Newton iterations. `check_ellipse_distance.py`
checks6,262 ribbon points against a bounded minimizer including endpoints;
the worst float32-operation error is0.0000387 design pixels. This numerical
check establishes the field calculation, not visual quality.

## Open gate

The integrated GitHub images must show smoother marks without opaque strip
patches, missing crossing lines, false edges, contact regressions or temporal
swimming. Opaque paint receives the same local geometric AO as the floor;
line pixels near geometry can differ from the old transparent overlays.
The authored mark placement and broad texture are not claimed corrected.

The current native scene is a local reproducible build proof, not a delivered
render or an archived final scene. The canary must save the integrated
native scenes in its GitHub checkpoint. All G1/G2/G3 gates remain open.
