# Rise head form-shading candidate R09

This is a 14-parameter world-normal two-zone pigment model, inferred from source head interiors at F8058/F8087, with F8117 held out. It is a candidate shader, not reconstructed original authoring software or a certified visual match.

The script uses the actual R08 native camera/head transforms (run49077122034, commit64cce3766db59ed449be9423c85b5b9b1305386f). Those editable scenes are preserved in draft release480155124. Reference pixels remain private and are never a material input or render result. Replaying the fit requires the user's exact source frames and the verified R08 native render images.

The old continuous skin material produced a broad smooth gradient where the source has a stronger, more uniform shadow region. The candidate changes only the head base form color. Body skin, cup lighting, facial geometry, head pose, existing directional rim and ink remain unchanged. All input colors are scene-linear exactly once.

The interior-only display-RGB mean error falls from about11–12 to6.1–6.3 in this narrow numerical experiment, including the held-out frame. This is not a full-frame quality score. The fit reaches its threshold, transition-width and bright-color bounds; no claim of uniquely recovered lighting is made. Blender's actual smooth normals, rim interaction and native image must still be reviewed at all three states before retaining it.

`native_build_receipt.json` verifies Blender4.3.2 material installation, no external image inputs, unchanged head transform/geometry, and unchanged material assignments on1591other meshes. No local Blender image was rendered.
