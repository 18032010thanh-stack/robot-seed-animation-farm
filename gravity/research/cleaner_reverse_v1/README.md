# Cleaner reverse39 — frozen native candidate, all visual gates open

Source: `8f9177e10bdcc4445f1161aeb43a0f6eeafbaa56ce09f01190255af53ad17c69`.
Range: PART05_004, F8398–8436,39frames. First actual canaries8398/8416/8436.
All native camera,45-bone cleaner, prop, foreground child and pane-glint states
are baked. **No local render. G1/G2/G3=false; approved frames=0.**

This is a distinct adapter over frozen cleaner_character_v1
`edd8bd1db9d57ddb7a9d1d4a8c13d33fdacf748c0a7aaca1f8716c80ec678c4e`
and cleaner_corridor_v1
`9bc589a84dfc098443411c4bfaf42f1159d522ac6b9bd8c6a525b4970318c104`.
Their source files, forward performance, environment geometry and materials
are unchanged. The forward60 proof is not repeated by this adapter.

## Observed source and bounded camera correction

Exact private keys8398/8416/8436 and motion keys8410/8424/8430 were viewed.
8403/8406 were subsequently inspected to resolve the pole's initial left swing
and lift. The source shows a frontal elderly cleaner, two on-shaft hands as
they become visible, late wrist pronation/closed eyes, the child's large back
head leaving below the frame, and a broad late reflection sweeping the pane.
No source file is read by runtime code.

The frozen reverse camera omitted optical-axis roll. Adding it while keeping
the room static improves sparse observed guide RMS18.76→8.93px. Maximum
source guide discrepancy remains26.54px. Independent upper-jamb holdout errors
change53.15→9.13,48.31→14.03 and24.45→6.00px. These are construction diagnostics,
not a composition pass. The unbounded-looking last sparse camera is rejected:
the source background holds after about8420, so location/roll hold at the
middle camera and only a small optical reframe finishes. No forward camera is
changed and no per-frame wall or image warp is introduced.

`camera_controls.json` retains the actual residuals and the rejected terminal
camera. `fit_roll.py` is an offline sparse construction record, not runtime
image fitting. Camera-height-only compensation was tested and rejected during
prop diagnosis: it retained excessive arm reach and eventually lifted the
fixed actor's feet. No such height compensation enters the frozen candidate.

## One canonical prop candidate; cross-cut compatibility is open

The inherited forward2.038358683m shaft was inferred from an explicitly
unobserved first tip and an assumed floor pin. In this reverse source the cap
and both on-shaft hands become directly visible. With that long shaft, the
floor-preserving depth solution put the lower8410/8416/8424 grip162–210px too
high; the first hidden-grip adjustment exceeded31m. The first successful
save/replay was therefore rejected before dispatch despite zero IK clamp.

A middle-key1.324959m floor-pinned construction fixed visible grips but still
misrepresented the initial lift. Source8403/8406 shows the cap rising and
swinging, so floor contact cannot be pinned at every frame. The final shared
construction intersects cap and shaft/grip rays with one X=.025m gesture
plane. The lowest visible8398 cap sets a constant **1.0659124005m shaft** using
the explicitly inferred initial Z=.025m floor gauge. The same rigid shaft then
lifts; its lower endpoint varies0.0250–0.2838m above floor. It does not telescope.

This is a **candidate canonical prop correction**, not a declaration that two
different props exist across the cut. Reconcile it with the forward actual
when available. The source does not show the mop floor end here; absolute
length still depends on the existing common-world gauge and inferred initial
contact. `canonical_prop_construction.json` preserves these assumptions and
the rejected middle-key construction.

The old shaft diameter is retained separately from its corrected axial length.
A real black grip sleeve and eight curved ochre surface marks are appended to
the actual native prop. The frozen shaft/cotton source remains unchanged.
Actor scale1.14 and head scale0.5316057182 are constant; all bone dimensions
remain the frozen asset's. A rigid late L-wrist pronation changes the hand view
without scaling palm or phalanges.

Visible8406/8410/8416/8424 grip keys require zero height adjustments. Their
maximum sparse projected deviation is7.09px, mostly source hand centre versus
shaft centre ambiguity. The source-clipped first R hand retains a disclosed
**101.06mm** along-shaft reach adjustment, with an80px difference from its
unobserved authored guide. It is not claimed as a verified source contact.
Maximum actual head-bound residual is18.95px. Appearance, coat silhouette,
anatomical hand contact, initial near-arm shape and expression need actuals.

## Foreground and pane ownership

The foreground child reuses V1's closed round-head mesh and canonical native
curl at one physical scale. Only the back head is visible; an unseen full body
is not invented. Visible top/right bounds author the early placement; hidden
centre/depth and below-frame exit are explicit staging assumptions. Native
volume stays at least33.4mm inside the actual pane. It physically occludes the
cleaner/glass; no compositor matte or source card supplies the head.

A smooth native reflection band moves on the actual glass plane after8425.
It is an illustrative source event, not a recovered optical reflection. The
frozen two diagonal bands and corridor geometry/materials remain intact.

## Native save/replay

Blender4.3.2 build45.9145s; zero local render calls and zero external images.
All39 object/bone/camera/visibility states replay with maximum error0. Static
live geometry and evaluated cleaner/foreground meshes at8398/8416/8436 are
byte-identical after reopening with use_scripts=False.45cleaner bones,
385meshes,1259curves. Maximum bone length error0.209µm, shaft length error
0.161µm, wrist clamp0. Camera implementation error0.000376px over12probes.

BlendSHA256:
`ee7bb019136e05fc910830a21629cb537005569e97a6dc378ccfcf29381a0645`.
Private proof:
`rise_private_qa/cleaner_reverse_native_final/native/cleaner_reverse_8398_8436_animated.blend`.
`native_build_receipt.json` retains all measurements. The rejected long-shaft
and floor-pinned receipts/closures remain alongside it, clearly named rejected.
These exact structural checks do not approve visual or motion fidelity.

## Dispatch

`controller_proposal.json` contains only the three requested first canaries.
The root agent owns publication/dispatch. Actual output uses the strict
outputs/volume-<sid16> path with F######.json and.blend only; detailed structural
fields are embedded in each F receipt. No standalone native receipt is placed
in uploaded runtime outputs. Runtime refuses local image rendering.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cleaner_reverse_v1/entry.py -- \
  --shot cleaner_reverse --art-profile native_cleaner_reverse \
  --start 8398 --end 8398 --out OUT --save-scene
```

Build-only adds--build-only. The full39performance is constructed once per
entry invocation; contiguous ranges reuse it. No final video or source match
is claimed by this candidate.
