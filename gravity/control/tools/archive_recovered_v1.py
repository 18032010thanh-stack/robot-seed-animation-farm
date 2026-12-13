"""Preserve exactly five recovered V1 legacy artifacts in a separate draft.

These INK_STAGE/Cairo/PIL outputs are historical evidence, not native-render
quality approval. Reference video, comparison media and account information
are never uploaded. --verify-local performs read-only checks without network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile

sys.dont_write_bytecode = True
GRAVITY = Path(__file__).resolve().parents[2]
REPOSITORY = '18032010thanh-stack/robot-seed-animation-farm'
V1_COMMIT = '66919c6b417b478e23499519acc365c55aa505f3'
STAGING_COMMIT = '5476a23a159a685a83b78c3fbafa16f09a6e36bb'
STAGING_BRANCH = 'gravity-staging-r2-fa3e'
TAG = 'gravity-v1-recovered-legacy-staging-5476a23a159a'
MANIFEST_NAME = 'RECOVERED_V1_LEGACY_STAGING.json'
RELEASE_NAME = 'Gravity V1 recovered legacy staging - NOT NATIVE / NOT FINAL'
# Immutable recovery boundary: run, artifact, ZIP bytes, ZIP SHA256, commit.
PINNED = (
    (48988850496, 16623300281, 24558938,
     '1c9b4138a109a8b92aef76a32e09717a1d8e37bb18676d29a738fcbff76a4f41',
     '5476a23a159a685a83b78c3fbafa16f09a6e36bb'),
    (48988807493, 16622772870, 12979949,
     '602dac12ca328eb848554c97a70a27066a534e50b726b44e761f276506c4882d',
     'bc5bb16a571ca8e49f0615a5cbef2d6f9e8bc952'),
    (48988564627, 16622413280, 22076951,
     '917c0ac8dac0b978feded4caa9ba0b2a18b8df10936e330b145a8a48672925ad',
     '649e1ef2c1ba52c2a29436eb1feee49ba95d03ed'),
    (48988407939, 16622368340, 13885326,
     'cab84ab4ea9f73faad44de54cde6105e9c3ab28a0fbae2e8998418faddd7af4a',
     'ccb437af4e16c3eb8bd9395d6fc14698e6ba91b7'),
    (48988208260, 16622068550, 22097388,
     '5fb63feaf9287c5c866e4e0ec2b09e55889ef613cc72f6b0dfd93ebdb9e7a44c',
     '0be5bb6cbbb0440a9d6aa776278a5b14974ea943'),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2) + '\n').encode()


def load_inventory(path):
    inventory = json.loads(path.read_text())
    require(inventory.get('schema') == 'gravity.v1.extended_recovery.v1', 'Wrong inventory schema')
    require(inventory.get('original_v1_commit') == V1_COMMIT, 'Wrong V1 baseline')
    require(inventory.get('confirmed_v1_staging_ancestor') == STAGING_COMMIT, 'Wrong V1 staging ancestor')
    entries = inventory.get('recovered_github_artifacts', [])
    require(len(entries) == len(PINNED), 'Exactly five legacy artifacts are allowed')
    by_id = {row.get('artifact_id'): row for row in entries}
    require(len(by_id) == len(PINNED), 'Duplicate artifact ID')
    verified = []
    for run, artifact_id, size, sha, commit in PINNED:
        row = by_id.get(artifact_id)
        require(row is not None, 'Pinned artifact missing from inventory')
        require(row.get('run') == run and row.get('sha256') == sha, 'Inventory identity mismatch')
        require(row.get('archive') == f'recovered_first60/staging/staging-{run}.zip', 'Unexpected local archive namespace')
        receipt = row['receipt']
        require(str(receipt.get('run')) == str(run) and receipt.get('sha') == commit, 'Inventory receipt lineage mismatch')
        require(receipt['request'].get('shot') in ('edge', 'child', 'rise'), 'Unexpected legacy shot')
        expected = set(receipt['files']) | {'receipt.json'}
        require(set(row['members']) == expected and len(row['members']) == len(expected), 'Inventory member set mismatch')
        require(all(re.fullmatch(r'[0-9a-f]{64}', sha) for sha in receipt['files'].values()), 'Invalid member hash')
        verified.append(dict(row, expected_bytes=size, source_commit=commit,
                             asset_name=f'legacy-staging-{run}-{sha[:12]}.zip'))
    return verified


def validate_member(info, expected):
    name = info.filename
    parts = PurePosixPath(name).parts
    require(name in expected and len(parts) == 1 and parts[0] == name, 'Unexpected ZIP member namespace')
    require(not name.startswith(('/', '.')) and '\\' not in name and ':' not in name and '\x00' not in name,
            'Unsafe ZIP member path')
    require(re.fullmatch(r'(?:[0-9]{5}\.png|(?:edge|child|rise)\.(?:blend|mp4)|host\.txt|time\.csv|receipt\.json)', name),
            'Non-legacy member prohibited')
    mode = stat.S_IFMT(info.external_attr >> 16)
    require(mode in (0, stat.S_IFREG) and not info.is_dir(), 'ZIP symlink/directory/special file prohibited')
    require(not info.flag_bits & 1, 'Encrypted ZIP prohibited')


def verify_archive(path, entry):
    require(path.is_file() and not path.is_symlink(), 'Archive must be a regular local file')
    require(path.stat().st_size == entry['expected_bytes'], 'ZIP byte count mismatch')
    require(digest(path) == entry['sha256'], 'ZIP SHA256 mismatch')
    expected = set(entry['members'])
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        require(len(members) == len(expected), 'Duplicate or missing ZIP member')
        require({info.filename for info in members} == expected, 'ZIP member set mismatch')
        require(sum(info.file_size for info in members) <= 256 * 1024 * 1024, 'Uncompressed archive limit exceeded')
        for info in members:
            validate_member(info, expected)
        receipt = json.loads(archive.read('receipt.json'))
        require(receipt == entry['receipt'], 'Stored receipt differs from recovered inventory')
        for member, wanted in receipt['files'].items():
            h = hashlib.sha256()
            with archive.open(member) as source:
                for block in iter(lambda: source.read(1024 * 1024), b''):
                    h.update(block)
            require(h.hexdigest() == wanted, 'Legacy member SHA256 mismatch: ' + member)
    return {'artifact_id': entry['artifact_id'], 'original_run_id': entry['run'],
            'source_commit': entry['source_commit'], 'asset_name': entry['asset_name'],
            'zip_bytes': entry['expected_bytes'], 'zip_sha256': entry['sha256'],
            'request': receipt['request'], 'frame_count': receipt['n'],
            'member_sha256': receipt['files'], 'member_hashes_verified': True,
            'receipt_json_sha256': hashlib.sha256(json_bytes(receipt)).hexdigest(),
            'receipt_hash_representation': 'canonical_sorted_JSON_not_raw_member_bytes',
            'renderer': 'LEGACY_INK_STAGE_CAIRO_PIL', 'native_visual_pass': False}


def validate_metadata(metadata, entry):
    run = metadata.get('workflow_run', {})
    require(metadata.get('id') == entry['artifact_id'] and not metadata.get('expired', True), 'Artifact absent or expired')
    require(metadata.get('size_in_bytes') == entry['expected_bytes'], 'GitHub artifact size mismatch')
    require(metadata.get('digest') == 'sha256:' + entry['sha256'], 'GitHub artifact digest mismatch')
    require(run.get('id') == entry['run'] and run.get('head_sha') == entry['source_commit'], 'GitHub run/commit mismatch')
    require(run.get('head_branch') == STAGING_BRANCH, 'Artifact outside confirmed V1 staging branch')
    require(run.get('repository_id') == 1464143332 and run.get('head_repository_id') == 1464143332,
            'Artifact from another repository or fork')
    require(re.fullmatch(r'ink-' + entry['source_commit'] + '-' + str(entry['run']) + r'-[1-9][0-9]*', metadata.get('name', '')),
            'Artifact name is not the pinned V1 staging output')


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


class GitHub:
    def __init__(self, token):
        self.prefix = 'https://api.github.com/repos/' + REPOSITORY
        self.headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                        'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'gravity-v1-legacy-preservation'}
        self.no_redirect = urllib.request.build_opener(NoRedirect)

    def api(self, path, body=None):
        require(path.startswith('/') and not path.startswith('//'), 'Unexpected API path')
        data = None if body is None else json_bytes(body)
        headers = dict(self.headers)
        if data is not None:
            headers['Content-Type'] = 'application/json'
        try:
            with self.no_redirect.open(urllib.request.Request(self.prefix + path, data=data, headers=headers), timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            # Report only the allowlisted API path and GitHub JSON message.
            # Never log signed locations, authorization headers or token values.
            try:
                message = json.loads(error.read(4096)).get('message', 'no JSON message')
            except (ValueError, UnicodeError):
                message = 'non-JSON response omitted'
            raise RuntimeError('GitHub API ' + ('POST ' if body is not None else 'GET ') +
                               path + ' HTTP ' + str(error.code) + ': ' + str(message)[:240]) from None

    def download(self, entry, path):
        endpoint = self.prefix + '/actions/artifacts/' + str(entry['artifact_id']) + '/zip'
        try:
            with self.no_redirect.open(urllib.request.Request(endpoint, headers=self.headers), timeout=60):
                raise ValueError('Expected a signed artifact download redirect')
        except urllib.error.HTTPError as error:
            if error.code != 302:
                raise
            location = error.headers['Location']
        parsed = urllib.parse.urlsplit(location)
        require(parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.password,
                'Invalid signed artifact location')
        # New unauthenticated request: never forward the GitHub token.
        count = 0
        with urllib.request.urlopen(location, timeout=60) as response, path.open('xb') as output:
            while block := response.read(1024 * 1024):
                count += len(block)
                require(count <= entry['expected_bytes'], 'Artifact exceeds pinned byte count')
                output.write(block)
        require(count == entry['expected_bytes'], 'Truncated artifact download')

    def lineage(self, ancestor, descendant):
        relation = self.api('/compare/' + ancestor + '...' + descendant)
        require(relation.get('status') in ('ahead', 'identical') and
                relation.get('base_commit', {}).get('sha') == ancestor and
                relation.get('merge_base_commit', {}).get('sha') == ancestor,
                'Commit is not in confirmed V1 ancestry')

    def find_release(self):
        for page in range(1, 11):
            releases = self.api(f'/releases?per_page=100&page={page}')
            matches = [row for row in releases if row['tag_name'] == TAG]
            require(len(matches) <= 1, 'Duplicate recovery release')
            if matches:
                return matches[0]
            if len(releases) < 100:
                return None
        raise ValueError('Release paging limit exceeded')

    def upload(self, release, path, known):
        # Recheck the draft immediately before each possible mutation.
        current = self.api('/releases/' + str(release['id']))
        validate_draft(current)
        require(current['target_commitish'] == release['target_commitish'], 'Recovery anchor changed')
        wanted = 'sha256:' + digest(path)
        if path.name in known:
            asset = known[path.name]
        else:
            upload = current['upload_url'].split('{', 1)[0]
            parsed = urllib.parse.urlsplit(upload)
            require(parsed.scheme == 'https' and parsed.hostname == 'uploads.github.com' and
                    parsed.path == '/repos/' + REPOSITORY + '/releases/' + str(release['id']) + '/assets' and
                    not parsed.username and not parsed.password and not parsed.query,
                    'Unexpected release upload namespace')
            headers = dict(self.headers)
            headers['Content-Type'] = 'application/zip' if path.suffix == '.zip' else 'application/json'
            url = upload + '?' + urllib.parse.urlencode({'name': path.name})
            with self.no_redirect.open(urllib.request.Request(url, data=path.read_bytes(), headers=headers), timeout=60) as response:
                asset = json.load(response)
        require(asset.get('name') == path.name and asset.get('size') == path.stat().st_size and asset.get('digest') == wanted,
                'Existing or uploaded release asset does not match verified bytes')
        return {'id': asset['id'], 'name': path.name, 'bytes': asset['size'], 'sha256': wanted[7:]}


def validate_draft(release):
    require(release.get('draft') is True and release.get('tag_name') == TAG and
            release.get('name') == RELEASE_NAME and
            re.fullmatch(r'[0-9a-f]{40}', release.get('target_commitish', '')),
            'Refusing published or unrelated release')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-local', type=Path, metavar='WORKSPACE_ROOT',
                        help='Read only: verify the five recovered archives below this workspace; no network or writes')
    args = parser.parse_args()
    inventory_path = GRAVITY / 'qa/v1_extended_recovery_inventory.json'
    if args.verify_local is not None:
        entries = load_inventory(inventory_path)
        root = args.verify_local.resolve(strict=True)
        verified = []
        for entry in entries:
            path = root / entry['archive']
            require(path.resolve(strict=True).is_relative_to(root), 'Local archive escapes workspace')
            verified.append(verify_archive(path, entry))
        print(json.dumps({'status': 'READ_ONLY_FIVE_LEGACY_ARCHIVES_VERIFIED_NOT_NATIVE_PASS',
                          'archives': verified, 'network_calls': 0, 'files_written': 0}))
        return
    request = json.loads((GRAVITY / 'render-request.json').read_text())
    if request.get('archive_recovered_v1') is not True:
        print(json.dumps({'recovered_v1_archive': 'SKIPPED_NOT_REQUESTED'}))
        return
    entries = load_inventory(inventory_path)
    require(request.get('authorized') is True, 'Current request is not authorized')
    require(os.environ.get('GITHUB_ACTIONS') == 'true', 'Archive writes require the authorized GitHub workflow')
    require(os.environ.get('GITHUB_REPOSITORY') == REPOSITORY, 'Recovery is confined to the original repository')
    run = os.environ['GITHUB_RUN_ID']; commit = os.environ['GITHUB_SHA']
    require(run.isdigit() and re.fullmatch(r'[0-9a-f]{40}', commit), 'Invalid workflow identity')
    github = GitHub(os.environ['GH_TOKEN'])
    github.lineage(STAGING_COMMIT, V1_COMMIT)
    with tempfile.TemporaryDirectory(prefix='gravity-v1-legacy-preservation-') as folder:
        folder = Path(folder); verified = []; paths = []
        for entry in entries:
            metadata = github.api('/actions/artifacts/' + str(entry['artifact_id']))
            validate_metadata(metadata, entry)
            github.lineage(entry['source_commit'], STAGING_COMMIT)
            path = folder / entry['asset_name']
            github.download(entry, path)
            verified.append(verify_archive(path, entry)); paths.append(path)
        # All five archives are verified before any release is created.
        release = github.find_release()
        if release is None:
            # The tag identifies this preservation operation. Original source
            # commits stay pinned per archive and in the manifest. Use this
            # authorized workflow commit as the recovery anchor, as with native
            # checkpoints; do not ask the workflow token to tag an older workflow
            # revision it is not authorized to modify.
            release = github.api('/releases', {'tag_name': TAG, 'target_commitish': commit,
                'name': RELEASE_NAME,
                'body': 'Five recovered historical V1 staging artifacts, bound to their original commits and member hashes.\n\n'
                        'The historical INK_STAGE renderer used Cairo/PIL; these archives preserve source controls and evidence, '
                        'not a native Blender quality PASS. No reference video, comparison media, source audio or account data '
                        'is included. This draft must remain separate from native render checkpoints.',
                'draft': True, 'prerelease': True, 'make_latest': 'false'})
        validate_draft(release)
        github.lineage(V1_COMMIT, release['target_commitish'])
        existing = github.api('/releases/' + str(release['id']) + '/assets?per_page=100')
        require(len(existing) < 100, 'Release asset paging required')
        allowed = {entry['asset_name'] for entry in entries} | {MANIFEST_NAME}
        require(all(asset['name'] in allowed for asset in existing), 'Recovery release contains unrelated assets')
        require(len({asset['name'] for asset in existing}) == len(existing), 'Duplicate release asset names')
        known = {asset['name']: asset for asset in existing}
        assets = [github.upload(release, path, known) for path in paths]
        manifest = {'schema': 'gravity.v1.legacy-preservation.v1',
                    'status': 'DRAFT_LEGACY_PRESERVATION_NOT_NATIVE_OR_FINAL_APPROVAL',
                    'repository': REPOSITORY, 'v1_baseline_commit': V1_COMMIT,
                    'recovery_anchor_commit': release['target_commitish'],
                    'confirmed_staging_ancestor': STAGING_COMMIT, 'release_id': release['id'],
                    'tag': TAG, 'archives': verified, 'archive_assets': assets,
                    'reference_media_included': False, 'account_data_included': False,
                    'native_visual_pass': False, 'final_approved_frames': 0}
        manifest_path = folder / MANIFEST_NAME
        manifest_path.write_bytes(json_bytes(manifest))
        assets.append(github.upload(release, manifest_path, known))
        validate_draft(github.api('/releases/' + str(release['id'])))
        result = {'schema': 'gravity.v1.recovered-archive-receipt.v1',
                  'status': 'DRAFT_RECOVERED_V1_LEGACY_ARCHIVES_VERIFIED_NOT_NATIVE_PASS',
                  'release_id': release['id'], 'release_url': release['html_url'], 'tag': TAG,
                  'workflow_run_id': run, 'workflow_commit': commit, 'v1_baseline_commit': V1_COMMIT,
                  'recovery_anchor_commit': release['target_commitish'],
                  'assets': assets, 'reference_media_included': False, 'native_visual_pass': False}
        (GRAVITY / 'recovered-v1-archive.json').write_bytes(json_bytes(result))
        print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except urllib.error.HTTPError as error:
        raise SystemExit('GitHub legacy preservation HTTP failure ' + str(error.code)) from None
