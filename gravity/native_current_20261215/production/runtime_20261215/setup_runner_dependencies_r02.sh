#!/usr/bin/env bash
# Isolated Ubuntu 24.04 dependency setup. Existing host mirror configuration and
# third-party repositories are untouched. Ubuntu archive signatures are required.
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
python3 - <<'PY'
import pathlib, platform
release = platform.freedesktop_os_release()
assert release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04', 'Expected Ubuntu 24.04 runner'
assert pathlib.Path('/usr/share/keyrings/ubuntu-archive-keyring.gpg').is_file(), 'Ubuntu archive signing key is unavailable'
PY
source_dir=$(mktemp -d "${RUNNER_TEMP:-/tmp}/gravity-ubuntu-sources.XXXXXX")
trap 'rm -rf -- "$source_dir"' EXIT
chmod 755 "$source_dir"
cat > "$source_dir/ubuntu.sources" <<'SOURCES'
Types: deb
URIs: https://archive.ubuntu.com/ubuntu
Suites: noble noble-updates noble-backports
Components: main restricted universe multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg

Types: deb
URIs: https://security.ubuntu.com/ubuntu
Suites: noble-security
Components: main restricted universe multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
SOURCES
apt_options=(-o Dir::Etc::sourcelist=/dev/null -o "Dir::Etc::sourceparts=$source_dir" -o Acquire::Retries=2 -o Acquire::https::Timeout=30)
sudo apt-get "${apt_options[@]}" update -qq
sudo apt-get "${apt_options[@]}" install -y --no-install-recommends "${missing[@]}"
printf 'Installed native dependencies from signed Ubuntu noble repositories.\n'
