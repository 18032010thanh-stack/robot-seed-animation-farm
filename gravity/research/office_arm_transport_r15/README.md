# Isolated OFFICE shared swept-arm pilot

This pilot uses the saved R15 candidate with SHA-256
`635ebc6b1843d09f336b53e2e8d15fbdac1e6aea9ed3821a028eff072225ec34`.
It changes neither production nor the root's R15 actor/grip helper. All three
frozen R10E runtime hashes are checked before and after the native run.
No images, camera fitting, local rendering, voxel union or remeshing occur.

## One three-dimensional construction

`swept_arm.field` takes the actual shoulder/elbow/wrist endpoints, retained
section charts and posed endpoint frames. It builds a C1 Hermite centreline,
transports sections backwards from the wrist, and distributes the remaining
endpoint roll smoothly so the shoulder boundary is retained too. The handle
factor is found from a common sampled curvature/section-envelope limit of
0.85 within fixed bounds 0.5–1.35. No frame number enters this formula.

This is not the CUP tension 0.90 applied to OFFICE. The three pilot poses
produce different handle factors from the same geometric condition. Their
actual link lengths remain approximately 0.603074 m and 0.561064 m.

The source's nine sections are not orthogonal ellipse charts. Earlier body
shape transformations leave small shear components, and the boundary planes
are slightly oblique to the bone chords. The pilot preserves each complete
2D chart, including that shear, rather than replacing it by two nominal radii.
Rest-chart reconstruction is checked below 1e-6 m. Principal radii are recorded
in the native receipt and are not scaled or shrunk.

The first endpoint guard exposed two rejected assumptions: using bone-chord
tangents moved the shoulder/wrist boundary; subsequently orthogonalising the
ellipse itself still moved some points. The retained
`endpoint_setup_diagnostic.json` is that rejected intermediate construction,
not the final candidate or a relaxed tolerance. The final proof keeps the
same 1e-5 m endpoint guard and achieves errors below 1e-6 m.

## Native pilot and limits

Every target vertex is a sample of the common section field. A native shape
state is obtained by inverse linear skinning into the retained armature,
then evaluated through Blender's actual Armature modifier. The pilot's
modifier uses linear skinning explicitly; the original uses preserve-volume
skinning. This is a coherent pose corrective, not independently pushed
collision vertices. The existing 216-vertex topology and material are retained.

| Frame | Old self pairs | New self pairs | New arm/head pairs | Head clearance in head-local units | Geometric handle factor |
|---|---:|---:|---:|---:|---:|
| 309 | 16 | 0 | 0 | +0.007374 m | 0.712524 |
| 316 | 0 | 0 | 0 | +0.010759 m | 0.655729 |
| 350 | 0 | 0 | 0 | +0.011566 m | 0.696860 |

These are native triangle and distance checks. The head-local values must
not be confused with world distances after source staging scales the actors.
Maximum endpoint-ring error is 9.925e-7 m, native inverse-skin error 2.755e-6 m,
saved world-point replay error 5.841e-7 m and bone replay error zero.

The file contains only three corrective shape states. At other frames it
does not claim the new sweep is baked or verified. There is no full46 motion,
source silhouette, source width, or visual approval. In particular the
still-open F319–321 arm/head case has not been solved by this three-key pilot.
The sampled envelope condition is not a formal global continuous bound;
global self-intersections and contacts are independently checked on the mesh.

## Cuff and piping

The wrist endpoint ring is preserved. The gold cuff and gold piping remain
the original objects and were not rebound. Cuff maximum/p95 nearest-surface
distances remain essentially the old values, while its median distance
increases in these keys. Piping p95 distances decrease modestly but remain
nonzero. These unsigned distances cannot alone distinguish a surface offset
from an intrusion or certify the drawn seam; exact numbers are in the receipt.
Their visual attachment therefore remains open.

Before integration, apply the common field through the full source pose
range, verify actual mesh/head and shared attachments, preserve saved replay,
and compare rendered silhouettes to the source. Do not shrink the existing
profile, move the camera or treat the pilot as production approval.
All G1/G2/G3 flags remain false.
