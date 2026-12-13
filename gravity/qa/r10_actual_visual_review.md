# R10 actual-render review — independent, 2026-12-13

## Evidence and present decision

Reviewed actual GitHub run **49088716901**, commit `e6f614e2f82f9363d39c9d682679d103fed41b7b`, source `e248a421531a0b92fea97141285f59a8f17f4ee01169817f3b9f87d37b4c9d9d`: **CUP7954; RISE8058, 8064, 8087, 8117**. Each displayed PNG hash was checked against its original `Fxxxxxx.json` render receipt. Source is the verified MP4 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`; comparisons use the identical zero-based source frame, 1920×1080, without spatial or timing adjustment. Five full pairs and focused crops were inspected. Comparison images remain private; they are not output artwork.

**G1 NOT PASSED. G2 NOT PASSED / continuous motion not yet reviewed.** These stills show useful components, but not the approved overall design, silhouette, line, material and contact quality. No complete source-synchronized RISE motion clip was available in this review. This is the current R10 result, not a restatement of the older audit.

Late CUP images are excluded from art decisions because the confirmed R10 root bake regression corrupts their world pose. The root fix is committed at `394669325144df52a3c50875444a9daaaeb869a2` and has native build/replay evidence in [r10_root_bake_regression.json](r10_root_bake_regression.json), but corrected GitHub images are still required.

## Current image findings by root cause

| Priority / root cause | Observed actual R10 evidence | Consequence for the next representation |
|---|---|---|
| P0 — semantic drawing is not supplied by the posed volume | Across the four RISE frames the left hand reads as an open, upward-facing palm with separate fingertips; source reads as a closed/curled hand with knuckle divisions. The right forearm/elbow becomes a pointed wedge. The shirt reads as a smooth apron with a deep regular U neckline; source has an asymmetric neck/chest construction, visible sleeve boundaries and force folds. The right thigh/hem overlap remains a dark notch. | Rig support is reusable; the visible hand, neckline, sleeve/hem and limb-overlap design still needs authored illustration. A shader change on the same surfaces cannot supply these missing contours. Current native contour selection draws object contours, not the source's internal anatomical/fold lines. |
| P1 — value boundaries and line hierarchy remain separate from geometry | All RISE heads lack the source's lower-left painted crescent. Smooth white forearms and weak internal lines overpower the intended illustrated grouping. The native head is slightly too wide: at the F8058 center row y=363 the external dark runs span x=934..1171, versus source x=939..1167. This is a one-row diagnostic, not a whole-contour fit. | Retain source-indexed face events and head placement as guides, but review the complete visible head/neck artwork. The isolated world-normal boundary candidate applies to the volumetric head only. |
| P1 — contact appearance differs from support geometry | RISE shows broad pale foot/ankle wedges, a strong dark soft floor blob and a bright diffuse floor patch. Source feet are narrower, with a more graphic depressed ring, crack edges and controlled reflected value. | Ground-contact support is useful but not approved. If hybrid art hides the volume, verify that the retained proxy shadow/contact still matches the visible feet and body. |
| P1 — prop appearance is not certified by world placement | CUP7954 has correct root staging, yet the bowl reads as a vertical faceted cup with a triangular facet band and almost flat lower edge. Source visibly shows a curved underside with a drawn gold ellipse and a different upper/lower shape relationship. | Reuse bowl placement and contact coordinates; separately solve the visible bowl orientation/profile/underside drawing. A hybrid actor alone will not close this prop mismatch. |
| P1 — shared room/material response remains visible | The main room landmarks and camera structure are recognizable. R10 nevertheless has smoother, darker/cleaner panel fields, prominent pale chips and a broad soft floor-light treatment, while the source organizes blue-purple painted planes, hardware and scratch lines more distinctly. | Reuse the room/camera assets, not their current visual approval. Judge room, actor palette, rim and floor together after the visible actor is corrected. |
| P1 — FX must follow the final illustrated anatomy | F8087 particles and F8117 x50/arrows/bone symbols are present at the right sampled event. Their anatomical reading is weakened by the open hand, altered torso/leg silhouette and different empty spaces underneath; some lines cross those altered spaces. | Preserve the FX artwork and source timing. Review its attachment and depth with the final visible actor rather than retiming FX to compensate for a rejected body. |

## Reusable now, with scope limits

- **Frame/artifact identity and native animation infrastructure:** verified receipts, source timing, shared camera, the corrected root bake and saved-scene playback checks.
- **RISE 58-bone construction:** useful depth, pose editing and attachment support. Its visible meshes are not G1-approved.
- **Room objects / camera / stage:** substantial reusable construction; source-like material and line treatment remains open.
- **Face and chalk-FX event structure:** the sampled tired/angry/tired expressions and x50 sequence are present. Continuous timing and the close-up CUP event window require corrected native clips.
- **Existing V1 authored illustration:** a justified alternative for the missing hand, neckline and cloth drawing. The new hybrid implementation needs its own actual rendered evidence; native geometry tests are not that evidence.

## Hybrid/native integration implications

The inspected hybrid path uses `character_native.py` / `head_native.py` art and hides the volume head, face and owned contour shells from camera rays. It retains the construction as shadow/contact support while illustration surfaces do not participate in shadow rays. Therefore:

1. Do not stack or credit the volumetric `rise_head_style` numeric fit as a visible hybrid-head fix. Inspect the rendered hybrid art itself.
2. At the first hybrid render, check foot/bank occlusion, proxy-shadow extent, garment/leg painter order, line thickness and UV/shading continuity. A correct armature binding does not establish those image properties.
3. The three requested illustration keys are not a 60-frame art animation. G2 requires all intervening source frames and continuity across art-state changes after the key-image gate.
4. `renderctl` pixel identity includes command/profile, which protects the PNG cache. The driver's durable `.blend` and `Fxxxxxx.json` names still share the same source-only directory across art profiles; running volume and hybrid for the same shot/range in one workspace can overwrite those native evidence files. Current R10B does not request that A/B collision; retain profile-separated evidence if it is added later.

## Next gate

Review corrected CUP7969/7988–7991/7994 before making any further CUP art decision. Compare hybrid RISE8058/8087/8117 against these actual R10 images and the identical source frames, prioritizing closed-hand design, asymmetric neck/cloth construction, overlap and foot contact. Only a visibly improved key result should proceed to the complete 60-frame source-synchronized motion review. No component count, build success or pixel difference metric closes G1/G2.
