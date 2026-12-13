# R05 — actual-image diagnosis and bounded method correction

R04 rendered six exact source keys on GitHub in run 49071672584, commit `a67af449d139628f23dd1364f27f2e6f7bd2c2d6`, native source identity `0899265de76aada838038c99e5dde3974b9dbdb3a02c0cada6e96c850e4f72be`. All six still fail graphics review. No continuous foundation clip or whole-film QA PASS follows from these keys. See `qa/volume_r04_actual_review.json`.

## Four causes supported by actual artifacts

1. **False wrist bands from inflated outlines.** Four rays through actual dark wrist pixels hit an opaque outline backface ahead of intact front-facing skin. Two corresponding skin/shell polygon pairs have normal dot products near −0.998 and −0.995; one shell face grows to approximately 31.5 times the skin-face area. Normal displacement is larger than the small mesh cells at the joint. Another union/remesh does not remove this outline mechanism. The connected skin and rig are retained.
2. **A fixed glyph scale destroys stroke weight.** The cup far-brow correction scaled its thickness together with its length. The shortened glyph remained short after the head turned toward camera. Matching a bounding box did not match the visible ink shape.
3. **Missing surface detail on a real wall.** The new opaque return wall correctly covers the old room surfaces, but it only owned the base pigment. Seams, wear and architectural detail must belong to that wall, not remain behind it.
4. **The shader excluded the requested style.** A smooth LINEAR color field with the toon branch disabled cannot represent the observed broad sharp shadow band. The early rim also used a different nearby point direction from the broad key controlling face color, suppressing the visible rim.

## R05 implementation boundaries

| Component | Native implementation | Validation and limits |
|---|---|---|
| Articulated contours | Freestyle visible object contours limited to the two connected arm/hand meshes. Hide only their inflated hulls. Crease, material-boundary, generic silhouette and other selectors are disabled. Width follows actual wrist depth, bounded 0.9–6 px. | One F7969 actual-render probe first. Check removal of the measured false bands, finger separation, overlap, line stability and runtime. Geometry and rig are unchanged. |
| Cup brows | Surface-bound 3D centerlines with independent round pen radius and caps. Bounded view-yaw length correction restores the far worried brow during the turn. | Rise geometry remains unchanged in the component check. Cup stroke weight, lengths and rim occlusion require actual frames. This is an authored corrective, not recovered original authoring software. |
| Cup return wall | Fixed metric N/Z paint geometry reusing V1 wear/seam primitives, plus a closed narrow pier and low band. | Static layout is an inferred compromise; cross-frame seam uncertainty remains about 0.2 m. The hatch wall still carries mismatched wide-view artwork. |
| Cup shading | Explicit broad head cel zone, coherent broad-key form/rim direction, independent upper/bowl rim contributions, wider late head response. Hands retain local bowl response. | No new sparse-color optimization. Base rise materials remain unchanged. Actual image and motion review remain required. |
| Cup steam/rim | Four thin bowl-anchored native curves and one bowl-mouth curve, full 41-frame bake. Broad haze stays disabled. | F7954 opacity is zero; by F7958 it emerges. Width, phase and opacity are approximate. Effects must not hide anatomy defects. |

The initial R05 request is one exact F7969 frame at 1920×1080. It is an integrated candidate comparison, not a controlled claim that every image difference comes from contours alone. The contour-specific causal evidence comes from R04 pixel rays, retained skin geometry, suppressed shells and the new native edge method. After the first frame, inspect additional keys before a source-aligned continuous clip.

## Failures this change does not solve

The cylindrical neck, shelf-like palm/finger transitions, glove-shaped palm lobes, garment anatomy, incomplete source-specific architecture, and all unimplemented film sections remain open. A later surface-cage change must preserve the real rig and use anatomical rest geometry with coherent weights; neither another blind primitive union nor per-frame screen-coordinate reconstruction is accepted as the default repair.

The partial pullback research under `research/pullback_candidate/` only supports candidate camera/support geometry at F6857–6892. `rig_pose_ready=False`; F6807 is explicitly rejected. This is preserved research, not a third-angle production proof.

## Preservation and motion review

The existing controller still verifies content-addressed frame receipts. A motion-only helper uses that controller to encode each contiguous interval separately, preserving global source-frame ranges and replay manifests. Sparse key assemblies remain ineligible as motion evidence.

An optional current-run archival job can preserve verified native PNG/Blender ZIPs in an unpublished draft release. It accepts only known native paths, verifies artifact and PNG hashes plus producer receipts, records partial/reused coverage explicitly, and never accepts reference media or comparison boards. This is a preservation mechanism, not a quality gate or public release announcement. Its first network execution remains untested until explicitly requested by a checkpoint.

Final-approved footage remains **0/34,015 frames**. Graphics, continuous motion, audio and full-film acceptance remain separate gates.

## Primary technical references

- Blender 4.3 Freestyle line selection: https://docs.blender.org/manual/vi/4.3/render/freestyle/view_layer/line_set.html
- Blender 4.3 Freestyle view-layer controls: https://docs.blender.org/manual/en/4.3/render/freestyle/view_layer/freestyle.html
- GitHub artifact download API and redirect behavior: https://docs.github.com/en/rest/actions/artifacts
- GitHub release asset upload and digest fields: https://docs.github.com/en/rest/releases/assets

These references describe supported mechanisms. They do not identify the source video's original renderer or certify this reconstruction.
