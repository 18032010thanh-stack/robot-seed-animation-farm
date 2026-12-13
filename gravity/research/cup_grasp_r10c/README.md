# CUP native relief and grasp candidate R10C

This is a **frozen FAILED_CONTACT** V1 implementation candidate for F7954–7994. Do not integrate it into runtime or send it to the next GitHub canary. It is **not a production approval**. G1 image, G2 motion, and complete-scene integration gates remain open. No image was rendered locally and no reference pixels are inputs to scene construction.

## Why this candidate exists

The corrected-root R10B images still showed short fingers, large palms, wide dark finger gaps, a high upright bowl, and incorrect hand/bowl occlusion. Direct source inspection at F7954, F7969, and F7994 supported longer packed finger profiles and a compact palm. F7959/F7964 distinguish the far hand reaching over the rim from the near front cradle. Those source images are private QA, not runtime assets.

A complete spherical head and a deep circular vessel could not occupy the inferred source silhouettes and near/far order without large solid intersections. The old independent depth fits and the constant 18-degree tilt trial are retained as rejected evidence. This candidate uses one native illustrative support model for the complete shot: a closed head relief, one constant elliptical bowl cross-section, and a grasp family constrained by their evaluated surfaces. This is an implementation of the approved specification's hybrid mode, not a claim about the source video's authoring process or hidden anatomy.

## Representation and boundaries

- The existing 58-bone V1 rig controls root, head, arms, wrist, and every phalanx. Native Armature deformation plus inverse-skinned pose correctives drive the connected visible skin. The rig is not a dormant attachment.
- The V1 cage is retained as the connected arm/palm/web/five-digit topology. Four digit proportions are lengthened from their retained tips; the palm is shortened; far-hand digit order is mirrored. Dorsal nails use the retained muted nail material. Shared Freestyle contours are narrowed.
- Each hand remains a closed native surface. A fixed compressed dorsal/volar section is an illustrative profile, not a cylindrical finger or a raster cutout. Contact measurements use the final subdivided surface, not just joint centres.
- The head, head outline, face meshes, curl/brow curves, and weighted neck join use a positive native Geometry Nodes construction chart. It preserves their production-camera ray projection while giving the head about 63 mm of nonzero depth. **This is a CUP relief art profile, not a generic 3D head or an approved representation for arbitrary camera angles.** The measured volume reduction and variation are in `native_receipt.json`.
- Original V1 form-shading normals are stored before the head relief and consumed by the existing shared material. Materials without that attribute retain their real geometry normal. Actual geometry remains responsible for depth, occlusion, and secondary rays.
- The construction-chart parameters are baked in object coordinates. Selecting a different inspection camera after the bake does not recompute the chart or change world vertices. Two native alternate cameras are saved for inspection; numerical invariance does not constitute visual identity approval.
- The bowl has one fixed metric scale `(1.0, 0.22, 1.08)` throughout the shot. It never changes size to hide a collision. Its projected centre retains V1 source staging. A single grasp-controlled head-relative depth rule changes wall presentation to front hold; hidden depth is explicitly inferred. Tilt follows the retained body-turn control from 0 to 18 degrees around a fixed world axis, rather than applying the rejected constant 18-degree tilt to every frame.
- Sixty-four nonplanar wall/rim polygons use smooth shading. A native bowl-local lower-return curve and small warm surface ribbon interpret the source's visible gold lower oval. This is authored surface art, not a claim that the original horizontal foot is exposed from above.
- Hidden thumbs fold across their own volar palms. They are resting poses, **not certified opposing bowl-contact pads**. Source thumbnails are occluded at the held keys; that hidden anatomy remains an inference.

## Contact method

Prop and head support uses actual evaluated native BVHs. Each finger section samples its full elliptical perimeter; the resulting joint controls and visible pose corrective share the same support geometry. After subdivision, bounded geometric ray-interval corrections preserve each local surface thickness and the production projection. The near hand can rest on the far hand rather than forcing two pads onto the same bowl location.

The reach phase preserves already disjoint depth ordering. A resting thumb safely behind the other forearm must not be dragged through that solid merely to impose the eventual front-cradle order. The rejected dorsal-sweep version and its F7956 diagnostic are in `rejected_dorsal_reach/`. Intersections are still measured independently on the actual final meshes. The raw nearest-face-normal sign is a local measurement proxy near concave edges. Independent six-direction parity checks found the apparent 65.10 mm hand and 27.63 mm bowl extrema outside their obstacles. A real inside vertex and reported triangle crossings remain; their adjacency and signed-segment classification are under read-only reassessment. These numbers must not be presented as certified physical penetration depths or a visual PASS.

## Integration API

Call this only after the real actor, bowl, face, and head outlines exist. Keep the camera, room, materials, and normal scene setup from the production driver.

```python
from research.cup_grasp_r10c.grasp_family import bake_grasp_family

state = bake_grasp_family(
    scene, camera, actor, actor['bowl'],
    frames=range(7954, 7995),
    frame_callback=set_ordinary_frame_state,
    post_pose_callback=key_dependent_fx,
)
```

`frame_callback(frame)` runs before the candidate takes ownership of actor/arm/hand pose, bowl transform, and head relief for that frame. It may update ordinary camera, expression, room, and lighting state. It must not render.

`post_pose_callback(frame, actor, bowl)` runs after corrected controls and skin are available. It may key dependent light/FX state using `actor['cup_staging']`; it must not call the ordinary actor or bowl posing routine again. The staging contains current wrist/palm positions in actor/world/bowl-local coordinates, current bowl quaternion/scale/depth, and nearest actual bowl-surface normals with their limitations. Original source wrist annotations remain separately labelled.

The return value includes native objects, skin/nails, per-frame staging in `state['staging_by_frame']`, and numerical construction receipts in `state['receipt']`. It is an in-memory build API; ordinary native keyframes and shape keys are the saved-replay contract. No Python frame handler is required.

Old V1 arm/hand and nail objects are retained with `_V1_RETAINED_SUPPORT` names and hidden from render. The candidate replaces the contour collection's subjects with the new two connected hand meshes. Unaffected V1 actor meshes remain present. The head relief attaches to descendants already present at construction, so adding face or outline objects afterwards is unsupported.

The bowl root's nonuniform scale affects its existing children. Surface rim geometry should inherit it; world-upright steam must use the complete parent matrix inverse, including scale, rather than only inverse Euler rotation. Dependent lighting must use the returned bowl world position. Those full-scene FX operations belong to the integrating driver and require a native scene check before GitHub rendering.

For a risk-image request, explicitly pass `frames=[7954, 7969, 7994]` and label it **three-key art proof, not full-shot motion**. The default is all 41 frames. Do not extrapolate this candidate outside the shot or use it to approve other body/view families.

## Native proof and GitHub gate

```bash
blender -b --threads 2 \
  --python gravity/research/cup_grasp_r10c/check_native.py -- \
  --output /absolute/scratch/output --full-native
```

The checker builds actor/prop/face only; no room or FX completeness is claimed. It measures actual surfaces on every authored frame, saves a `.blend`, opens it afresh, and replays without the build callback. It records all root/bone/sample-skin replay errors, face visibility, head depth/volume, selected source projection metrics, exact module hashes, and alternate-camera geometry invariance. It never invokes a render.

The native `.blend` belongs in the GitHub artifact/archive, not git source. The receipt records its SHA-256. Source comparison metrics are approximate manual landmarks, not segmentation truth. Good numeric bounds do not establish correct line style, identity, illumination, rim/underface interpretation, occlusion, or temporal stability.

After the remaining common contact/measurement cause is resolved, required next evidence is GitHub native canary at F7954, F7969, F7994, compared to exact source frames. Then examine reach F7958–7966, F7969/F7974, and final hold F7990–7994 in the real 30-FPS sequence. Preserve failed artifacts and do not promote G1/G2 based on a successful build or workflow.

## Preserved rejected variants

- `../cup_bowl_r10/`: constant-tilt/foot-widening experiment, frozen and rejected. This candidate reuses only its topology-checked smooth-band function and source-state helper; it does not enable foot widening or the rejected constant pose.
- `rejected_phase_depth/`: earlier independently fitted depth and opposed-thumb attempts. Its decision receipt distinguishes exact archived code from older numerical snapshots.
- `rejected_dorsal_reach/`: the fixed dorsal section sweep and forced front ordering that failed full-shot reach bounds. The correction is semantic and geometric, not a larger numeric bound.

The authoritative approved specification remains `APPROVED_FOUNDATION_V2.0.md`. This file records implementation choices and limits; it does not replace or weaken that specification.

## Frozen execution evidence

`native_receipt.json` records 41 authored frames and native saved replay with zero sampled matrix/skin discrepancy; `expression_replay_receipt.json` independently confirms 198 expression objects with complete constant visibility keys and correct groups on all 41 frames. Build time for the current family was 67.46 seconds locally; this is not render cost. The hand/nail family has 10 objects, 30,420 vertices, and 30,256 faces. The closed head relief spans 62.56–62.70 mm; its volume is 4.10–4.42% of the original V1 sphere, with about 7.7% variation within the relief sequence. Native alternate-camera invariance alone does not approve its identity or physical interpretation.

After baking the family, replay each native frame to key dependent FX from `state['staging_by_frame'][frame]`. The saved-scene rendering path must use `replay_only`; calling ordinary `set_pose`, ordinary bowl staging, or the ordinary full frame-state callback afterwards overwrites the authored family.

`cup_fx_candidate.py` and `cup_fx_full_parent.patch` are separate optional integration candidates; the production `volumetric/cup_fx.py` is untouched. Steam uses the complete actual parent's inverse 3×3 matrix. A native empty cancels the bowl's fixed nonuniform scale for the world-upright haze ellipsoid; the mouth/rim retain real bowl scale. The patch rejects unsupported affine shear. `native_fx_receipt.json` records transform/reload proof for 41 frames, with zero saved haze matrix discrepancy. This check evaluates the foreground overlay's own depsgraph, because its geometry is excluded from the base layer. It does not approve the visual FX.

The complete freeze disposition, archive paths, hashes, failed measurements, and next method question are in `decision_receipt.json`. Geometry source is frozen; subsequent independent diagnosis is evidence only.
