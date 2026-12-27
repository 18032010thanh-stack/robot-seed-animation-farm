set -euo pipefail
bash setup.sh
mkdir -p output
g++ -O3 -ffast-math -std=gnu++17 ensemble.cpp -o film -l:libcairo.so.2
export SIZE=1920 PIPE=1
for j in $N $((N+7));do
 if [ "$TYPE" = hands ];then
  blender -b -t 2 --python-exit-code 1 -P act.py -- all "$j"
 fi
 python3 -c 'from plan import rows
import sys
i=int(sys.argv[1]);a,b=rows[i][2:4]
for k,s,e in [(0,0,a),(1,a,b),(2,b,14)]:
 if (k==1)==(sys.argv[2]=="hands"):print(k,i*500+s*25,i*500+e*25)' "$j" "$TYPE" > ranges
 while read -r k s e;do
 name=$(printf "%02d_%d" "$j" "$k")
 ./film 1920 $(seq "$s" $((e-1))) 2>rig.log | ffmpeg -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 25 -i - -an -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 16 -g 50 -bf 0 -threads 3 "output/$name.mp4" || { head rig.log;exit 1; }
 if [ -s rig.log ];then head rig.log;exit 1;fi
 test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 output/$name.mp4)" = "$((e-s))"
 echo "$name $s $e OK"
 done < ranges
done
