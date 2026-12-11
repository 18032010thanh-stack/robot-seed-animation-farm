# Source-derived native vector impact — frames192–194

This module recreates the three-frame flat graphic flash with vector geometry
traced from the authorized raw reference. It is explicitly a rotoscoped graphic,
not an independently invented 3D scene. No raster image, video surface, external
asset, or other experiment material is embedded in the render asset.

The40 joint Lab colour pairs preserve regions that invert between the two dark
exposures192/193 and the bright exposure194, while keeping the cream figure.
The compressed text asset expands into191134 vertices and131298 triangles,
batched in40 native Blender meshes with keyed emission materials. Native
frames193/194/195 correspond to source192/193/194.

The extractor is `analysis/impact_contours/extract_impact.py`; its source and
asset hashes, component count and geometry statistics are recorded beside it.
The compressed asset stores geometry indices, coordinates and colours only.

## Local comparison evidence

Both candidates were rendered at1920×1080. Against the exact raw frames,
whole-frame mean absolute RGB error on a0–255 scale changed as follows:

| Source frame | Manual R04 graphic | Native traced vector |
| --- | ---: | ---: |
|192|26.023|4.672|
|194|21.044|3.956|

These diagnostics measure colour error, not a perceptual similarity percentage
or full-film quality. Direct inspection confirms the denser source ray pattern,
figure silhouettes and polarity are much closer than the manual candidate.
Limited palette and contour approximation remain; source193 shares192 geometry
because the raw pair differs only slightly in compression-level pixels.

The new scene was saved at source192 and reopened for194; GitHub must still
validate all three native exposures and their lossless sequence before use.
No full-film visual approval is asserted.
