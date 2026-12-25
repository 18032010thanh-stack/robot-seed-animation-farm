#!/bin/bash
set -euo pipefail
W=$1
out=$2
g++ -std=gnu++17 -O3 ep.cpp -o ep -l:libcairo.so.2
PIPE=yes ./ep "$W" $(seq 0 649) | ffmpeg -v error -y -f rawvideo -s:v "${W}x$((W*9/16))" -pixel_format bgra -framerate 25 -i - -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 15 -movflags +faststart "$out"
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$out")" = 650
