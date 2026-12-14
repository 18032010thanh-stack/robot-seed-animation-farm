# Gravity V1 INSERT R08 — cloth forms

Candidate only. Continues the frozen R07 native insert and preserves its early wrist repair.
Actual GitHub frame8137 revealed a missing100G mark, a pointed left pigment patch and a detached horizontal crease where the source has a diagonal fold. Five exact source keys were inspected before authoring this correction.

The implementation changes exactly two cloth producers and adds four native glyph meshes. All196 other projected mesh geometries from the actual R07 F8137 scene remain equal; the camera remains equal. The painter depth of following objects advances four layer increments to retain the proper chest/hand occlusion over the new mark.

Five independently built native states passed, with no external image inputs and zero local render calls. F8137 saved and reopened with identical geometry. This is a procedural26-frame route; its saved scene is one frame, not an animated26-frame scene.

First GitHub risks: F8137 for the correction, F8126 for the retained early wrist and chart transition. All visual/motion/final gates remain false. Floor marks and basin, hand detail, chalk placement and other inherited differences remain open. The new cloth charts are manual approximations and require actual comparison.

Run from gravity: `blender -b -t 3 --python-exit-code 1 --python research/insert_r08_cloth/entry.py -- --start 8137 --end 8137 --out OUTPUT --save-scene`. Only GitHub may render images.
