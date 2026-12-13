# OFFICE R14 isolated camera/room research

This research was performed while R13 source was frozen and waiting for GitHub canaries. No production module, contract, or driver was changed. No local Blender render was run. All images under these directories are analytically marked copies of the original reference, not production output.

## Common method

Fit a single native room/furniture model against several exact source images, with one real perspective camera per observed frame. The world floor and ceiling set the scale gauge. Use only visible landmarks; omit actor-obscured and off-screen corners. These are manually inspected source correspondences and candidate geometry, not a claim to recover the original metric room.

## Floor0 (309,316,321)

Files: `floor0_bundle_r14/fit_floor0_bundle.py` and `candidate_floor0_bundle_r14.json`.

The shared model brings major column/table/chair landmarks to roughly0–6px. Full medians are5.7/5.0/5.5px, but window residuals are materially larger: max10.4/28.7/60.5px. The321 window disagreement remains unresolved. The first/second image top/sill conventions and window-to-furniture correspondence need further checking before adoption. Source321 also contains a large near foreground chair/partition silhouette that is absent from the current partial scene family.

Two model-sensitivity checks were retained rather than silently discarded:

- Per-frame focal length (`fit_floor0_intrinsics_sensitivity.py`) changes the numerical objective only from19.68 to18.96;321 window max remains57.3px. **Not an effective repair.**
- Per-frame optical-center shift (`fit_floor0_shift_sensitivity.py`) lowers the objective to17.68 but still leaves321 window max50.4px and adds a73px horizontal crop assumption. **Not adopted.**

Do not hide these residuals by changing actor projection or by declaring the nonunique fit a visual pass. Check point correspondence first, then consider an explicitly documented illustration-space deformation only if a rigid room cannot explain verified observations.

## Floor40 (326,330,335)

Files: `floor40_bundle_r14/fit_floor40_bundle.py` and `candidate_floor40_bundle_r14.json`.

The shared candidate fits column/sign/wall/foreground board with medians4.4/5.6/7.1px and max14.7/9.9/19.7px. The camera approaches3.35m from330 to335 in the chosen scale; the foreground board grows much faster than the far40 wall as it does in the source. This candidate has no actual native render yet.

A topological error is confirmed independently of fitting: the original source has a continuous wall extending from the right end of the40 facade toward the camera, carrying a circular wayfinding plaque. Current native code builds only a closed box fromY8 to16, while the plaque is placed atY1.5. In R12 actual330, this missing right wall exposes rows of desks and a dark sky strip. Add the source-visible actual wall before evaluating a candidate render; camera adjustment alone cannot supply it.

The far source glass wall and selective desk groups are also not fully represented by the current repeating generic bank layout. Plant shape and size, window grid, right desk, and further foreground chairs are outside this first bundle. They remain required source comparisons, not inferred hidden content.

## Collision debris: source321 versus316

The exact original316 image has numerous open angular wire silhouettes around the pair. By321, the source also shows larger triangular pieces with visible olive/gold/gray filled faces, alongside expanding pale angular outlines. This is a directly observed change in debris appearance; the precise material or object class is not inferred from the image alone.

R13 currently authors open wire triangles only. That representation cannot reproduce the later filled triangle faces simply by translating or rotating the existing wires. A subsequent grouped C+D correction must review the intermediate source frames and author the onset, support depth, filled faces, edge hierarchy, and motion together. Retain real native geometry and environment occlusion; do not substitute reference pixels. Successful R13 canaries alone do not pass the full316–321 event or motion gate.

## Adoption gate

R13 actual review takes priority when the eight canaries arrive. These candidates remain isolated until that review. Any camera/furniture change must preserve the source-visible adult pose and be rerun through all46 saved-scene visibility samples with real architecture occlusion. Artifacts must then be rendered by GitHub and compared at the same source frame, including316/321 and326/330/335 where appropriate. A small reprojection error is not a graphics or motion pass.
