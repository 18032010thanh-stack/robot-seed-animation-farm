#!/bin/bash
set -euo pipefail
# Start with cached plate files, compiled mesh and new/ containing all previous acting shots.
# Produce only the changed shots. Short-circuit on an unchanged tree.
mkdir -p new
python3 incremental.py "$@" > changes.txt
if [ ! -s changes.txt ];then exit 0;fi
sed '/^python3 timing.py/,$d' batch.sh > .compiler.sh
source .compiler.sh
xargs -n 4 -P 2 bash -c 'set -eo pipefail; '"$(declare -f render)"'; render "$@"' _ <changes.txt
