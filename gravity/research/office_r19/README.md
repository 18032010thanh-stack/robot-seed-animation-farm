# OFFICE R19 — restore the native ceiling event

R19 is a bounded preservation correction after all four actual R18 keys, F316/F326/F330/F332, were compared with exact source and previous actual R16. **No actual R19 image has been reviewed. G1, G2 and G3 remain false.**

The actual R18 room has useful station-spacing, caster/support, pointed-plant, ceiling-coverage and receiving-light gains. Its parallel ceiling bands introduce an event regression. The source has no hard fan through F329, a broad fan at F330, weaker hard rays during the F331–333 blue/fracture peak, and stronger wedges again at F334–335. These observations come from the exact ten-frame source sequence and are recorded in `../../qa/phase2_office_r18_all4_ceiling_event_review.md` and its JSON evidence binding.

## Exact correction

Three state fields change over the frozen R18 route:

1. The copied corridor material's `Office event ceiling amount` follows the original material's surviving keyed amount. No new field, curve or gain is introduced.
2. `OFFICE floor1 source ceiling light penumbra` is visible from F330 through the existing event end, F338. Its original R16 color, shape, feather weights and dip/rebound opacity track remain unchanged. The hard-fan onset moves from the inherited F329 to the observed F330.
3. `OFFICE R18 received aperture light room ceiling` is hidden. Its geometry remains in the saved scene, so its exact native field identity can be checked. It no longer duplicates the ceiling event.

The original broad field is evaluated by world position on the real ceiling shell. The preserved finite penumbra mesh lives at world Z = −0.812 m. Its source-derived path controls were converted once to that physical support. The camera moves through the native scene; no per-frame image warp, reference texture, source pixel, AI output or camera-facing room card is introduced.

All other R18 transport remains intact: pre/peak floor and apron weights, angular phase, real apertures, local lamp pool, cool foreground-fixture field and peak pane contrast. Furniture, ceiling extension, F316 cup removal, actor meshes/rigs/C1 surfaces and source camera remain unchanged. Frozen R15–R18 source files are not edited.

## Native interface and bounded verification

```bash
blender -b -t 3 --python-exit-code 1 \
  --python research/office_r19/entry.py -- \
  --start 330 --end 330 --out outputs/office_r19_canary \
  --save-scene
```

Image rendering is permitted only under `GITHUB_ACTIONS=true`. Local validation adds `--build-only`. `--compare-preserved-native PATH` additionally compares the newly built scene with a saved scene carrying the exact frozen R18 source identity.

Every build bakes all46 states F309–354, preserves the F313/F316 cuts, installs the existing C1 surface and saves/reopens with scripts disabled. Native playback then uses only `frame_set`. The saved-state gate retains the existing 3e-5 absolute numeric threshold, with Boolean/string identities exact. It covers the camera, both rigs, evaluated C1 surfaces, environment transforms/visibility, material controls and the ceiling-event record for all46 frames.

The preservation comparison permits only the three fields named above to differ. Every other captured state retains the same numeric gate. A separate strict SHA256 binds all scene mesh coordinates, topology, material-slot identities and color attributes. Another strict hash binds all R18 receiving meshes and vertex light weights. No visibility flags, source footage or newly painted mask can substitute for those proofs.

### Inherited cross-run precision difference

The first comparison used the verified actual GitHub R18 F330 saved scene. Its strict gate stopped at a 6.383657455444336e-5 difference in the hidden F313 hero `thumb.L.1` rotation matrix. A diagnostic rerun localized the difference before any render; the art candidate was unchanged. The maximum evaluated C1 surface difference was 3.4570693969726562e-6 m, camera/environment transforms differed by at most 1.1920928955078125e-7, every non-ceiling material control was identical, and all raw meshes/receiver attributes were byte-identical.

A separate read-only control then opened the untouched original local R18 proof and the actual GitHub R18 proof. It reproduced exactly the same category maxima and all30 largest differences without building or loading any R19 art. The original local R18 proof has SHA256 `3bf3127f84be3fdf52506b6c1299a83a8719e87867dc488d94aefa81103b604d`; the actual GitHub proof has SHA256 `9bf6400ef01a597e24e3278379f7d827095c78944fa7d20abe7f69a34cc7de59`. Both carry the same frozen R18 source identity.

The final same-host preservation build uses that original local R18 scene while retaining the 3e-5 gate. The inherited GitHub/local discrepancy remains explicitly recorded in `inherited_r18_cross_run_diagnosis.json` and is not reported as zero. `preservation_diagnosis.json` retains the rejected first comparison. No pose, threshold, visibility convention or frozen dependency was modified to suppress it.

## Actual canaries and limits

The proposal selects F330 and F332 first, followed by F326 and F335. F330 checks the recovered broad fan; F332 checks the subdued peak, warm ceiling and fracture context. F326 checks that premature parallel bands disappear and the structural ceiling fix remains. F335 checks the late footprint. F329 is an optional extra onset check; F316 is preserved by native-state comparison rather than another unrelated art change.

Actual R16 F330 supports the fan's broad direction, not an approval of the whole producer. The older R15 F335 audit image had overly broad/strong wedges, and there is no actual R16 F335 in this evidence. Preserving R16 attenuation therefore remains a testable candidate, not a presumed pass.

Peak ceiling warmth and fixture shadows, pre-event apron light, cool worktop shape and right-wall triangles remain unresolved. Source-specific furniture/props, city/wear/graphics and the older actor pose also remain incomplete. Full46 motion and the final34015-frame video remain unapproved. The controller proposal is for actual canaries only; root owns commit and dispatch.

## Frozen build receipt

The final bounded candidate has source SHA256 `a0721c8216fa391f6dfd067f1dd4f5343cfe8f61ee541a131f31a1892a26f932` across25 runtime files. Blender4.3.2 completed build/save/reopen in41.2224seconds. All46 saved states and the ceiling-event track replay with maximum difference0.0. The strict preservation comparison against the original local R18 proof also has maximum difference0.0 outside the three named fields. All raw mesh and receiver-field identities are exact.

Native scene: `outputs/volume-a0721c8216fa391f/office_330_330_animated.blend`, SHA256 `34cf8e41d8b0744a607308e5da06ce90da7357e9a173f75b0b8bcbe4b1759f42`. All-scene mesh identity is `7c3eaf71a3eda448faca77a699c966042d76c09cdd143becd5a39a811d2751bf`. The preserved R18 receiver identity remains `5b766407f26fdeba0883ad32170fc9d7ea61ba377192c4ab2edb6cbb5ffe8f2d`. The proof contains0 external image inputs and0 local rendered images.

This was one unchanged art candidate with two rejected cross-run comparison attempts, a read-only untouched-R18 control, and the successful same-host preservation build. The verification attempts did not become art revisions. The full46 route is supported; no visual or motion gate is passed.
