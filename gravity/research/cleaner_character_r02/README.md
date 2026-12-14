# Shared elderly cleaner R02 — native art candidate

## Purpose and observed failure

Actual forward corridor frames8316,8356 and8371 from GitHub run49245535131 exposed a shared construction failure in V1. The profile skull was a tall narrow ellipsoid, the nose a separate long bulb, the collar a full-size capped cylinder below a head scaled to0.5316, and the garment smooth round volumes. The source has a broad cranium, continuous cheek/jaw, hooked nasal support, a rounded tucked neck connection and tapered illustrated cloth.

R02 preserves the entire45-bone skeleton, fixed-link solver, anatomical hand construction and pose implementation. Their function syntax trees are identical to the frozen V1 asset; forward proof records the comparison. It replaces the surface support and native art. No camera or raster input belongs to this asset.

## Reusable construction

- `support.py` defines one closed anatomical cross-section system. Skull volume, front facial ink and rear hair use it together. The jaw and occiput differ from a sphere.
- `head.py` retains view/expression controls and native vector features, remaps them coherently to the new skull, and adds a connected hooked bridge/bulb. The ear position and posterior hair region follow the same anatomy. Camera color uses authored matte fields; non-camera rays retain a diffuse surface.
- `character.py` retains45 fixed bones and hands. The coat has a tapered waist, connected upper back and narrower cloth sleeves with native front/back color fields. Patch art follows the retained bone owners.
- The collar is constructed from the **actual constant head-size gauge**. Its rounded upper cap lies within the skull and its lower support lies within the coat. `configure_head_scale` changes surface support only, not the neck link.
- `props.py` supplies a constant-radius wood shaft, rounded cap and dark grip with8 curved ochre marks. The real endpoint remains local `(0,0,1.4)`. Axial length and diameter are independent.

## API

```python
from research import cleaner_character_r02 as cleaner
from research.cleaner_character_r02 import props
actor = cleaner.build(scene, collection, scale=1.14, head_radius=.22)
cleaner.configure_head_scale(actor, constant_head_scale)
gauge = props.set_world_gauge(actor)
cleaner.pose(actor, controls, frame=frame)
```

Call `configure_head_scale` once after the stage chooses a constant head scale, before animation is baked. It regenerates collar support for that actual head size. The original head-root default nod remains part of the pose API; the forward adapter explicitly compensates it as V1 did.

The new prop already contains the source grip. A later reverse R02 must **omit** the old reverse `build_source_grip` helper to avoid duplicate wrap geometry. The canonical1.0659124005m length and0.03203135m wood diameter are the disclosed reverse gauge candidate. Absolute length is not directly observed; neither this asset nor its gauge certifies floor contact.

## Validation and limits

Integrated proof is in `research/cleaner_corridor_r02/native_build_receipt.json`, with a read-only saved-geometry diagnosis and source closure. The asset closure was generated before that integrated proof; current build evidence is the integrated receipt. No local render was made. All G1/G2/G3 gates remain false.

This is an actual-driven shape repair candidate, not a likeness-approved model. The source is drawn art; the three-dimensional support and native color fields still need exact front/profile and continuous-motion comparison. In particular the reverse face, head turn, collar silhouette, cloth folding and hand occlusion have not been visually approved. Frozen V1 and frozen reverse sources are unchanged.
