#!/bin/bash
set -euo pipefail
mkdir -p new
g++ -std=gnu++17 -O3 -ffast-math stage.cpp -o film -l:libcairo.so.2
render(){
 echo "Shot $1, output $3 to $4"
 PIPE=1 ./film 1920 $(python3 -c 'import sys;a,b,c,d=map(int,sys.argv[1:]);print(*(a+i*(b-a)/(d-c) for i in range(d-c)))' "$@") | ffmpeg -nostdin -v error -y -f rawvideo -s:v 1920x1080 -pixel_format bgra -framerate 25 -i - -an -c:v libx264 -threads 2 -crf 16 -pix_fmt yuv420p -preset veryfast -bf 0 -g 50 "new/$1.mp4"
}
python3 timing.py "$1" > plan
xargs -n 4 -P 2 bash -c 'set -eo pipefail; '"$(declare -f render)"'; render "$@"' _ <plan
