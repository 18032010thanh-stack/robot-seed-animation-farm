# OFFICE R17 — observed corridor furniture and native aperture light

This isolated candidate follows real GitHub R16 images326,330,332,350,354 and exact source/R15 comparisons. The findings and image identities are in `actual_r16_review.md` and `actual_r16_review.json`. **R17 has no actual images yet. G1/G2/G3 are false.**

## Scope and retained foundation

The R16 source module, R15 native shell/camera contract, actors, C1 arm surface, impact graphic, three-floor timeline and output interface remain frozen. R17 rebuilds the corridor floor with the same shell/window/40-room/ceiling-fixture locations, then adds source-observed corridor art. The first and lower floor geometries remain R16, except that the unsupported lower R16 tabletop cup/paper addition is omitted. The separate actorR16 and final-plaza candidates are not integrated.

| Actual cause | R17 implementation | Expected visible coverage |
|---|---|---|
|Old ceiling ends at y=-1.5;326 corner rays hit around-2.4.|Finite ceiling extension to y=-8 at the existing z=-0.8 underside.|326 and330 top-left; transition325 must be checked. |
|Generic rows repeat at6.5m, with identical +1.15/+3.30 chair slots.|Preserve first bank anchor, explicit central stations at2.1754/14.4/26.5/39.6/53.2/66m, source-observed near-chair slots, far-side furniture outside the40 block.|Corridor aisle and bank rhythm326–335. Hidden far extents are construction assumptions, not verified source facts. |
|Block chair bases, unbroken backs, oversized regular lamp silhouettes.|Reusable split-back chair with central support, five caster feet, separate arm supports; smaller faceted open lamp shade.|Near and foreground chair/lamp silhouettes326/332. |
|Console was absent, then added as a blank box.|Two tops, separate aprons and metal feet; bounded world fit from actual330 top points; three small native pen-cup compartments.|Right console326/330/332. |
|Shared cosine pigment cannot know apertures or occluders.|Finite real window openings; native geometry rays from an exterior light point to owned room-surface vertices; world-supported receiver meshes clipped by actual room/desk/chair geometry.|Window/floor/ceiling/desk-apron/right-wall relationship326/330/332. No camera masks. |
|Lamp pools did not visibly meet the intended source support.|World-space pools attached to the actual worktop height and lamp/shade location; front pool uses the observed tabletop point.|Foreground lamp and visible station lamps. |
|Blunt strip leaves and flat near column art.|Bent tapered native leaf blades, sparse finite structural face strokes.|Near plant and blue column. Source-codec grain is not imitated. |
|R16 introduced unmatched cup/paper at354.|Omit only the lower sparse-tabletop addition; preserve actual wall-attached notes.|354 near worktop. |

## Actual light ownership

The exterior light origin is `(-10,16,-2.65)` in preserved room coordinates. Finite apertures lie on the actual x=0.16 window support, bounded by existing bay spacing. Each receiving vertex is checked against the real room/desk/chair/window mesh BVH. Its ray is cast toward the exterior light, never from the camera. Each mesh remains on a finite actual floor, ceiling, tabletop, apron or wall plane. Scene geometry supplies camera occlusion in the real renderer.

Native alpha is animated with the existing global corridor event timing; the inherited corridor ceiling fan/ellipse and common cosine wash are disabled only for corridor materials. Other floors retain frozen R16 light. The small jagged luminous pane regions are manually authored native geometry at the real window plane from inspected332 scalar observations. No source raster is loaded or redistributed.

This is an illustrative native transport candidate. The light origin, penumbra and far station extents are declared construction choices; actual GitHub comparison must determine whether their visible result matches. No physics calculation is treated as a visual gate.

## Runtime and checks

`entry.py --start N --end N --out PATH --save-scene` is the compatible GitHub entry. Local invocation requires `--build-only`. It builds/bakes309–354, retains the source cuts, saves/reopens with scripts disabled and verifies all46 states using native frame playback. The20-file closure hashes the entire loaded code/contract route. No existing source/runtime/control/workflow file is edited.

The proposed first actual keys are326,330,332,354. After those images, inspect325/338 transition continuity before a full46 clip. The entry supports all46 frames but does not certify their motion.

## Open limits

Lower-family chair/desk/lamp shapes and event receiver softness, source-specific city/cloud detail, complete40 typography, adult/Daybreak pose/head/hand ownership and surface-bound gold piping remain open. The separate frozen actor candidate is awaiting actual332/350 images. This R17 environment candidate cannot approve any actor change or complete the34,015-frame movie.

## Completed bounded build

Blender4.3.2 completed one build-only validation in31.5749seconds. All46 saved/reopened native states matched with maximum error0.0. The complete20-file source SHA256 is `5d0ea99bf6fc63679f2816b23afa43e7486303201758b623d83aa099c51ac2a8`. There are no external image inputs and no local rendered images. Native light construction produced {'receivers': 6, 'vertices': 40761, 'quads': 7331, 'illuminated_vertices': 6523}; these counts validate construction only. See `native_build_receipt.json`. No further art changes or camera refits are made before actual GitHub frames.

### Concrete remaining light coverage limit

Read-only inspection of the saved native scene found exactly six reached supports: station14.4 left worktop/apron, part of the far console top, room floor, room ceiling and right return wall. The current exterior-light/aperture configuration does **not** generate projected-light quads on the front console aprons or the foreground worktop. Owned material and lamp pools remain there. This is explicitly incomplete source-light coverage; the build result does not solve it. `native_receiver_coverage.json` binds this finding to the saved scene hash. The candidate remains frozen after its single build; actual326/330/332 must guide any next transport change.
