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
