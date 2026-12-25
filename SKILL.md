---
name: fight-kit
description: Make a cartoon action scene in Blender. A calm fighter in a white tank top walks through a container port at night in the rain - a crane hook, two robots, gunmen, bullets in slow motion, a container door as a shield, an exploding truck, a second wave, a giant robot falling from the sky, and his aura crushes the ground into a crater. One camera move, no cuts, recorded human motions. Use when the user asks for an action scene, a fight, bullet time, robots, soldiers, or wants to change the place, the weather, the fighter, the enemies or the moves.
---

# fight-kit

A cartoon action scene, built from code in Blender: the port, the fighter, the soldiers, the robots, the truck, the bullets, the camera. Everyone moves with real recorded human motions (40 clips in `motions/`). You describe what you want, Claude changes the plan, renders a few pictures to check, then the whole clip.

The scene that comes with it (29 seconds): `scripts/port_plan.py` writes `examples/port_night.json`, `scripts/port.py` renders it.
For the same fight on a moonlit forest track, use `examples/forest_night.json` with the same renderer. The hook becomes a swinging log and the shield comes off a hunter's shed.

## What you need
- **Blender** (free, blender.org). Tested with Blender 5.2, older versions may need small changes.
- **Python 3 with numpy and Pillow** for the effects. If they are missing, make a small environment inside the project and use it as `PYTHON`: `python3 -m venv .venv && .venv/bin/pip install numpy pillow imageio-ffmpeg && export PYTHON="$PWD/.venv/bin/python"`. No `python3` at all? Blender brings its own: use the `python3.x` in Blender's `python/bin` folder to make the environment (on macOS under `/Applications/Blender.app/Contents/Resources/<version>/python/bin/`).
- **ffmpeg** to make the video. If `ffmpeg` is not on the PATH (no Homebrew), take the one that came with imageio-ffmpeg above and use it as `FFMPEG`: `.venv/bin/python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`. Do not search the user's other folders for one.

If Blender is not on the PATH, set it, for example on macOS: `export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender`. All commands below run from inside the `fight-kit/` folder and use `"${BLENDER:-blender}"`, so they work either way. `PLAN.json` is your plan (start with `examples/port_night.json`), `WORK` is any empty folder.

## How Claude works with this kit
Always in this order. Never render the full clip before the user has seen pictures.

1. **Understand the scene.** What happens, where, what weather, who fights, how it ends, how long (15 to 30 seconds is good). If something is missing, pick something good and say what you picked.
2. **Change the plan.** Edit `scripts/port_plan.py` (story, timing, camera) and run it: `"${PYTHON:-python3}" scripts/port_plan.py examples/my_scene.json`. Add `--place forest` for the forest version. Small changes (place, colors, weather) can go straight into the JSON.
3. **Pictures first.** Render 6 to 8 moments and show them on one numbered sheet:
   `"${BLENDER:-blender}" --background --python scripts/port.py -- PLAN.json WORK/stills --width 960 --stills 1.45,3.2,6.13,7.6,12.4,14.7,19.0,20.5`
   then `"${PYTHON:-python3}" scripts/post.py PLAN.json WORK/stills WORK/stills_done` and `"${PYTHON:-python3}" scripts/sheet.py WORK/stills_done WORK/sheet.jpg`. Times are scene seconds, the same times as in the plan. Avoid the exact moment of a big hit (strength 4, for example 9.88 and 18.1 in the example): there the picture is a black-and-white impact frame on purpose. Use a new `WORK` folder for every round of pictures, because `post.py` skips pictures that already exist. Ask the user what bothers them, change it, show again.
4. **Check the motion small.** `BLENDER="${BLENDER:-blender}" zsh scripts/render.sh PLAN.json WORK/small 960` (or add `--grey` as a fourth word for a grey clay version: about five times faster, light figures with outlines in a grey world, good for checking camera, moves and timing). Look at it frame by frame: a contact sheet with 3 pictures per second works well.
5. **Final render.** `BLENDER="${BLENDER:-blender}" zsh scripts/render.sh PLAN.json WORK/final 1920`. The video is `WORK/final/fight.mp4`. Settings: `JOBS=4` Blender copies side by side (default), `PYTHON=` and `FFMPEG=` if they are not on the PATH. Full HD takes about an hour on a fast laptop, half size about 20 minutes.

`render.sh` needs zsh (macOS has it). Without zsh, do its three steps yourself: start a few `"${BLENDER:-blender}" --background --python scripts/port.py -- PLAN.json WORK/raw --width 960 --part i/N` side by side (i from 0 to N-1), then `"${PYTHON:-python3}" scripts/post.py PLAN.json WORK/raw WORK/final`, then `"${FFMPEG:-ffmpeg}" -framerate 30 -i WORK/final/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 WORK/fight.mp4`. On Windows the environment's Python is `.venv\Scripts\python.exe`.

`post.py` skips frames that are already finished. If you render only some frames again (`--frames a:b`), delete those frames from `final/` first.

## The plan file
- `world`: `style` (`cartoon`), `place` (`port` by default, or `forest`), `seed`, `wet` (puddles: 0 = dry ground, 0.9 = the example, 1 = a little more), `rain` (0 or 1), `snow` (0 or 1, slow drifting flakes that settle for a moment; set `rain` to 0), `snow_cover` (0 or 1, port only: the snow lies), `moon`, `haze` (color of the night air). `examples/port_snow.json` is the same scene in snow.
- `aisle`: the lane between the container stacks: `x0`, `x1`, `y` (half width), `door_x` (the container whose door gets ripped off), `gaps` (side alleys).
- `fighters`: one entry per person. The hero has colors (`skin`, `top`, `pants`: light, shadow, rim), `hair` (three colors in the same order: short spiky hair; leave it out and he is bald), `top_style` (`tank`), `sleeves` (`long`), `pants_style` (`loose`), `eyes` (`anime`, with `iris` for the eye color), `shading` (`cel` = cartoon bands with comic hatching). `examples/my_fighter.json` is the same scene with another hero: black hair, a red long-sleeved shirt, blue jeans. Enemies have `kind` (`soldier` or `robot`), `variant`, `gun`, `scale` (the boss is 2.2), `aim_until` (when a soldier stops aiming).
- `keys`: for each person a list of moments: time `t`, a `clip` from `motions/`, position `x`, `y`, facing `yaw` (0 looks along +x), `loop` (repeat the clip), `travel` (the clip moves him forward), `speed` (`match` = feet never slide, or a number), `from` (start the clip later), `ground` (height of the floor, for jumps from the sky), `ease` (`hold`).
- `shots`: every bullet: who fires, when, where it goes (`to`), optional `from` and `near` (for the bullet that crawls past his face).
- `hits`: every contact: time, point `at`, `strength` 1 to 4, `kind` (`punch`, `floor`, `spark`, `fire`, `aura`). Strength 3 and up gives two black-and-white frames.
- `props`: the crane `hook` (swing), the container `door` (rip, throw, target), the `truck`, the `explosion`, the `aura` (crater radius, depth, when it glows, sinks and sends the shock wave).
- `camera`: keys with `pos`, `look`, `lens`. `follow: 1` means the numbers are relative to the hero. One camera, no cuts. Keep it moving.
- `shake`: camera shakes after big hits (`t`, `amp`).
- `time`: film seconds to scene seconds. In `port_plan.py` this is the `SEG` list: (scene from, scene to, speed). Slow motion before a big moment, a short hit stop (speed 0.3) on every hit, almost 0 for bullet time.

## Rules that make it look good
- **Contacts must really touch.** The punch lands 0.333 s after `punch-cross` starts, the kick 0.458 s after `kick-roundhouse`. Put the enemy exactly where the fist or foot arrives, and put the hit at that time.
- **Feet never slide.** Use `speed: "match"` for walking and running.
- **Something new every second or two:** a hit, a dodge, a camera turn, a slow-motion moment.
- **Hit stops on every hit.** A tenth of a second at speed 0.3 makes a hit feel heavy. Without it, it looks like a push.
- **Enemies must look different from the hero:** other shapes, helmets, visors, other colors.
- **Bullets are small and fast,** with a thin trail. Only in bullet time are they big and slow, and never closer than 25 cm to a face.
- **The camera is never inside anything** (containers, the truck, people). Check the pictures for walls filling the frame.
- **Faces stay free.** Effects are never drawn over a head.

## Change it
- **Weather:** `"rain": 1` for rain, `"snow": 1, "rain": 0` for snow, both 0 for a dry night. In the port, `"snow_cover": 1` lets the snow lie: a white ground with bluish drifts instead of puddles, the yellow lines only show through, and caps of snow sit on the container stacks and on the truck until it blows up (`snow_caps()` in `scripts/port.py`, the `Snow` part in `scripts/truck.py`). Rain and snow are drawn in `scripts/post.py` (`snowfall()` and the rain part of `finish()`), `scripts/port.py` passes the setting and the camera on. Wet puddles stay unless you lower `wet`.
- **Another place:** set `"place": "forest"` inside `world` and leave `"style": "cartoon"` in place. The forest uses the same `aisle`, `props.hook` and `props.door` keys. Remove `place` or set it to `"port"` to bring back the harbor. Use a fresh folder for each set of pictures. For a completely new place (a street, a rooftop, a beach), write a builder like `scripts/forest.py` and switch to it in `scripts/port.py` the same way the forest does; keep the people, the camera and the effects.
- **Your own fighter:** colors, `hair` and `sleeves` go straight into the plan, see `examples/my_fighter.json`. For more, the body is made of simple capsules in `Fighter.pose()` in `scripts/kit.py`: change sizes, add a hood or a jacket. The hair is the `HAIR` table right above the fighter, one row per lock.
- **Other enemies:** `scripts/enemies.py` (soldiers and robots), `scripts/truck.py` (truck and explosion), `scripts/bullets.py` (bullets, muzzle flashes, shells).
- **New moves:** convert another recorded motion with `scripts/clip2json.py` and put it in `motions/`. Check the license of every clip you add.
- **Do the last bit by hand:** `"${BLENDER:-blender}" --background --python scripts/port.py -- PLAN.json WORK/hand --stills 12.4 --save WORK/hand/scene.blend` renders nothing and saves that moment (scene seconds) as a Blender file. Open it in Blender: the view looks through the plan's camera, world and people are in one scene, sorted into the collections `People` (one per name in the plan), `World`, `Lights` and `Bullets`. Move a lamp or the camera yourself and press F12. That picture is the scene without rain, glow and impact effects (those come from `post.py`), and with one color setting for everything (Standard, High Contrast look, exposure -0.3), so the world is a little brighter than in the film. Everything hides what is behind it there; in the film only containers, doors, the truck, the hook and trees can cover a person.

## Files
- `scripts/port.py`: scene entry point for both places (world, people, props, camera).
- `scripts/forest.py`, `scripts/forest_mesh.py`, `scripts/shed.py`: forest, swinging log, batched scenery meshes, shed and wooden shield.
- `scripts/port_plan.py`: writes the plan (story, timing, camera, shots, hits).
- `scripts/kit.py`: shared parts: options, materials, the fighter, motion playback, camera path.
- `scripts/enemies.py`, `scripts/truck.py`, `scripts/bullets.py`: soldiers and robots, truck and explosion, bullets.
- `scripts/post.py`: rain, aura, impacts, sparks, fireball, black-and-white frames, film light.
- `scripts/render.sh`: renders in parallel, then post, then the video.
- `scripts/sheet.py`: puts the stills on one numbered sheet.
- `scripts/clip2json.py`: turns a recorded motion (GLB/FBX) into a clip for `motions/`.
- `scripts/poses.json`: a few hand-made poses the kit still uses.
- `motions/`: 40 recorded motions, see `motions/CREDITS.md`.
- `examples/port_night.json`: the finished plan of the scene (rain). `examples/port_snow.json`: the same in snow. `examples/my_fighter.json`: the same with another hero. `examples/forest_night.json`: the same fight in the forest.
