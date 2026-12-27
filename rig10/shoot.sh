set -euo pipefail
mkdir -p seq
bash setup.sh
bash build
export SIZE=1920 PIPE=1
blender -b -t 2 --python-exit-code 1 -P closeups.py -- "$REEL"
read start end < <(sed -n "$((REEL+1))p" edges)
count=$((end-start))
dst=$(printf 'seq/%02d.mp4' "$REEL")
./cinema 1920 $(seq "$start" "$((end-1))") 2>joints.log | ffmpeg -nostdin -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 25 -i - -an -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 17 -g 50 -bf 0 -threads 3 "$dst" || { head -20 joints.log;exit 1; }
if [ -s joints.log ];then head joints.log;exit 1;fi
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$dst")" = "$count"
echo "$REEL $count frames OK"
