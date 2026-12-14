# CUP R11 — frozen native scene cache per runner

This adapter changes production startup only. It preserves the CUP41 source
`5bda8a4e99e7adee3c7fafc7ca0dc72e90ec125dc5b9809e0f10da0057e9e126`,
including its artwork, motion, failed F7962/F7969 construction diagnostics
and unapproved visual gates. The separate F7975 art source `7591b49a…` and
all frozen CUP files remain unchanged.

## First command and later commands

The first command on a runner copies the exact frozen dependencies into a
private directory under `RUNNER_TEMP`, then invokes the unchanged native
entry with `--build-only` for F7954–F7994. That entry performs its existing
full build, save, reopen and all-41 reverse-replay check. The adapter checks
all 41 receipts and the saved `.blend` SHA256 before publishing a cache.

Later commands on that runner reuse the same native `.blend`. Every cache
use verifies source files, Blender 4.3.2 and its build hash, all receipt hashes,
the scene hash and native object identity. It opens the scene with
`use_scripts=False`, sets the frame on every component scene, and compares
evaluated artwork, head, bowl, hand construction, all bones, root, camera,
face/art visibility and component-scene frames at F7962/69/75/90/94.

Rendering still requires the actual GitHub Actions environment. There are
no source-frame images, raster textures or new image-generation inputs.
The adapter never invokes the character builder on a valid cache hit.

## Additional import-time input found during isolation

The old 80-file native closure omitted one file read at import time by
`research/cup_bowl_r10/check_candidate.py`:

| Additional dependency | Exact SHA256 |
|---|---|
| `research/cup_solver_r06/source_targets.json` | `88963b0f86c85348c8755555e8984b2aebd60937397f2f6456fceeff222405e8` |

It contains existing numeric target observations, not image data. The
isolated preparation initially stopped at this import, before constructing
any scene. This adapter now explicitly checks and includes the file in its
complete source identity, dependency copy, cache manifest and frame receipt
as `preparation_data_sha256`. The old source identity was not rewritten.
The existing Git commit remains the complete provenance of older proof;
the old 80-file native identity alone should not be treated as a complete
cache key across changes to this additional input.

## Artifact and cache separation

The cache and all build intermediates are outside the Gravity project, so
old-source receipts cannot contaminate uploaded `gravity/outputs`. The cache
is atomically published after successful preparation, with a process lock
preventing duplicate preparation on the same runner. A mismatched or damaged
cache is rejected, never silently trusted or overwritten.

Each adapter command writes only `F######.json` and the editable `.blend`
under `outputs/volume-<adapter source prefix>`. The native scene is copied
byte-for-byte, rather than resaved; repeated sparse commands therefore do
not produce `.blend1` backups. Frame receipts have the adapter's own complete
source identity and explicitly record `base_source_sha256`,
`saved_scene_source_sha256`, cached blend SHA256, cache-hit status and replay
results. They retain `external_reference_images: 0` and all failed/unknown
quality gates. No archive guard is changed.

The exact cached `.blend` retains its original native source identity inside
the scene. That is deliberate provenance: the adapter does not change the
scene to make it look as though a different source created its geometry.

## Interface

From `gravity`, the command shape matches the frozen entry:

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r11_cached/entry.py -- \
  --start 7962 --end 7962 --out OUTPUT --save-scene
```

Use the same runner for another source key to reuse the native scene. There
is no promise that separate GitHub runners share the cache. The optional
`--cache-root` is for explicit test environments; it must be outside the
Gravity project. `--build-only` prepares or verifies the cache and writes
native receipts without rendering. `--source-id` works with ordinary Python.

`controller_proposal.json` supplies the five requested risk keys and a
conservative first-call startup estimate. Grouping more than one key in a
runner batch is what saves repeated builds; independent runners can still
work in parallel. The adapter itself performs no dispatch or scheduling.

Successful cache validation establishes deterministic native reuse. It
does not repair the frozen contact failures, approve the artwork, or count
as a completed video.

## Verified result

Frozen adapter source identity:
`3b5a6c3904b25ab476a0c7f4a88290cc40d89ead79d99651f0d1e51260eb204f`.
Its complete closure contains 83 files: the original 80, the published base
closure, the additional import-time JSON input and this adapter entry.

One successful cold native preparation and one fresh-process cache hit were
performed with `--build-only`. No images were rendered locally.

| Check | Cold preparation | Fresh-process cache hit |
|---|---:|---:|
| Requested receipt frame | 7962 | 7994 |
| Native full-shot builds | 1 | 0 |
| Startup including verification | 133.18 s | 2.44 s |
| Five-key surface replay error | 0.0 m | 0.0 m |
| Bone/root/camera matrix error | 0.0 | 0.0 |
| Art, face and component-frame visibility/state | Equal | Equal |

The same saved native scene SHA256 was used by both commands:
`bb14ec679c9ce6fd40ef1e4ddb6d6688fc405fe7372f3a656e5668aa4730c0bc`.
The artifact copy has exactly those bytes. After both commands the adapter
output directory contains one `.blend` and two `F######.json` receipts, with
no old-source cache files or `.blend1` backups.

`native_cache_verification.json` records the checks, timings, unchanged
construction failures and artifact inventory. `cache_manifest_verified.json`
records the source/runtime/native-scene/payload bindings. These timings
measure native startup and verification only; actual GitHub render time is
unchanged and still needs its own observed receipt.
