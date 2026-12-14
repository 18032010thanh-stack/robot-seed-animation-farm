# Downward translation/orientation construction — rejected

Scope F8266–8315. This is one bounded analytic camera-family test followed by
read-only ray consistency measurements. No accepted native scene is supplied.
G1/G2/G3 remain false; no Blender build or local render occurred. All earlier
failed camera, joint-gauge and actor-path candidates remain unchanged.

## Source evidence and cause tested

The exact source first/last frames and intermediate F8280,8285,8289,8290,8292,
8296,8302,8305 were inspected. The static wall moves substantially upward;
the visible top of the floor tray becomes shallower. Both feet remain in the
floor depression as the knees extend. This supports a downward-translation
component together with optical tilt, but does not identify absolute camera,
room or anatomical depth in metres.

The inherited path ties translation and orientation to one scalar progress.
The preceding scalar lead improves wall timing but leaves large residuals and
makes the old compensating actor path worse. The sole new hypothesis here is
that translation and orientation progress differently along the same fixed
spatial endpoint states. It adds no camera key, per-frame fit, lens change,
filmback shift, room deformation, foot slide or anatomical length change.

For retained eased time `s`, the two progress values are
`u = s + a_translation*s*(1-s)` and
`v = s + a_orientation*s*(1-s)`. Position uses `u`; the small unwrapped
orientation angles use `v`. Both remain monotone under the fixed bounds
−0.9..+0.9. The full early camera and settled endpoint are preserved exactly.
This changes the interior spatial path; it is not simply another scalar
retiming of the whole camera pose.

## One solve, then stop

Exactly one bounded robust solve used the same 98 room observations as the
scalar experiment. F8292 and the whole pipe-band track remained excluded
numerically. They were historically seen, and no unseen-source claim is made.
Floor-tray and planted-ankle observations were also excluded from this fit.

The solve converged in 5 evaluations, with no bound hit. Its leads are
0.38118156958638233 for translation and 0.6212796971897828 for orientation.
The two-column fit Jacobian condition is 4.798, so the negligible improvement
is not explained by an exactly redundant pair of controls.

| Diagnostic | Shared scalar lead | Separate progress |
|---|---:|---:|
| Moving-room RMS distance | 21.0016 px | 20.9002 px |
| Moving-room maximum | 35.2324 px | 35.1657 px |
| Numerically excluded RMS | 15.5667 px | 15.4572 px |
| Numerically excluded maximum | 30.9054 px | 30.9417 px |
| F8296 tray-corner range | 15.09–19.69 px | 14.12–18.35 px |
| F8290 planted ankles L/R | 38.33 / 42.40 px | 33.28 / 39.68 px |
| F8296 planted ankles L/R | 52.05 / 48.88 px | 47.07 / 43.95 px |

Tray uncertainty is 7 px; ankle uncertainty is 12–15 px at these keys. The old
actor is still invalid without refitting: at F8292 its wrists miss by
106.16/103.07 px and elbows by 231.90/163.09 px. This family is rejected.
There was no restart, added time control, relaxed threshold, actor fit or
native render after this result.

## What the static-ray diagnostic adds

`ray_consistency.py` evaluates one closed-form common point-to-ray
least-squares intersection for each semantic static feature under each
already frozen camera. It uses all available observations, including past
numerical exclusions. It changes no source coordinates or runtime geometry.
It is a Euclidean ray-distance measurement, **not** a globally minimal pixel
RMS, minimax lower bound or reconstructed-original-camera claim.

Under the separate-progress camera, allowing each room feature its own
static diagnostic point still leaves about 10–15 px RMS and 23–31 px maximum
on the window, tally, vault, pipe and shelf features. The weak right-panel
feature has ray-system condition about 8278; its depth is especially poorly
constrained. The other room features also have conditions around 310–1718.
A single altered wall depth is therefore not supported as a sufficient fix.

Diagnostic free ankle points improve residuals to maxima 21.23/23.32 px,
but imply ankle heights 0.0900/0.0955 m instead of the inherited 0.14 m.
They have approximately 0.3962 m separation versus inherited 0.3885 m,
with ray-system conditions about 356–358. These are gauge-sensitive points
inside outlined anatomy, not recovered bone centres or justified new plants.
The four free tray corners produce different heights from −0.0166 to
+0.0136 m despite the assumed one-level top face. None of these points is
copied into native geometry.

The measurement separates two issues: an inherited world/foot gauge can
account for some contact displacement, while changing static point depths
alone in these camera hypotheses does not produce accurate room tracking.
It does not uniquely identify the original camera or prove the source is
nonphysical. Tracker uncertainty, camera-path shape and the original source's
illustrated depth construction remain possible contributors.

## Concrete remaining constraint

The current floor evidence is concentrated in a small distant tray whose
visible depth is only about 10–25 px; its corner tolerance is 7 px. The broad
floor cracks are decorative curves, so treating them as an orthogonal grid
would invent a metric constraint. Before another camera/room family is worth
building, independently tracked, well-spread *same floor features* through the
transition are needed to constrain floor parallax without assuming their
shape is rectangular. The existing source can provide those observations;
new per-frame camera controls are not a substitute.

No actor repair is implemented under this failed projection. It would again
compensate camera error with hidden limb depth. The retained fixed-length
58-bone adapter remains available, but its existing failed build gate is not
bypassed. The new WINDOW R2 and reverse candidate sources are unaffected.

## Preserved files

- `fit_transport.py`: the single reproducible two-control experiment.
- `transport_trial_receipt.json`: input hashes, parameters, every residual and
  explicit failed gates.
- `ray_consistency.py` and `ray_consistency_receipt.json`: the read-only
  conditional static-point diagnostic and uncertainty limits.
- `source_observation_audit.json`: exact private source PNG identities and
  visual observations. Reference pixels are never runtime inputs.

The timing-only study's truthful README is separately saved in
`research/chamber_downward_timing_r1/README.md`. Its original script and both
receipts remain unchanged. There is no render-controller proposal for this
rejected family.
