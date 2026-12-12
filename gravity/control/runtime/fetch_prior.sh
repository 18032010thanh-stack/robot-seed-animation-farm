#!/usr/bin/env bash
# Explicit history only. Cross-run receipts will be checked against current dependencies.
# Project adaptation: this workflow publishes gravity-frames-* artifacts.
# Set FRAME_ARTIFACT_PATTERN explicitly when importing the legacy generic prefix.
set -euo pipefail
out="${1:?output directory}"; mkdir -p "$out"
ids="${RUN_IDS:-}"
# Push requests have no workflow_dispatch inputs. Use only their explicit IDs.
if [[ -z "$ids" && -f render-request.json ]]; then
  ids="$(python -c 'import json; d=json.load(open("render-request.json")); v=d.get("reuse_run_ids",[]); assert isinstance(v,list) and all(isinstance(x,int) and x>0 for x in v); print(",".join(map(str,v)))')"
fi
[[ -z "$ids" ]] && exit 0
[[ "$ids" =~ ^[1-9][0-9]*(,[1-9][0-9]*)*$ ]] || { echo 'Invalid run IDs' >&2; exit 2; }
IFS=, read -ra entries <<< "$ids"
((${#entries[@]} <= 10)) || { echo 'Select at most 10 prior runs' >&2; exit 2; }
pattern="${FRAME_ARTIFACT_PATTERN:-gravity-frames-*}"
for id in "${entries[@]}"; do
  timeout 300 gh run download "$id" --repo "${GITHUB_REPOSITORY:?}" --pattern "$pattern" --dir "$out/$id"
done
