# Mountain POST R02 — connected fractured mass and shock ownership

**Native candidate awaiting actual GitHub images. G1, G2 and G3 remain false.** This repair changes only PART11_015, source F21716–21744. The frozen PRE R02 construction, F21646–21713, remains intact. The independent graphic frames F21714/F21715 are rejected by this render entry.

The exact source frames F21716, F21720, F21735 and F21744 and actual baseline F21735 were inspected before implementation. No whole-film research, source reindexing or local Blender render was performed. The source has no character in this shot.

## Actual failure and cause

The actual baseline F21735 came from run `49239952227`, commit `be34ed3a0707a22222eefd365baa12fa3bab7826`, artifact `16731398185`. Its PNG SHA256 is `481303a0bec07ba0fd94c93bcb8e5356f34941640dbd253c6c334edaa7f5511c`; the receipt reports99.707seconds render time. Archive SHA256 is `ffbeeecb003c56c87cdb91e254a3de34284d766508913d95e9008f17ee073478`. `actual_baseline_review.json` binds the source, image, native scene and findings. Reference pixels remain private.

The source's damaged mountain still reads as a continuous massif. The native image instead shows separate concentric rows of floating blocks with sky-sized gaps. In the original construction, the interior terrain collapses while inner fragments receive a separate upward burst and all cells shrink. Those independent trajectories do not preserve their shared support.

The source also has a thick expanding shelf with a deep front scarp. The native plate is shallow and divided into regular low blocks. One razor-thin white ellipse is legible, while the source has two distinct wave footprints and a broad warm dust envelope. The old first ring sits at Z1.15m inside the rising rock footprint; its loss is consistent with geometric occlusion. The old dust object is a thin translucent annular surface. Increasing the ring's emission would not restore its physical ownership or produce the missing dust volume.

The foreground forest remains too sparse, regular and pale, and the clouds form oversized hard ribbons. A large tree count did not compensate for crowns that were too narrow for their spacing.

## Bounded construction

### Connected core, attached crags and shelf

A welded, closed core has three native shape states: intact, fractured and collapsed. Irregular crag cells are distributed in XY rather than in visible concentric rows. Their feet remain deeply inside the changing core. Only the preserved airborne-debris objects are allowed to fly. Shared shape weights provide the progressive fracture and late collapse without exposing empty row gaps.

The base shelf is one closed, connected volume with an uneven top, a genuine vertical scarp and a bottom below the ground. It expands from the original mountain footprint into a much deeper foreground footprint. The source's wide front face motivates the elliptic world depth; this is a declared construction hypothesis under the retained camera, not a unique reconstruction of the original scene.

| Source frame | Shelf X radius | Y/X depth ratio | Nominal top-height scale |
|---|---:|---:|---:|
| 21716 | 90 | 1.10 | 0.25 |
| 21720 | 105 | 1.22 | 2.10 |
| 21728 | 146 | 1.50 | 7.30 |
| 21735 | 195 | 1.82 | 12.00 |
| 21744 | 265 | 1.86 | 13.50 |

Values are world modelling units, not measured physical dimensions of the original. The irregular top varies around the nominal scale. The shelf remains connected at intermediate frames through native shape-key interpolation. Its source likeness and exact contact still require images.

### Separate waves and genuine dust envelopes

Two finite horizontal wave meshes are constructed once from four sparse source F21735 anchors on separate world planes, Z16 and Z8. These are foreground air-wave lobes; the construction does not claim physically concentric spheres centered at the summit. The world footprints subsequently expand according to the preserved source-event radius progression with a single1.3 power to reflect the observed early-small/late-wide spread. No per-frame contour fitting or image warp is used.

The inherited emission strength3.2 is unchanged. The lower echo has a weaker transparent mixture, and both retain fixed physical line width as their radius changes. Native camera projection bounds and core/shelf occlusion are recorded at F21720/F21735/F21744. They expose a buried or misplaced contour instead of disguising it with emission gain. Forest occlusion, haze and final visibility must still be judged in actual images.

Three closed ellipsoid meshes contain participating media: a warm summit plume, an airborne shelf mantle, and a foreground shock envelope. Procedural three-dimensional edge falloff and noise control density and emission inside those volumes. They can attenuate and overlap actual geometry. They are not transparent scene cards or surface-only rings. Their first chosen optical strengths and the16-sample render remain unverified.

The foreground grove and ground have a separate world-space warm response under the near echo. The original mountain heat, clearance radius, point light, flash and event timing remain unchanged.

### POST forest and cloud reuse

The forest uses the existing three-tier native conifer constructor and the broader-crown approach from frozen PRE R02, at different scales for the wide POST camera. Sloped crowns remain smaller than foreground grove crowns. Independent jitter and slow density variation break the repeated lattice. Cool-blue pigment variation replaces the pale sapling appearance; the same original clearance field controls destroyed forest. Counts and summed crown footprints are construction data, not rendered coverage scores.

The POST clouds reuse the frozen R02 finite lobe and open-path constructors. Six rounded banks and eight separate open wind gestures occupy real world depths. No cloud is parented to the camera. This preserves source negative spaces instead of reusing the enormous old ribbons.

The first build stopped before save because one upper-left hanging tongue had a self-crossing tight S-turn. That one gesture was simplified to an open monotonic sweep of the same source feature, and the actual native cloud constructors were then run alone. All14 finite volumes constructed without a crossing. The rejected log and cloud-construction receipt are retained. No threshold was relaxed and no massif, camera or per-frame fitting sweep followed this geometry correction.

## Preservation and native proof

The entry starts with frozen `mountain_landscape_r02`, then adds the POST construction. Original geometry and material data are retained. Only the obsolete POST owners' render visibility changes during POST. New objects are hidden in every PRE state. The original34 airborne fragments, radial-streak timing and temporary summit-crack timing remain unchanged; they are explicitly still imperfect.

The build gate requires:

- Exact preservation of all68 PRE states, original geometry attributes and all97 camera/event-field states.
- A saved/reopened97-state replay, including all29 POST states, with scripts disabled and native `frame_set` playback.
- Exact geometry/shape/attribute and material-graph identities before and after save.
- Zero boundary/nonmanifold edges for the core, crags, shelf, two wave tubes and three participating dust envelopes.
- Recorded projected ring bounds and explicit core/shelf occlusion probes at the three risk states.

No gate measures visual similarity. No external image input or private reference read is permitted at runtime. The render CLI accepts only F21716–21744; the saved scene also retains PRE for inspection.

```bash
blender -b -t 3 --python-exit-code 1 \
  --python research/mountain_post_r02/entry.py -- \
  --start 21735 --end 21735 --out OUTPUT --save-scene
```

Local use requires `--build-only`. Actual render calls require `GITHUB_ACTIONS=true`. Root owns commit, dispatch and canary selection. Primary actual keys are F21720 and F21735; F21716/F21744 are the next risks before a full29-frame comparison.

## Open limits

No new image is approved. The exact ridge silhouette, scarp thickness, material facets, forest density, long tree shadows, cloud softness and motion remain open. The inherited debris may remain too small or poorly distributed. The warm volume can be too dense, too bright or noisy, and late wave arcs can be occluded as the shelf grows. These are explicit actual-image risks, not reasons to invent an approval.

The frozen camera travel remains a hypothesis. Source F21735 wave-anchor placement is one valid native staging choice rather than an inferred original camera/light solution. Complete29 motion, source cut continuity, audio and the final34015-frame video remain unapproved.

## Frozen build result

Source SHA256: `a7727625509cc3de7a634f3b34871cd8252cfcc530226a619c58f9d57604e892`, across17 closed runtime dependencies. The native build completed in50.3931seconds. All97 saved states replayed with maximum difference0.0. All68 PRE states, all97 camera states, original heat/clearance/flash values and original geometry remained exact. All125 checked structural and volume objects have zero boundary/nonmanifold edges.

The attached mass contains118 irregular crags over one closed core; minimum authored root burial is1.6479 world units. The new POST layer contains87,252 genuine trees:18,304 on the mountain and68,948 in the base groves. Its crown radii are0.28565–0.86000 units. The summed circle budget116,299.07 world² is not a union-coverage or visual-density measurement.

The saved scene is `outputs/volume-a7727625509cc3de/mountain_post_r02_21735_21735_animated.blend`, SHA256 `81e2ba2a66f239481736b141096b561059dfeab23e70a8527dc222e6b27b4990`. Geometry/shape/attribute hash is `01ba78526587fb8a06f9922a2a8a90dc52456762aadf44f854398f301deae4ef`; material graph hash is `db1da60651c3648aa51db3c5261bd20ee43cd71e07d1ce716857708230644bb0`. No local image was rendered.

A second build attempt caught a visibility-extrapolation bug: objects without an old visibility Action inherited the first hidden POST key backward into PRE. The wrapper now writes the exact original PRE visibility at21646/21713 before hiding POST owners. The strict preservation gate was not changed. `rejected_pre_visibility.log` retains that failure. The subsequent build passed; no further art iteration followed.

### Measured wave risks

AtF21735 the upper native bounds are approximately(313,574)–(1607,627), versus sparse source guides(298,574)–(1622,626). The lower native bounds are(238,639)–(1677,790), versus guides(202,639)–(1714,789). These side differences of approximately15/36pixels are explicitly unpassed.

| Frame | Upper ring rock-occluded probes | Lower ring rock-occluded probes | Interpretation |
|---|---:|---:|---|
| 21720 | 0/16 | 0/16 | Both candidate wave tubes clear the core/shelf |
| 21735 | 0/16 | 3/16 | Lower far arc has partial structural occlusion |
| 21744 | 0/16 | 12/16 | Late lower echo is substantially occluded; unresolved |

These probes exclude forest and participating-medium optics. They do not establish rendered visibility. The late lower wave's radius, depth/occlusion and correspondence to the visible source arcs need direct sequence review. No emission gain or further per-frame fitting was used to hide that limit. The first proposed actuals are21720/21735; late21744 remains a mandatory risk before motion approval.
