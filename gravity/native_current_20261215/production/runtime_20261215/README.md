# Native scene adapter, 15 December 2026

Use `render_entry.py` only to connect a native Blender entry to the existing
`control/renderctl.py` freeze, plan, run, cache and assembly pipeline.

Native entries accept `--frames 60,61,... --out ABSOLUTE_DIRECTORY --width 1920
--height 1080 --samples 16` after Blender's `--`. They write `F000060.png` and
optionally a saved native `.blend` into that output directory. Source frame
numbers remain zero based. Never load reference pixels into the native scene.

`make_manifest.py` creates a separate manifest at the `gravity/` root and
validates its declared dependencies without launching Blender. Supply every
local renderer dependency and the source-comparison gate as explicit paths.
Do not modify the historical `render-project.json` or `render-request.json`.

The adapter preserves native files, raw log, direct-child return status, CPU
time, peak RSS and the actual execution backend in `outputs/stage2-20261215/`.
Completed PNGs are copied to renderctl's temporary directory; renderctl then
retains them under its original content-addressed frame receipts. A partial
renderer failure does not delete already completed native evidence.

Use `GRAVITY_BLENDER` for an explicitly selected runtime executable. Do not
change GitHub identity environment variables in Cloud. A Git checkout may
legitimately provide a commit in a Cloud execution receipt.

Technical completion remains `NOT_REVIEWED`; it never grants visual or final
approval. Production source comparison and continuous-motion review belong
to the coordinator's actual image and video QA.

## Retained EMPTY benchmark ingestion

The retained F8437 native replay rendered successfully. Its original ingestion
validator required Cloud execution commits to be null, while this restored Git
checkout recorded its real commit. `empty_ingest_git_checkout.py` is an isolated
extension that accepts an explicitly supplied and locally verified commit and
keeps the legacy native, source, event, image and receipt checks. The legacy
ingester and its frozen dependency closure remain untouched.

The observed recovery imported F8437 into the existing controller cache without
starting Blender or modifying any of the nine raw evidence files, including the
native file. This benchmark contributes no new timeline coverage and has no
visual approval. `RUNTIME_PROBE.json` preserves both the original adapter failure
and the successful ingestion recovery.
