#!/usr/bin/env bash
# Configurable, verified runtime for a GitHub Linux x64 worker. No fixed project.
set -euo pipefail
manifest="${1:-render-project.json}"
renderctl_install_started=$(python3 -c 'import time; print(time.monotonic())')
renderctl_dependency_helper="${RENDERCTL_DEPENDENCY_HELPER:-}"
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]]
mapfile -t spec < <(python - "$manifest" <<'PY2'
import json,re,sys,urllib.parse
r=json.load(open(sys.argv[1]))['runtime']; assert r['kind']=='blender'
assert re.fullmatch(r'[0-9a-f]{64}',r['sha256']) and re.fullmatch(r'[0-9]+\.[0-9]+(?:\.[0-9]+)?',r['version'])
u=urllib.parse.urlsplit(r['url']); assert u.scheme=='https' and u.netloc and not u.username and not u.password and not u.query and not u.fragment
print(r['version']); print(r['sha256']); print(r['url'])
PY2
)
[[ ${#spec[@]} == 3 ]]
version="${spec[0]}"; hash="${spec[1]}"; url="${spec[2]}"
if [[ -z "$renderctl_dependency_helper" ]]; then
packages=(xvfb xauth libgl1 libgl1-mesa-dri libegl1 libxi6 libxrender1 libxfixes3 libxkbcommon0 libsm6 libice6 libxxf86vm1)
missing=(); for p in "${packages[@]}"; do if ! dpkg-query -W -f='${db:Status-Status}' "$p" 2>/dev/null | grep -qx installed; then missing+=("$p"); fi; done
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then missing+=(ffmpeg); fi
if ((${#missing[@]})); then sudo apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 update -qq; sudo apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 install -y --no-install-recommends "${missing[@]}"; fi
fi
cache="$HOME/.cache/renderctl/blender/$hash"; mkdir -p "$cache"; archive="$cache/archive.tar.xz"
check(){ [[ -s "$1" ]] && printf '%s  %s\n' "$hash" "$1" | sha256sum -c --status; }
downloaded_from=''; effective_url=''; cache_hit=true
if ! check "$archive"; then
 cache_hit=false
 tmp=$(mktemp "$cache/.archive.XXXXXX"); trap 'rm -f "$tmp"' EXIT
 download_urls=("$url")
 # Official Blender-listed mirrors, only for this exact immutable runtime pin.
 # Keep the canonical manifest URL and pixel identity unchanged.
 if [[ "$url" == 'https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz' && "$hash" == '4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6' ]]; then
  download_urls+=(
   'https://mirror.clarkson.edu/blender/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz'
   'https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz'
  )
 fi
 for candidate_url in "${download_urls[@]}"; do
  : > "$tmp"
  printf 'Runtime download attempt: %s\n' "$candidate_url"
  if effective_url=$(timeout 180 curl -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 10 --max-time 160 --retry 1 -w '%{url_effective}' "$candidate_url" -o "$tmp"); then
   if check "$tmp"; then downloaded_from="$candidate_url"; break; fi
   printf 'Runtime checksum mismatch; rejecting archive from %s\n' "$candidate_url" >&2
  else
   download_status=$?
   printf 'Runtime download failed with status %s from %s\n' "$download_status" "$candidate_url" >&2
  fi
 done
 [[ -n "$downloaded_from" ]] || { printf 'No verified Blender archive could be downloaded.\n' >&2; exit 1; }
 mv "$tmp" "$archive"; trap - EXIT
fi
install_dir=$(mktemp -d "${RUNNER_TEMP:-/tmp}/renderctl-blender.XXXXXX")
tar -xJf "$archive" --strip-components=1 -C "$install_dir"
if [[ -n "$renderctl_dependency_helper" ]]; then
 python3 "$renderctl_dependency_helper" --blender "$install_dir/blender"
fi
"$install_dir/blender" --version | sed -n '1p' | grep -E "^Blender ${version//./\\.}([[:space:]]|$)"
python - "$archive" "$version" "$hash" "$url" "$downloaded_from" "$effective_url" "$cache_hit" "$renderctl_install_started" "$renderctl_dependency_helper" <<'PY3'
import datetime,json,os,pathlib,sys,time
archive,version,sha,canonical,downloaded,effective,cache_hit,install_started,dependency_helper=sys.argv[1:]
path=pathlib.Path('outputs/runtime/install_receipt.json'); path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(json.dumps({'schema':'gravity-verified-runtime-install/1','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version':version,'archive_sha256':sha,'sha256_verified':True,'archive_bytes':pathlib.Path(archive).stat().st_size,'canonical_url':canonical,'download_requested_url':downloaded or None,'download_effective_url':effective or None,'cache_hit':cache_hit=='true','setup_wall_seconds':time.monotonic()-float(install_started),'dependency_helper':dependency_helper or None,'github_run_id':os.environ.get('GITHUB_RUN_ID'),'github_commit':os.environ.get('GITHUB_SHA')},indent=2)+'\n')
PY3
if [[ -n "${GITHUB_PATH:-}" ]]; then echo "$install_dir" >> "$GITHUB_PATH"; else printf '%s\n' "$install_dir"; fi
