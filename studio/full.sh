#!/bin/bash
set -euo pipefail
export PRODUCTION=1
mkdir -p bg cache
blender -b -t 4 --python-exit-code 1 -P wide.py
convert bg/wide.png -resize 960x540 -blur 0x18 -depth 8 bg/b.png
blender -b -t 3 --python-exit-code 1 -P mesh.py -- $(seq 0 649)
g++ -std=gnu++17 -O3 -ffast-math lab.cpp -o film -l:libcairo.so.2
render(){
 PIPE=1 SIZE=1920 ./film 1920 $(seq "$1" "$2") | ffmpeg -v error -y -f rawvideo -s:v 1920x1080 -pixel_format bgra -framerate 25 -i - -an -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -preset veryfast "$1.mp4"
}
render 0 322 &
pid=$!
render 323 649
wait "$pid"
printf "file '0.mp4'\nfile '323.mp4'\n" > list.txt
ffmpeg -v error -y -f concat -i list.txt -c copy -movflags faststart picture.mp4
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 picture.mp4)" = 650
