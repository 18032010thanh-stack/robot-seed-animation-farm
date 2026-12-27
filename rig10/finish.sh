set -euo pipefail
mkdir -p deliver review
score=score.m4a
echo "efa079970ff804412d8d310f32eb0faa6c995765a980b34c0e3c887157d32862  $score"|sha256sum -c
for i in 0 250 515 875 1100 1290 1492;do echo "file 'seq/$i.mp4'";done > shots.ffconcat
file=deliver/BANH_SINH_NHAT_CUA_BA.mp4
ffmpeg -loglevel error -y -f concat -safe 0 -i shots.ffconcat -i "$score" -map 0:v -map 1:a -c copy -movflags +faststart -metadata title="Bánh sinh nhật của bà" "$file"
ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,duration,r_frame_rate -of csv "$file"
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$file")" = 1700
ffmpeg -v error -xerror -i "$file" -map 0:v -map 0:a -f null -
ffmpeg -v error -i "$file" -vf "fps=2,scale=432:244" -q:v 2 review/%03d.jpg
test $(ls review|wc -l) = 136
cd deliver
sha256sum *.mp4 > SHA256SUMS
cat SHA256SUMS
