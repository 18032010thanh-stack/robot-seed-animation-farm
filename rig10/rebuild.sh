set -euo pipefail
cd "$(dirname "$0")"
mkdir -p parts
if [ ! -e base.mp4 ];then
 curl -fsSL --retry 4 "https://github.com/18032010thanh-stack/robot-seed-animation-farm/releases/download/demo-dong-tac-r09/DEMO_R09_05m12.mp4" -o base.mp4
fi
for N in {0..6};do
 for TYPE in hands ensemble;do
  N=$N TYPE=$TYPE bash make.sh
  mv output/*.mp4 parts/
 done
done
python3 edit.py
