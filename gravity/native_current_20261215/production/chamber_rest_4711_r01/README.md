# Native chamber rest F4711–4885 — HOLD

This 175-frame candidate covers a resting face and blink, a person raising an index finger to their lips through the observation window, the guard flashlight view, the illuminated child face and hand, and an overhead pullback from the supine child to the chamber. The six shot cuts retain the observed global frame boundaries.

All visual inputs are authored native Blender mesh/curve geometry, procedural material nodes and animation. Private reference pixels are not loaded into the production scene. The overhead view is a manually authored projected construction; it is not a claim to recover the source physical camera. `hand_r02.py` is the current scoped hand. The earlier `hand.py` prototype is excluded from the frozen closure.

The complete 175-frame 640×360 preview was checked on nine chronological contact sheets, with seven HD key views spanning all six units. The guard uses the final R06 sill/arm correction. The QA record describes remaining face/anatomy, shading, room perspective and timing limitations. All visual gates remain HOLD.

## Render contract

`entry.py --frames 4711:4885 --out ABS --width 1920 --height 1080 --samples 16 --save-native --no-denoise`

Comma-separated global frame lists are also supported. Output names are `F%06d.png`; execution receipts include backend, frame hashes, source hashes, size, samples and denoise state. Native compressed `.blend` snapshots are written per rendered shot. GitHub execution is allowed only with the exact sixteen Python files in `SOURCE_FREEZE.json`. The working source is immutable after that freeze.

Full 175-frame HD output and final synchronized acceptance remain pending. Render completion is not visual acceptance.
