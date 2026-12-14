# Bounded whole-grasp probe — not integrated

A single analytical experiment was run while the R11 sequence native
replay was being fixed. It did not render images or change frozen source.
No search loop, additional collision penalty or per-vertex depth push was
used. It is recorded so the next session does not repeat the same experiment.

Starting from the preserved F7975 palm and finger profile, the experiment
kept both wrists at their F7975 bowl-local offsets and transformed the whole
palm bases with the bowl's rigid orientation. The far fingers used the same
explicit early hook articulation as the sequence; the existing 0.62/0.49 m
upper-arm/forearm links were solved through the retained two-bone IK.
The native surface used the actual saved R11 full-shot construction and
unchanged topology. Evaluated triangle crossings were measured independently.

| Frame | Hand–hand | Far hand–head | Near hand–head | Far hand–bowl | Near hand–bowl |
|---:|---:|---:|---:|---:|---:|
| 7962 | 270 | 0 | 0 | 727 | 0 |
| 7969 | 90 | 0 | 178 | 0 | 0 |
| 7975 | 0 | 0 | 0 | 0 | 0 |
| 7994 | 0 | 0 | 0 | 0 | 0 |

Bowl–head crossings were zero at all four sampled frames. The maximum
fixed-link residual was 1.384e-7 m and IK reach residuals were zero.

The test improved several diagnostics, but F7962 and F7969 still failed.
Those failures are sufficient to reject this as a completed grasp solution.
It was not integrated into `pose.py`. Whole grasp transport is a useful
future direction for the held range, but another hidden-contact experiment
should wait for actual source/render comparison of the new native artwork.
No visual gate or continuous contact approval follows from these numbers.
