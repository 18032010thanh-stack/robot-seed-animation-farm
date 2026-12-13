# Fixed-constructor control ablation

**Status: failed animated contact; no runtime promotion.** The constructor repaired the original wrist-port twist and palm-row reversal. F7969 now has zero proper self-crossing pairs both before and after subdivision. The three-key native saved scene replays exactly, but F7962 and F7975 fail construction/contact gates. No local rendering has occurred. G1/G2/G3 remain false.

This report separates a fixed anatomical construction from the additional contact controls and from native animated staging. Every reported count below is an independent proper triangle-crossing count, not a signed nearest-face distance. Shared-vertex pairs are excluded; coplanar candidates remain separate.

## 1. Neutral construction invariant, all 41 frames

`check_neutral_rebuild.py` freshly constructed both complete arm/hand cages at each source frame, using exactly the valid F7969 anatomical control chart and each original actor-root rigid transform. All **82 fresh constructions** have identical local geometry and **zero self-crossings**. The fresh-build receipt is `neutral_fresh_41.json`.

This neutral test deliberately disables animated wrist/grip changes and local contact controls. It proves that frame number, actor staging transforms and the unchanged constructor do not spontaneously generate folds. It is not a 41-frame animated pose/contact pass. The separate ablation named `additional_contact_off` retains native V1 animated wrist/grip fitting and is explicitly not called neutral.

## 2. Causal delta table

Raw cage results, with one unchanged constructor, camera/root, anatomy dimensions, bowl scale and support bounds:

| Enabled additional controls | F7962 self L/R | F7969 self L/R | F7975 self L/R | Inter-hand F7962 / 7969 / 7975 |
|---|---:|---:|---:|---:|
| None; native animated fitting retained | 0 / 5 | 0 / 5 | 0 / 0 | 353 / 201 / 15 |
| Depth projection only | 0 / 0 | 0 / 0 | 16 / 37 | 1167 / 483 / 131 |
| Depth + head section support | 0 / 149 | 0 / 0 | 16 / 37 | 1063 / 534 / 131 |
| Depth + near-over-far support | 0 / 0 | 0 / 0 | 16 / 50 | 753 / 279 / 138 |
| All controls, thumb support disabled | 0 / 117 | 0 / 0 | 16 / 50 | 666 / 407 / 138 |
| All controls | 0 / 117 | 0 / 0 | 16 / 50 | 666 / 407 / 138 |

`causal_receipt.json` contains the single-control ablations; `interaction_receipt.json` contains the additional combinations. Their full geometric inputs are preserved in `control_inputs.json` and `interaction_inputs.json`.

### Thumb/palm failure

At F7962, additional-contact-off has a near-hand MCP depth span of **6.6 mm**. All controls increase that span to **133.9 mm**, with a **101.8 mm maximum nonrigid joint displacement** after subtracting the mean hand translation. The thumb remains in the palm frame while the four roots deform independently.

Depth projection alone produces no self-crossing at this key. Adding head section support creates **149** near-hand self-crossing pairs. Adding near-over-far subsequently reduces this to 117 but does not repair the fold. Disabling thumb support changes none of those results. Therefore the main failure is the inconsistent relationship between the displaced MCP cloud, the palm frame and the thumb root, rather than a thumb-only support displacement.

### Elbow failure

At F7975, native fitting without the additional controls produces elbow path turns of **99.4° far / 91.8° near** and no self-crossings. Depth projection changes them to **118.1° / 123.7°**, and produces **16 / 37** raw self-crossing pairs. Their region labels identify upper-arm/forearm and forearm/forearm crossings. Near-over-far adds a near-thumb/palm fold, increasing near-hand total to 50.

The elbow failure is induced by the changed wrist range and the tubular joint construction at that range. It is not an actor-root reset, and changing only thumb dimensions cannot address it.

### Inter-hand and head failure

Inter-hand overlap already exists before additional controls: 353 / 201 / 15 pairs across the three keys. Depth projection worsens it to 1167 / 483 / 131 by independently moving controls into overlapping support layers. Near-over-far decreases some counts but does not establish a coherent ordered two-hand grasp.

Head support is not monotone in surface validity. With depth projection alone, the raw hand/head crossing counts at F7962 and F7969 are zero. Adding head section support changes them to **182 / 112** and **266 / 154**, respectively. Constraining a few section centres/rings does not guarantee that the connecting skin remains outside the head when those controls move by different amounts. Proper triangle crossings, rather than the earlier ambiguous normal-sign proxy, establish this result.

### Bowl failure

Bowl section support alone changes none of the three native-animated cases. Depth plus bowl support likewise reproduces depth-only results. At F7975 it still has **30 / 96** raw hand/bowl crossing pairs; the saved subdivision proof retains 211 near-finger/bowl crossing pairs. Satisfying sparse control samples therefore does not certify contact of the connecting curved surface.

### Fixed-length feasibility failure

`link_length_audit.json` checks every saved three-link digit against the declared native lengths, the existing 0.92 compact factor and the retained 1.75 length factor. With additional contact disabled, the link ratios are approximately 1.000. Full contact changes individual links to **0.726–1.966 times nominal length**. Some root-to-tip distances reach **1.235 times the entire available three-link length**.

Keeping the native rest-bone data unchanged therefore did not preserve posed anatomical lengths: the previous family scaled each bone to its separately displaced endpoints. Several of those endpoint pairs are mathematically unreachable with fixed lengths. A distal-only IK repair with the same erroneous fixed MCP targets would be infeasible. The palm pose must participate in retargeting, and image observations with uncertainty must remain residuals rather than forcing a hidden scale change.

## 3. Required model change

Further local depth fitting or thumb radius tuning is stopped. The next control model must preserve the ownership of the anatomical parts:

1. **One rigid palm frame per hand.** The metacarpal roots and thumb base belong to one authored local chart. Contact may change the whole palm transform, not independently move its roots into a 134 mm depth spread. No hand scale, camera, actor root, bowl scale or source anchor may be changed to conceal the failure.
2. **Articulated distal chains with fixed nominal lengths.** Retarget finger tips/contact goals through actual joint angles while pinning the MCP roots to that palm frame. Moving the root backwards from each independently lengthened tip is not a rigid palm representation. A goal outside the chain's feasible reach must be reported as infeasible, not silently stretched or clamped per vertex.
3. **Ordered whole-hand and part contact.** Define the near/far ordering from the actual reach-over-rim and front-cradle phases. Solve head, bowl and inter-hand constraints jointly against the shared surfaces. The existing sequence of independent ray pushes is not accepted as a final contact solver.
4. **Joint range checked before accepting the wrist solution.** Forearm IK keeps the native upper-arm and forearm lengths. The elbow skin needs a bounded pose corrective valid at the resulting bend; a wrist update that creates an invalid joint surface is rejected. A valid neutral tube does not prove validity at a 124° turn.
5. **Step acceptance on actual surfaces.** Check raw skin, native subdivided skin and inter-object crossings before accepting a contact/pose update. Preserve the last valid anatomy state and apply continuity from that state across the shot. A full 41-frame bake is deferred until these three risk keys demonstrate a clear improvement.

The fixed head remains the already documented approximately 63 mm illustrative relief candidate. The bowl metric remains `(1.0, 0.22, 1.08)` throughout. Neither is being resized in this ablation. Visual recognisability, the source hand silhouette, finger packing, rim occlusion and motion quality still require actual GitHub images and clips.

## 4. Preserved native artifact

The actor/prop/face-only three-key scene is outside the repository at:

`/workspace/scratch/0caf86e1af75/cup_construction_r10d_check/risk_extrema/cup_construction_r10d_native.blend`

Its exact hash and saved-replay evidence are in `experiments/09_risk_snapshot/native_receipt.json`. It has 10 new native skin/nail objects and 30,420 vertices, including 15,058 skin vertices per hand. It is a failed contact diagnostic, not a canary-ready scene.

The earlier frozen 35-file grasp candidate and the five-file read-only reassessment directory remain unchanged. All construction experiments are preserved separately; none is silently promoted because it builds or renders successfully.
