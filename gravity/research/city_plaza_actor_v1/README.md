# Final plaza actor V1 — bounded candidate

**Native actor/environment candidate. G1, G2 and G3 remain false.**

This isolated entry adds the source's mature round-headed protagonist to the
frozen `city_plaza_v1` environment. Its only timeline is PART16_048,
F33894–F34014. No Daybreak, fountain, broadcast shutdown, other scene or invented
ending is substituted into this shot. The original source identity is
`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

## Inherited and authored work

The character reuses V1 OFFICE's actual adult armature and native torso, limbs,
cropped trousers, right upper-arm band/ties, bare heels/toes, round head, facial
surface geometry and curl. The R16 native pocket hands remain inside the
trousers. No generic replacement actor, 2D silhouette, source image, texture or
AI picture is used. The palette is adapted to the observed pale blue/lavender
night scene. The rear orientation and a readable fixed curl plane are authored
on the existing native head/rig.

The body has one fixed scale of1.4. Manually inspected head circles and foot
targets drive root placement and fixed-length two-bone leg poses. Hidden ankle
targets are explicitly inferred; they are not represented as exact observed
joints. The head is observed throughF33936, then progressively occluded in the
source. The later position/depth is inferred from visible body/feet and the
existing crater support. FromF33975–33990 the native body moves behind the
crater. All actor render flags remain enabled: no visibility animation makes
the character disappear. The source does not expose a clear protagonist at
F34014, so no conspicuous figure is intentionally added there.

Every pose is baked to the global frame timeline. The saved scene replays with
scripts disabled; rendering only calls `scene.frame_set` after reopen.

## Verified native build

| Item | Evidence |
|---|---|
| Complete native source SHA256 | `83ea29f3d96fea6f2ae15d2f3f4de38685f022c23c826a4bf284e6c7121c591c` |
| Closure | 19 declared dependency files |
| Blender | 4.3.2 |
| Baked / replayed frames | 121, F33894–F34014 |
| Save/reopen maximum object/camera/bone-matrix error | 0.0 |
| Comparison to initial native actor build after closure completion | 0.0 |
| Native bind mesh digest after reopen | Unchanged |
| Frozen plaza geometry before/after actor construction | Identical |
| Primary actor | One protagonist,38 bones,73 native actor objects |
| External source images / local render calls | 0 / 0 |
| Complete closure verification, rebuild, save/reopen time | 3.7542 seconds |

The first actor build took2.8142 seconds. A closure review then added the
already-imported `rise_head_track.py` dependency; the native source fingerprint
changed while geometry and poses remained byte/transform-equivalent. The
initial incomplete-closure fingerprint must not be used for dispatch.

Native scene, outside tracked source:

`outputs/volume-83ea29f3d96fea6f/city_plaza_actor_34014_34014_animated.blend`

## Concrete unresolved issues

The inherited early environment camera remains **unacceptable**:
F33894 maximum anchor error188.53 pixels, RMS136.20 pixels. Adding an actor
does not repair or approve that camera or the environment geometry.

The actor head's maximum native projection error against its *authored scalar
target* is0.000458 pixels. That only proves construction placement; it does not
prove the target is exact, or that the body silhouette, curl, form light,
anatomy or movement matches the source. Maximum ankle reach clamping is
0.015903 model metres, approximately0.0223 world metres at this fixed scale.

**Crater contact is not solved.** Minimum sampled foot-vertex distances to the
frozen crater include the following. These are unsigned minimum distances,
not sole/contact patches or signed penetration checks.

| Source frame | Anatomical left foot | Anatomical right foot | Implication |
|---|---:|---:|---|
| 33894 | 0.3072m | 0.000051m | Raised left foot; near right support alone does not prove planting |
| 33930 | **0.2700m** | **0.2152m** | Both feet separate from available support; unresolved staging/contact |
| 33942 | 0.00103m | **0.1975m** | Intended lowered right-foot support remains unresolved |
| 33960 | 0.1387m | 0.00059m | Raised left foot; right support still needs rendered/signed-contact review |
| 33975 | 0.0917m | 0.0557m | No verified planted foot |

AtF33990 andF34014,1,355 of1,360 sampled actor surface points are occluded by
the crater;5 remain unobscured by this restricted geometry query. This is
**not proof of complete rendered disappearance**. The query excludes other
environment occluders and self-occlusion, does not rasterize the silhouette,
and cannot determine whether the remaining points create visible pixels.
Actual F34014 must be inspected for a residual figure/sliver.

Foot-contact fractures, small debris, detailed cloth/skin crease behavior and
intermittent inset corners remain incomplete. Exact intermediate gait, depth,
ground reaction and occlusion must be assessed from actual synchronized
frames/motion. No final-scene completeness or artistic gate is inferred from
the successful native build.

## Entry and next diagnostic

The bounded first proposed actual image isF34014. F33960 would expose the
visible actor/crater interaction more clearly if the root selects it later;
the problematic early camera must not be approved through a final-view image.

```bash
blender -b -t 3 --python-exit-code 1 --python research/city_plaza_actor_v1/entry.py -- --start 34014 --end 34014 --out /tmp/city-actor-output --save-scene
```

Rendering requires the actual GitHub Actions environment. Add `--build-only`
for local construction and saved-scene verification. The entry also accepts
`--compare-native` in build-only mode. The standalone
`controller_proposal.json` is not installed in the shared controller or
dispatched; its render timing is an unbenchmarked scheduling estimate.

Evidence is in `native_build_receipt.json` and `pose_diagnostics.json`.
Code and existing environment are frozen pending actual image review.
