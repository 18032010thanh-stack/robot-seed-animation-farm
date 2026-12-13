# Isolated R10D garment candidate

This directory continues the approved Gravity V1 execution. It is not a new
specification and does not activate a production change. The R10C runtime
remains frozen for its exact F8058–F8117 motion review and preservation.

## Evidence and scope

The actual R10C images from run `49091473083`, commit
`119779dc191a26c7f50d97a8a643278868291943`, closed the old shoulder–neck gap and
removed the duplicate face. The exact-source comparison still showed a small
black hook behind the near cuff, independent closed borders around the hanging
cloth and neck, and a plain diagonal shirt front where the source has a visible
underside return and force marks. The observations and private comparison crop
locations are recorded in `../rise_art_r10c/followup_readonly_evidence.json`.
Reference pixels are not copied into this directory or into any shader.

`baseline_character_native.py` is the unchanged V1 R10C art module.
`character_native.py` is its isolated candidate copy. `baseline_receipt.json`
records the exact input hashes and the retained native dependencies.

The candidate makes one grouped garment correction:

- The sleeve, hanging cloth and neck use the actual posed cuff endpoint as
  their common junction. The hanging cloth keeps an opaque fill but only its
  visible open boundary is inked. Its old hidden closing cap is removed.
- The neck and hanging cloth depart smoothly from that junction. The later
  sleeve fill owns the covering edge; no disconnected rim or camera patch is
  introduced.
- The underside hem return shares an exact subcurve of the existing shirt
  boundary. Only its lower visible edge receives a new stroke. The primary
  shirt remains the owner of the common hem.
- The broad force crease and three short marks derive from the same posed
  sleeve and hem anchors as that return. They remain clipped to the actual
  shirt surface and inherit the existing load motion. There are no new
  per-frame pose, translation or phase keys.

The head module, expressions, crescent, camera, root, rig target functions,
near/far foot and lower-leg artwork are preserved. The current neck-to-head
bridge endpoints are preserved. The candidate does not resolve every remaining
garment, environment or lighting discrepancy.

## Native geometric verification

Run the checker in Blender without rendering:

```bash
blender --background --factory-startup --disable-autoexec \
  --python gravity/research/rise_art_r10d/check_candidate.py -- \
  --frames 8058:8117
```

The checker intentionally puts this directory first on Python's import path.
It confirms that the candidate copy was imported, then uses the unchanged
native Canvas, 58-bone actor and 3D illustration support. Each of the 60 states
is built independently. It checks finite evaluated geometry, correct armature
binding, area preservation, sampled reprojection, preserved input controls and
root/head/bone matrices, exact shared hem attachment, open contour ownership,
and absence of external image inputs. The protected lower drawing block and
camera/load functions are also compared directly with the baseline.

`native_geometry_receipt.json` is written only when the requested check finishes
successfully. It contains all frame records, guide geometry, source hashes and
the assertion that production dependencies are unchanged. It is **not** a
visual, motion, G1 or G2 PASS. No image is rendered and no scene is published by
this checker.

## Integration boundary

Keep this candidate isolated until the actual R10C 60-frame motion is reviewed
and its native source checkpoint is preserved. If integration is selected,
compare actual GitHub renders with the same original frames, inspect the
shoulder junction and under-hem return, then review the affected consecutive
motion range. Keep the original R10C evidence and all unresolved P1 findings.
Do not mark the scene or a resource family approved from this geometry receipt.
