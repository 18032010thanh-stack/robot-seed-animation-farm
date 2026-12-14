# CUP R11 — persistent native sequence candidate

This is an independent **F7954–F7994, 41-frame** development route. The
preserved `cup_7975_canary_r10e/entry.py` still accepts only F7975, and the
first R11 art proof remains frozen under `cup_r11_art`.

## What changed

The first art proof supplies a connected neckline, broad arm masses,
packed hand silhouettes and thin brown-gray internal finger marks. The
sequence reuses those actual native mesh components instead of creating a
separate character mesh bank for each frame. Native relative shape keys
and the existing 58-bone rig hold every authored frame. The head, camera,
room, hatch, bowl, face animation, bowl lighting and full-parent steam
remain V1 source components.

Sparse, manually authored component controls follow the original source
camera. The early far hand uses one hooked-cap drawing, then changes to
the frontal packed drawing at F7969. The source has this view change;
stretching the F7975 drawing through the whole shot would not reproduce it.
The face's original blink/smile event keys are baked on all 41 frames.
Hands and forearms remain outside the rendered view through F7957; the
first approach drawing is F7958 and the visible rim grip follows at F7959.

The original F7975 closed hand geometry is constructed at that frame only.
The separate sequence controller transports whole rigid palms, articulates
fixed-length digits and solves fixed upper/forearm links. It does not pull
individual mesh points away from contacts or alter the old source guard.
The F7975 head, hands, bowl, bones, root and camera are compared before and
after sequence authoring. Other frames have no inherited contact approval.

## Validation and honest limits

`entry.py --build-only` builds all 41 source states, saves and reloads the
native Blender scene, and scrubs all 41 frames in reverse order. It compares
sampled evaluated art vertices, all bone matrices, camera, root and face/art
visibility against the pre-save states. This catches stale face visibility,
unbaked art, or animation that works only while the Python builder runs.

Actual construction triangle crossings at F7962, F7969 and F7975 are
reported explicitly. Hidden construction is still available for inspection
and shadow support; camera artwork is never reported as proof that hidden
contacts are valid. The result must pass direct GitHub-render comparisons
and construction review before G1/G2 can become true.

The art is reusable within the source camera/pose family. It is not a
generic character for arbitrary 360-degree camera motion. Inferred wrists,
hidden elbow positions and depth remain authoring choices, not uniquely
recovered anatomy. Native art meshes have nonzero, curved scene depth and
genuine rig deformation; no reference frame, raster texture, AI image or
compositor character card is an input.

## Interface

From `gravity`:

```sh
python research/cup_r11_sequence/entry.py -- --source-id
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r11_sequence/entry.py -- \
  --start 7962 --end 7962 --out OUTPUT --save-scene --build-only
```

Every requested range must fall inside 7954–7994. The native scene always
contains all 41 authored states. Removing `--build-only` requires the actual
GitHub Actions environment. Local rendering is prohibited by the entry.

The next useful picture keys are F7962, F7969, F7975, F7990 and F7994. Review
pose, neckline, hand silhouette, bowl occlusion, source-timed expressions and
lighting before dispatching the 41-frame motion package. Successful native
builds or render jobs alone do not constitute visual approval or FINAL.

## Files

| File | Ownership |
|---|---|
| `tracks.py` | Source-view body, arm, hand and view-variant controls |
| `pose.py` | New whole-pose trajectory with immutable palm/link profile |
| `surface.py` | Persistent native component meshes and 41-frame art keys |
| `entry.py` | Build, source identity, construction diagnostics, save/replay and GitHub-only render |

The reference media is private and is not part of the source closure or
repository delivery. Source observations are authored controls only.

## Frozen native build result

Source identity:
`5bda8a4e99e7adee3c7fafc7ca0dc72e90ec125dc5b9809e0f10da0057e9e126`.
The final local operation was build-only, under Blender 4.3.2; it made no
render calls. The complete report is `native_build_receipt.json`, with the
80 dependency hashes in `source_closure.json`.

| Check | Actual result |
|---|---:|
| Build, save, reopen and verify | 115.30 s |
| Authored/replayed source frames | 41, F7954–F7994 |
| Persistent art meshes / vertices | 56 / 15,585 |
| Rig bones | 58 |
| Maximum fixed-link residual | 1.238e-7 m |
| Maximum arm IK reach residual | 0.0 m |
| Reopened surface sample / matrix error | 0.0 / 0.0 |
| F7975 protected mesh difference | at most 5.47e-7 m, below 1e-5 m tolerance |
| F7975 construction crossing pairs | 0 |
| F7962 / F7969 construction | FAIL; counts preserved in the receipt |
| Visual / motion / overall gate | G1=false, G2=false, G3=false |

An earlier build caught stale hidden-viewport mesh evaluation during reverse
scrubbing. Both hand variants now remain evaluated for inspection, while
native render visibility selects the active drawing. The corrected saved
scene replays every frame without a builder callback.

The editable scene is
`outputs/volume-5bda8a4e99e7adee/cup_r11_sequence_7954_7994_animated.blend`,
SHA256 `9fbc41c1726c4ac364c819d82345e64343031f00ba7d8c40d4e89b804327fa99`.
This is a build checkpoint, not an accepted render or a completed video.
