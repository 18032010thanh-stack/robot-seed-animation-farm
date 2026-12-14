# Mountain R02 — actual F21646 review

**R02 improves the unlit soil color and replaces the old oversized angular cloud rings/blocks with a more useful curved construction. It still fails source appearance. The canopy is visibly coarser than the source, and the new cloud designs are too simple. Only actual F21646 has been reviewed; F21713 and its warm-light response remain unseen.**

## Actual evidence

The actual R02 PNG is from GitHub run `49247796282`, commit `60e86e079d8dfdd5024d2698ee6a9aa43113f1d5`, source `37e93c29a55f0bd641371204efb3ac9d7026c9d49b08744e3ca03753f4921c20`. Native artifact `16733319947` has SHA256 `6f5aff0e10b67d86568553a2c5336b51d96b9399d40673661ccba00c9b1ebeec`. PNG SHA256 is `d9e12d530dce24bd78d68a1b698d2048a8db4ed8f1d6a41eb19eb57c949496db`, equal to the native frame receipt.

The actual retained V1 comparator is source `32aab7909ca6ad2ad568a5730d0a031148a3bcdc4574d4adfcb8dc8877d389aa`, run `49239952227`, commit `be34ed3a0707a22222eefd365baa12fa3bab7826`. Its PNG SHA256 `598feafcdabb7e0328156e44b5ffd9f19f685627470763d276249f059da2fb19` also matches its native receipt. The private exact source frame has SHA256 `c27542d4367bf5ef78f2d31da6b4e6dc607534979edaf6d473fa84c317cc3be8`.

Inspection included full frames and unscaled three-way crops of the forest, upper-left cloud and right cloud banks. No source pixels or comparison boards are included in git. No new scene build, render, code change or material change was made for this review.

## Component decisions

| Component | Actual V1 to R02 result | Source comparison and decision |
|---|---|---|
| Unlit forest soil and bare channels | The light grey forest floor and pink/brown channel stripes become dark blue. The mountain reads as a more coherent dark mass. | This is a clear scoped improvement. The real clearing layout remains present, as required. At this early unlit source key the channels are much less conspicuous than the smooth lanes in R02, so their material/form integration is still open. Do not erase the clearings: exact source21690/21713 already establishes their existence. |
| Crown coverage | Added broad crowns occupy more space and break some of the original sparse plantation pattern. | The source is a dense, fine, dark needle texture. R02 still exposes individual bright triangular tiered trees against smooth ground, and its larger added crowns make the local texture coarser. Increasing count or bounding-circle area has not established the required projected coverage. Keep this layer unapproved. |
| Upper wisps | The very large angular almost-closed ribbons are replaced by smaller curved open strands. The huge hard-edged loop no longer dominates the sky. | Native curvature and finite open paths are useful. However, the source upper-left cloud has a flattened irregular body, a compact negative-space hole and softer broken edges. R02 produces long clean tapered strips feeding a smooth lobe, which does not reproduce that shape. |
| Main cloud banks | Giant polygon blocks become separate flattened rounded banks, with more sky visible between them. | This is a better construction family. R02 still has too few broad lobes and long clean facet strips. The source has smaller scalloped overlapping lobes, more varied tiers, short diagonal facets and different negative spaces. The current design is too smooth and simple. |
| Horizon cloud band | The ruler-like V1 band becomes a curved silhouette. | The source has small, distinct nested scallops. R02's broad low undulations lack that scale and layered rhythm. |

The retained mountain, camera, event timing and POST geometry were intentionally protected by the native build. This review does not retune them or certify their likeness. The actual source/native mountain profile, sky treatment and distant terrain still require broader sequence evaluation.

## Limited image measurements

The following are descriptive mean encoded sRGB values in fixed image-coordinate patches. They do not segment matching world surfaces or estimate a likeness score.

| Patch, exclusive upper coordinates | Exact source RGB | V1 actual RGB | R02 actual RGB |
|---|---|---|---|
| Central unlit channel `(920,700)–(950,730)` | `(36.0,52.1,105.8)` | `(101.2,94.3,122.7)` | `(40.9,60.5,102.7)` |
| Left forest patch `(740,800)–(790,850)` | `(31.0,49.6,96.9)` | `(67.6,82.7,114.4)` | `(40.9,60.3,97.8)` |

These samples support the observed direction of the dark-blue ground repair. They do not show adequate canopy coverage or correct tree scale. Across the complete native frames, 1,393,160 pixels change; that difference count is also not a quality score.

## Measured cost and practical implication

Both actuals use Blender4.3.2, CPU Cycles, 16 samples and1920×1080.

| Measured operation | V1 | R02 |
|---|---:|---:|
| Native build | 7.741s | 24.216s |
| Actual F21646 render | 81.595s | 129.723s |

R02 render time is approximately **1.59 times** the baseline, an increase of48.128s for this frame on their respective GitHub workers. This is a measured cross-run comparison, not a controlled hardware benchmark. The18,012 new crowns and their594,396 vertices have not yet bought the fine continuous appearance seen in the source. Future work should target the projected canopy's scale, connected coverage and restrained contrast rather than adding another large undirected tree population.

## Next bounded decision

Preserve the improved dark-blue PRE material treatment and the reusable finite curved-cloud method as evidence. Keep the current crown layer and specific cloud designs unapproved. Before another landscape revision, inspect actual F21713 for the retained warm response, channel visibility, crown illumination and cloud continuity. There is no reason to modify POST geometry or the original event fields from this unlit still.

The next common canopy cause is the mismatch between broad isolated tiered crowns and the source's fine connected forest surface. A bounded native foliage treatment should join coverage at lower crown levels while retaining small upper tree silhouettes, protect the real clearing function, and control the old/new foliage contrast together. That is a proposal only; no such geometry has been built or validated here. Cloud refinement separately requires a richer semantic lobe/negative-space design, not a global blur or gain sweep.

The existing97-state save/reopen proof remains a native consistency result. It does not validate cloud motion, source likeness, the impact, POST continuity, audio or a final video. **G1, G2 and G3 remain false. F21713 has not been viewed.**
