# R10E isolated RISE room paint-loss research

This directory continues the approved AI V1 execution. It preserves the W5
room baseline and investigates the remaining C+D wall wear using actual
R10M frames8058,8087 and8117 against their exact source frames. Production
`room_native.py`, camera, actors, timing, floor and contact are unchanged.
No local Blender image render or reference-image shader input is used.

## Existing work retained

The production room is byte-identical to the frozen W5 candidate. W4 already
introduced five broad asymmetric seam profiles and tapered/broken scuff
ribbons. W5 changed the transverse response and local light/dark opacity
of those41 scuff paths. The actual W5 review found a modest local gain, with
some pale peaks already too strong. It explicitly left source wear layout
and clustering unresolved. Those revisions and their source-ledger limits
are retained here; this is not a new specification or another8098 opacity
sweep.

## What the three actual keys show

The baseline seam generator advances by3–7.5 design pixels and rejects a
nearly constant18% of samples. Its531 retained broad chip contours then use
three shared pigment responses. The room therefore has similarly persistent
pale chains on seams that differ substantially in the source.

Eight fixed seam strips were measured at the same design-space positions
over all three keys. The diagnostic subtracts nearby wall tone and measures
the positive luma response across each seam. It does not align to individual
flakes or reconstruct their exact source centroids.

| Visible region | Source mean pale response | Native mean pale response | Implication |
|---|---:|---:|---|
| Upper-left horizontal seam | 8.15 | 18.37 | Pale body is too persistent/strong |
| Lower-left blue horizontal seam | 18.98 | 11.82 | A room-wide reduction would worsen it |
| Middle right horizontal seam | 9.03 | 25.40 | Quiet gaps and lower pale contrast are missing |
| Far right horizontal seam | 6.06 | 23.24 | Uniform chain dominates the source's sparse clusters |
| Left vertical seam | 12.79 | 11.52 | Preserve this class in the first candidate |
| Inner-left vertical seam | 11.02 | 10.23 | Preserve this class in the first candidate |

The right horizontal strips also have less variation between12-design-pixel
bins: the far-right coefficient of variation is0.26 in native versus0.67 in
the source. These numbers describe the sampled strips, not a visual score.
Neighboring paint, rust, seams and residual calibration can contaminate
them; the direction of the larger difference persists at all three keys.

Panel paint has another unresolved imbalance. The measured upper-right
panel has medium dark-contrast coverage of3.75% in native versus7.10% in
source. A lower-right panel contains isolated bright native peaks without
the source's broader dark interruptions. This needs coarse paint-layout and
material-body review. The current evidence does not justify increasing all
panel opacity or adding a wall-wide noise field. That work stays open.

## One bounded candidate

The isolated `room_native.py` changes only `_seam_paint_loss` and adds two
pure helpers. Coarse, fixed room-space intervals modulate visible wear
occupancy on the upper-left horizontal and right-wall seam classes. The
intervals are authored interpretations of visible groups, with explicit
uncertainty; they are not per-frame controls, source pixel masks or exact
flake reconstructions.

The lower-left blue seam and left vertical seams retain their exact W5
pigment commands. Across the complete seam set,245 pigment commands remain
unchanged and286 receive a bounded response. Every original531 contour,
its order and the RNG's final state remain exact. The quiet gaps retain a
small positive alpha so native Canvas does not skip a draw and move the
depth of every later paint layer. No peak alpha increases.

Material sharing uses sixteenth-step response levels. The native W4 chip
silhouettes, fine breakup, wall planes, dark seam outlines and all other room
functions remain unchanged. Separate cup-return seam coordinates do not
match these RISE contracts and retain their previous response. The main
room is nevertheless shared by shots, so integrating this candidate still
requires an affected-shot review.

This first candidate is scoped to the pale seam-chain cause. It does not
claim to fix the remaining panel patch layout, whole-room likeness or floor
style.

## Evidence and checks

`baseline_receipt.json` identifies the original video, exact source/native
PNG hashes, frozen W5 source and R10M run. `measure_wall_distribution.py`
produces the numerical diagnostic and private analytical comparison strips;
none are runtime inputs. `check_source_preservation.py` verifies exact
contour/order/RNG preservation and that all source after the skirting remains
byte-identical. `check_native_candidate.py` compares the candidate's native
geometry, UVs, homogeneous depths and draw order to the saved actual R10M
room, then saves and reloads a background-only native scene without rendering.

The native proof completed in25.08 seconds. All1,272 transferred room meshes,
456,156 finite vertices and152,052 polygons retained the actual R10M
geometry/UV/depth/order hashes exactly, including after saved-file reload.
The scene has no image inputs, render layers or opacity groups. The seam
palette uses36 shared color/response combinations instead of the original3;
this adds material cost but no geometry. Render-time cost and visible benefit
remain to be measured by the actual GitHub canary.

`integration.patch` is the source change for later root review. No new
runtime dependency is required; the existing driver closure already includes
`room_native.py`.

## Open issues and next gate

The foreground floor has different mark definition and broad tonal balance
in the reviewed R10M keys. R10D is currently changing its contact footprint,
so no floor-field fit or floor geometry change is made here. Review actual
R10D first and separate any remaining broad-light/line-style issue from its
new footprint.

The next meaningful check is an actual integrated GitHub canary at8058,
8087 and8117. Inspect pale contrast, quiet gaps, broad cluster placement,
the preserved left-side wear, and pixels outside the intended wall regions.
Source/geometry preservation cannot guarantee identical rendered pixels
outside those regions. If this method does not visibly improve the common
cause, revise the authored seam/panel layout rather than repeat scalar gains.

G1, G2 and G3 remain open. No production expansion or final-frame approval
follows from these receipts.
