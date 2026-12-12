# Reference research — 06:18–12:36

**Status: research checkpoint, not a final shot specification or quality PASS.**

Inspected **84 unique timestamps** using Video Understanding. The full range was sampled every 12 seconds, with denser 3-second sampling at 381–447s and 6-second sampling at 453–651s. Exact cuts and continuous motion remain unverified. Audio exists, but could not be heard by this model.

## Production conclusion

The visual target depends on detailed cel-drawn people integrated with modeled perspective environments. Generic 3D mannequin substitution would miss facial construction, hands, asymmetric painted shadows, costume damage, graphic effects and sharp pose silhouettes. A Blender implementation using genuinely modeled environments and authored character curves/Grease Pencil drawings is a plausible approach. This is a proposed reconstruction method; original software/renderer are unknown.

## Reuse groups and story progression

| Sample span | Observed content | Main production dependencies |
|---|---|---|
| 378–501s | Laboratory confrontation; enormous dark gravity field; damaged cylindrical shaft; three staff approach; elderly man supplies brown coat; crouched launch. | Lab/corridor/shaft damage states; protagonist and purple woman; debris, hands, field FX; staff and elderly man. |
| 507–546s | Pink-haze skyline; forest sunset dialogue pose; news broadcast; hero interiors/mirror; billboards and fans. | City kit, forest clearing, news/advertising graphics, light-blue hero, halo man, speedster, pedestrians. |
| 549–585s | Speedster trophy room; entry, drinking, reflected conversation, gold pose echoes, hand/glass electricity. | Trophy room, two costumes, detailed hand/glass poses, reflection and translucent pose trails. |
| 591–666s | Wet city fight: punch contact, circling speedster, cracked glass/road, exhausted reactions, protagonist weights/vest reveal. | Wet city, progressive damage, fight poses, circle trails, micro facial expressions, costume-state ledger. |
| 678–726s | Two-person launch, upper atmosphere/space, Earth view, solo speedster descent and protagonist landing. | Grapple/flight/landing poses, planet geometry/cloud design, shock ring, long trail, gold aura and debris. |
| 738–750s | Three suspended humans in shaft, then THE FOUR press-stage crop. | Shaft reuse, supporting people, stage/podium/backdrop; transition unresolved. |

## Details that materially define fidelity

- **Costumes:** gray torn 100G shirt at 408s; fragment transition by 429s; bare torso and tied armband at 435–465s; brown patched coat by 489s; under-vest/weights at 633–642s; bare/gray landing appearance at 726s. These are dependencies, not interchangeable wardrobe variants.
- **Hands:** the torn strip at 432s, reach to old man at 483s, open sleeve hand at 498s, blue-sleeved palms at 531s, glass grip at 579–582s, fist-face contact at 597s and weight manipulation at 630/642s each need distinct anatomy and contact poses.
- **Expression:** protagonist’s restrained half-lids contrast with the purple woman’s detailed mouth/eyes and the speedster’s worried iris, sweat and eye-vein insert at 621s.
- **Environments:** tiled lab geometry, orange corridor and concentric shaft need consistent reverse-view layout. Wet city uses irregular puddle reflection shapes, warm lamp pools, cool tall facades and progressive star cracks in glass.
- **Graphic FX:** 6 M measurement at 381s; orbital beads and rings; translucent gold speedster pose echoes; sweat/hearts; news ticker; magnified particle insert at 645s; large launch shock ring. These cannot be omitted as decoration.

## Critical comparison frames

| Gate | Timestamps (seconds) |
|---|---|
| hands_pose_contact | 381, 396, 420, 432, 483, 498, 531, 579, 582, 597, 630, 642, 654, 702, 726 |
| environment_and_camera | 393, 402, 405, 414, 435, 474, 495 |
| costume_continuity | 408, 429, 435, 486, 489, 573, 627, 633, 639, 642, 726 |
| graphics_text_and_insets | 522, 537, 543, 546, 558, 645, 750 |
| effects_motion | 558, 561, 594, 603, 606, 609, 615, 651, 678, 690, 714 |

## Evidence index

Every sampled frame is recorded in `analysis_middle.json` with timestamp, zero-based reference frame (`time × 30`), environment group and concrete observation. This document does not imply inspection of the missing frames.

## Required next inspection

1. Resolve cuts to exact reference frames, especially 657–756s and short costume/impact transitions.
2. Inspect hand/weight/inset graphics at native resolution and contact sequences at sufficient temporal density.
3. Audit actual normal-speed movement, easing, mouth sync and audio via a supported capability.
4. Convert each actual shot into measured scene specs and compare real Blender output before approving reuse.
