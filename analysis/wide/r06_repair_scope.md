# R06 wide-shot repair scope

The R04 visual gate failed. This revision addresses the rigid-bar defect and
several resulting contact/occlusion errors, but does not claim complete source
likeness. The raw source is the sole reference; no other experiment was read.

## Changes

- Replaced the twisting shaft quad with consistent far-first / near-last
  vertices generated from a single near-to-far axis.
- Matched visible near hubs and plate face aspects at134/140/146, keeping the
  plate broad until the observed turn. Hidden hub coordinates are explicitly
  inferred drafting continuations, not claimed raw observations.
- Kept the far face occluded through133 and exposed its thin right rim at134.
- Added late152/154/156/158 plate poses, including the edge-on154 exposure and
  the opposite visible front face at156. The shaft keeps turning upward.
- Added source-paired exposures to the bar and grips. Full body/cloth exposure
  matching remains incomplete.
- Built palm/thumb masses around the finger groups, used the measured visible
  grip centers, and hid the occluded far grip in130–135.
- Corrected forearm/wrist-band overlap behind the near plate. When inspection
  revealed that moving the grips detached them from the previous late arm
  shapes, added coordinated late shoulder/forearm/cuff endpoint shapes.
- Added the observed late head shift to the left instead of holding152.

## Local evidence

Full-HD8sample candidates were directly inspected at134/140/146/158. The
first candidate retained a floating wrist-band and hid the shaft behind the
front disk recess; both were corrected. The next candidate exposed late hand
detachment, which was corrected before the final snapshot.

The earlier build-at140→native158 replay exactly matched a fresh158 build,
but subsequent contact/occlusion revisions require their own remote native
replay. Do not apply the earlier probe hash to the final source file.

## Remaining blockers

The body anatomy, knee/sole pivot, hand shape, face, cloth identity/path and
contour animation, foreground drawing, grass and environment finish still
differ visibly from the source. The near stack shading and far plate surface
are simplified. The coordinated late arm repairs improve attachment but are
manual approximations. Continuous all-frame source comparison and full native
validation must follow the new render. No whole-film QA round is complete.
