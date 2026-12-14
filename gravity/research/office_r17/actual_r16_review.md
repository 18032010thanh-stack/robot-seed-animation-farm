# OFFICE R16 actual review — source, R15, R16

Actual GitHub run **49229697652**, commit prefix `e8b557e`, source closure `28c51c36e079ae7987e93713b98d5b60246e18e5ab123ce7aa141e37a2795ec2`. Exact source and native full1080p frames326,330,332,350,354 were viewed; R15 baselines were viewed as well. All identities and private evidence paths are in `actual_r16_review.json`. No source image is embedded in repository code.

**The slab fix is a real local gain; OFFICE is still not visually approved.** The added right console also recovers missing composition. Neither resolves the dominant room-wide station/chair/light mismatch. G1/G2/G3 remain false.

| Frames | Finding | Classification | Concrete next correction |
|---|---|---|---|
|326|Wrong black slab band is gone.|Confirmed local gain.|Retain R16 slab release. |
|326,330|Blue triangular top-left ceiling wedge is exposed.|Latent shell defect newly made visible.|Extend finite actual ceiling from old y=-1.5 boundary; corner rays require y about-2.4 at326. Keep camera. |
|326,330,332|Repeated close chair/bank cadence, solid chair feet and unbroken backs flatten the corridor.|Legacy, dominant.|Preserve first bank anchor, use observed station cadence and individually owned near-chair slots; native shared pedestal/caster/split-back chair. |
|326,330,332|Right console now exists but is a mostly blank white/tan box.|R16 presence gain, incomplete art.|Keep worktop corners; add proper panel/runner support, small observed props and surface-specific light. |
|330,332|Ceiling is less gold but light is weak on floor, wall and aprons. Window event remains a wire outline instead of filled luminous apertures.|Legacy semantic problem; opacity reduction partly weakens contrast.|Window-plane native apertures, actual room-plane projected light and geometry occlusion; no camera mask. |
|350,354|Actor silhouette, lower desk/lamp/chair silhouettes and broadly smooth light still fail source likeness.|Legacy; separate queued actor candidate.|Keep bounded R17 on corridor; do not refit lower camera or actor from one key. |
|354|R16 paper/cup added to a source-clear worktop.|New unverified addition.|Omit that lower sparse-prop addition. |
|326,330,332|Plain40 and flat blue structural face lack source-specific shape/strokes.|Legacy art detail.|Native digit/seam detail only after layout/light corrections. |

## Common-cause priority

The corridor uses eight generic rows at6.5m pitch and identical chair offsets1.15/3.30m. The first bank-end world anchor projects to approximately(885,617) and(1111,615) at326, close to observed source(886,618)/(1107,616), so changing the camera or moving that bank is unnecessary. The repeated downstream slots and asset silhouette are the problem. The source room has larger gaps, source-specific near-chair poses, split supports and visible cast-light shapes.

The old shared cosine pigment field has no actual aperture/occluder relationship. Muting its ceiling fan cannot reconstruct that relationship. R17 will use finite actual native receiving surfaces and window openings. Manual source geometry observations are scalar controls; the runtime will load no source raster.

## What this review does not establish

No continuous46-frame motion has been accepted. No global visual score is converted to PASS. The frozen actor-art candidate and final plaza candidate remain pending their own GitHub images. Source grain/compression will not be reproduced as an art substitute.
