#!/bin/sh
set -eu
mkdir -p audio
curl --fail --location --retry 3 'https://cdn.freesound.org/previews/540/540131_10965608-hq.mp3' -o audio/bag.mp3
curl --fail --location --retry 3 'https://cdn.freesound.org/previews/521/521270_5838112-hq.mp3' -o audio/metal.mp3
curl --fail --location --retry 3 'https://cdn.freesound.org/previews/843/843339_16682330-hq.mp3' -o audio/concrete.mp3
for f in audio/bag.mp3 audio/metal.mp3 audio/concrete.mp3; do ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done
