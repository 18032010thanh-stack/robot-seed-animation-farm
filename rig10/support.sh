set -euo pipefail
bash setup.sh
bash build
mkdir -p firstpass
export PIPE=1 SIZE=1920
take() {
 local reel=$1 start=$2 end=$3 type=$4
 local dur=$((end-start))
 local file=firstpass/r$reel-$start.mp4
 if [[ "$type" == new ]];then
  ./cinema 1920 $(seq $((10#$reel*1500+start)) $((10#$reel*1500+end-1))) 2>joints.log | ffmpeg -v error -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 25 -i - -an -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 17 -g 50 -bf 0 -threads 3 "$file"
  if [ -s joints.log ];then head joints.log;exit 1;fi
 else
  ffmpeg -v error -y -ss "$(awk -v a="$start" 'BEGIN{print a/25}')" -i "seq/$reel.mp4" -map 0:v:0 -frames:v "$dur" -c:v copy "$file"
 fi
 test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$file")" = "$dur"
 echo "file '$file'" >> "parts$reel.txt"
}
take 00 0 172 old
take 00 172 251 new
take 00 251 1500 old
take 12 0 978 old
take 12 978 1084 new
take 12 1084 1500 old
take 13 0 99 new
take 13 99 302 old
take 13 302 396 new
take 13 396 1500 old
for r in 00 12 13;do
 ffmpeg -v error -y -f concat -safe 0 -i "parts$r.txt" -c copy "seq/$r.mp4"
 test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "seq/$r.mp4")" = 1500
done
