# Render toolkit audit

Status: code inspected; no renderer fixture, scene render, or GitHub mutation performed in this audit. All 18 supplied FILES.sha256 entries verified. The uploaded archive is GITHUB_RENDER_CONTROL_OPTIMIZED(5).zip, not the filename stated in the request. No compare.py is included.

## Reuse and adapter contract

Keep renderctl.py, runtime/setup_blender.sh, runtime/fetch_prior.sh, the portable workflow, and the three monitoring/recovery tools. They already provide dependency hashing, exact PNG receipts, missing-frame planning, bounded parallelism, targeted reuse, coverage checks, encoding, and decoding. Add a project scene adapter and timestamp comparison tool; do not replace this controller.

- A renderer command is an argv array containing {start}, {end}, and {out}; {root} is optional. It runs with the manifest directory as cwd.
- Inclusive source frames must appear as {out}/frame_%06d.png (or the manifest's explicit permitted pattern), at the exact manifest dimensions. A script can invoke Blender with --python and parse arguments after --.
- The manifest must declare native rational FPS, dimensions, runtime, quality identity, dependencies, authorization, and measured timing. The user's current instruction authorizes real project rendering; templates should remain unauthorized.
- The controller concatenates shots in manifest order. It does not establish reference timestamp coverage or ensure no content was omitted. Maintain a separate absolute reference-frame timeline and validate the complete union/order before assembly.
- final gating checks only the existence of review evidence and a permitted gate label. It cannot judge that evidence. Do not label visual/audio PASS without actual inspection; assembled files remain NOT_REVIEWED.

## Environment observed

Local Blender: 4.3.2. Example GitHub runtime: pinned Blender 5.0.1 Linux x64. Align one actual supported runtime before production; API changes and renderer differences invalidate comparisons. The example checksum is provided by the ZIP, not independently verified by this audit.

Local resources at inspection: 9 logical CPUs, approximately 8.1 GB available RAM and 7.6 GB free scratch disk. Native PNG sequences can exhaust this; monitor bytes per frame on the first real segment. These are local observations, not GitHub runner specifications.

Installer adds X/GL dependencies, ffmpeg, ffprobe, and checksum-verifies the archive. It does not itself select CPU/GPU, launch an X display, configure EEVEE/Cycles, or verify driver identity. Set these in the project adapter/workflow and record the observed backend. The assemble job runs separately and does not call the runtime installer: explicitly verify ffmpeg/ffprobe there before costly renders.

## Real production risks

1. whole mode preserves stateful execution, but one missing frame schedules the whole shot. It can create a batch larger than batch_seconds. Keep each measured shot safely inside chunk_timeout_seconds and the 120-minute render job limit. Avoid whole-shot workloads whose native timing cannot fit.
2. run_batch collects PNG receipts after each renderer process returns. A hard runner cancellation during a long process can lose that chunk's temporary output. Short, real timeline chunks mitigate this; do not assume the upload-always step preserves unfinished temporary files.
3. independent mode is appropriate only after proving the same actual project frame matches when rendered alone and in sequence (or after baking state). Do not turn it on merely to improve throughput.
4. Byte-different PNGs under the same identity cause a conflict. Pin engine, build, backend, seeds, color management, and output options. Prior partial whole-shot outputs can conflict with a nondeterministic rerender; preserve provenance and resolve conflicts explicitly instead of selecting arbitrary bytes.
5. Runtime/quality identity are declarations; the controller does not validate actual Blender settings. The adapter should emit an observed settings receipt and a dependency/source identifier.
6. Artifact retention is 14 days for frames/plan and 30 for delivery. This is not permanent project memory. Record IDs, SHA256, commit and expiry; move essential reviewed renders to durable storage with retrieval instructions in GitHub.
7. fetch_prior.sh accepts at most ten explicit prior runs and fails if a selected download fails. Select relevant, unexpired runs, and preserve downloaded exact-ID archives with artifact_manager.py. Do not repeatedly transfer all history.

## Smallest useful genuine-scene canary

Choose a short native interval actually present in the reference that exercises the shared character silhouette/materials, a visible hand or face, a representative action, and the intended camera. No synthetic fixture. First render exact diagnostic frames on one runner, compare at unchanged reference times, fix visible errors, then render the native continuous interval. Record first-frame/setup and later-frame timing separately; use measured conservative timing to plan subsequent work. Only validate independent frame execution using frames from that same interval. Reuse final-quality output in the full timeline.

## Cache and source policy

Include shared renderer code, rigs, shaders, fonts, color settings, shared geometry and common lighting in shared_dependencies initially. Include scene-specific geometry, animation curves, textures and baked state in that shot's dependencies. Hash transitive dependencies, not only the .blend; no caches/output directories in dependency globs. Splitting dependency scope is useful only after closure is demonstrated. Source and review evidence belong in repository history; large media require an immutable location and manifest entry. Never publish the supplied reference video or restricted assets merely to make the workflow convenient.

Use existing status + artifact_manager + recovery_plan together at checkpoints. Classify failures from the actual job/attempt log before targeted retry; quality failures require fixes, not retries. A technical SUCCESS is not visual approval.

## Native integration checkpoint — 2026-12-13 00:41:31 Asia/Bangkok

Observed run [49005003266](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49005003266), source `1382bb24ef32bf3ba999d31ac5377e237352a4a7`: queued since 00:38:36, with queued plan job `150730396322`, no job steps and no artifacts. The branch run collection contained exactly this one run. No earlier same-branch native run was observed to occupy the branch-specific concurrency group. Queue cause and runner assignment are not established; the connector rejected the individual job-details URL. There is no observed render or workflow failure to retry.

Concrete integration defect fixed locally: `control/runtime/fetch_prior.sh` searched `render-frames-*`, while `.github/workflows/gravity-native.yml` uploads `gravity-frames-*`. The copied helper now defaults to `gravity-frames-*` and accepts an explicit `FRAME_ARTIFACT_PATTERN` override for legacy imports. Current run has no selected prior IDs, so this defect does not affect its first render. Only this helper and this audit record changed; workflow and render request were not changed, and no new run was triggered. Shell syntax passed. The original toolkit's archived checksum record predates this documented project adaptation.

Before a future push-triggered reuse request: `RUN_IDS` currently comes only from `inputs.reuse_run_ids`, which is populated by workflow_dispatch, not by the present push request JSON. Explicitly wire authorized prior run IDs for push requests before relying on push-mode reuse. Do not infer that adding a JSON field alone enables it. Downloaded frame receipts are still validated against current dependency keys by renderctl; matching artifact names are not visual approval.

Repo-wide queue check at 00:42:22 Asia/Bangkok: 0 in-progress runs, 0 waiting runs, and 3 queued runs (`49005003266`, `49004938396`, `49004466801`). Their run-jobs collections expose 5 queued jobs in total, all requesting `ubuntu-24.04`, with `runner_id: 0`, empty runner names and no executed steps. The earliest queued job was created at 00:33:22. This confirms several independent branches await runner assignment; it does not establish account-wide concurrency/quota exhaustion or a hosted-service incident. No active workload inside this repository was observed to explain a local concurrency backlog. Exact scheduling cause remains unknown. No unrelated jobs were cancelled or retried.

## R02 request after actual local diagnostic

Local native R01 and R02 were rendered and visually compared while the hosted plan job had no runner. R02 source correction is real, not a retry of a failed job. The next push replaces only this branch’s unexecuted R01 using an explicit `[supersede-queued]` commit marker; the concurrency expression is false on ordinary commits. It tries ubuntu-22.04 for the same pinned Blender runtime. No unrelated job is canceled. Cause of ubuntu-24.04 allocation delay remains unknown. Explicit push reuse IDs are now read from render-request.json when dispatch input is empty; existing validation and limit10 remain.
