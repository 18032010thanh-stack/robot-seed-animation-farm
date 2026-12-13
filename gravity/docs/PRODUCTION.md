# Production specification and plan

## Current implementation direction — 2026-12-13

The current source, technical decisions, component contracts, full-video execution plan and quality gates are in [FOUNDATION_SPEC.md](FOUNDATION_SPEC.md). The screen-space production method described below is preserved as historical V1 context, not the default representation for new multi-view characters. Research is documented separately in STYLE_EVIDENCE.md, V1_FOUNDATION_AUDIT.md and TECHNICAL_METHOD_RESEARCH.md. Original modules and render evidence remain unchanged. No scene has final approval.

## Current validation checkpoint — R04

Six R03 GitHub keys failed source-likeness review. R04 changes connected arm/hand and garment surfaces, fixed hatch/camera/room staging, cup facial controls and position-aware NPR lighting. See [R04 representation review](VOLUME_R04_REPRESENTATION_REVIEW.md) and `qa/volume_r04_integrated_build.json`. Integrated build-only checks pass for the two candidate scopes, while graphics, continuous motion, audio and whole-film approval remain open. Final-approved frame count remains 0/34,015.

## Evidence and uncertainty

R04 actual review is now complete: all six keys fail graphics (`qa/volume_r04_actual_review.json`). R05 changes the demonstrated contour, stroke, wall-detail and shading causes, with a single F7969 GitHub probe planned before expansion. See [R05 method review](VOLUME_R05_CONTOUR_AND_SURFACE_METHOD.md). Anatomical cage design remains unresolved; there is no final or full-film approval.

The attachment is the only visual source of truth. `analysis/source.json` contains source fingerprint and tool metadata. Initial full-range analysis is sparse evidence, not an exhaustive shot list; transitions, hidden frames and motion must be inspected before implementing each scene. Original software/renderer cannot be inferred with certainty from pixels.

Observation: detailed drawn figures with dark variable contour, flat or stepped shadow regions, colored rim highlights and viewpoint-specific facial/hand drawings. Circular-headed protagonist retains curl, brows, eye and mouth systems; body develops across ages and clothing states. Backgrounds show perspective grids, repeated windows/panels and moving camera parallax. These support a hybrid drawing-plus-3D reconstruction strategy, not a claim about the original pipeline.

## Why the details matter

- Silhouette, face spacing and hand shape identify characters even during fast action.
- Held poses and sharp pose changes carry force and humor; generic smooth interpolation would change the performance.
- Golden and violet accent lighting links character powers to environments and silhouette.
- Contact shadows, deforming floor and cracks sell weight; a floating foot breaks the central gravity premise.
- Close-ups show pressure, anatomy, tears and pain. Those are required story content, not optional decoration.
- Camera cuts, lens/perspective changes, speed lines and flashes govern action clarity. They must follow source timing.

## Resource families

| Family | Shared resources | Scene-specific work |
|---|---|---|
| Night city / rooftop | street grid, tower windows, lamps, skyline atmosphere | shot camera, street density, roof props, debris, flight path |
| Gravity chamber | panel walls, circular vault door, window, gauge, pipework, floor rings | age/clothes, pose, deformation, chalk anatomy and force labels |
| Medical / holding rooms | tiled industrial interior, doors, lamps, table and equipment | restraints, hands, dialogue pose, violence/reaction effects |
| Interiors / broadcasts | screens, room construction, illustrated news graphics | distinct architecture and individuals, readable labels |
| Public event / auditorium | stage, audience, microphones and reporters | character blocking, destruction and crowd reaction |
| City battle / ruins | city family, damaged terrain and debris library | escalating damage, key character combat poses, shock waves, rain |

Each family is a reuse opportunity only after a representative real scene passes visual and motion review.

## First real interval: gravity rise

Source window 268.6–275.533333 s (frames 8058–8265). Adjacent-frame visual inspection verified the close-up cut at frame 8118, return at frame 8144 and next-scene cut at frame 8266; start 8058 was also confirmed against frame8057. Prior authored layout covers frames 8058–8265 but is NOT approved.

Required details: large round pale head, single curl, tense changing brows/eyes/mouth, sweat and red effort mark, grey shirt with short sleeve folds, dark pants with cuffs, bare feet, fingers around knees, visibly bent/loaded legs. Off-axis vault at left, small framed window, tally marks, horizontal pipes, radiator at right, floor rings and cracks. Cool blue-violet room, warm top/side contour highlights. Chalk thigh bones and ×50 appear over the crouch; camera cuts inward to the legs. Foot contact and body rise must use source frame identities.

## Native method and rendering

Use editable contour geometry for drawings, native emission/cel materials, native perspective background geometry where parallax is visible, and Blender camera/compositor. Port prior authored vector contours only as geometry; no raster layer may masquerade as native render. Render 1920×1080 at 30 fps; pin runtime and software backend. A single actual frame verifies integration, then a contiguous 2-second source interval measures motion and speed before larger work.

Keep reference media out of public git. The supplied soundtrack may be preserved privately for exact sync where appropriate; no listening PASS can be claimed with unavailable audio perception. No public redistribution of source audio is authorized.

## Quality gates and dependency repair

G1: exact same-frame stills, scene layout, silhouette, face/hand/foot crops and material/lighting comparison.

G2: synchronized native clip at normal speed, held/changed poses, expression, deformation, body weight, contact and camera timing.

G3: complete cut, complete content and duration, transitions/continuity, audio and final playback.

Global completion needs every scene to pass G1 and G2, then full film G3. Automated metrics can flag differences but never replace viewing. Two failed/non-improving repairs trigger root-cause/method review. Changes invalidate only evidence whose dependency hashes changed.

## Technical sources

- Blender Grease Pencil animation manual: https://docs.blender.org/manual/en/4.2/grease_pencil/animation/introduction.html — drawings, inherited animation and 3D-space integration.
- Blender Shader to RGB manual: https://docs.blender.org/manual/en/5.2/render/shader_nodes/color/shader_to_rgb.html — EEVEE cel ramp method and pass limitations.
- Official Blender runtime archive: https://download.blender.org/release/Blender4.3/ — exact release/checksum source; actual chosen backend recorded in manifest.

These document possible reconstruction methods, not the reference creator's original technology.
