set -e
mkdir -p cache test qa
python3 plan.py
sed '/^void scene(D a)/,$d' stage.cpp > library.h
sed '1d;s/namespace Model/namespace Close/' render.h > close.h
for f in bg/?.png;do convert "$f" -resize 960x540 -blur 0x14 -depth 8 "cache/${f#bg/}";done
