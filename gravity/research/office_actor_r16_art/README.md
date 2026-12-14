# OFFICE actor R16 art candidate

This independent Gravity V1 candidate uses the frozen OFFICE R16 environment
and the preserved R15 adult rig, root/head tracks, fixed-link grasp and C1/RMF
surface. No previous runtime file is modified. No reference image is read at
build or render time. New art is native geometry on existing head/body support.

## Observed causes and implemented corrections

| Evidence | Cause | Correction |
| --- | --- | --- |
| Source/R15 F315, F350, F354 |The crown curl projects to only 0.4--1.6 pixels in these views because its plane is nearly edge-on |Two source view-family planes for the existing native curve, still attached to the head bone |
| Source/R15 F332, F350, F354 |The supposed pocket hands contain extended fingers outside the trousers |Construct actual tucked palms/fingers inside the pocket volume, preserving wrists and long arm bones; add a source pocket seam |
| Source/R15 F350 and F354 |Swept quiff, large smile and angular portrait differ from the source short-cropped adult |Replace only the hand-authored portrait controls on the unchanged V1 nonplanar head chart |
| Source/R15 F332 and F350 |Gold cape projects as a conspicuous sail outside the torso |Restrain the existing cape width/back offset and pigment; retain articulated native geometry |
| Source/R15 F350 |Sleeve shadows read as hard triangular blocks |Retain directional form pigment but broaden its transition |
| Source graphic F313--315 |Facial details remain in a flat silhouette insert |Hide internal portrait/facial glyphs during the explicit source insert; outer head contour remains |

A read-only fixed-endpoint elbow-orbit observation at F350 showed that an
elbow-pole change alone could not reach the weak source elbow observation
(best projection remained about 43 pixels away). That candidate was not
adopted. The shoulder/wrist staging problem remains open; this file does not
claim to solve the grasp by changing colors or by tuning more penalties.
The old embedded gold piping also remains unchanged and unapproved.

## Native proof

Blender 4.3.2 builds all 46 states F309--354, installs the unchanged C1 surface,
saves/reopens with scripts disabled, then compares rigs, five arm/cuff/piping
surfaces, camera, environment, material controls and every actor art object's
matrix/visibility. The completed build took 32.88 seconds; maximum replay
error was 0.0. No local render was invoked. External image inputs and image
texture nodes are absent.

Native source SHA256: `bf0611d0a7d4f8d09e1bc922b954dd99781cb60d6e332906df727c3b910f7cfd`.
Full runtime closure: 21 files. `source_closure.json` lists their hashes.
Evidence: `native_build_receipt.json`.

## Next actual evaluation

Use `entry.py` with the established `--start --end --out --save-scene`
interface on GitHub. F350 plus F332 is the smallest useful canary; F315 and
F354 cover the graphic insert and lower-view ending. Keep the frozen R16
image alongside each comparison so that actor changes are isolated.

After actual source likeness improves without contact/occlusion regression,
this route already supports all 46 frames. G1/G2/G3 remain false until actual
image and continuous-motion review. A native replay pass is not a visual pass.
