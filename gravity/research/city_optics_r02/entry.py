"""Isolated optical change over frozen V1 plaza/actor; GitHub pictures only."""
from __future__ import annotations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))


def main():
    import bpy
    from research.city_plaza_actor_v1 import entry as driver
    from research.city_plaza_v1 import entry as environment_entry
    from research.city_optics_r02 import optics
    original = environment_entry.build_scene
    expected = {}

    def build_scene():
        scene, state, environment = original()
        expected['contract'] = optics.install(scene)
        expected['identity'] = optics.identity(scene)
        return scene, state, environment

    environment_entry.build_scene = build_scene
    driver.HERE = HERE
    driver.VERSION = 'GRAVITY_V1_CITY_OPTICS_R02'
    driver.main()
    replay = optics.identity(bpy.context.scene)
    if expected['identity'] != replay:
        raise RuntimeError('Native optical node graph changed after scene save/reopen')
    sid, closure = driver.source_identity()
    proof = dict(expected['contract'], source_sha256=sid,
                 native_graph_saved_replay_equal=True,
                 frozen_actor_environment_mesh_preservation=True,
                 G1=False, G2=False, G3=False)
    durable = ROOT / 'outputs' / ('volume-' + sid[:16])
    for p in durable.glob('F*.json'):
        row = json.loads(p.read_text())
        row['optical_correction'] = proof
        row['known_open'].append('R02 optical radiance/filter weights are unreviewed; all geometry and camera shortcomings remain.')
        p.write_text(json.dumps(row, indent=2) + '\n')
    if '--build-only' in sys.argv:
        (HERE / 'optical_native_receipt.json').write_text(json.dumps(proof, indent=2) + '\n')
    print('CITY_OPTICS_R02_PROOF', json.dumps(proof), flush=True)


if __name__ == '__main__':
    main()
