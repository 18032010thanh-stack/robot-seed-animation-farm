# CUP R14 — bounded shared arm support, rejected at clearance

**This candidate is frozen as a failed construction experiment. It is not
ready for GitHub dispatch.** The corrected application reached all five
sparse poses, then the unchanged strict clearance gate rejected F7962. No
R14 native scene was saved, no R14 cache was published, and no render was
performed. R12 and R13 remain unchanged.

Frozen source:
`9521aa08121b6c8fd9e4bc8e04ff8a6447621d7a34469a9a946194ce4f6cceb0`.
The complete closure contains **92 runtime inputs**, including all 86 R12
inputs, its published closure, the source-ownership observation data, the
native overlap query coordinates, and the three new Python modules.

## Purpose and bounded method

The actual native arm sheets intersect in source regions where the exact
reference frames show the near/right arm in front. Frozen R12 has 155
proper arm/arm triangle pairs at F7962 and 40 at F7969. Independent curved
supports indexed by their original canonical coordinates do not provide a
stable shared order after projection. The source observations and proposal
are in `research/cup_shared_support_r14_proposal/`.

R14 changes only the depth support of the five far-arm and seven near-arm
objects. It retains their existing topology, projected vertices, UVs,
materials, bone ownership and object transforms. The 44 hand, hook and body
objects, physical construction meshes, rig, head, bowl, root and camera are
protected. No ray-visibility flag is changed. A blanket whole-near-hand
depth rank is deliberately excluded: the exact source does not support that
ownership at the R13 inner-hand crossing region.

For each of F7962, F7969, F7975, F7990 and F7994, a quadratic reciprocal-depth
field is fitted to the existing native arm geometry in camera coordinates.
Both arms use the same nonplanar field. The offset order places the near
components ahead of the far components and preserves painter order within
each arm. Vertices move only along their existing camera rays.

One global separation is computed from the maximum actual projected
triangle size and the field's Hessian. There is no iterative depth push.
The maximum interpolation-error bound is **0.0000322850410567 inverse
metres**, the reciprocal-depth numerical margin is
**0.000156223184153**, and the resulting order step is
**0.000220793266266 inverse metres**. The target is at least 0.5 mm of depth
order, with explicit rejection above 20 mm of individual displacement or
1 mm of balanced arm depth-centroid change. These bounds and acceptance
tolerances were not changed between the two build attempts.

## The application error and its demonstrated correction

The first attempt stopped before geometric clearance. Its inherited Basis
shape key contains canonical design coordinates of roughly 470–608 units;
the native pose coordinates are about one metre. Blender's float32 relative
shape calculation subtracts and adds those widely different scales. The
same fixed target evaluated 19–42 micrometres away from the intended native
position, exceeding the existing 10-micrometre target invariant. Explicit
dependency tagging produced exactly the same errors, ruling out the
suspected stale-evaluation problem.

An isolated comparison recentered the numerical Basis reference on the
first authored native pose while leaving all absolute target pose keys
unchanged. The largest target error fell below **0.66 micrometres**, and
the largest projection error fell from about **0.033 pixels** to below
**0.00048 pixels**. Neither the support target nor its tolerances changed.
R14 applies this reference recentering once, only to the twelve modified
arm objects. Their topology, UVs and materials are untouched.

`basis_precision_diagnostic.json` records that fixed-target comparison.
It is an isolated debugging result, not a complete native replay receipt.
The identity of the first draft was not retained, and the diagnostic is
explicitly not represented as proof for the final frozen source.

## Corrected build result

The corrected run completed all five native support applications. Each
application passed the existing limits of 0.05 pixels of projected vertex
error and 0.00001 metres of target error. The protected geometry and
visibility comparison loops also completed at all five keys. The run then
stopped at the first failed clearance condition:

| F7962 proper triangle crossing pairs | Frozen R12 | R14 |
|---|---:|---:|
| Far arm / near arm | 155 | 0 |
| Far arm / head | 7 | 6 |
| Near arm / head | 0 | 0 |
| Either arm / bowl | 0 | 0 |

The seven R12 far-arm/head pairs were subsequently verified by reopening
the unchanged saved R12 scene, without rebuilding or mutating it. Thus the
head failure is an unresolved existing class; the lower pair count does
not demonstrate preserved visible depth ownership. **The clearance gate
remains failed.**

The entry did not reach native saving or reopening. Full ownership-ray
results and head/bowl precedence rows had been calculated in memory but
were not retained before the exception; no result is claimed for those
checks. F7969 arm/arm clearance is likewise not certified by the retained
failure log, even though its support application completed. The inherited
47-point F7975 layer regression was not reached.

`native_rejection_receipt.json` binds the complete source, original and
corrected failure logs, numerical diagnostic and independent R12 baseline
clearance. There were two build attempts, two limited numerical debugging
invocations and one read-only baseline inspection. There were no solver
iterations, no changed separation parameters and no local render calls.

## Runtime and remaining work

The entry retains the strict Blender 4.3.2, base-source, saved-scene and
cache-payload bindings inherited from R12 and the frozen R11 cache adapter.
The import-time numeric input
`research/cup_solver_r06/source_targets.json` remains part of the complete
closure. All scene opens use `use_scripts=False`, and all component scenes
receive the requested source frame. Cache intermediates stay outside
uploaded outputs. The local-render and archive guards remain unchanged.

The standard interface exists, but currently rejects before producing a
native artifact. There is intentionally no controller proposal for this
failed source. The five sparse keys remain the only intended scope; the
41-frame sequence has not been extended by this experiment.

The inherited physical hand/head/bowl construction failures, F7969's
semitransparent hand-sheet crossings, and the R13-specific opaque hand
crossing remain unapproved. This arm-support experiment installs no new
production shadow proxy. Actual R12/R13 images are still required to judge
their visible appearance. **G1, G2 and G3 remain false.**

The next useful decision is whether the retained far-arm/head crossing is
visible in the actual render and which surface must own that boundary.
That evidence should determine a separate bounded obstacle-aware support
change. Increasing depth offsets, flattening the artwork, silently changing
ray flags or bypassing clearance is not justified by this result.
