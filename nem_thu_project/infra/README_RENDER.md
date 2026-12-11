# Current-project render adapter

Target repository: `18032010thanh-stack/robot-seed-animation-farm`.
Task branch: `nem-thu-parkour`. Remote project folder: `nem_thu_project/`.
Workflow source: this folder's `nem-thu-parkour.yml`; deploy the identical text at `.github/workflows/nem-thu-parkour.yml`.

This adapter uses the unchanged, source-verified V10 Blender runtime and artifact manager from the user's V11 package. It is a new task-specific push-trigger adapter, not the V11 local `gh`/`workflow_dispatch` controller. It does not require default-branch registration or local credentials. The V11 package is retained unchanged in `render_control/` for provenance and reusable checks. Its old EP02 renderer, requests and dispatch markers are not executed.

## Frozen source and requests

After scene, narrator, compositor and settings are final, run:

```bash
python3 nem_thu_project/infra/control.py seal
python3 nem_thu_project/infra/control.py preflight
```

`input_lock.json` hashes actual scene/audio source, render settings, controller/workflow and unchanged runtime files. Only run-request/gate changes are excluded from the render identity. Every render job verifies those bytes again and records its actual GitHub commit. The preview and production commits can differ only in operational request/gate or other non-rendering text; any meaningful rendered source/settings/audio change invalidates the gate and needs a new reviewed preview.

Push a complete scoped commit containing `infra/run_request.json` to the task branch. Only a change of that path triggers this workflow. Creating/uploading code without changing the trigger file does not launch a render. Before an update, inspect the actual branch head and current active runs; use a non-forced Git ref update with an expected-head lease. Do not modify main or another film's branch.

## Preview pipeline

`run_request.json` initially selects `preview` with an explicit request ID. Prepare verifies source and generates Vietnamese narration once via pinned edge-tts 7.4.2 and NumPy 2.2.6. TTS has bounded provider calls and TLS verification enabled. The measured WAV duration determines integer total frames at 30 FPS. The audio artifact includes exact WAV/MP3, timing, generation receipts, subtitles and a SHA256 receipt.

Render then produces ten semantic risk samples and a genuine two-second continuous motion clip at the same native 1080 × 1920, Eevee eight-sample settings used for production. Global frames are zero-based. Blender 5.0.1's official archive hash is checked by the unchanged runtime script. Eevee uses Xvfb and Mesa software rendering; the runtime adapter installs the required libraries. No hardware acceleration or speed is claimed before the run.

The assemble job downloads verified current artifacts and the exact same narration, checks frame/source/audio identity, retains the background clip and sampled PNGs, and calls `audio/assemble_video.py` to make a voiced two-second preview with progressive story cards. It verifies dimensions, FPS, decoded frame count, video codec and presence of audio. The source and final composites must still be inspected visually by the assistant; technical pass does not claim user approval.

When a previous preview produced valid speech but its scene failed, a new preview request may provide `audio_source` with the observed artifact/run IDs, WAV/timing SHA256 and unchanged story/generator SHA256. Preflight verifies the source hashes; prepare restores that immutable artifact and verifies its receipt and every delivered audio file. It then writes a new receipt bound to the new render identity, preserving the original source run/identity under `derived_from_audio_source`. Only the receipt is rebound; WAV, MP3 and measured timing remain identical, and the TTS provider is not called. The new preview uploads this verified audio plus the new receipt, so subsequent production uses the newly reviewed preview's artifact/run normally.

## Production gate

There is intentionally no `visual_gate.json` until actual preview output is inspected. The record must contain all of:

- `reviewed: true`, `technical_only: true`.
- The actual matching `render_key`.
- Integer `preview_run_id` and immutable `audio_artifact_id` for the reviewed narration.
- Actual `audio_sha256` and `timing_sha256` from its receipt.
- Nonempty `review_findings` describing framing, jump/landing motion, geometry, lighting, pixel texture, card legibility and narration review status.
- Nonempty `preview_artifacts` containing observed artifact IDs/digests and the reviewed source head.

After that technical review, create a new request ID and switch `mode` to `production`. The full run downloads the original preview audio artifact by immutable ID and run, verifies all audio bytes against the gate, and never regenerates speech per shard. At current settings, frame ranges use 120 frames per shard and at most six active render jobs; actual runner availability can queue jobs. Every job has a bounded timeout. The matrix has fail-fast false, and frame coverage is exact and deterministic.

Successful shards remain usable across a targeted native retry of a genuinely transient failure. Assembly accepts the newest matching receipt for each current job, verifies checksums and source identity, then requires exact ordered frame coverage. Missing or duplicate frames stop assembly. Code/quality/input problems must be fixed before another request; never blindly retry successful scope.

## Cloud output

The full assemble job concatenates the verified background, adds the same measured speech and current story cards, and delivers `NEM_THU_FINAL.mp4`, `NEM_THU_SCENE.mp4`, selected proof images, compositor/background/delivery receipts. It installs pinned Pillow 11.1.0 and NumPy 2.2.6 plus system FFmpeg/DejaVu fonts. No release publication or messages to other people are part of the workflow. Rendered files are temporary GitHub artifacts, not Git blobs; the user-facing result must be retrieved and preserved before expiration.

## Artifact retrieval in Chat

Read run, latest jobs and artifacts via the GitHub connector; confirm current head/request and immutable IDs. Call `download_workflow_artifact` only for selected current artifacts. The returned `file_uri` supplies the byte URL without a local gh login.

`receive_artifacts.py --root <task-download-folder>` reads one JSON object on stdin containing `repository`, the actual API `run` object, the complete current `jobs` and `artifacts` arrays, and `downloads` records with `artifact_id` and its connector `file_uri`. It invokes the original V10 snapshot and artifact manager with these observed responses, verifies immutable ID/size/API SHA256/ZIP CRC, then safely extracts the selected bytes. Signed URLs are not retained in receipts. For 100 or more jobs/artifacts use a paginated V10 snapshot, rather than this deliberately small current-task bridge.

The delivery bridge was tested on one existing 248,667-byte artifact from this repository; returned bytes exactly matched its API SHA256 and ZIP CRC. That read-only transfer check is not evidence that the new scene has rendered. The real preview/full runs and their evidence must be recorded separately.
