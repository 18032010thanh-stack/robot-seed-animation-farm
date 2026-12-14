# OFFICE actor R17 body-proportion candidate

Native source SHA256: `8c01d32c812fd079f33ee7672c89bbb8765f3df6f0c0d985adeee118c3cfd7c6`. Runtime closure: 22 files.
This isolated candidate retains the exact R16 environment, adult portrait,
pocket hands, curl, C1 arm surface, source head tracks, arm/contact controls
and source cut behavior. No prior runtime is edited. There are no image inputs.

## Actual cause and bounded correction

The actual R16 F350 comparison shows the protagonist's waist and bare feet
above their source regions; the torso is short and the instep reads as a
pointed wedge. One continuous rest field lowers the retained lower-body
assembly by0.10m, tapering to zero at z1.45m. It changes skinned geometry and
rest joints together. Limb lengths are fixed after this design; no per-frame
bone stretching or image-space translation is used. Existing tucked palms
and finger bones follow the same rest field into the trouser pockets.
The bare instep height is reduced to0.65 about the existing sole datum while
keeping the authored heel/toe length and real volume.

The hero's source boots hang beneath the calf; the R16 toe projects too far
forward and has excess size. Each complete boot and its fixed rest foot bone
are rotated40degrees about anatomical X and scaled0.70 around the ankle.
Both boots use the same construction in all46 poses and all source views.
The thigh/shin pose, head/portrait and shoulder/arm design remain unchanged.

## Rejected arm-depth experiment

`rejected_linear_depth/` preserves source7a619cfb827bbfc4ab69c2dc999ce8e1c4b70dbc087d2bf29d1f476c8841a052,
its original runtime files and native evidence. It improved two endpoint
elbow regions by moving the under-jaw contact frame and relative actor depth,
but selected a different feasible elbow branch between F352 and F353.
The projected elbow jumped from x821.34 to x908.92 while the head advanced
only about15pixels. It was rejected before rendering despite zero measured
head penetration. Its stage.py is excluded from this candidate's runtime.

Read-only depth/pole diagnostics also showed that one common scalar depth
relation cannot satisfy both the source arm contour and contact in the late
view. The remaining repair belongs to a coherent shoulder/arm anatomy and
pose design. It is not claimed solved by the body correction here.

## Native proof and limits

Blender4.3.2 build/save/reopen: 31.45s. All46 saved native
states replay with maximum captured error0.0. Saved scene SHA256:
`11653eefd6e585089e1131b638f1bfdeac476b2658d16636a7a9fd7ae833a4c9`.

The read-only comparison with the actual R16 native scene covers all46 states.
Maximum fixed-link length error is0.000000736m. Evaluated C1 arm/palm/fingers/
thumb have no measured head intersection. The old arm's projected joints
change by at most0.00202pixels and the protagonist head by0.00173pixels.
Camera rebuild differences are explicitly recorded: maximum matrix element
error0.000000119, rather than a false claim of byte equality. Seven risk keys
have no unexpected room obstruction among the retained actor ray probes.

These checks do not establish source likeness, correct boot/cloth silhouette,
or final motion. The source shoulder/arm staging and portrait remain open.
Render F315/F332/F350/F354 on GitHub, compare with exact source and actual R16,
then decide on component retention before any full46-frame motion output.
G1/G2/G3 remain false. No local render was invoked.
