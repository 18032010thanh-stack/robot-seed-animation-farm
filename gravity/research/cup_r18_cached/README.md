# CUP R18 full41 native motion cache adapter

**Ready for a diagnostic GitHub motion render of F7954–F7994.** All visual,
contact and G1/G2/G3 gates remain open. The adapter corrects inherited receipt
inventory fields and reuses the exact complete native scene; it makes no
geometry, material or animation edit and never resaves the scene.

| Identity | SHA256 |
|---|---|
|Adapter |`70d765bd5ce940062c09751a2ffcc2e23d036d473b6209d827f7dababc220d0c` |
|Frozen native motion |`3e72d822d520b4b8cb4eedd244af3bd3312886b626013bd67dfcd36766dcfe3b` |
|Unchanged saved blend |`492245cd94dcc1845f525426e0d3970d88ac9d36df08618baf44e7355a71c883` |

The exact adapter closure has93 inputs. Its controller proposal
lists95 dependencies, including all source and published base/cache
closures. All numeric preparation inputs are bound. No source raster or
AI-generated image is used. The cached scene is opened with
`use_scripts=False`, and every component scene receives the requested frame.

A cache-hit proof reopened all41 saved states in12.614s,
with zero builds, geometry edits or saves. Actual inventory is56 persistent
art meshes /210,675 art vertices, and2720 total scene-owned
mesh objects /772373 vertices. Full evaluated replay is exact.
The older R11 inventory is retained only as explicitly named provenance.

`controller_proposal.json` describes one independent-frame shot with41
frames, two maximum workers, a1200-second batch budget,300-second cold
startup budget and30 seconds per frame. The five measured R12 actual renders
were19.60–20.28s per frame; their source geometry and rendering settings are
retained here. Cold native motion completion measured112.564s locally with
the retained caches present. The larger startup budget also covers cold
base/R12 preparation. The planner can split the full shot into28 and13-frame
chunks; root owns global capacity and actual dispatch.

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r18_cached/entry.py -- \
  --start 7954 --end 7994 --out OUTPUT --save-scene
```

All inclusive subranges within7954..7994 are accepted and frame-independent.
Actual rendering requires GitHub Actions. `--build-only` does no rendering;
`--require-cache` additionally forbids all preparations and was used for the
adapter proof. Cold runners prepare the frozen sources once; further commands
reuse the bound saved native scene.

Artifacts under `outputs/volume-70d765bd5ce94006` contain only the unchanged
native blend and `F######.json` receipts. Each command's first frame receipt
includes its full native41-frame build evidence; later receipts identify that
frame and include their own exact native state, replay and shared summary.
Cache intermediates remain outside uploaded outputs. Archive guards are
unchanged. This is a1.3667-second diagnostic motion foundation, with no audio
claim and no final-video or quality approval.

See `research/cup_r18_motion/README.md` and `MOTION_AUDIT.json` for the precise
coverage gap repaired, source expression comparison, contact limitations and
remaining temporal risks. No R13, R15 or R17 hand/bowl candidate is merged.
