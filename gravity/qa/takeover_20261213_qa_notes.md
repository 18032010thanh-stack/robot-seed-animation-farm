# Gravity V1 takeover — independent audit notes, 2026-12-13

## Scope and evidence

This review uses the approved [foundation V2.0](../docs/approved/APPROVED_FOUNDATION_V2.0.md) for **AI V1**, the full [R01–R09 audit](../docs/approved/R01_R09_AUDIT_AND_R10_SPEC.md), and the restored handoff evidence. The approved specification takes precedence over older implementation restrictions in the audit. No AI V2 code or method was used.

Coverage: all 22 comparison boards were opened, all 149 supplied source/render pairs were swept in 19 analytical contact sheets, and CUP timing / RISE head regions were inspected more closely. Contact sheets resize existing diagnostic pixels; they are not newly rendered artwork. This is complete evidence inventory coverage, not 149 native-resolution per-pixel approvals. No complete real-time motion or audio audit has yet been performed in this takeover.

Native R09 b004 / b006 / b007 Blender scenes for 8058 / 8087 / 8117 were opened read-only in Blender 4.3.2 to export evaluated head geometry and camera matrices. No local image render or scene save was performed. The reference MP4 is the SHA-256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b` already verified by the takeover. Exact source PNGs obtained by fast seek were byte-identical to full-decode selected frames.

## Error ledger grouped by root cause

All rows describe the **R01–R09 audited baseline**. R10 implementation/build success does not close any visual item. Severity is production priority, not a new approval criterion.

| Priority / root cause | Factual baseline evidence and consequence | Required closure evidence |
|---|---|---|
| P0 — pose construction / support mechanics | RISE 8058–8117 loses the source's diagonal compression/lean; large raised thighs and chair-like squat dominate. Hem is trapped behind thigh. These coupled silhouette errors recur across revisions. | Native source-aligned poses with shoulder/pelvis/heel support relationships, including all intervening motion; improve gesture before shader detail. Actor task owns correction. |
| P0 — CUP hand depth and grasp model | 7958–7966 hand/finger depth diverges; palms/fingers appear as a forward comb, expose too much bowl, and have weak grasp. Late curl near 7992–7993 is absent. Mesh continuity alone does not resolve pose/contact. | Same-frame hands and bowl contact, side-depth sanity view, and actual lift/withdrawal sequence. Actor task owns correction. |
| P0 — garment construction / deformation | R07 spike fix is useful but R09 cloth does not repair neutral pattern, volume, wrong attachments, or hem/thigh relationship. 7989–7991 and 8060–8065 remain regression ranges. | Stable kinematic garment fit/correctives on accepted posture, finite deformation, source-like openings/folds, then motion. Simulation is optional under approved V2.0. |
| P0 — scene integration and provenance | A material or pose fix can be hidden by an unchanged import/dependency hash, stale garment cache, alternate camera, or unbaked per-frame state. Single-frame native scenes explicitly do not establish full animation. | Freeze all pixel-affecting dependencies and settings; actual GitHub render manifest; frame identity and source hash; retain truthful range/animation scope. |
| P1 — form gradient conflated with painted shadow boundary | Source 8058 / 8087 / 8117 has a distinct lower-left crescent with its own boundary and a gradient inside each zone. R09's shared dot-product gate reached threshold/width fit bounds and erased that distinction. | Independent boundary field candidate below; three-state GitHub comparison and moving sequence. Absolute colors, rim, and expression remain separate checks. |
| P1 — visible lighting / spill integration | Camera rays use an authored Emission pigment while other rays use Diffuse. Adding area lights alone therefore cannot create the intended visible warm skin/shirt spill or cast/self shadow. | Inspect actual near-bowl and withdrawal renders; spill must track bowl distance and direction without flattening retained early head boundary. Root owns integration. |
| P1 — expression event timing | Source 7987–7988 has a flat mouth; 7989 is the first smile/partial lid event; 7990 retains pupil under the lowered horizontal lid; 7991 closes with a curved lid. R05 smiles one frame early and closes one late. | Candidate face API is ready; compare 7987–7991 and ensure RISE 8058–8265 does not regress. Static metadata is insufficient. |
| P1 — graphic environment / contact FX | High object/vertex counts do not produce the source's painted blue-purple surfaces, hatching, hardware/wear, or its depressed/reflective cracked floor contact. FX attached to the wrong pose remain misplaced. | Actual OFFICE/chamber images, layer/line hierarchy, and final-pose-anchored FX. Office/FX tasks own changes. |

Legacy R11 comparison frames are an aesthetic clue, particularly for silhouette, but come from a rendered MP4 rather than recovered native PNGs. They must not silently become a higher-provenance benchmark or a replacement implementation.

## Reuse candidates and exact entry points

| Module | Callable entry point / reuse | Integration limit |
|---|---|---|
| `research/cup_expression_timing_r10/face_candidate.py` | `build_face(head, materials, radius=.57)`; `set_expression(face, frame, shot="rise")`. Existing research reports preserved unrelated transforms and RISE states. | Parent has integrated this candidate. It remains visually unapproved; inspect early open-eye glyph placement separately from event timing. |
| `volumetric/cup_lighting.py` | `configure(scene, materials, config=None)`; `set_frame(lighting, stage, frame, keyframe=False)`; `emitter_positions(stage)`. | Keep early R06 boundary behavior; warm spill must be driven by actual bowl/actor state. This module is an authored color field, not occlusion. |
| `research/cup_light_timeline/cup_light_timeline.py` | `state_at(frame, config)` preserves 41 integer R06 field states for the documented config SHA. | Useful decoupled timing evidence, not current physical bowl clearance. Frozen nominal coordinates need explicit reconciliation after staging changes. |
| `volumetric/cup_fx.py` | `configure_overlay(...)` uses shared camera and bowl ancestry in a separate alpha scene. | Existing four steam curves intentionally bypass actor occlusion as graphic wisps; haze is disabled. Do not assume a shared lighting or occlusion pass. |
| `volumetric/rise_head_style.py` | `install(head)` copies only the head material; native world normal and directional rim nodes remain usable. | R09's two-zone gradient is retained as the baseline. Independent-boundary candidate is isolated in research while R10 freezes. |
| `build_volume.py` | `source_id()` and `_frame_state(...)` are central dependency/state integration points. | New runtime imports outside `volumetric/*.py`, assets/JSON controls, and environment render profiles need explicit identity coverage. Frame state order includes pose, expression, camera, update, contours. |
| `renderctl` freeze/final gates | Existing dependency/pixel identity and `visual_gate` / `gate_evidence` machinery. | A process exit code or artifact existence is not visual approval or full-film completion. |

## Independent RISE head-boundary candidate

Files: [candidate module](../research/rise_head_boundary_r10/rise_head_style_candidate.py) and [numeric / node-build receipt](../research/rise_head_boundary_r10/boundary_fit_receipt.json).

The candidate leaves the R09 broad form gradient intact and applies a separate world-normal pigment multiplier before the existing warm rim. A fixed 3D normal plane was fitted from 22 manually delimited source boundary points at 8058/8087, mapped to the actual retained native head via ray/triangle intersection. The 8117 holdout uses five unobscured bottom-arc points; its left arc is obstructed by white graphic FX and was not claimed as validated.

- Boundary world direction: `[0.16750041019119358, -0.8904725518100302, 0.42308657158874097]` (the receipt stores full computed precision).
- Threshold: approximately `0.37658651`; narrow authored transition width `0.028`.
- Training boundary-distance approximation: **0.554 px MAE**, **1.567 px maximum**.
- Holdout lower-arc approximation: **1.173 px MAE**, **1.725 px maximum**.
- Shadow tint is the median source shadow/lit contrast extrapolated at those training boundaries, in linear RGB. It preserves variation inside the shadow instead of painting a flat patch.
- Native node-build at 8058/8087/8117 retained every scene-object world matrix, head geometry, and every other object's material slots; zero image texture nodes; repeated installation was idempotent. No local render, no saved scene.

**Status: NUMERIC FIT / NODE BUILD ONLY, NOT VISUAL PASS.** The runtime `volumetric/rise_head_style.py` was deliberately left unchanged during the R10 freeze. Boundary location fit does not certify color, anatomy, face, rim, or motion. Recheck with the new actor's actual transforms before promoting; render the same three frames on GitHub and inspect movement continuity.

## Immediate review order after GitHub R10 images arrive

First verify frame/hash provenance, then compare actor silhouette and hand/bowl interaction. Only then judge garment fit, face timing, boundary/spill, room, and FX. Record each item as improved / unchanged / regressed with same-frame evidence. Do not broaden production while G1/G2 remain open. If a second successive repair round shows no clear improvement on a root cause, use the approved method-reconsideration rule rather than another local patch.
