set -euo pipefail
python3 - <<'PY'
import json
r=json.load(open('request.json'))
assert r.get('motion')=='impact' and r.get('p75',0)>0 and (r['p75']*60+12)*1.35<235
PY
timeout 235 blender -b --factory-startup --python-exit-code 1 -P BLENDER/build.py -- --fast --shot impact --start 1 --end 60 --out frames
cp frames/benchmark.jsonl result/motion.jsonl
ffmpeg -v error -framerate 30 -i frames/frame_%06d.png -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -crf 14 -movflags +faststart result/impact.mp4
ffmpeg -v error -xerror -i result/impact.mp4 -f null -
