#!/bin/bash
set -euo pipefail
export PRODUCTION=1
mkdir -p bg new
batch=$1
plates="wide kitchen yard"
if [ "$batch" = 5 ];then plates="wide kitchen";fi
if [ "$batch" = 3 ];then plates="wide";fi
if [ "$batch" = 4 ];then plates="kitchen yard";fi
for py in $plates;do blender -b -t 4 --python-exit-code 1 -P "$py.py" > build.log || { tail -40 build.log;exit 1; };done
for pair in "wide w" "yard y" "kitchen k";do set -- $pair; if [ ! -f bg/$1.png ];then continue;fi;convert bg/$1.png -blur 0x2.4 -depth 8 bg/$2.png;done
blender -b -t 4 --python-exit-code 1 -P form.py
g++ -std=gnu++17 -O3 -ffast-math stage.cpp -o film -l:libcairo.so.2
render(){
 echo "Frames $1 - $2"
 PIPE=1 SIZE=1920 ./film 1920 $(seq "$1" "$(($2-1))") | ffmpeg -nostdin -v error -y -f rawvideo -s:v 1920x1080 -pixel_format bgra -framerate 25 -i - -an -c:v libx264 -threads 2 -crf 16 -pix_fmt yuv420p -preset veryfast -bf 0 -g 50 "new/$1.mp4"
}
python3 segments.py "$batch" > plan
cat plan|xargs -n 2 -P 2 bash -c 'set -eo pipefail; '"$(declare -f render)"'; render "$@"' _
