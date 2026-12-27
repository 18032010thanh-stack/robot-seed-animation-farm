#!/bin/bash
set -euo pipefail
mkdir -p bg
export PRODUCTION=1
for py in wide yard kitchen;do
 blender -b -t 4 --python-exit-code 1 -P "$py.py" > build.log || { tail -40 build.log;exit 1; }
 convert bg/"$py".png -blur 0x1.35 -depth 8 bg/"${py:0:1}".png
done
blender -b -t 4 --python-exit-code 1 -P form.py
