"""Preserve local native key-frame evidence with verified committed source.

The supplied control/tools/artifact_manager.py still owns GitHub artifact
downloads. This small companion packages local PNG/receipt/blend triples;
it never renders, includes reference media, uploads, or grants visual approval.
"""
import argparse
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

from compare import digest

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parent


def relative(path):
    return path.relative_to(PROJECT).as_posix()


def source_binding(group, commit):
    snap = PROJECT / 'outputs/source-snapshots' / group['snapshot']
    cached = group['kind'] == 'wide_cached'
    if group['kind'] == 'insert':
        names = ['build_closeup.py', 'closeup_native.py', 'native_canvas.py',
                 'head_native.py', 'room_native.py', 'render_config.json']
    elif group['kind'] in ('wide_cached', 'wide_direct'):
        names = ['native_canvas.py', 'build_scene.py', 'room_native.py',
                 'contact_native.py', 'character_native.py', 'head_native.py',
                 'rise_fx.py', 'render_config.json']
        if cached:
            names.append('native_room_cache.py')
        names += ['legacy_contours/' + p.name
                  for p in sorted((PROJECT / 'legacy_contours').glob('*.py'))]
    else:
        raise ValueError('Unsupported native scene kind')
    combined = hashlib.sha256()
    bindings = {}
    for name in names:
        local = snap / name
        if name.startswith('legacy_contours/') and not local.exists():
            local = PROJECT / name
        content = local.read_bytes()
        target = group.get('overrides', {}).get(name, name)
        git_object = target if ':' in target else commit + ':gravity/' + target
        stored = subprocess.check_output(['git', 'show', git_object], cwd=REPO)
        if content != stored:
            raise ValueError(f'Committed source mismatch: {group["label"]} / {name}')
        combined.update(name.encode())
        combined.update(content)
        bindings[name] = {'git_object': git_object,
                          'sha256': hashlib.sha256(content).hexdigest()}
    if group['kind'] != 'insert':
        combined.update(b'native_room_cache=' + str(cached).encode())
    if combined.hexdigest() != group['source_sha256']:
        raise ValueError('Source bundle identity mismatch: ' + group['label'])
    return bindings


def archive(spec):
    target = PROJECT / spec['archive']
    record_path = PROJECT / spec['record']
    if target.exists() or target.with_suffix('.partial.zip').exists():
        raise FileExistsError('Refuse to overwrite existing archive or partial archive')
    manifest = {'source_commit': spec['source_commit'], 'groups': [], 'files': {},
                'reference_media_included': False, 'quality': 'UNAPPROVED_NATIVE_EVIDENCE',
                'cache_dependency': spec.get('cache_dependency'),
                'restore': 'Extract relative to gravity project root, preserving paths. '
                           'Restore the separately recorded native EXR for cached scenes. '
                           'Source bindings use git show COMMIT:PATH. Original receipts '
                           'retain their truthful local-uncommitted labels.'}
    count = 0
    for group in spec['groups']:
        bindings = source_binding(group, spec['source_commit'])
        rows = []
        for frame in group['frames']:
            png = PROJECT / group['images'] / f'frame_{frame:06d}.png'
            receipt = PROJECT / group['receipts'] / f'F{frame:06d}.json'
            scene = receipt.with_suffix('.blend')
            actual = json.loads(receipt.read_text())
            if (actual['frame'] != frame or actual['source_sha256'] != group['source_sha256']
                    or actual['png_sha256'] != digest(png)
                    or actual['external_reference_images'] != 0):
                raise ValueError(f'Native receipt mismatch: {group["label"]} / {frame}')
            if group['kind'] == 'wide_cached':
                cache = spec['cache_dependency']
                if (actual['native_cache_identity'] != cache['identity']
                        or actual['native_cache_sha256'] != cache['exr_sha256']):
                    raise ValueError('Native cache dependency mismatch')
            elif actual['image_backed_inputs'] != 0:
                raise ValueError('Direct native scene has image-backed inputs')
            paths = []
            for path in (png, receipt, scene):
                if not path.is_file():
                    raise FileNotFoundError(path)
                rel = relative(path)
                manifest['files'][rel] = {'sha256': digest(path), 'bytes': path.stat().st_size}
                paths.append(rel)
            rows.append({'frame': frame, 'paths': paths, 'png_sha256': actual['png_sha256']})
            count += 1
        manifest['groups'].append({**group, 'source_bindings': bindings, 'actual_frames': rows})
    cache = spec.get('cache_dependency')
    if cache and cache.get('include_in_archive'):
        identity = cache['identity']
        if len(identity) != 64 or any(c not in '0123456789abcdef' for c in identity):
            raise ValueError('Invalid native cache identity')
        directory = PROJECT / 'outputs/native-room-cache' / identity
        cache_manifest = directory / 'manifest.json'
        cache_image = directory / 'room_linear.exr'
        data = json.loads(cache_manifest.read_text())
        provenance = json.dumps(data['provenance'], sort_keys=True,
                                separators=(',', ':'), allow_nan=False)
        if (data.get('cache_identity') != identity
                or hashlib.sha256(provenance.encode()).hexdigest() != identity
                or data.get('native_only') is not True
                or data.get('external_reference_inputs') != []
                or data.get('cache_sha256') != cache['exr_sha256']
                or digest(cache_image) != cache['exr_sha256']):
            raise ValueError('Included native cache lacks verified provenance')
        for group in manifest['groups']:
            if group['kind'] != 'wide_cached':
                continue
            for name, value in data['provenance']['files'].items():
                if group['source_bindings'].get(name, {}).get('sha256') != value:
                    raise ValueError('Included cache producer differs from committed source: ' + name)
        for path in (cache_manifest, cache_image):
            manifest['files'][relative(path)] = {
                'sha256': digest(path), 'bytes': path.stat().st_size}
        manifest['restore'] = (
            'Extract relative to gravity project root, preserving paths. The included '
            'native EXR resolves the saved scenes\' relative image paths. If the project '
            'root changes, preserve the original manifest and record its hash before '
            'changing only cache_path to the extracted EXR absolute path; reverify '
            'EXR SHA and unchanged provenance. Source bindings use git show COMMIT:PATH. '
            'Original receipts retain their truthful local-uncommitted labels.')
    manifest['native_frames'] = manifest['saved_blend_scenes'] = count
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix('.partial.zip')
    with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as z:
        for rel in manifest['files']:
            z.write(PROJECT / rel, rel)
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2) + '\n')
    with zipfile.ZipFile(temporary) as z:
        if z.testzip() is not None:
            raise ValueError('Archive CRC failure')
        for rel, row in manifest['files'].items():
            if hashlib.sha256(z.read(rel)).hexdigest() != row['sha256']:
                raise ValueError('Archived member hash mismatch: ' + rel)
    temporary.replace(target)
    record = {**spec, 'bytes': target.stat().st_size, 'sha256': digest(target),
              'native_frames': count, 'saved_blend_scenes': count,
              'files': len(manifest['files']) + 1,
              'restore': manifest['restore'],
              'status': 'LOCAL_ARCHIVE_SHA_CRC_SOURCE_VERIFIED_PENDING_PERSISTENCE'}
    record_path.write_text(json.dumps(record, indent=2) + '\n')
    return {k: record[k] for k in ('archive', 'record', 'bytes', 'sha256', 'native_frames', 'files')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(archive(json.loads(args.spec.read_text())), indent=2))
