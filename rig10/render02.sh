#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for k in b n s d a l f h r c w y k v;do test -s bg/$k.png;done
test -s form.bin
if [ "$#" -gt 0 ];then
  for reel in "$@";do
    [[ "$reel" =~ ^([0-9]|1[0-4])$ ]] || exit 2
    REEL="$reel" bash shoot.sh
  done
else
  for n in {0..14}; do REEL="$n" bash shoot.sh; done
  bash cut.sh
fi
