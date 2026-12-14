# RISE R13 — isolated static world-floor marks

This is one bounded continuation of the approved Gravity V1 work. It keeps
the frozen R11 actor art, camera, rig, hem, floor lighting, basin, contact
field, fracture paths and room wear. The separately queued R12 neck repair
is **not** merged here. R11's unapproved neck/contact appearance therefore
remains visible in this floor diagnostic.

## Actual evidence and selected cause

The source/R10E/R11 F8098 floor comparison shows a retained mismatch rather
than a new R11 room regression. Exact source F8058/F8098/F8117 and actual
R11 F8058/F8098 were inspected. Current R11 F8117 imagery was unavailable;
the source endpoint is not relabelled as a current native comparison.

Sparse line measurements are in `evidence.json`. At source F8098 the long
foreground arc lies about 6.5 design pixels below the native curve at x260,
3.5 pixels below at x400, then about 5.5 pixels above it at x930. Native
contrast remains approximately uniform across the curve; the source is
strongest in the middle and fades substantially at its right tail:

| Design-space station | Source local luma response | R11 response |
|---|---:|---:|
| x320 | 18.59 | 13.45 |
| x400 | 20.31 | 12.71 |
| x650 | 11.04 | 14.93 |
| x750 | 4.25 | 13.62 |
| x930 | 1.80 | 8.68 |

The diagonal's reliable middle samples have roughly 6.5–8.5 design-pixel
half-response widths versus about 3.5–4.5 in R11. Its back end is too
persistent. The ellipse crossing and low-contrast back region cannot
reliably constrain a new centerline, so the diagonal's original path stays
fixed. These measurements are approximate appearance diagnostics, not
quality scores or runtime images.

Prior `floor_light_r10e` work rejected a global gain change after finding
about 2/255 median clean-patch RGB error. This candidate does not repeat
that fit. It does not claim that mark correction solves the entire warm
pool, mottling, room-wear or whole-frame likeness issue.

## One native correction

`floor_marks.py` imports the retained room under a private module name. A
strict Canvas adapter rewrites exactly five front-arc strokes and widens
exactly five diagonal strokes. Every other draw call uses the original
Canvas defaults, material commands, RNG sequence and painter order.

The front arc uses six broad static stations. A bounded floor-space
pigment response strengthens its middle and fades the right tail. The
diagonal uses twice the original width and a fixed longitudinal response
that fades its back end. The retained opaque pigment composition remains
on actual native mesh strips. The shader and mesh use the same width
change. All marks transfer through the existing projective UV mapping
onto the inferred world floor; they are not screen overlays.

The two controls are shared by the shot. There are no per-frame gains,
source masks, image textures, image-generation outputs, new lights or
animated floor motion. The outer ellipse, inner pressure mark, long
diagonal, faint divisions, cracks, basin and all other room surfaces stay
inherited.

## Structural validation

One F8098 native build/save was run locally with the actual-render guard
intact. Scene construction took 46.99 seconds; the saved scene retains 58
bones and zero external image inputs. No local render was invoked.
`verify_saved.py` reopens that candidate and the actual GitHub R11 F8098
scene to compare protected native geometry, UVs, homogeneous depths,
camera/rig states and floor/contact shaders. It records exact preservation
separately from small platform-dependent float or triangulation-order
differences in the rebuilt native actor. It never relabels those rebuilt
meshes as byte-identical.

The detailed saved-file result is `native_receipt.json`. Runtime identity
is frozen by `source_closure.json`; verification, evidence, proposal and
documentation are outside the runtime closure. All quality gates remain
open. No final approved frames are added by this build proof.

## GitHub canaries

Source SHA256:
`bfd0952a26794ee26e066533ba7b7d099cf10dd94d510c2e4f41d0ca05ae18b2`

Run the three independent keys F8058, F8098 and F8117:

```text
blender -b -t 3 --python-exit-code 1 --python research/rise_floor_r13/entry.py -- --shot rise --art-profile hybrid_rise --start FRAME --end FRAME --out OUTPUT --save-scene
```

`controller_proposal.json` is a merge proposal for the root manifest. Its
paths are relative to the `gravity/` root, not this nested folder. The
105-second startup-plus-frame budget is a planning estimate, not a measured
R13 GitHub render time. Actual outputs use the strict existing directory
`outputs/volume-bfd0952a26794ee2/`, with F receipts and native `.blend` only.

Review mark crossings, opaque-strip boundaries, width, edge softness,
right-tail fading and actor/contact preservation in the actual images.
F8117 retains a source-floor/camera residual of roughly 6–8 design pixels
after removing the retained camera model. The static correction cannot
close that residual, and it must remain visible in the comparison rather
than being hidden by animated paint.

G1, G2 and G3 remain false. This is a floor canary, not an approved whole
scene, motion pass or final-video checkpoint.
