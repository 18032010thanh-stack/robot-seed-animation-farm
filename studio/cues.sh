set -e
mkdir -p cache
blender -b -t 4 --python-exit-code 1 -P mesh.py -- $(seq 150 349) 
blender -b -t 4 --python-exit-code 1 -P act.py
