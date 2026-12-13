# R10E isolated V1 garment section

This continues the approved V1 execution after the actual R10D canary. It is
an isolated copy of the exact integrated R10D `character_native.py`; the
production module remains unchanged. The baseline run is `49096600989`,
commit `a3146b1b3c0919194d7973cae56f0b0848892e9d`, SID
`eeb40db4a0f48b9a5d525aa5d8352f66c518a1655ef3711c9839bc75639658c6`.

The previous actual review is
`gravity/qa/r10d_rise_independent_actual_review.json`. That review found a
credible head/contact gain, a remaining thin hem spur, and shoulder-return
shape differences. It did not approve G1 or G2.

## Cause and correction

The old front hem travels to the underside of the far sleeve. In the clean
source keys it travels into the lower neck/shoulder fold instead. Across
the measured x934–1000 strips the old edge RMS is about 20–26 full-resolution
pixels from the source. Its opaque front hides the intended returned plane;
making only the exposed tip thicker cannot correct that arrangement.

The candidate uses one lower-neck section for the front join and the two
existing surface glints. It preserves the actual rig, head track, camera,
body timing, cuffs, feet and lower-leg drawing.

| Visible part | Geometry and owner |
|---|---|
| Main hem | One common cubic shape family joins the real lower-neck contour. Its visible start is the last geometric intersection with that contour. |
| Hidden front cap | The old far-sleeve detour is removed. A 0.75-design-pixel overlap sits inside the opaque neck so near-tangent tessellation cannot open a sliver. The visible join is exact. |
| Shared upper edge | The existing neck contour owns its ink. The front no longer strokes the same hidden/shared boundary independently. |
| Return plane | Its upper boundary follows the corrected actual hem with a hidden fill overlap. Its nominal tip follows the unchanged upper-trouser entry. When compression moves that tip inside the front, the visible return is trimmed at the actual shared intersection. |
| Lower lip | A finite dark band lies inside the grey returned plane, with a single lower outline. It is not an extended free stroke. |
| Upper neck glint | Extracted from the inward boundary of the existing neck surface and clipped to that owner. |
| Lower shoulder glint | Extracted from the existing dark shoulder overlap boundary and clipped to that owner. The later far sleeve still performs the real occlusion. |

The source has both glints. The candidate keeps both; it does not infer a
duplicate from their count. The existing highlight colours are retained.
The measured return profile also contains a grey plane above a dark lip;
the candidate retains the grey fill instead of making the whole wedge black.

## Source constraints

`design_parameters.json` records a fixed section fraction and two shared
curvature depths. The depths were selected from clean F8058/F8070 upper-edge
strips and rounded to 0.1 design pixel. There are no new frame keys, local
contour offsets or camera changes. `measure_source_constraints.py` reproduces
the measurements from private exact-frame PNGs and the retained native guide
receipt. It does not load source images into Blender or runtime materials.

| Frame | Role | R10D edge RMS, full pixels | Candidate design RMS, full pixels |
|---|---|---:|---:|
| 8058 | Parameter selection | 25.750 | 1.803 |
| 8070 | Parameter selection | 24.104 | 1.509 |
| 8066 | Check only; previously viewed | 20.494 | 4.410 |

These are geometric predictions against manually bounded edge strips, not
new rendered-pixel scores. The estimated strip uncertainty is approximately
3 full-resolution pixels. The residual at F8066 is retained; this task does
not change the protected body motion to make that one measurement fit.
Later FX obscure portions of the relevant edges, so hidden F8117 contours
are not claimed as measured validation.

The final measurement receipt also evaluates the actual constructed hem
curves from `native_geometry_receipt.json`. Their predicted strip positions
agree with the design curves within 0.01 full-resolution pixel; no parameter
was adjusted in this verification.

Private source/vector overlays are analytical evidence only. They are not
render outputs and must not be placed in public artifacts as project imagery.

## Native proof

`check_candidate.py` uses the existing V1 native Canvas, real 58-bone actor
and illustration support. It checks all 60 camera/layout/load inputs against
the exact baseline, normalizes the single naming refactor of the unchanged
upper-trouser path, and verifies the protected lower drawing and complete
far-sleeve/near-hand/head drawing tail. It evaluates finite vertices,
projection, native area preservation, contour boundaries and positive
head/neck overlap without rendering.

The final run saves the 60 native art states and all 60 poses to one `.blend`,
reloads it with scripts disabled, and replays poses, art vertices and exact
visibility in reverse frame order. The receipt records actual coverage and
hashes. A pilot or an interrupted run cannot substitute for that receipt.

The final native run completed all 60 states, containing 6,556 art objects
and 5,768,571 evaluated vertices in total. Maximum reprojection error was
0.0000864 design pixel; maximum relative area error was 2.36e-11. The minimum
head/neck overlap was 1.422 design pixels. Saved-scene replay produced zero
pose and art-point error, exact state visibility and hidden art outside the
shot. The compressed scene is 93,478,892 bytes. These are structural results;
the scene has not been rendered locally and does not establish likeness.

`check_contours.py` first sweeps all 60 frames without building meshes. This
checks positive areas and intersections in roughly two seconds, so compression
failures are resolved before the native check. The native checker temporarily
unlinks each checked art collection while building the next state, then relinks
all 60 before visibility checks, save and replay. This is only a checker cost
reduction; it does not change the production baker or predict render performance.

`checker_setup_correction.json` preserves the setup and topology findings
encountered before the final proof. The production pose guard was never
bypassed. A scene-frame setup error was corrected in the checker; visible
intersections were solved as common geometry, and the hidden fill allowance
addresses a quantified near-tangent tessellation case.

Example native-only command:

```bash
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python gravity/research/rise_art_r10e/check_candidate.py -- \
  --frames 8058:8117 --blend /absolute/scratch/RISE_R10E_ART_NATIVE_ALL60.blend
```

## Integration boundary and next gate

Only `character_native.py` is an art runtime candidate. `integration.patch`
is against baseline SHA
`77dced45413be58457644128c259eace5e96a8a96006e7014f6aa1056dff3f27`.
The helper `_shared_garment_guides` now receives the shared shoulder section
and retained upper-trouser outline. Any diagnostic wrapper copied from R10D
must accept those arguments. The public `draw_character` and `wide_layout`
entry points remain unchanged.

The controller/illustration provenance and the source closure must be updated
when this candidate is integrated, then checked on the combined scene.
Actual GitHub canaries must compare source, R10D and the new render, including
F8058/F8066/F8070/F8087/F8098/F8099/F8107/F8108/F8117. Check grey return versus dark lip,
shoulder glint clipping, neck continuity, no new spurs or exposed closing
seams, and retained head/feet/FX. Inspect the changed continuous 60-frame
sequence after those keys establish a useful improvement.

The intersection endpoint moves faster than its owning hem during some
compression changes. Explicit motion-risk pairs are F8098/F8099 and
F8107/F8108; their geometric movement is recorded in
`contour_displacement_diagnostic.json`. This is not proof of a visible pop,
because part of the endpoint is occluded, and it is not a motion pass.

Native geometry, a saved `.blend`, or a source-curve score does not approve
G1/G2. Room/seam work and floor work remain separate candidates. This folder
does not add production coverage or final-approved frames.
