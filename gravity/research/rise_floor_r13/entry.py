"""Run one floor-mark candidate with byte-identical frozen R11 actor art."""
import hashlib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ART = ROOT/'research/rise_r11_art/character_native.py'
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT/'legacy_contours')]
VERSION = 'GRAVITY_V1_RISE_FLOOR_R13_NATIVE_1'
RISK_FRAMES = (8058, 8098, 8117)


def source_paths():
    paths = list((ROOT/'volumetric').glob('*.py'))
    paths += [ROOT/n for n in ('build_volume.py', 'prepare_garment.py',
        'native_canvas.py', 'room_native.py', 'head_native.py', 'character_native.py',
        'rise_head_track.py', 'contact_native.py', 'rise_fx.py', 'render_config.json')]
    paths += list((ROOT/'legacy_contours').glob('*.py'))
    paths += [ART, HERE/'floor_marks.py', Path(__file__)]
    return sorted(set(paths))


def source_closure():
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in source_paths()}


def source_id():
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()


def load_module(name, path):
    if name in sys.modules:
        raise RuntimeError('Floor candidate requires a fresh native Blender process: '+name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load():
    import native_canvas
    sys.modules['ink'] = native_canvas
    room = load_module('room_native', HERE/'floor_marks.py')
    art = load_module('character_native', ART)
    import build_volume as driver
    from volumetric import illustration
    if illustration.draw_character is not art.draw_character:
        raise RuntimeError('Frozen R11 actor not selected')
    illustration.VERSION = VERSION
    illustration.source_identity = source_closure
    driver.source_id = source_id
    original_build = illustration.build_frame

    def build_frame(*args, **kwargs):
        state = original_build(*args, **kwargs)
        state['receipt'].update({
            'version': VERSION,
            'source_art_lineage': 'Frozen R11 actor; isolated R13 static native floor marks',
            'isolated_art_candidate': 'research/rise_r11_art/character_native.py',
            'isolated_floor_candidate': 'research/rise_floor_r13/floor_marks.py',
            'actor_camera_hem_modified': False,
            'floor_light_basin_cracks_modified': False,
            'external_reference_images': 0,
            'source_closure': source_closure()})
        return state

    illustration.build_frame = build_frame
    return driver, art, illustration, room


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if '--shot' not in args or args[args.index('--shot')+1] != 'rise':
        raise ValueError('Floor R13 is RISE only')
    if '--art-profile' not in args or args[args.index('--art-profile')+1] != 'hybrid_rise':
        raise ValueError('Floor R13 requires the frozen native hybrid RISE actor')
    driver, art, illustration, room = load()
    driver.main()
