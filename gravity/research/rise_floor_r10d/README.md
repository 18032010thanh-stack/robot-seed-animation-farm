# R10D shared contact-field candidate

This is a bounded execution experiment under the approved V1 A+B+C+D specification. Production R10C remains unchanged while its full60-frame motion diagnostic runs.

Actual R10C PNGs show that reducing the added geometry AO closed only a small part of the under-foot darkening. The older native floor-pigment ellipse remains displaced forward relative to the source contact footprint. Its parameters were originally authored against F8098 in the earlier staging. A single shared ellipse is fitted from exact F8058/F8087 floor samples and checked on held-out F8117. The candidate shifts the footprint left and back, broadens it slightly and makes it shallower in image height. Its central linear multiplier stays close to the retained original; this is a footprint correction rather than global brightening.

The UV probe opens an actual GitHub `.blend`, intersects its opaque floor mesh, and reproduces the shader's projective `BasinFloorDesignUV / ChamberDesignDepth` coordinate. The fitting script uses original/native PNGs only as private numeric measurements. No reference image, mask, video frame or generated imagery is a shader input or a candidate output.

`candidate.py` changes only the existing native scalar pigment node group. The fitted parameters and limitations are in `contact_field_candidate.json`. The original procedural floor illumination, local geometry AO, actor, camera, rig, architecture and all source material remain intact. The proposed numbers have **not** been rendered or visually approved. The approximation excludes actor/raised-bank/crack-spine samples, and can differ from a real Cycles result because of compositing and antialiasing. Exact GitHub images are required before use beyond this experiment.

This does not close the remaining floor-line, wear-pattern, architectural-lighting, or whole-scene likeness findings. It must be reviewed together with continuous motion and the grouped cloth correction, without treating numeric improvement as a quality gate.
