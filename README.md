# fight-kit

A free skill for Claude Code (it should also work with Codex): a calm fighter in a white tank top walks through a container port at night in the rain. Robots, soldiers, bullets in slow motion, a container door as a shield, an exploding truck, a giant robot falling from the sky, and in the end his aura crushes the ground. Built and rendered in Blender, one camera move, no cuts, real recorded motions.

**Install:** give Claude the link to this folder and say "install this skill for me". Or copy the folder to `~/.claude/skills/fight-kit` (Claude Code) or `~/.codex/skills/fight-kit` (Codex).

**Use:** say what you want to see, for example: *same scene, but snow instead of rain*, or *a forest instead of the port*, or *give the fighter a red tank top and black gloves*. Claude shows you pictures first, then renders the whole clip. Everything else is in `SKILL.md`.

You need Blender (free), Python 3 with numpy and Pillow, and ffmpeg. Claude sets up what is missing inside the project folder (see SKILL.md).

**License:** the code is MIT, use it in your own videos. The motions in `motions/` come from the Mesh2Motion set (CC0), partly from the CMU motion capture database (mocap.cs.cmu.edu), see `motions/CREDITS.md`.
