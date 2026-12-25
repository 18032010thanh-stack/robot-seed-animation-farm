#!/bin/zsh
# fight-kit: render the whole fight with several Blender copies side by side, then post and make the video.
#   scripts/render.sh PLAN.json WORK_DIR [width] [extra options for port.py, e.g. --grey]
# Needs: blender on the PATH (or BLENDER=/path/to/Blender), python3 with numpy + pillow, ffmpeg.
H="${0:A:h}"; PLAN="$1"; W="$2"; WIDTH="${3:-1920}"; shift 3 2>/dev/null; B="${BLENDER:-blender}"; PY="${PYTHON:-python3}"; FF="${FFMPEG:-ffmpeg}"; N="${JOBS:-4}"
mkdir -p "$W/raw" "$W/final"
for i in $(seq 0 $((N - 1))); do "$B" --background --python "$H/${SCENE:-port.py}" -- "$PLAN" "$W/raw" --width "$WIDTH" --part $i/$N "$@" > "$W/blender$i.log" 2>&1 & done; wait
grep -h -E "Error|Traceback" "$W"/blender*.log | sort | uniq -c | head
for i in $(seq 0 $((N + 1))); do "$PY" "$H/post.py" "$PLAN" "$W/raw" "$W/final" --part $i/$((N + 2)) & done; wait
"$FF" -v error -y -framerate 30 -i "$W/final/%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart "$W/fight.mp4" && echo "done: $W/fight.mp4"
