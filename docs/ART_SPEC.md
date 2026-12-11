# Independent art and animation specification

Source: user-confirmed 26754-frame video, SHA256 5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04. This document is newly authored from direct source inspection. Full shot descriptions are being conformed in the independent editorial analysis.

## Visual method
The source uses detailed cel-animation drawings, expressive silhouettes, shaped lavender shadows and painted environments. Recreate in Blender with editable curve/mesh artwork and spatial elements appropriate to the shot. Camera-specific orthographic illustrations are explicitly identified as2.5D, not freely rotatable character models. No source video, source image planes or source-pixel replacement is rendered.

### R05 facial-asset method revision

The athlete closeup now uses source-derived colour-region vector geometry for
its face. The permitted source72 was segmented into32 colours; its visible
regions were traced and triangulated into editable Blender meshes, with the
mouth separated for native animation. This is an explicit rotoscoping step,
not a claim that facial topology was manually invented or recovered in3D.
The render asset contains vertex coordinates, triangle indices and materials;
the native scene contains no facial raster texture. Body, hands, props and
other shot elements remain separately authored.

The first extraction lost thin ink and created gaps at colour boundaries.
The accepted still candidate instead traces subpixel boundaries and triangulates
holes explicitly. Source72 face-region mean absolute RGB error at960x540 fell
from31.227 for the R03 manual face to6.610 for the native vector face on a
42368-pixel eroded face mask. This diagnostic is not a likeness percentage,
motion approval, or full-film acceptance. The source/old/new face comparison
and mask definition are recorded in `analysis/face_contours`.

## Opening plate, source frames0–61
Hard cut to athlete at62. The large front disk occupies the right half, tilts diagonally, and is followed by several individually outlined rear plates. The off-centre projected socket and diagonal steel shaft require distinct geometry. Steel is desaturated violet, with dark ring recesses, irregular pale wear, rust patches and thin yellow rim highlights. The stadium/track behind is directionally blurred; thin air/water trails pass behind most of the plate silhouette. Camera movement includes push-in and lateral drift, to be matched from intermediate frames before motion approval. Initial controls are provisional.

## Cuff closeup
Independently authored by direct inspection around source315–390. Frame330 is the first keyed art target. Preserve the diagonal forearm, shaped lavender shadow, naturally curved steel body, bevelled1000 numeral shapes, irregular surface patina, latch hinges and exact finger/thumb overlaps. Opening the latch needs separate mechanical pivots and additional finger poses; a static pose is never marked as a completed unlatch animation.

## Wet academy walk
Independently measured source957,975,993. Frame975 target: hero at approximately x866, school on right, rail wagons/coach on left, large foreground pools and source-specific footprints. Match hero head outline, curl, half-lidded eyes, blush, mouth, yellow tank, muscular arm contours, dark trousers and ankle cuffs. Coach requires distinct jacket, narrow white shirt opening and hand/cup contacts. Wheel/rail visibility, flags, reflections and perspective need careful review.

## Native animation and timing
Source frameN corresponds to Blender frameN+1. Use explicit contact and release keys, pose holds, flash frames and real cut boundaries. Every saved scene must reopen in a fresh process without importing author code. Frame coverage, code hashes and saved scene identity are recorded. Initial image gates do not prove motion quality.

## Lighting and material sets
Use separate cloudy/wet academy, clear stadium, warm cottage sunset, night/fire and ruined-cottage lighting designs. Match the shape and hue of shadows rather than relying on default smooth shading. Paint/geometry detail must cover brick, rails, grass, water, wood, bamboo, cloth, steel and individual hands. Effects are authored to the source timings and visible shapes; implementation may combine curves, particles and compositor operations.

## Audio
The supplied source has an AAC stereo44100Hz track. The reference soundtrack can remain the synchronized audio master for this reconstruction; no speaker cloning is required. Exact dialogue/music/impact cue logging and whole-film listening remain outstanding. Original audio is not committed to the public source repository.

## QA and acceptance
Round1 compares same-frame full-resolution visual contours, camera, face/hands, materials, set details and lighting. Round2 reviews continuous motion/contact/occlusion and native playback at normal and slow speed. Round3 verifies and watches the complete assembled film with audio, all26754frames at1920x1080/30fps including the measured189-frame black tail beginning26565. No round is marked complete without actual evidence at its required scope.

## Known limits at first gate
Only a few independently authored image/short-motion candidates exist. Most shots are not authored. The procedural backgrounds, surface details, poses and motions still require visual comparison and repair. No final film or full-film QA pass exists.

## Runtime compatibility
GitHub uses guide-pinned Blender5.0.1; local authoring uses4.3.2. The compositor and action-channel accessors are version-aware, following official Blender5.0 migration notes: https://developer.blender.org/docs/release_notes/5.0/python_api/ . Actual GitHub rendering will verify compatibility.

### R06 graphic-impact method revision

The source192–194 flat graphic flash is now explicitly reconstructed with
source-derived native vector contours and keyed colour pairs. The permitted
raw input is traced into mesh geometry, without an image/video surface.
See `src/impact_vector/README.md` and the measured full-frame diagnostics in
`analysis/impact_contours`. This replaces the looser manual R04 graphic only
after native GitHub sequence validation. It does not change the status of
unbuilt shots or imply a reusable3D character rig.
