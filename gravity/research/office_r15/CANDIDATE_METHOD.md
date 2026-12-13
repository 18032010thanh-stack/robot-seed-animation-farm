# Isolated R15 C+D candidate

This is an implementation candidate under the approved Foundation V2.0, following the frozen R14 actual review. Production files and the eight-file R14 QA checkpoint remain unchanged. No local render was performed.

## C: correspondence before surface treatment

The large source F321 left element can be represented by a real end partition on the preceding bank. With the retained floor0 camera and bank X/width, its near/far top corners fit within 1.4 pixels. Its top projects outside the left boundary through F320. The new visible faces have finite thickness; the fitted value describes the near face, so the native box center includes half its thickness. `saved_effect_native_receipt.json` checks the actual saved mesh vertices, rather than merely repeating the setter target.

For the corridor, source F326/F330/F335 show a central bank whose rear panel is taller than its longitudinal divider. R14 hardcoded a different bank center and used a common panel/divider height. The first near chair in F326/F330 leaves the view by F335; the visible F335 chair is a farther chair. The new study retains that distinction.

A fixed-camera trial forced a worktop around 0.56 m and left a 31.9 px corner residual. The joint trial adds the observed bank/chair controls to the existing R14 room/column/sign/foreground-board bundle. Across all measured controls, median error changes 6.96→4.66 px, RMS 14.60→6.40 px and maximum 91.28→22.53 px. The candidate worktop is 0.718 m; its rear panel is 1.288 m and divider 1.143 m. The camera/lens and geometry move together. Fixture rectangles were refitted under the same camera; the source corner fit is 2.34 px L2. These measurements are not an actual-image approval.

The rejected joint JSON with `invalid_closure_binding` is a probe implementation failure: a Python closure read column dimensions after local names were reassigned to table dimensions. It is not evidence of a nonprojective source or a failed scene method. The corrected script stores the second column before reassignment.

Candidate near chairs use the observed shorter/narrower back proportions and corrected positions; the plant uses native polygon leaves at several world depths with a real pot. The lower room's successful R14 near architectural face remains intact.

## D: separate the light event from fracture onset

The frozen runtime tied the floor40 ceiling fan to glass start F331, so it could not produce the source fan at F330. The candidate separates light onset F329, an authored F330 ceiling support, fracture onset F331 and the peak F331–333 receiver palette. Receiver colors were sampled from identified source regions; neither global exposure nor source rasters drive the native shader.

The candidate also adds fixture pigment appearance states at F318–321, lamp pools attached to actual worktops, a lower-floor pool, a later soft ceiling wash and a fading angular lower fan. The original real surface/depth support remains. Entry curves use a nearer true depth; all eight sampled rays now hit their own native curves before architecture in the saved scene. Larger pane edges have a stronger hierarchy, while their topology remains an open visual issue.

## Native proof and limits

`environment_native_receipt.json` summarizes exact full evidence retained in gzip. The isolated candidate was built with the unchanged R14 actor solely to test environment regressions: all 46 frames plus a shuffled replay retain identical bones, material controls and effect state; 913 actor visibility samples have zero structural blockers. F309 effect rays separately have zero structural blockers. The saved scene bytes match before/after read-only evaluation. No runtime setter or local render is used in `check_saved_effects.py`.

Root's R15 anatomical grip, elbow and face work must still be integrated and rechecked against this changed camera. The R14 numerical grip used in the environment test is not a semantic hand-contact approval. `arm_geometry_peer_review.json` supplies read-only source normal widths and uncertain shoulder/elbow/wrist estimates for that work.

Source fracture topology, detailed cloud/city art, some furniture details, environment pigment and final continuous motion remain open. All final quality gates remain false. The next actual canary should include F332 and a camera-entry/transition key in addition to the affected R14 keys; actual rendering belongs to GitHub.

## Promotion boundary

`prepare_candidate.py` composes `runtime_candidate/illustrated_office_candidate.py` and `runtime_candidate/office_contract.json` from the frozen R14 source. It edits neither production file. For promotion, root must deliberately adopt the reviewed candidate and restore the production `ROOT`/`CONTRACT_PATH` paths, update version/provenance and canonical driver source closure, then perform the combined saved-scene proof. The candidate's own source ID is not a GitHub production driver ID.
