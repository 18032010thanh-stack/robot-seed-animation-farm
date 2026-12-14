"""Run retained RISE R12 native art under the current cloud-first policy.

The R12 art module and its frozen evidence stay untouched. This wrapper
adds the backend implementation and authorization note to a new source
closure, retaining every geometry, shader, sampling and camera setting.
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / 'legacy_contours')]
VERSION = 'GRAVITY_V1_RISE_CLOUD_R01_RETAINED_R12_NECK_CONTACT'
SOURCE_BASE_COMMIT = 'f81425d8b324f828488f6583bc0034423ad46e26'
RISK_FRAMES = (8058, 8066, 8098)
PARENT = ROOT / 'research/rise_r12_neck_contact/entry.py'
spec = importlib.util.spec_from_file_location('gravity_retained_r12_neck_entry', PARENT)
retained = importlib.util.module_from_spec(spec)
spec.loader.exec_module(retained)
_retained_paths = retained.source_paths


def source_paths():
    return sorted(set(_retained_paths() + [
        Path(__file__), ROOT / 'control/runtime/render_backend.py',
        ROOT / 'docs/CLOUD_EXECUTION_AUTHORIZATION_20261215.md',
    ]))


def source_closure():
    return {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in source_paths()}


def source_id():
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()


def assert_source_lock():
    frozen = json.loads((HERE / 'source_closure.json').read_text())
    if frozen['source_sha256'] != source_id() or frozen['paths'] != source_closure():
        raise RuntimeError('Cloud RISE source changed after freezing the runtime closure')


def load():
    assert_source_lock()
    retained.VERSION = VERSION
    retained.source_paths = source_paths
    driver, art, illustration = retained.load()
    driver.source_id = source_id
    illustration.source_identity = source_closure
    return driver, art, illustration


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    if '--shot' not in args or args[args.index('--shot') + 1] != 'rise':
        raise ValueError('The cloud R01 entry is restricted to the RISE shot')
    if '--art-profile' not in args or args[args.index('--art-profile') + 1] != 'hybrid_rise':
        raise ValueError('Cloud R01 retains the native R12 hybrid RISE art')
    driver, art, illustration = load()
    driver.main()
