# After Hours • Blender 4.3 / ink compositing

The current production branch is isolated from other projects. All scene construction, Cycles output, frame animation, audio synthesis, compositing and encoding are run on GitHub-hosted Linux runners. Do not run rendering locally.

- DESIGN.md records the timing study, stylistic measurements and test plan.
- stage.py and props.py build editable sets using Blender Python. Units are metres.
- ink.py is the 2D rig. The frame function draws each pose from paths, independently of previously rendered images.
- edit.py controls typography, camera crops and RGB pipes to FFmpeg.
- study.py plays f11–34, 53–67 and 366–412 in order at 24 fps. Stage renders are independent of the reference.
- For offline inspection only, use `python compare.py original.mp4 motion-study.mp4 compare.html` and `python metric.py original.mp4 motion-study.mp4 paired.csv`. These read the original, which is not in this repository. Do not publish the local comparison HTML.
- inspect_cut.py accepts a master and requires ffmpeg and ffprobe on PATH.
- CREDITS.md includes third-party materials and character rights notes.
