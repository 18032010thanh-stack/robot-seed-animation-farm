# RISE multi-frame execution — read-only code and existing timing inspection

## Recommendation

After the native neck canaries pass visual review, use the existing
start/end route in roughly 12-frame chunks for F8058–8117. No new scene
cache or infrastructure is required. This note does not authorize promotion
or dispatch a full 60 render. Frozen renderer and controller sources were
not modified, and no benchmark or local render was run.

## Existing behavior

`research/rise_r12_neck_contact/entry.py` binds the isolated character art,
then delegates to `build_volume.main()`. The driver calls `build_scene()`
once per invocation. That one call creates the room, actor, lighting and
the requested FX interval. It then bakes all 60 rig/camera poses, constructs
the requested native art states and optionally saves one animated blend.
The final start/end loop changes frame state and calls Blender render for
each frame. It does not reconstruct the room or rig inside that loop.

For a 12-frame request, the default art selection is those same 12 frames;
no `--art-frames` override is needed. The guard rejects a requested output
frame without its native art state. FX and art remain scoped to the chunk,
although the saved rig/camera animation spans all 60 poses. Consequently,
each12-frame saved scene correctly keeps its full-scene-complete flag false.
Do not relabel that flag merely because the assembled outputs cover60 frames.

`control/renderctl.py::run_batch()` launches one `subprocess.run()` per
planned chunk. Multiple one-frame chunks packed into one runner are still
separate Blender processes. They share neither a live rig nor a built room.
The batch grouping only schedules serial commands on the same runner.
Neither the RISE wrapper nor the retained driver enables Cycles persistent
render data; scene-object reuse inside one process is the supported benefit.

## Existing GitHub measurements

Evidence: GitHub run `49229697652`, batch `b004`. Actual R11 source SHA256:
`760c69161e31b1655f99309df2e6fbf21a77250d3c85b6f21c663253b649e1ed`.
The existing `F008098.json`, `F008099.json`, `F008107.json`, `F008108.json`
and `render_frames/batch_receipt.json` supplied these timings. All four
renders used 16 samples at 1920×1080. These are R11 single-frame measurements,
not a new R12 multi-frame benchmark.

| Frame | Scene build, s | Native art build, s | Render, s | Complete Blender command, s |
|---|---:|---:|---:|---:|
|8098|34.35|4.08|39.00|88.78|
|8099|33.82|4.40|38.73|88.99|
|8107|33.93|4.17|39.25|88.93|
|8108|33.70|4.36|39.22|89.04|
|Mean|33.95|4.25|39.05|88.94|

The batch consumed355.7484 seconds. The `build_seconds` field measures only
the initial `build_scene()` call. It excludes later rig-key baking, native
art construction, validation, scene saving and process overhead. The mean
remaining time after subtracting scene build, art build and render is 11.69
seconds; that remainder has several causes and is not a measured rig-build
timer. Observed single-frame peak RSS was831.72–861.20 MiB. No 12-frame peak
memory measurement is claimed.

## Controller configuration without runtime changes

For one stable RISE shot with `range_mode: independent`, the current planner
uses:

```text
n = floor((batch_seconds - runner_setup_seconds - startup_seconds)
          / seconds_per_frame)
```

Example budget inputs are 650 seconds/batch,60 seconds runner setup,
50 seconds startup and45 seconds/frame. They yield 12 frames per chunk:

| Chunk | Inclusive source range |
|---|---|
|1|8058–8069|
|2|8070–8081|
|3|8082–8093|
|4|8094–8105|
|5|8106–8117|

The ordinary command remains:

```text
blender -b -t 3 --python-exit-code 1 --python research/rise_r12_neck_contact/entry.py -- --shot rise --art-profile hybrid_rise --start {start} --end {end} --out {out} --save-scene
```

This reduces cold room/rig constructions from 60 to 5 while still creating
all 60 required art states. The observed mean scene-build component alone
would fall from about 2037 seconds to about 170 seconds if comparable; that
1867-second saving is an arithmetic estimate, not a measured chunk result.
Five jobs can be scheduled with the existing runner limit. Four simultaneous
runners mean a second scheduling wave for the fifth job.

Use `independent` for frame-level reuse and contiguous missing ranges.
`whole` deliberately reruns an entire declared range if any frame in it is
missing; it is suitable for explicitly fixed chunks when that behavior is
desired. Cached holes can split an independent range into smaller remaining
commands, which is correct for rerendering only affected frames.

Cache identity includes shot ID, range mode, runtime, quality identity,
dependency hashes and command. Changing from separate canary shot IDs to a
new full 60 shot ID will not automatically reuse the canary frames even with
the same native source hash. Preserve identities deliberately when reuse is
desired; do not assume batch grouping or native-source equality alone makes
two controller frame keys interchangeable.
