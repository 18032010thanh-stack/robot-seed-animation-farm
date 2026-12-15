"""Install only missing dependencies for verified native Blender or encoding."""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import time
import urllib.parse

SOURCE = Path('/etc/apt/sources.list.d/ubuntu.sources')
LIBRARY_PACKAGES = {
    'libGL.so.1': 'libgl1', 'libEGL.so.1': 'libegl1', 'libGLX.so.0': 'libglx0',
    'libOpenGL.so.0': 'libopengl0', 'libGLESv2.so.2': 'libgles2',
    'libX11.so.6': 'libx11-6', 'libXi.so.6': 'libxi6', 'libXrender.so.1': 'libxrender1',
    'libXfixes.so.3': 'libxfixes3', 'libXext.so.6': 'libxext6',
    'libXxf86vm.so.1': 'libxxf86vm1', 'libxkbcommon.so.0': 'libxkbcommon0',
    'libSM.so.6': 'libsm6', 'libICE.so.6': 'libice6', 'libxcb.so.1': 'libxcb1',
    'libXau.so.6': 'libxau6', 'libXdmcp.so.6': 'libxdmcp6',
    'libasound.so.2': 'libasound2t64', 'libfontconfig.so.1': 'libfontconfig1',
    'libfreetype.so.6': 'libfreetype6', 'libdbus-1.so.3': 'libdbus-1-3',
    'libgomp.so.1': 'libgomp1', 'libstdc++.so.6': 'libstdc++6', 'libgcc_s.so.1': 'libgcc-s1',
}


def validate_sources(text, read_mirror):
    """Accept the signed Ubuntu direct or official runner mirror+file source."""
    count = 0
    for paragraph in text.split('\n\n'):
        fields, key = {}, None
        for line in paragraph.splitlines():
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            if line[:1].isspace() and key:
                fields[key] += ' ' + line.strip()
            else:
                key, separator, value = line.partition(':')
                if not separator:
                    raise ValueError('Malformed Ubuntu source field')
                key = key.lower()
                fields[key] = value.strip()
        if not fields or fields.get('enabled', '').lower() == 'no':
            continue
        if fields.get('signed-by') != '/usr/share/keyrings/ubuntu-archive-keyring.gpg':
            raise ValueError('Unexpected Ubuntu signing key')
        if any(fields.get(k, '').lower() == 'yes' for k in ('trusted', 'allow-insecure', 'allow-weak')):
            raise ValueError('Unsigned repository configuration is forbidden')
        suites = set(fields.get('suites', '').split())
        if not suites or not suites <= {'noble', 'noble-updates', 'noble-backports', 'noble-security'}:
            raise ValueError('Expected Ubuntu noble sources')
        uris = fields.get('uris', '').split()
        if not uris:
            raise ValueError('Missing Ubuntu URI')
        for uri in uris:
            parsed = urllib.parse.urlsplit(uri)
            if parsed.scheme == 'mirror+file':
                if parsed.netloc or parsed.path != '/etc/apt/apt-mirrors.txt' or parsed.query or parsed.fragment:
                    raise ValueError('Unexpected runner mirror-list location')
                mirrors = [line.split()[0] for line in read_mirror(parsed.path).splitlines()
                           if line.strip() and not line.lstrip().startswith('#')]
            else:
                mirrors = [uri]
            if not mirrors:
                raise ValueError('Empty Ubuntu mirror list')
            for mirror in mirrors:
                address = urllib.parse.urlsplit(mirror)
                host = address.hostname or ''
                if address.scheme not in {'http', 'https'} or address.username or address.password:
                    raise ValueError('Unsupported Ubuntu mirror URI')
                if not (host == 'archive.ubuntu.com' or host.endswith('.archive.ubuntu.com') or host == 'security.ubuntu.com'):
                    raise ValueError('Unexpected Ubuntu mirror host')
        count += 1
    if not count:
        raise ValueError('No enabled signed Ubuntu source')
    return count


def source_config():
    release = platform.freedesktop_os_release()
    if release.get('ID') != 'ubuntu' or release.get('VERSION_ID') != '24.04':
        raise ValueError('Expected Ubuntu 24.04 runner')
    text = SOURCE.read_text()
    count = validate_sources(text, lambda path: Path(path).read_text())
    return text, {'source_sha256': hashlib.sha256(text.encode()).hexdigest(), 'signed_source_entries': count,
                  'signature_verification': 'Ubuntu archive key; no insecure override',
                  'original_source_configuration_changed': False}


def missing_libraries(binary):
    result = subprocess.run(['ldd', str(binary)], text=True, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError('ldd could not inspect the verified Blender executable')
    return sorted(set(re.findall(r'^\s*(\S+)\s+=>\s+not found\s*$', result.stdout, re.M)))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--validate-config', action='store_true')
    mode.add_argument('--blender', type=Path)
    mode.add_argument('--encoding', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    if args.validate_config:
        _, config = source_config()
        config.update(schema='gravity-native-dependency-config/1', status='VALIDATED_WITHOUT_APT_INSTALL',
                      wall_seconds=time.monotonic() - start)
        write(Path('outputs/runtime/dependency_config.json'), config)
        print(json.dumps(config))
        return
    libraries = missing_libraries(args.blender) if args.blender else []
    if any(name not in LIBRARY_PACKAGES for name in libraries):
        raise ValueError('Unmapped missing ELF dependency: ' + ','.join(name for name in libraries if name not in LIBRARY_PACKAGES))
    packages = sorted({LIBRARY_PACKAGES[name] for name in libraries})
    encoding_present = bool(shutil.which('ffmpeg') and shutil.which('ffprobe'))
    if args.encoding and not encoding_present:
        packages.append('ffmpeg')
    receipt = {'schema': 'gravity-native-dependency-install/1', 'mode': 'native_render' if args.blender else 'encoding',
               'missing_elf_libraries_before': libraries, 'packages_requested': packages,
               'ffmpeg_available_before': encoding_present, 'ffmpeg_required_in_this_job': bool(args.encoding),
               'apt_executed': False, 'fast_path_no_install': not packages,
               'github_run_id': os.environ.get('GITHUB_RUN_ID'), 'github_commit': os.environ.get('GITHUB_SHA'),
               'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if args.blender:
        receipt['verified_blender_binary_sha256'] = hashlib.sha256(args.blender.read_bytes()).hexdigest()
    try:
        if packages:
            text, config = source_config()
            receipt.update(config)
            with tempfile.TemporaryDirectory(prefix='gravity-ubuntu-sources-', dir=os.environ.get('RUNNER_TEMP', '/tmp')) as directory:
                folder = Path(directory)
                folder.chmod(0o755)
                (folder / 'ubuntu.sources').write_text(text)
                options = ['-o', 'Dir::Etc::sourcelist=/dev/null', '-o', 'Dir::Etc::sourceparts=' + str(folder),
                           '-o', 'Acquire::Retries=1', '-o', 'Acquire::http::Timeout=30', '-o', 'Acquire::https::Timeout=30']
                receipt['apt_executed'] = True
                subprocess.run(['timeout', '--kill-after=15s', '150s', 'sudo', 'apt-get', *options, 'update', '-qq'], check=True)
                subprocess.run(['timeout', '--kill-after=15s', '150s', 'sudo', 'apt-get', *options, 'install', '-y', '--no-install-recommends', *packages], check=True)
        if args.blender:
            receipt['missing_elf_libraries_after'] = missing_libraries(args.blender)
            if receipt['missing_elf_libraries_after']:
                raise RuntimeError('Blender dependencies remain unresolved')
        if args.encoding and not (shutil.which('ffmpeg') and shutil.which('ffprobe')):
            raise RuntimeError('Encoding tools remain unavailable')
        receipt['status'] = 'READY'
    except Exception as error:
        receipt['status'] = 'FAILED'
        receipt['error_type'] = type(error).__name__
        raise
    finally:
        receipt['wall_seconds'] = time.monotonic() - start
        name = 'dependency_receipt.json' if args.blender else 'encoding_dependency_receipt.json'
        write(Path('outputs/runtime') / name, receipt)
        print(json.dumps(receipt))


if __name__ == '__main__':
    main()
