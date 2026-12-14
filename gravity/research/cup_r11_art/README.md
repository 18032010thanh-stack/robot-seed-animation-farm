# CUP R11 — first native art comparison

Status: **build and saved replay verified; actual GitHub image pending**.
This route accepts F7975 only. It does not loosen the frozen entry's guard
and does not claim that F7962/F7969 or the complete 41-frame shot is solved.

## Change and purpose

Direct review of the private source and the actual F7975 diagnostic found
separated, long finger outlines, a detached collar/sleeve construction and
staircase head shading. The source presents two packed illustrated hand
masses, selective brown-gray flexion lines, long sleeves and a connected
neck/collar silhouette.

`art.py` replaces camera-visible body construction with authored native
meshes. They preserve UV gradients and share the real scene depth pass.
Their surfaces have nonzero depth variation and genuine inverse-bind
weights on the existing chest, neck, arm, hand and phalanx controls. The
native 58-bone rig, protected frozen hand/arm meshes, head relief, vessel,
camera, room, lighting and steam are preserved. Source pixels are never
loaded. The camera-hidden construction remains available for inspection.

The head's pre-relief normal is evaluated from its known local sphere
position on the POINT domain. This replaces the retained CORNER normal
field for camera form shading. It changes no head vertex, relief depth,
camera, material palette or animation of the light field.

This is a view-aware illustration candidate under the approved A+B+C+D
and POST_R09 appendix. It is not an approved general 360-degree character.
The artistic surfaces themselves still require visual occlusion/contact
review; unchanged frozen construction contact is not a new art-contact pass.

## Dispatch

From the `gravity` directory:

```bash
blender -b -t 3 --python-exit-code 1 --python research/cup_r11_art/entry.py -- --start 7975 --end 7975 --out PATH --save-scene
```

Actual rendering requires GitHub Actions. Add `--build-only` for a native
construction/reload check without rendering. `--source-id` reports the
complete current source identity. `controller_proposal.json` supplies a
standalone request, and its shot can be included in a mixed bounded canary.

The entry first invokes the unchanged F7975 native diagnostic in build-only
mode, installs the new art in that verified scene, compares every protected
evaluated head/hand/bowl vertex and rig/camera transform, saves the new
scene and reopens it. Actual render and receipt use a separate source hash.

## Verified locally

Blender4.3.2 CPU, 1920×1080, 30 FPS, Cycles16 configured; **zero local render
calls**. Protected construction geometry/pose matches within the retained
0.01 mm tolerance, and the new art's saved-replay vertex error is exactly
zero in this build. See `native_build_receipt.json` for the measured source
hash, scene hash, objects, bone bindings and depth span.

## Next acceptance evidence

1. Exact F7975 GitHub render beside the private source and R10E frozen proof.
2. Inspect head boundary, collar union, sleeve action line, finger grouping,
   bowl exposure, rim/glow and all apparent intersections at full resolution.
3. Generalize component pose controls across F7962/69/75/90/94; retain a
   coherent rigid-palm/fixed-link construction or replace its failing
   representation explicitly, not by relaxing metrics or hiding a failure.
4. Only after the main image and interaction defects improve, produce and
   review the complete F7954–7994 native sequence.

G1, G2 and G3 remain false. A successful workflow does not promote them.
