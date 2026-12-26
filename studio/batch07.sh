#!/bin/bash
set -euo pipefail
export PRODUCTION=1
mkdir -p bg cache
batch=$1
if [ "$batch" = 3 ];then
 src=mixed
 sed '/^#include/d;s/^void scene(/void closeAction(/' zoom.cpp > close.inc
 sed '/^#include/d;s/^void scene(/void wideAction(/' stage.cpp > wide.inc
 for py in wide kitchen yard;do blender -b -t 4 --python-exit-code 1 -P "$py.py" > build.log;done
 for pair in "wide w" "yard y" "kitchen k";do set -- $pair;convert bg/$1.png -blur 0x2.4 -depth 8 bg/$2.png;done
 convert bg/wide.png -resize 960x540 -blur 0x17 -depth 8 bg/b.png
 DIAL07=1 blender -b -t 3 --python-exit-code 1 -P motion.py -- range 975 1225
elif [ "$batch" = 1 ] || [ "$batch" = 2 ];then
 if [ "$batch" = 2 ];then export PATCH07=1;fi 
 src=zoom
 for py in wide yard;do blender -b -t 4 --python-exit-code 1 -P "$py.py" > build.log;done
 convert bg/wide.png -resize 960x540 -blur 0x17 -depth 8 bg/b.png
 convert bg/yard.png -resize 960x540 -blur 0x16 -depth 8 bg/soft.png
 blender -b -t 2 --python-exit-code 1 -P motion.py -- range 0 3899 &
 p=$!
 blender -b -t 2 --python-exit-code 1 -P motion.py -- range 3899 7800
 wait $p
else
 src=stage
 if [ "$batch" = 5 ];then
  blender -b -t 4 --python-exit-code 1 -P yard.py > build.log
  convert bg/yard.png -blur 0x2.4 -depth 8 bg/y.png
 else
 for py in wide kitchen yard;do blender -b -t 4 --python-exit-code 1 -P "$py.py" > build.log;done
 for pair in "wide w" "yard y" "kitchen k";do set -- $pair;convert bg/$1.png -blur 0x2.4 -depth 8 bg/$2.png;done
 fi
fi
g++ -std=gnu++17 -O3 -ffast-math "$src.cpp" -o film -l:libcairo.so.2
render(){
 echo "Frames $1 - $2"
 PIPE=1 SIZE=1920 ./film 1920 $(seq "$1" "$(($2-1))") | ffmpeg -nostdin -v error -y -f rawvideo -s:v 1920x1080 -pixel_format bgra -framerate 25 -i - -an -c:v libx264 -threads 2 -crf 16 -pix_fmt yuv420p -preset veryfast -bf 0 -g 50 "$1.mp4"
}
python3 segments.py "$batch" > plan
cat plan|xargs -n 2 -P 2 bash -c 'set -eo pipefail; '"$(declare -f render)"'; render "$@"' _
awk '{print "file " $1 ".mp4"}' plan > files
ffmpeg -nostdin -v error -y -f concat -i files -c copy -movflags faststart picture.mp4
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 picture.mp4)" = "$(awk '{sum+=$2-$1} END{print sum}' plan)"
