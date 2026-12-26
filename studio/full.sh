#!/bin/bash
set -euo pipefail
export PRODUCTION=1
mkdir -p bg cache
for py in wide night kitchen;do blender -b -t 4 --python-exit-code 1 -P "$py.py"; done
convert bg/wide.png -resize 960x540 -blur 0x18 -depth 8 bg/b.png
convert bg/wide.png -blur 0x2.6 -depth 8 bg/w.png
convert bg/kitchen.png -blur 0x2.7 -depth 8 bg/k.png
convert bg/night.png -blur 0x1.9 -depth 8 bg/n.png
bash cues.sh
g++ -std=gnu++17 -O3 -ffast-math episode.cpp -o film -l:libcairo.so.2
render(){
 PIPE=1 SIZE=1920 ./film 1920 $(seq "$1" "$2") | ffmpeg -v error -y -f rawvideo -s:v 1920x1080 -pixel_format bgra -framerate 25 -i - -an -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -preset veryfast "$1.mp4"
}
render 0 840 &
pid=$!
render 841 1699
wait "$pid"
printf "file '0.mp4'\nfile '841.mp4'\n" > list.txt
ffmpeg -v error -y -f concat -i list.txt -c copy -movflags faststart picture.mp4
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 picture.mp4)" = 1700
