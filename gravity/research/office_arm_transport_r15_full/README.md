# OFFICE full46 field diagnostic, original R15 staging

This isolated study retains the six frozen pilot files unchanged. It reads
the root's saved R15 scene `635ebc6b1843d09f336b53e2e8d15fbdac1e6aea9ed3821a028eff072225ec34`.
It does not modify runtime, the root's helper, skeleton, poles, arm section
charts, camera, actor staging or the source scene. No local render occurs.

## Full46 result

The same frozen C1/RMF field removes all161 old arm self-intersection pairs
across46 poses;93 belonged to the31 source-visible poses. Actual native arm
triangles have zero self pairs at all46 integer frames and45 half frames.
The nine complete oblique section charts, including shear, remain fixed.
The maximum sampled curvature/support product is0.85. This sampled local
condition is not a global or continuous-time proof.

Head contact is not solved at the old staging:

| Frame | Exact arm/head crossing pairs | Head-local sphere margin | Arm region |
|---|---:|---:|---|
|319|38|−6.058mm|Distal forearm, rings6–8|
|320|60|−15.169mm|Distal forearm, rings6–8|
|321|94|−31.780mm|Distal forearm, rings6–8|
|334|8|−0.726mm|Distal forearm, rings7–8|
|335|8|−0.718mm|Distal forearm, rings7–8|

The head-local analytic margin is explicitly distinguished from world
distance after source staging. The native faceted-head triangle test is
independent. F333's analytic sphere margin is−0.031mm but its native mesh
does not cross; this is retained, not rounded into a contradictory pass.
F330's unchanged elbow projects to(588.560,417.286),15.730px from the weak
source estimate(583,432)±6px. No per-key target is fitted here.

Maximum endpoint-ring discrepancy is1.959e−6m. Maximum actual inverse-LBS
read error is1.749e−5m in rig coordinates and2.161e−6m in world coordinates.
At tiny staged scales~0.04, float32 object/armature matrix arithmetic exceeds
the pilot's arbitrary1e−5 local read guard. The retained setup diagnostic is
that numerical check failure, not an accepted collision fix. The full study
records raw values and a3e−5m numerical read budget; clearance and triangle
thresholds are unchanged. No affine probe is retained in the candidate.

Hidden F325 has an invertible LBS blend determinant0.02607 and finite rest
coordinates(maximum2.212m); it was measured before the decision to skip such
hidden inverse states in subsequent integration. It is not a pose-quality
approval. Source hides310,322–325 and336–345. Saved/reloaded/shuffled mesh,
bone, root and camera comparisons are exactly zero in this run.

## Temporal evidence

All27 visible-to-visible half frames have zero arm self pairs both for the
direct field and native shape-key interpolation. Their maximum difference
is1.147mm in rig coordinates. The111.431mm all-interval maximum occurs
between hidden324/325, and must not be reported as a visible pop.

The raw check at±1e−4 frame reads zero because Blender snaps key channels
within that neighbourhood. `temporal_limits_receipt.json` corrects the
interpretation using±.001 and±.01 probes. Raw quaternion angles can also
use the complementary360° branch; the physical SO(3) maximum across visible
intervals is27.107°, including the authored312/313 view-family boundary.
These are numeric diagnostics, not a rendered-motion or G2 pass. Subframe
motion blur through hidden/cut poses remains outside this study.

## Rejected per-vertex attachment binder

`attachment_binding.py` binds each old gold vertex once to a rest arm
triangle, barycentric coordinates and signed metric normal/tangent offset.
It avoids pose-dependent nearest-point jumps and reproduces rest geometry.
Its full46 native receipt is retained **as a rejected construction**:
piping develops49 self pairs,40 on visible frames, because different frame
transports are applied independently within a tiny stroke cross-section.
The cuff has no self pairs. Save/reload is exact but does not validate art.

Signed geometry also exposes old placement that unsigned distance hid.
The cuff has65/278 inside samples, with median vertex offset+2.660mm,
consistent with an embedded band needing visual review. Piping has79/98
inside samples already at rest and median vertex offset−37.039mm. Rebinding
cannot certify its visibility without correcting that authored placement.
This study intentionally does not push old buried gold outside the suit.

Independent three-direction float64 ray parity records signed side;
camera rays record whether arm skin precedes each attachment and whether
the owning chart normal faces the camera. These rays do not certify other
actors or architecture. Per-vertex normal-offset preservation is not enough
to preserve the tube section. The next method must bind and transport each
whole cuff/stroke section as one chart, while retaining its complete shape.

The newer stage2 scene and section-level binder belong to the separate
`research/office_r15_joint_surface` study. All G1/G2/G3 flags remain false.
