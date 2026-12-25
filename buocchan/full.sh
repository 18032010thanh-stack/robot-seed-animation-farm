#!/bin/bash
set -euo pipefail
mkdir -p bg
export PRODUCTION=1
blender -b -t 4 --python-exit-code 1 -P wide.py
blender -b -t 4 --python-exit-code 1 -P night.py
blender -b -t 4 --python-exit-code 1 -P bell.py
convert bg/wide.png -blur 0x2.6 -modulate 105,113,100 -depth 8 bg/w.png
convert bg/night.png -blur 0x1.9 -depth 8 bg/n.png
bash picture.sh 1920 picture.mp4
