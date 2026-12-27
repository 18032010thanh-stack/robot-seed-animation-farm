set -euo pipefail
bash setup.sh
mkdir -p seq frames
g++ -O3 -std=gnu++17 episode.cpp -o ep -l:libcairo.so.2
export SIZE=1920 PIPE=1
blender -b -t 2 --python-exit-code 1 -P hero.py -- "$A" "$B"
./ep 1920 $(seq "$A" $((B-1))) 2>jointcheck | ffmpeg -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 25 -i - -an -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 15 -g 50 -bf 0 -threads 3 "seq/$A.mp4" || { tail jointcheck;exit 1; }
if [ -s jointcheck ];then head jointcheck;exit 1;fi
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 seq/$A.mp4)" = "$((B-A))"
echo "$A $B ok"
