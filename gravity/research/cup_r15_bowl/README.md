# CUP R15 — isolated native bowl form material

This is a **three-frame diagnostic candidate**, layered on frozen R12 source
`04c81eab9a6288c1279aceadc00cc502b7714d1b47ddfa56b32434670f768de4`.
It does not combine the R13 hand or R14 arm-support branches. G1, G2, G3,
physical contact and contact-shadow approval remain false.

## Actual image basis

The directly viewed R12 source/render pairs at 7962, 7969, 7975, 7990 and 7994
show a retained bowl problem: a broad dull brown, angular patch replaces the
reference's curved gold edge and warmer vessel form. At 7962 the exposed right
wall/lower curve is especially clear; at 7975 much of the vessel is hidden by
the hands and head; at 7994 the exposed upper bowl is still flat and dark.
The source's contact shading and silhouette also differ. This candidate does
not claim to repair those separate defects.

The actual R12 evidence is run **49232599805**, commit
`35df9100bd61793ad468e539ed245a6084db1cd8`, artifact **16728700094**,
artifact SHA256
`1b857da0742ece620d8a3cf6731fb8fc032a29a3df31eb772c97ace074979b8d`.
The exact private-source video SHA256 is
`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.
No source pixels are stored in this folder or loaded by its runtime.

## Measured common cause and one material hypothesis

The inherited real vessel uses a constant `(1.0, 0.22, 1.08)` construction
scale. Its compressed depth makes broad outer-wall normals face the camera
with mean cosines around 0.74–0.97 in the inspected surface bands. That
suppresses the grazing-angle rim. The uncompressed profile has a wider curved
normal range. Its downward-facing lower wall would nevertheless be rejected
by the inherited static upper-key rim gate. `baseline_normal_diagnostic.json`
contains the native measurements; they are facing-only surface samples,
including occluded areas, not a visible-pixel score.

The bounded candidate makes three related edits to the **bowl alone**:

1. Smooth the upper outer wall normal transitions in bands 8 and 9. No vertex,
   face index, contact anchor or object transform moves.
2. Store native corner form normals with compensation for the constant depth
   compression. The shader then rotates the original vessel profile's normal
   field in world space. This is an explicit V1 illustrative form-normal path,
   analogous in purpose to the existing head relief's preserved form normals.
3. Let the bowl's existing warm grazing color represent an environment
   reflection without the actor's upper-key direction gate. Palette colors,
   rim color, rim strength, facing falloff, exposure and all world lights stay
   as inherited. No emission/gain sweep is performed.

The actual closed shell, cavity, outline hull, surface linework, all actor
geometry, bones, camera and ray visibility remain protected. The inner bowl
material stays inherited. This is authored native NPR shading, not recovered
photometry or a physical-light/contact-shadow claim.

## Native verification and the inherited cache issue

`entry.py` uses the complete frozen base/R12 preparation chain. It compares
all scene geometry, object transforms, ray flags, all rig bones and camera at
7962/7969/7975/7990/7994, saves the full native scene, reopens with
`use_scripts=False`, and repeats exact comparisons. The normal field has an
independent world-vector check, and the material node graph has a saved hash.

The first extended whole-scene verifier exposed a pre-existing lazy-expression
cache effect: nine hidden closed-eye/brow objects retain stale cached world
matrices until their first visible key. This was reproduced on an untouched
R12 scene with **zero mutations**. Their native matrix bases stayed exactly
equal. Some evaluated hidden geometry likewise populated on first activation.
The verifier therefore visits the five valid keys once before taking baseline
snapshots and after reopening, and reads ordinary hidden unconstrained
parent/basis transforms recursively. It does not change hide flags, ray flags,
geometry, poses or acceptance tolerances. The two diagnostic JSONs preserve
this evidence. After activation, unchanged and bowl-modified cycles have no
different scene objects. An empty hidden curve's absent evaluated surface is
recorded alongside its complete native spline input rather than treated as a
mesh.

`native_build_receipt.json` records the completed proof. A successful native
proof remains separate from actual-image acceptance.

## GitHub interface and exact scope

```sh
blender -b -t 3 --python-exit-code 1 \
  --python research/cup_r15_bowl/entry.py -- \
  --start 7975 --end 7975 --out OUTPUT --save-scene
```

Only a single key **7962**, **7975** or **7994** is accepted for rendering.
The inherited artwork is valid at the five R12 risk keys only; intermediate
art states are not claimed valid. Without `GITHUB_ACTIONS=true`, actual
rendering is rejected. `--build-only` performs native proof without rendering.

The cache binds complete source closure, Blender 4.3.2/build identity, frozen
base/R12 saved-blend hashes and every cached payload SHA256. Intermediates stay
outside uploaded outputs. The artifact folder contains only the final native
blend and requested `F######.json` receipts, with
`external_reference_images: 0`. `controller_proposal.json` lists the complete
closure and the three actual risk keys for root integration.

## Remaining limits

- Actual gold edge/form quality must be decided from GitHub-rendered images.
- Bowl silhouette, head/body staging, hand designs and warm contact shading
  retain their previously reported discrepancies.
- R12 construction failures at the early keys remain failures; no contact,
  solver or motion gate is promoted by this material candidate.
- Warm reflection is a bounded artistic hypothesis. If its rendered edge is
  too broad or resembles an unsupported halo, reject this candidate rather than
  silently accept it as physically correct.
