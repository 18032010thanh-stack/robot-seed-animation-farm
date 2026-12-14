# Mountain landscape V1 — first native construction

This isolated Gravity V1 family implements source **21646–21713** and
**21716–21744**, exactly 68 approach frames and 29 post-impact frames. It does
not replace or modify the existing two-frame graphic at **21714–21715**.
The authoritative mapping is `analysis/shotmap_21000_23099.json`, shots
`PART11_013` and `PART11_015`.

## Evidence and construction decisions

The seven restored exact source keys were viewed privately. Four targeted
additional source frames, 21705/21724/21728/21740, clarified the progression
from intact forested flanks to a fractured massif and the expanding rocky
base. The reference pixels and source video are absent from this folder and
are never opened by the runtime.

The mountain uses a curved, asymmetric terrain mesh with longitudinal gullies
and an intact/collapsed interior shape key. It is covered in batched native
trees with real trunks and three irregular branch whorls. Separate bare
corridors run down the right, centre and left front slopes. The surrounding
forest extends far into the foreground for the wider shot.

The fracture system contains independently moving closed rock volumes over
the actual terrain, a separately emerging base shelf, 34 angular summit
projectiles, hot fracture joins, and two horizontal annular wave fronts.
Annular shape keys preserve the thin ring width as its radius expands.
The dust curtain has finite world-space geometry. A short native exposure
wash covers the first few post-impact frames, as observed in the source.

Cloud banks are finite extruded strata with uneven silhouettes and layered
shadows; high cloud wisps are open, curled 3D ribbons. They are staged for
the two source camera setups. The post-impact camera travels from Y=-600 to
Y=-640 at a fixed 50 mm lens, so the foreground forest and distant clouds
respond at their real depths. These camera values are construction
hypotheses; they are not a recovered source-camera calibration.

The family reuses the existing V1 display-to-linear color conversion and
Cycles/Standard render configuration. All scene changes are ordinary native
keyframes. Saved replay uses no frame handler and no Python autorun.

## First actual render keys

| Frame | What the first image must resolve |
|---|---|
| 21646 | Silhouette, forest density, tree scale, clouds and distant layers |
| 21713 | Descending point/trail, upper-slope heat and intact mountain likeness |
| 21720 | Early fracture, first dark debris, flash decay and hot summit joins |
| 21735 | Rocky collapse, wide base shelf, ring projection and forest preservation |

Secondary risk keys are 21690, 21716, 21728 and 21744. Broad rendering should
wait for the first images and a real time/memory benchmark. In particular,
the source's dense forest and irregular faceted destruction cannot be
approved from an object count or a successful build.

## Portable entry

Run from `gravity/` on the existing GitHub render controller:

```bash
blender -b -t 3 --python-exit-code 1 \
  --python research/mountain_landscape_v1/entry.py -- \
  --start 21646 --end 21646 --out /tmp/mountain-frames --save-scene
```

The same entry supports each complete contiguous source range. It rejects
a range crossing 21714/21715. Every invocation builds all 97 authored states,
saves the native scene, reopens it with scripts disabled, and compares every
in-scope state plus mesh topology, shape geometry, branch pigment and tree
radius attributes before rendering the requested frames. A local invocation
must include `--build-only`; rendering outside GitHub is blocked.

`source_closure.json` pins all runtime dependencies. `native_build_receipt.json`
records the single bounded build/save/replay proof. `controller_proposal.json`
provides only the four isolated canaries for root to select and dispatch.

## Status

The single local Blender 4.3.2 build/save/reopen completed in **16.62 seconds**.
All **97** in-scope native states replayed with maximum numerical difference
**0.0**. The native mesh, shape coordinates, topology, tree pigment and tree
radius attributes also matched after reopening. The saved scene contains
**67,573** actual trees (29,176 on the mountain and 38,397 across the base),
**2,300,790** vertices and **2,146,054** mesh polygons. The compressed scene is
approximately 61 MiB. These are construction and durability measurements.

The approach summit construction point projects to approximately
(979,459), and the descending point to (1207,103) at 21690 and (967,310) at
21713. Manual source observations place those latter two points near
(1225,80) and (973,299). That leaves a visible framing/trajectory risk for
the first native images; these values are not an alignment PASS. The
post-impact probe in the receipt follows the unchanged intact summit
coordinate only and must not be mistaken for the moving fractured silhouette.

This is a native source candidate, with **G1/G2/G3 false**. The exact open
risks and inspected source frame IDs are in `shot_contract.json`. There are
no locally rendered images, reference textures, AI images or source-frame
geometry. No frozen predecessor, controller, workflow or production range
was changed. Actual native likeness and continuous motion remain unverified.
