# Native shot entry and archive contract

This records the working V1 controller/archive interface. It does not grant
graphics, motion or final approval. Reuse it when adding actual source shots.

## Source and scope

- Declare exact zero-based source-frame limits. Reject requests outside them.
- Keep the approved V1 source and earlier useful candidates unchanged; use an
  isolated module for a new representation or actual source-shot family.
- Hash the complete runtime dependency closure, including numerical controls.
  Do not include generated receipts or local paths in the source identity.
- Distinguish a full rig bake, selected artwork/FX states, a full native animated
  scene and actual rendered frame coverage. They are different claims.
- Builder code may run locally for structural validation. Actual Blender image
  rendering requires the real GitHub Actions environment; never spoof it.

## Controller interface

The command accepts `--start`, `--end`, `--out` and `--save-scene`. Output picture
names are `frame_%06d.png` at1920×1080,30fps, retaining the global source index.
Use the pinned Blender4.3.2 archive and declared render settings. A sparse
`--frames` option must name only actual authored states and may not invent holds
or fill omitted source content. Use a valid source interval for motion clips.

## Durable uploaded output

Put native scenes and their per-frame receipts in
`outputs/volume-<first16-source-sha256>/`. The retained insert entry also uses
the separately allowed `native-insert-` prefix. The archive is deliberately
restricted to native `.blend` files and `F######.json` receipts in these folders,
plus controller-owned hashed PNG/receipt pairs in `render_frames/`.

Each rendered frame receipt must contain:

- `frame`, `source_sha256`, actual GitHub `commit` and preferably `run_id`.
- `external_reference_images: 0` and the measured image-input inventory.
- `png_sha256` and `bytes` for the actual rendered PNG.
- Renderer/runtime, dimensions, actual baked scope and unresolved quality gates.
- Saved scene checksum and native replay results when available.

Do not write extra overview JSON, reports, images, source video/audio, comparison
boards or builder intermediates inside uploaded output roots. Keep build-only
reports outside those roots or include the needed structural fields in the
per-frame receipt. A new archive layout requires explicit compatibility work;
renaming a native directory does not make it valid automatically.

## Native replay and actual review

Save, reopen with scripts disabled, then verify representative forward and
reverse frame evaluation, all relevant scene frames, bones, camera, evaluated
surfaces, visibility, material controls and FX. CUP41 exposed stale geometry
when `hide_viewport` disabled evaluation; keep alternate meshes evaluated and
use render visibility for the authored view switch.

Packaging-only changes require a new dependency identity but do not justify
claiming that an older native build used the new source. Retain the actual
built hash and document the exact non-geometry delta. Do not rerun expensive
construction solely to refresh a report label.

After build checks, inspect actual same-frame GitHub pictures and source-speed
motion. Preserve real contact/occlusion failures even when camera artwork hides
them. Successful builds, hashes and Actions jobs never establish G1/G2/G3.
