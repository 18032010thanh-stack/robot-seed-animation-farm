#!/usr/bin/env bash
# Install only the native worker's Ubuntu dependencies. Keep third-party sources
# and the system's APT configuration unchanged; signature checks stay enabled.
set -euo pipefail
packages=(xvfb xauth libgl1 libgl1-mesa-dri libegl1 libxi6 libxrender1 libxfixes3 libxkbcommon0 libsm6 libice6 libxxf86vm1)
missing=()
for package in "${packages[@]}"; do
  if [[ "$(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true)" != installed ]]; then
    missing+=("$package")
  fi
done
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then missing+=(ffmpeg); fi
if ((${#missing[@]} == 0)); then
  printf 'Native Ubuntu dependencies are already installed.\n'
  exit 0
fi
source_file=/etc/apt/sources.list.d/ubuntu.sources
[[ -r "$source_file" ]] || { printf 'Expected signed Ubuntu deb822 source is unavailable.\n' >&2; exit 1; }
python3 - "$source_file" <<'PY'
import pathlib, sys, urllib.parse
text = pathlib.Path(sys.argv[1]).read_text()
paragraphs = [p for p in text.split('\n\n') if p.strip()]
assert paragraphs, 'No Ubuntu sources found'
for paragraph in paragraphs:
    fields = {}
    for line in paragraph.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        key, sep, value = line.partition(':')
        if sep:
            fields[key.lower()] = value.strip()
    if not fields or fields.get('enabled', '').lower() == 'no':
        continue
    assert fields.get('signed-by') == '/usr/share/keyrings/ubuntu-archive-keyring.gpg', 'Unexpected signing key'
    assert not any(fields.get(k, '').lower() == 'yes' for k in ('trusted', 'allow-insecure', 'allow-weak')), 'Unsafe source option'
    uris = fields.get('uris', '').split()
    assert uris, 'Missing Ubuntu URI'
    for uri in uris:
        url = urllib.parse.urlsplit(uri)
        host = url.hostname or ''
        assert url.scheme in {'http', 'https'} and (host == 'archive.ubuntu.com' or host.endswith('.archive.ubuntu.com') or host == 'security.ubuntu.com'), 'Unexpected repository host'
PY
source_dir=$(mktemp -d "${RUNNER_TEMP:-/tmp}/gravity-ubuntu-sources.XXXXXX")
trap 'rm -rf -- "$source_dir"' EXIT
chmod 755 "$source_dir"
cp "$source_file" "$source_dir/ubuntu.sources"
apt_options=(-o Dir::Etc::sourcelist=/dev/null -o "Dir::Etc::sourceparts=$source_dir" -o Acquire::Retries=2 -o Acquire::http::Timeout=30)
sudo apt-get "${apt_options[@]}" update -qq
sudo apt-get "${apt_options[@]}" install -y --no-install-recommends "${missing[@]}"
printf 'Installed native dependencies using the existing signed Ubuntu source.\n'
