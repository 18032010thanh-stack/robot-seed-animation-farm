#!/bin/bash
set -euo pipefail
if [ ! -f old.mp4 ];then
curl -fsSL --retry 4 https://github.com/18032010thanh-stack/robot-seed-animation-farm/releases/download/demo-dong-tac-r07/DEMO_24_DONG_TAC_R07_05m12.mp4 -o old.mp4
fi
echo '846fe5cffa705de36d01c4db4c5bf7b2adaf68c2ae76377f49e959f85d9d4c95  old.mp4'|sha256sum -c
python3 timing.py
mkdir -p old
ffmpeg -y -v error -i old.mp4 -map 0:v:0 -c copy -f segment -segment_frames $(python3 -c 'from segments import runs;print(",".join(str(a) for x,a,b in runs() if a))') -reset_timestamps 1 old/%02d.mp4
python3 - <<'PY' > list.txt
from timing import schedule
for i,n,x,a,b,c,d in schedule():print("file", (f"old/{i:02}.mp4" if x else f"new/{a}.mp4"))
PY
out=DEMO_R09_05m12.mp4
ffmpeg -y -v error -f concat -safe 0 -i list.txt -i old.mp4 -f ffmetadata -i edit.txt -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c copy -movflags +faststart "$out"
python3 verify.py "$out"
sha256sum "$out"
