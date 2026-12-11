# Wet-track motion repair

`motion_repair.py` builds the repaired native shot for source frames **936–1008 inclusive** (`[936,1009)`, 73 frames at 30 fps). Source frame N is Blender frame N+1. Other frame requests fail explicitly.

The module imports this project's frozen `build_scene.py` drawing vocabulary. That file is deliberately unchanged because other authored shots depend on its helpers. No separate AI experiment, old reconstruction, image plane, movie texture, or image playback is used.

## Changes

- Head position, approach scale, hip height, both ankle-weight soles and both wrist-cuff centers are authored from direct raw-source observations at three-frame intervals.
- Native mesh and curve shape keys articulate each knee and elbow while preserving the rigid illustrated ankle and wrist weights. The lifted left cuff and planted right foot are distinct at source972/990/1008; the opposite contact is visible at source978/996.
- The official has a separately observed accelerating exit. Only left-edge fragments remain at1002, and the entire figure is offscreen by1005 and at1008.
- Individual crown meshes, expanding ripple curves and separately keyed airborne droplets occur on alternating contacts. Consecutive source-frame checks refine the left burst beginning977, right burst beginning987, and final right burst beginning1006. Their visible crowns continue through978/990/1008.
- Wet footprints fill over time with short droplet events. They are independent native contours.
- Native expression overlays preserve open lowered eyes and clenched teeth at1008. A short closed-eye state remains around993, where it was observed in the source.

## Build and replay

```bash
blender -b --threads 4 --python src/stage/motion_repair.py -- \
  --frame 936 --output /absolute/start_936.png \
  --blend /absolute/motion_repair.blend \
  --resolution 1920x1080 --samples 24
```

The scene contains all authored states when built. `--frame` selects only its final evaluated state. Open the saved `.blend` and set native frames937–1009 to replay it; no script handler or reference media is required. Animation action iteration supports both the Blender4 legacy accessor and Blender5 channel bags.

## Scope and remaining limits

This is a fixed-camera, manually authored 2.5D reconstruction. It is not a freely orbitable scene. The silhouette, facial details, splash contours, and clothing remain an illustrated approximation. Three-frame observations are interpolated between manually checked poses; this does not claim a per-frame optical match or physically simulated contact. The background, reflections and ground remain the frozen illustrated construction and still lack the source's softer painted texture and subtle framing drift.

Local replay evidence and the motion review are written under `analysis/stage/motion_repair/`. Technical reproducibility and bounded visual improvement do not constitute full-film approval or final source-motion approval.

The frozen local repair passed exact decoded-RGB equality at source972 and1008 against a native scene built at936 (Blender4.3.2,Cycles CPU,1920×1080,24samples). A73-frame native preview was rendered and its25samples at10fps inspected through the Video Tool. See `native_reproducibility.json`, `continuous_replay.json`, and `local_review.md` for the precise evidence and limits.
