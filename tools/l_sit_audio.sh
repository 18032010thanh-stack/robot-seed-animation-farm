#!/bin/sh
# Cut and layer the same licensed field recording used in the previous review.
set -eu

destination=$1
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
curl --fail --silent --show-error --location --retry 2 --max-time 12 \
  'https://cdn.freesound.org/previews/521/521270_5838112-hq.mp3' -o "$scratch/metal.mp3"
ffmpeg -v error -y -i "$scratch/metal.mp3" -filter_complex \
  "[0:a]silenceremove=start_periods=1:start_duration=0.01:start_threshold=-38dB,atrim=duration=0.27,afade=t=out:st=0.14:d=0.13,asplit=6[a][b][c][d][e][f];\
[a]volume=0.22,adelay=190|190[a1];\
[b]volume=0.28,adelay=2860|2860[b1];\
[c]volume=0.13,adelay=5960|5960[c1];\
[d]volume=0.16,adelay=9960|9960[d1];\
[e]volume=0.20,adelay=15730|15730[e1];\
[f]volume=0.18,adelay=21580|21580[f1];\
[a1][b1][c1][d1][e1][f1]amix=inputs=6:normalize=0,apad=whole_dur=22[mix]" \
  -map '[mix]' -ar 48000 -t 22 "$destination"
