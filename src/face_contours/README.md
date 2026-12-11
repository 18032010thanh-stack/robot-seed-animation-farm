# Source-derived native facial geometry

This asset improves fidelity to the permitted reference at source frame72.
It is explicitly derived by vector tracing, not manually drawn original
character art and not a recovered freely rotatable3D face.

The source hash is
`5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04`.
`face_72.json` contains a32-colour palette expressed as native material values,
25046 contour vertices, triangulation indices, part labels, source-frame
provenance and the manually selected head/mouth boundaries. Its3625 connected
colour regions are batched into material/part meshes for rendering. There is
no embedded PNG, JPEG, movie, pixel grid or texture payload.

`build_face.py` builds native meshes from those arrays. The face and mouth are
separate children of the existing native head control. The rest of the shot's
camera, arms, hands, plate, background and flare are separately authored.
Every frame can be rendered after reopening the saved scene; the source MP4
and extraction code are not needed by the render worker.

The offline extraction script is
`analysis/face_contours/extract_face.py`. It used OpenCV5.1.0, NumPy2.3.5 and
mapbox-earcut2.0.0. It reads only the permitted raw reference. Render-time
dependencies remain Blender's standard Python/bpy plus the text geometry asset.

## Review findings

The first extraction connected raster pixel centres, which dropped narrow ink
and left visible cracks. Explicit triangulation fixed polygon holes; an8x
boundary grid,0.18-source-pixel simplification tolerance and0.0625-pixel overlap
preserved narrow colour/ink regions. These corrective iterations were inspected
at the same source frame. The final asset is still camera-specific and palette
limited; it does not reconstruct unobserved facial surfaces.

The masked source72 mean absolute RGB error was31.227/255 for the R03 manual
face and6.610/255 for the vector candidate. The mask contains42368pixels at
960x540, excludes the lower foreground shoulder region and erodes the boundary
by two pixels. The metric is a bounded still-image diagnostic only. Neither
motion nor the full film is approved by this result.

`lifter_closeup.py` uses the vector asset by default from this revision. The
`--manual-face` option preserves the earlier manual-art path for comparison.
