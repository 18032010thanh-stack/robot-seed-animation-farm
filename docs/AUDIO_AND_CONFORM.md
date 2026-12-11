# Audio and final conform

The sole source remains the user-confirmed old reference, SHA-256
`5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04`.

The video has26,754 frames at30fps, or891.800 seconds. Its stereo AAC stream is44,100Hz, approximately128kb/s, starts at0 and lasts891.855238 seconds. The additional55.238ms is source audio/container timing; it must not be mistaken for missing video frames.

## Sound method

Preserve the user-supplied reference soundtrack as the timing master. A local AAC stream-copy extraction is available as `analysis/audio/reference_audio.m4a` (14,424,276 bytes, SHA-256 `a06712bd9b167dda0b00ad412cc9f415b9b0306a1cdde9d3a2945125b4e021ac`). No lossy audio re-encode was used for this extraction. It is a source-derived component, not newly synthesized dialogue, music or sound effects.

The active inspection interface supplied audio but this model session did not expose playable audio perception. No claim is therefore made to have listened to or transcribed its words, music or individual effects. The inherited track retains those source events without inventing replacements. Detailed semantic sound labels remain unverified.

For a silent motion gate, keep its source frame interval in the receipt. To review with source sound later, source audio starts at `source_frame_in / 30`; no arbitrary gain, music replacement or per-shot retiming is allowed. The full-film assembly must preserve the common zero time origin and source end timing.

## Final assembly prerequisites

1. Every non-black source interval must have authored native scene coverage. Short prototypes cannot be repeated or extended to fill missing shots.
2. A receipt must identify the exact authoring commit, source hash, frame range, resolution, native-replay checks and actual rendered outputs.
3. Continuous image and motion comparison is separate from native reproducibility. A successful GitHub job does not approve visual fidelity.
4. All segments must conform without missing/duplicated frames to `[0,26754)`. The black tail is the actual source tail `[26565,26754)`, not a substitute for unfinished scenes.
5. At least three comprehensive review-and-repair rounds must cover the assembled full film and its soundtrack. Present pilot revisions do not satisfy that full-film requirement.

There is no completed full-film assembly at this checkpoint.
