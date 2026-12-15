"""Identify authorized native render execution without impersonating a runner.

The current user instruction authorizes the available cloud runtime first,
with GitHub Actions as a fallback. The authorization note is preserved with
the source so receipts distinguish the new policy from older GitHub-only
snapshots. This module does not set or emulate GitHub environment variables.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import os
import re
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUTHORIZATION_NOTE = ROOT / 'docs/CLOUD_EXECUTION_AUTHORIZATION_20261215.md'
POLICY_VERSION = 'gravity-native-cloud-first-20261215'


def _commit(value):
    if value is None or value == '':
        return None
    if not re.fullmatch(r'[0-9a-f]{40}', value):
        raise ValueError('A source commit must be a complete 40-character Git SHA')
    return value


def resolve_backend(requested='auto', source_base_commit=None):
    """Return a truthful execution receipt for the authorized runtime."""
    if requested not in {'auto', 'cloud', 'github'}:
        raise ValueError('Unsupported native render backend: ' + requested)
    github = os.environ.get('GITHUB_ACTIONS') == 'true'
    if requested == 'github' and not github:
        raise RuntimeError('GitHub execution was selected outside GitHub Actions')
    backend = ('github' if github else 'cloud') if requested == 'auto' else requested
    if backend == 'cloud' and github:
        raise RuntimeError('A GitHub Actions runner must identify itself as github')
    authorization = {
        'policy': POLICY_VERSION,
        'note': AUTHORIZATION_NOTE.relative_to(ROOT).as_posix(),
        'sha256': hashlib.sha256(AUTHORIZATION_NOTE.read_bytes()).hexdigest(),
        'scope': 'native Blender; current stage 2; cloud first with GitHub fallback',
    }
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    source_base_commit = _commit(source_base_commit)
    if backend == 'github':
        actual_commit = _commit(os.environ.get('GITHUB_SHA'))
        run_id = os.environ.get('GITHUB_RUN_ID')
        repository = os.environ.get('GITHUB_REPOSITORY')
        if actual_commit is None or not run_id or not repository:
            raise RuntimeError('GitHub runner identity is incomplete')
        return {
            'backend': backend, 'commit': actual_commit, 'run_id': run_id,
            'github_run_id': run_id, 'github_repository': repository,
            'github_job': os.environ.get('GITHUB_JOB'),
            'source_base_commit': source_base_commit,
            'source_state': 'checked-out-GitHub-commit',
            'execution_started_utc': started, 'authorization': authorization,
        }
    # A materialized working tree may have no .git directory. In that case
    # preserve the locked base separately and use runtime closure hashes to
    # identify the executed, modified source; never claim it is committed.
    probe = subprocess.run(
        ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
        capture_output=True, text=True, check=False,
    )
    actual_commit = _commit(probe.stdout.strip()) if probe.returncode == 0 else None
    return {
        'backend': 'cloud', 'commit': actual_commit,
        'run_id': 'cloud-' + dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:10],
        'github_run_id': None, 'github_repository': None, 'github_job': None,
        'source_base_commit': source_base_commit,
        'source_state': 'working-tree-identified-by-runtime-closure',
        'execution_started_utc': started, 'authorization': authorization,
    }
