# OPEN_001 native candidate — source frames 0–59

This is a new, self-contained native Blender illustration scene for the first
two seconds of Gravity. It does not import the rejected OFFICE work or use
source images, rasterized frames, AI images, or texture sheets in production.

## Representation

`native.py` builds native filled contour meshes and ink ribbons in a 960×540
design plane, rendered at 1920×1080. Pigment is a Blender procedural shader.
Architecture is generated from a deterministic city block layout with native
projected facades, windows, parapets and service blocks. The character is authored
as rear, orbit, profile, dive and final approach view drawings. Curves share
anatomical names across the view transitions. Broad shade fields, cape, hair,
finger marks, trim and halo are separate authored parts in the same two meshes.

This method follows the current authorization for flexible native Blender
representation. It is intentionally a view-specific illustration asset rather
than a general purpose volumetric character rig. Full volume and face fidelity
outside the authored opening camera are not established.

The entry point reconstructs an arbitrary global source frame deterministically.
Saved `.blend` files are **single-frame native snapshots**, accurately labeled;
they are not falsely described as an animation bake. Continuous output is rendered
from the parameterized scene source at 30 fps. Only three scene objects exist:
camera, environment mesh and character mesh. Intermediate geometry is discarded
between frames to avoid memory growth.

## Run

```bash
blender --background --factory-startup --python gravity/production/opening_r01/entry.py -- \
  --frames 0:59 --out /absolute/output --width 1920 --height 1080 --samples 16 --threads 3
```

Comma-separated frames and inclusive `a:b` or `a-b` ranges are accepted.
Outputs are `F000000.png` etc., plus `native_execution_receipt.json` and a native
snapshot for the first requested frame. Add `--save-blend` to save every snapshot.
The backend receipt reads the actual execution environment and records GitHub
repository/run/commit identifiers only when running on an actual Actions runner.

## Actual verification before first sequence freeze

- Source frames 0, 13, 16, 17, 20, 23, 33, 43, 44, 47, 53 and 59 were viewed.
- Native canary images were rendered and viewed for 0, 13, 16, 23, 33, 43, 53 and 59.
- 1920×1080 / Cycles16 canaries 0, 43 and 59 were rendered in Cloud and viewed.
- The initial environment camera intersection and roof depth clipping were fixed.
- Two affine fitting trials deformed the F43 torso/hand. That representation was
  replaced with directly authored F43 contours and view-family interpolation.
  The replacement F43 and neighboring F33 were rendered and viewed at 960×540.
- All native builds contain no image file inputs or image texture material nodes.

**G1 HOLD, G2 HOLD, G3 NOT RUN.** Render success is not visual acceptance.
The city layout and painterly atmosphere still differ from the source. Anatomical
view transitions, tucked head profile, finger details and the F50–55 rooftop
entry require continuous comparison. The source-accurate contour revision is
queued as a full resolution candidate sequence, not final film content.

Private reference and comparison artifacts remain outside the source repository.
