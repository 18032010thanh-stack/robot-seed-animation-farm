# OFFICE R18 — all four actual frames and ceiling-event diagnosis

**R18 retains useful room, furniture and light-coverage gains, while its ceiling event remains a clear source-likeness regression. G1, G2 and G3 remain false.** This review supersedes the incomplete scope of the earlier F326/F330 report. Exact source, previous actual R16 and actual R18 were inspected at F316, F326, F330 and F332. The complete source sequence F326–335 was also inspected to distinguish event timing from ordinary window illumination.

## Evidence binding

All four actual R18 images came from GitHub run `49237047838`, commit `8da4175a18efa79fa912720bf4b4ac64819158a6`, native source `83956cae86058cbe21d3b97425bfab26ee75d43547949d60a5136e6a0d6bd72a`. Root verified archive CRC and the source/native bindings. This reviewer independently matched every native PNG to its frame receipt.

| Actual frame | Artifact | Native PNG SHA256 |
|---|---|---|
| 316 | `16730169951` | `7eb77a7b283a331e025d93e46e929cc9a361941b8c0d21084ae9d856e91c904f` |
| 326 | `16730468638` | `d6e6e551e046b210daf17100b45de3e4bfc1858c7cea99196805721b543e864a` |
| 330 | `16730468638` | `351fead0244c5cb4fd5b5445389a3d68139282639a245252378143f9e83cec00` |
| 332 | `16731329634` | `c201172ad4193d15f5b684c82e1101ef76b52e12fd6580865de03a8f8f1fefdc` |

The companion JSON contains archive hashes, prior/reference hashes, native scene hashes and private paths. Original MP4 SHA256 is `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`. The targeted ten-frame decode has zero-based source frame numbering; F326/F330/F332 are byte-identical to the previously recovered exact reference PNGs. Source pixels remain private and are absent from runtime and repository assets.

There is no independent R17 actual render in this evidence set. Image observations therefore establish the combined R17/R18 change relative to R16. Reading the frozen source then identifies the responsible ownership change; this is not an isolated visual R17 experiment.

## Gains and remaining defects by key

At F316 the unsupported near worktop cup has been removed. The retained first-floor camera and broad room arrangement remain consistent with the previous actual. Large actor, grip, cape, background and effect differences remain. This small prop correction does not establish a scene pass.

At F326 and F330, fewer and larger station groups reduce the earlier dense repetition. Chair star bases, casters and support details are visible. Narrower, pointed plant leaves replace broad polygon paddles. The ceiling shell extension closes the top-left blue triangular gap at F326 without reintroducing the wrong broad slab. These are concrete gains to preserve.

Warm far-window apertures, cast floor patterns and right-counter apron patches are now visible. The desktop lamp has a distinct local warm pool. These changes establish useful receiving surfaces and ownership, but their shape and timing remain incomplete. In particular, conspicuous pre-event apron light at F326 is stronger than the source, and the foreground cool worktop remains too uniformly filled. The source F330 right-wall triangles are still absent or poorly distributed.

At F332 the strong blue-column/sign/back-partition contrast and brighter far apertures retain the source's major peak distinction. Floor and apron coverage is more legible than in prior R16. Pane-fracture content, filled light mass, actor contact and exact shadow shapes remain unapproved.

Across the room, chairs and monitor backs remain boxy, pale and too uniform. The source has more varied orientation and clustered small props. City haze/windows, surface wear, sign and poster proportions also remain incomplete. The R18 environment still uses the older R15 actor construction; the separate actor-art candidate is not integrated. Existing actor issues must not be attributed to a new R18 actor change.

## Source timing separates the two light owners

The source sequence provides a concrete timing distinction:

| Source frames | Ceiling observation | Other surfaces |
|---|---|---|
| 326–328 | Gray roof and fixture pools, without a broad hard fan | Window and floor illumination remain visible |
| 329 | Broad hard fan still absent | Angular right-wall, column and apron illumination begins |
| 330 | Broad diagonal fan, large wedges and narrow rays | Strong apron and wall triangles |
| 331–333 | Broad warm ceiling field; much weaker hard fan; dark angular region near the right fixture and smaller near-window spill | Blue-column/sign contrast and fracture peak |
| 334–335 | Strong wedges return as the camera and actors continue descending | Blue contrast falls away |

R18 instead shows long, shallow warm bands on the ceiling already at F326. At F330 these parallel bands replace the source's broad diagonal fan. They persist at F332, where the source has a broader field with localized angular shadowing. The ceiling looks too similar across otherwise different source event states.

## Producer and suppression trace

The preserved R15 producer creates two genuinely native ceiling components. A world-position material field reconstructs the broad soft light on the real shell. A finite feathered mesh reconstructs three wedge paths at world Z = −0.812 m, just below the real ceiling. Its vertex weights form a penumbra. The geometry is authored once on that support; the retained camera provides its changing projection. No video frame, image texture or per-frame screen mask is involved.

R16 retains that geometry and changes its muted color and opacity. Its floor1 track already contains the source-like dip and rebound: 0.34 at F330, 0.09 at F331, 0.075 at F333, 0.34 at F334 and 0.41 at F335. The actual R16 F330 has a broadly more appropriate event direction than R18. This is partial evidence for preservation, not approval of the whole effect.

R17 copies the room materials, sets the copied ceiling's `Office event ceiling amount` to zero and hides the original floor1 penumbra object. The original material retains the complete native track. R17's replacement ceiling receiver instead shares the ordinary aperture/floor amount, already 0.78 during F324–328.

R18 improves other receiver directions but deliberately retains the R17 upward origin for its room-ceiling receiver in both directional states. Thus valid new floor/apron transport does not restore the earlier event's direction or timing. Changing one global gain would weaken useful new coverage while retaining the incorrect fan geometry.

## Bounded R19 correction

The isolated follow-up restores the copied ceiling material amount directly from the original surviving producer, re-enables the existing R16 penumbra, and hides only the duplicate R18 room-ceiling receiver. The hard fan begins at F330 rather than F329, following the exact source onset. Existing shape, muted color, feather weights and dip/rebound track remain unchanged. There is no angle or brightness sweep.

All other R18 receiving fields, angular phase, aperture intervals, lamp pool, cool fixture fill, furniture, shell, F316 prop removal, actors, C1 surfaces and camera remain intact. The preservation verifier names the three exact state fields allowed to differ. It also compares all raw mesh topology/coordinates/color attributes, every native receiver field, and all46 frame states against the verified R18 native scene.

The primary actual canaries are F330 and F332. F326 checks disappearance of the premature parallel bands and continued shell coverage. F335 checks the late fan footprint: the older R15 audit image was too strong/wide, and there is no actual R16 F335 in the current evidence. F329 is a useful onset check if the render budget permits. F316 needs no new art render if its unchanged native state is verified.

This correction leaves unresolved peak ceiling warmth/shadows, other receiver timing, source-specific prop details and the legacy actor. Four stills and a saved-scene proof cannot approve complete46 motion, audio or the full film. R19 requires its own actual source comparison before any visual gate can change.
