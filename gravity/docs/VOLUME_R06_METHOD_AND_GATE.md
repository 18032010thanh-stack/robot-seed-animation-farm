# R06 connected surfaces and native foreground effects

Status: implementation candidate; no graphics, interaction, continuous-motion or full-film approval. The exact source remains the recovered Gravity reference with SHA256 b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b. All image rendering runs in Blender4.3.2 on GitHub. No V2 source, reference image input or generated imagery is used.

## Why this representation changes

Actual R04 wrist bands came from inflated backface outlines folding across intact skin. R05 native visible contours removed that defect in actual F7969 while preserving the skin and rig. The remaining palm shelf is therefore a different surface problem. R06 replaces primitive union hand surfaces with shared-vertex palm/finger/thumb geometry, retaining the successful contour method.

The previous cylindrical neck and separate torso also produced poor shoulder flow. R06 gives the torso, shoulder transition and neck one continuous cage. This is a reusable surface change, not another frame-specific contour correction. The same58-bone rig, bone lengths, pose functions, head, facial layout, cameras and staging remain fixed for the first comparison.

## Implementation and affected systems

| System | Change | Scope and verification |
| --- | --- | --- |
| Arm/hand | Shared dorsal and volar sheets, four finger ports and thumb web; semantic deformation weights; subdivision after armature | Both arms in cup and rise. Closed one-component evaluated topology and five-pose structural checks; actual silhouette and grasp remain open. |
| Torso/neck | Hermite centerline with transported section frames and semantic chest/neck/head weights | Replaces separate torso and neck skin. Lower torso retained. Five poses have finite geometry and constant topology. |
| Garment neckline | Boundary and binder attached once to rest cage patches with barycentric weights and two transition strips | No frame-time pushout. Sampled visible skin crossings removed. Some rest corrections and projected shifts are substantial and must be judged in the four actual keys. |
| Head cel field | Narrower band boundary; early shadow holds the observed original color through7964, then transitions with measured withdrawal to the7969 color | Object Attribute was already valid. Preserve existing late transfer and material routing. Six source observations expose remaining late spatial variation; no flat-color claim of exactness. |
| Steam | Four native bowl-attached curves rendered in a separate transparent scene and composited over the base | Shared animated camera and transform parents; no actor/room/bowl mesh in the foreground render. Bowl rim remains depth-tested in the base. This intentional graphic layer does not approve physical bowl/head overlap. |

The foreground scene is referenced by a native Render Layers compositor node. Blender4.3.2 renders referenced scenes at the main frame; no manual extra render or raster cache is introduced. The base world, film and Freestyle remain unchanged. Actual canary output must still confirm visibility, frame synchronization and alpha composition.

Code: `volumetric/character.py`, `hand_cage.py`, `torso_neck.py`, `neckline_anchor.py`, `cup_lighting.py`, `cup_fx.py`, and driver integration in `build_volume.py`. Legacy source remains preserved. Geometry revision metadata records the four executed cage/character hashes in the actor structure receipt.

## Exact gate

Render source7954 and7969 for the early/withdrawn bowl positions, neckline, palms, contour stability, head band and steam onset/visibility. Render8058 and8117 for the same actor under compact and loaded squat poses. Compare every actual full frame and only then the relevant crops. The four-key MP4 is a sequence of stills, not evidence of continuous motion.

The contract in `qa/volume_r06_graphics_review_contract.json` identifies precise source regions and falsification conditions. A technically completed render does not override it. If a shared change regresses identity, anatomical continuity or silhouette, retain the evidence and change that method instead of multiplying local screen-space patches. Two non-improving repairs to the same cause trigger reassessment.

Source-independent build evidence is stored in the R06 surface, hand, neck, foreground and temporal-light QA records. This verifies executable contracts and limited geometry properties only. Measured hand/bowl gaps and penetrations, material differences and uncertain hidden anatomy remain explicit failures or uncertainties.

## Concurrent motion and full-film boundary

R05 motion run49073866398 uses frozen source e679e999e91b171e7ef2f9db3fb1a6bace70b0e6d805e3286a47043a3b46fcc2 and commit823c9654f05c6c109463eca443c65287a1ccd1b8. It requests41 cup frames7954–7994 and60 squat-preparation frames8058–8117. Its two intervals are separate source sections; the combined preview cut is editorial. Known R05 graphics errors remain. This motion test is not a full standing-up scene or final approval.

Next capability shots are specified in `NEXT_TWO_SOURCE_SHOTS.md`, including their complete ranges and unresolved initial-view/deformation requirements. The lower-body diagnosis identifies disconnected pelvis/leg-root rims and separates that geometry cause from pose, feet and floor contact. Neither document creates completed footage.

The full obligation remains34015 picture frames at1920×1080/30fps, source audio and complete scene content. The production index still has889 unimplemented segments and3 legacy candidates, all final routes null. No full-film QA round has passed. The current checkpoint and asset register make that state explicit while retaining the previous checkpoint in QA history.
