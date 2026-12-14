# RISE floor R13 — actual F8058 review

**Not promoted.** The source/R11/R13 exact-frame comparisons show a useful
local pigment change, with mixed line registration. Wait for 8098 and 8117
before deciding a next floor correction. No floor runtime was changed.

Actual evidence: run 49239952227, commit prefix `be34ed`, artifact 16730600694,
ZIP SHA `aee1aaa12456ef17723901a5c79a0e968d4017eee33fbd51e01fc3500ab8f4d6`.
The root verified archive/source/native bindings. Candidate source
`bfd0952a26794ee26e066533ba7b7d099cf10dd94d510c2e4f41d0ca05ae18b2` retains
the **R11 actor**, not the separate R12 neck repair.

## Direct image finding

The front arc now has a stronger central section and a much weaker right
tail. That is visibly closer to the source's uneven pigment than the R11
uniform luminous arc. The diagonal scuff is broader and less overbright.
Those are local gains; the whole frame still has the inherited gray-centered
light pool, darker generic foreground, different wear/mottling and room
layout. R13 does not repair those larger differences.

The front-arc path change is mixed at this early key. At design x400, x480
and x650, the new arc sits 3.5 design pixels below the source, whereas the old
errors were 0, 1.5 and 2. At x260 the error improves 4.5 → 1.5; at x930 it improves
9.5 → 3.0. This is why local contrast improvements alone cannot approve the
shared surface placement.

Sparse same-station contrast probes support the viewed pigment difference:
at x400, source/R11/R13 local contrast is 19.85 / 13.09 / 18.22 levels; at x850 it
is 3.53 / 10.71 / 3.96. These are diagnostic strip responses, not visual scores.

The diagonal remains 6–7.5 design pixels too far right at y400/425. Its local
contrast is now 7.07 / 6.62 versus source 9.90 / 8.58, and its low segment still
has insufficient width (7 versus 10 design pixels at y468). Its direction and
position were intentionally retained, so this image does not support a new
gain-only correction.

The source/R11/R13 floor triptych and measurements remain private. The JSON
companion records image hashes, all sparse stations and the decision.
Above image row 660, only 80 RGB channel values differ from the R11 actual,
with a maximum difference of 3/255; that small raster difference is not
attributed to the separate neck candidate.

**G1/G2/G3 remain false; approved frames: 0.** The next review must include
8098 and the known late camera/floor residual at 8117.
