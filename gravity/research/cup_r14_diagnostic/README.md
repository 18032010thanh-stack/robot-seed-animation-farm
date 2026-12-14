# CUP R14 NON_APPROVED diagnostic adapter

This separate adapter is ready for actual GitHub diagnostic frames **7962
and 7969 only**. It preserves the failed R14 source and its strict gate.
**Head clearance, physical construction, G1, G2 and G3 remain false.**
It is not an approved revision, a full41 motion pass or a replacement for
the frozen F7975 construction proof.

Frozen diagnostic source:
`f9d08d79af7d858906461547aa47fa8a35a189d9d0c494f5f28f359c6c83b58c`.
Its closure has **98 runtime inputs**. The controller lists all 98 plus the
published diagnostic and original cache-adapter closures, for 100 explicit
planner dependencies. The frozen failed source remains
`9521aa08121b6c8fd9e4bc8e04ff8a6447621d7a34469a9a946194ce4f6cceb0`.

## Why a diagnostic is justified

Actual R12 F7962 visibly has a small dark arm stroke inside the lower head,
where the exact source shows uninterrupted head. Actual F7975 also confirms
the useful R12 neck/forearm layer repair. Those gains and failures are
recorded in `research/cup_r12_review/`.

The unchanged R14 target comparison removes the two arm sheets' mutual
proper crossings. The original overlap queries have 456 two-arm hits at
F7962 and 115 at F7969; coverage is unchanged and all now place the near
arm first. Their minimum gaps are respectively 3.012 mm and 2.316 mm.

Across 61,004 regular and crossing-neighbour camera probes at five keys,
543 unambiguous first-hit changes move from far arm to near arm at the
source's near-forearm boundary. At F7962 another 127 unambiguous and nine
near-coincident changes move from the stray far-arm stroke to the head
inside the uninterrupted source head region. No other first-opaque-domain
changes were found by this finite probe set. This is source-consistent
visibility evidence, not a rendered-appearance pass.

The original strict gate still fails: F7962 has **six far-arm/head proper
crossing pairs**, versus seven in R12, and five arm-vertex/head precedence
changes. These failures are retained explicitly. The separate diagnostic
eligibility check prevents new obstacle classes or unreviewed ownership
changes; it never changes the original clearance gate. It calls that
original gate and records the rejection in the native receipt.

## Verified native scope

One diagnostic preparation took **14.10 seconds** with the unchanged R11
and R12 caches already present; command startup including verification was
16.60 seconds. No full41 or R12 reconstruction was needed locally. The
adapter recreated the same frozen targets; no support, rank, margin or
depth-design parameter changed.

| Check | Result |
|---|---|
| Native art states | 7962, 7969, 7975, 7990, 7994 |
| Actual-render command scope | Single 7962 or single 7969 |
| Modified native arm objects | 12 |
| Retained hand/hook/body objects | 44 |
| Mutual arm proper crossings | 0 at all five keys |
| Far arm / head | 6 at7962; 0 at the other four keys; still FAIL |
| Other arm/head/bowl pairs | 0 at all five keys |
| Visible hand/hook art vs head/bowl | 0 at all five keys |
| Maximum projected-vertex change | 0.000476 pixels |
| Maximum native target error | 0.66 micrometres |
| Maximum depth-support vertex movement | 14.173 mm, below the unchanged20mm guard |
| Maximum balanced depth-centroid change | 0.00624 mm, below the unchanged1mm guard |
| Complete protected head/bowl/physical-hand vertices, bones, root, camera | Exactly unchanged at all five keys |
| All60 evaluated mesh-coordinate/transform hashes after save/reopen | Exactly equal at all five keys |
| Saved sampled mesh/bone/camera/visibility replay | Zero error at all five keys |
| Saved contacts and original ownership queries | Exactly equal at all five keys |
| Native ray flags | All unchanged |
| Retained47-point F7975 intra-domain regression | 0 inversions |
| Local render calls | 0 |

The saved diagnostic scene SHA256 is
`c87e435be7dfa227bd2ed9194e691508a46df753391cafb6d9ba5a180a31865f`.
The complete build receipt includes the fixed-target comparison, both gate
statuses, explicit failures, full native preservation and saved replay.

## Runtime and interface

The cache binds the complete98-file source closure, the frozen R12 saved
scene SHA256, Blender4.3.2 version/build, diagnostic scene SHA256 and every
cache payload. Numeric `cup_solver_r06/source_targets.json` remains in the
inherited closure. Its data is not source pixels. Manual observation boxes
are used only to verify first-hit changes; they are never geometry inputs,
textures, alpha masks or shading inputs.

All scene opens use `use_scripts=False`; every component scene receives the
requested global source frame. Cache preparation stays outside uploaded
outputs. The artifact directory is `outputs/volume-f9d08d79af7d8589` and
contains only the native blend and `F######.json` receipts. Archive and local
render guards are unchanged. Repeated commands in one runner reuse the
saved scene without `.blend1` files.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r14_diagnostic/entry.py -- \
  --start 7962 --end 7962 --out OUTPUT --save-scene
```

The same command accepts single7969. Other frames and multi-frame intervals
are rejected even though all five sparse states were verified. Actual
rendering requires GitHub Actions. `--build-only` does no rendering.

`controller_proposal.json` supplies the two diagnostic keys and complete
dependencies. On a cold runner, base/R12 preparation is reused once; later
commands in the same batch reuse this saved diagnostic. No render is
dispatched by this adapter itself.
