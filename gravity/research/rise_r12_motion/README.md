# RISE R12 all60 native art motion diagnostic

Scope F8058–8117 at30fps,1920×1080. This proof expands the frozen R12 native
actor/art construction to every source picture. It changes no runtime source,
geometry authoring function, pose, shader, renderer or quality setting.

The retained runtime source is `067c68c1438982c1c1e38a643cb68d4b89c5a6014d3ec4fd02196a7855c9ed42`.
The existing validator is reused with its validation frame tuple expanded from
eight sparse keys to all60. No local image rendering is performed.

## Actual construction result

All60 native art states,58bones and exact visible-state ownership survive
save/reopen with measured pose-matrix error0.0. The scene contains6,616
illustrated objects and5,811,486 vertices; peak reported process memory is
1,730.902MiB. The complete construction/replay took750.617seconds.

The private92,431,551-byte editable scene has SHA256
`0aaeb3a0570b341cca01aef174332882bbb9c80190121530adc9cf1d547bdd3c`.
`native_build_receipt.json` preserves every per-frame result and original
source closure. The scene contains the illustrated actor and design camera;
it does not contain the complete room or FX scene. The full-scene production
entry constructs those retained components when the exact native frames render.

## Meaning and remaining evidence

This closes the sparse-state construction gap for R12. It cannot establish
source likeness, smooth in-betweens, motion quality, contact or temporal FX.
The previous actual8098/8117 show a local neck-contact improvement, while
whole-room/floor/late projection and remaining body-art differences stay open.
No unreviewed R13 floor variant is merged. G1/G2/G3 and final approval remain false.

`controller_proposal.json` requests the actual two-second continuous interval
through the existing native entry and controller. Source-frame-dependent native
art/FX are generated per chunk at unchanged1920×1080/30fps/Cycles16. Whole60
construction was materially more costly than the earlier sparse proof; finite
chunks avoid loading all6,616 art objects on every render worker. The planner
estimate is provisional until actual timing is observed.

The proposal has no current runner allocation and is not itself a dispatch.
Motion review uses the existing exact decoded-frame comparison and interval
assembly tools; no timing offset, frame interpolation or reference pixels
are inserted into native output.
