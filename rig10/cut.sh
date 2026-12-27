set -euo pipefail
mkdir -p out proof
python3 index.py
for i in {0..14};do printf "file 'seq/%02d.mp4'\n" "$i";done > splice.txt
for i in {0..5};do echo "file 'part$i.m4a'";done > music.txt
f=out/MAT_HIEU_CUA_BA_EP02.mp4
ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i splice.txt -f concat -safe 0 -i music.txt -f ffmetadata -i titles.txt -map 0:v:0 -map 1:a:0 -map_chapters 2 -map_metadata 2 -c:v copy -af 'aresample=async=1:first_pts=0,apad,atrim=duration=900' -c:a aac -b:a 144k -movflags +faststart "$f"
ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,duration,r_frame_rate -of csv "$f"
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$f")" = 22500
test "$(ffprobe -v error -show_entries chapter=id -of csv=p=0 "$f"|wc -l)" = 15
ffmpeg -v error -xerror -i "$f" -filter_complex "[0:v]fps=1/2,scale=448:252[v]" -map "[v]" -q:v 2 proof/%03d.jpg -map 0:a -f null -
test "$(ls proof|wc -l)" = 450
cd out
sha256sum *.mp4 > SHA256SUMS
cat SHA256SUMS
