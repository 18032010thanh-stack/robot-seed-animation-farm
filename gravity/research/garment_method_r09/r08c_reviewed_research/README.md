# R08c reviewed garment research experiment

**Ready for the integrated GitHub image gate. No visual or positive-contact pass.**

R08b's original35mm guard failure is preserved intact. Root explicitly reviewed the two true torso penetrations and authorized a45mm per-correction/cumulative bound for this single experiment, retaining12mm clearance. The maximum applied correction is39.145mm; all moves require negative nearest-normal distance and a majority of three independent inside-volume rays. No frontmost envelope, generic fullness expansion, per-frame pushout, hem lengthening or source-pixel input is used.

## Completed native research check

One native bake per shot was performed:60rise frames8058–8117 and41cup frames7954–7994, each preceded by36frames of neutral-to-source-pose pre-roll. Both use the unchanged58-bone rig and exact R07 collider geometry. The garment has410base vertices and372quads, four intended openings, and no edges with more than two incident faces. Six evaluated risk poses are finite with no zero-area faces.

The cloth and armature output is embedded in absolute shape keys. Both live modifiers are removed before deriving the garment outline. Neck and cuff ink follow the same captured boundary coordinates. Reverse playback error against captured native positions is exactly0m at all six requested keys. The six bounded front-panel nearest-normal checks have no negative-gap flags, but **these signs are not proof of collision-free contact or source-matching drape**.

The new attachment API has also been exercised on both cached shots at their first and last frames. The shirt, all three binders, and a newly derived outline reproduce their absolute keys exactly; only the current actor rig is linked, and neither garment nor outline contains Cloth. This test did not rebake or render.

## Production integration

Copy only the five code files listed in `handoff_manifest.json`. Root owns build_volume.py and workflow integration. Include prepare_garment.py in source_id()'s hash closure; all four helper modules are already covered by the volumetric/*.py glob.

Run one GitHub preparation job with Blender4.3.2:

```sh
blender -b --python gravity/prepare_garment.py -- --cache-root CACHE_ROOT --source-sha256 SID --commit COMMIT
```

CACHE_ROOT must be empty. The command produces exactly manifest.json and four native blends: rise/rise_native_prebake.blend, rise/rise_cached_absolute.blend, cup/cup_native_prebake.blend, and cup/cup_cached_absolute.blend. No binary needs to be committed to Git. The dedicated artifact should be verified/distributed to every frame job.

Immediately after build_actor(mats), before any outline, contour or face binding:

```python
from volumetric.garment_cache import attach_cached_garment
attach_cached_garment(
    actor, shot, cache_root,
    expected_source_sha256=source_id(),
    expected_commit=os.environ['GITHUB_SHA'],
)
```

The adapter verifies source identity, commit, Blender version, image-input count, exact shot range, selected native blend digest, geometry/pose dependency hashes, rig rest signature and initial rig targets. It appends only four garment objects, removes their old parent dependency, binds them to the current rig with identity local transforms, replaces cached materials with the active shader materials, and checks full-shot absolute-key coverage. Existing actor/frame keying then continues unchanged. Cached clothing is independent of fx_scope and chunk frame ranges. There is no missing-cache physics fallback.

The portable prepare command was syntax checked but has not been rerun locally. Its core functions are the once-tested native generator; GitHub performs the integrated preparation under the final source identity and commit. `attachment_check_artifact` contains local API-test provenance only and must not be presented as a GitHub artifact.

## Actual image gate still required

Review source and actual7954/7969/7994 for collar, short sleeves, depth and hand occlusion;8058/8064/8087/8117 for lap coverage, hem contact, folds and prior spike windows. Successful cache playback does not establish garment style, articulation or source fidelity.
