"""Run isolated RISE R12 art through the retained V1 native renderer.

Build-only is available for geometry/animation validation. Actual image
rendering retains build_volume's GitHub Actions guard without modification.
"""
import hashlib
import importlib.util
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT),str(ROOT/'legacy_contours')]
VERSION='GRAVITY_V1_RISE_R12_NECK_CONTACT_NATIVE_1'
RISK_FRAMES=(8058,8066,8070,8098,8099,8107,8108)


def source_paths():
    paths=list((ROOT/'volumetric').glob('*.py'))
    paths+=[ROOT/n for n in ('build_volume.py','prepare_garment.py',
        'native_canvas.py','room_native.py','head_native.py','character_native.py',
        'rise_head_track.py','contact_native.py','rise_fx.py','render_config.json')]
    paths+=list((ROOT/'legacy_contours').glob('*.py'))
    paths += [HERE/'character_native.py',Path(__file__)]
    return sorted(set(paths))


def source_closure():
    return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in source_paths()}


def source_id():
    digest=hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b'\0');digest.update(path.read_bytes())
    return digest.hexdigest()


def load():
    """Choose the candidate before any retained drawing module imports it."""
    import native_canvas
    sys.modules['ink']=native_canvas
    existing=sys.modules.get('character_native')
    if existing is not None and Path(existing.__file__).resolve()!=HERE/'character_native.py':
        raise RuntimeError('RISE candidate requires a fresh isolated Blender process')
    spec=importlib.util.spec_from_file_location('character_native',HERE/'character_native.py')
    art=importlib.util.module_from_spec(spec);sys.modules['character_native']=art
    spec.loader.exec_module(art)
    import build_volume as driver
    from volumetric import illustration
    if illustration.draw_character is not art.draw_character:
        raise RuntimeError('Retained illustration did not bind the isolated candidate')
    illustration.VERSION=VERSION
    illustration.source_identity=source_closure
    driver.source_id=source_id
    original_build=illustration.build_frame
    def build_frame(*args,**kwargs):
        state=original_build(*args,**kwargs)
        state['receipt'].update({
            'version':VERSION,
            'source_art_lineage':'V1 R10E preserved + R11 shared shoulder + R12 native head-contact occlusion',
            'source_art_correction_receipt':'research/rise_r12_neck_contact/native_receipt.json',
            'isolated_art_candidate':'research/rise_r12_neck_contact/character_native.py',
            'shared_section_owner':'body_support_neck_front_shoulder',
            'per_frame_warm_intensity_keys':False,
            'source_closure':source_closure()})
        for obj in state['objects']:
            obj['gravity_source_art_module']='research/rise_r12_neck_contact/character_native.py'
            obj['gravity_source_art_lineage']=state['receipt']['source_art_lineage']
        return state
    illustration.build_frame=build_frame
    return driver,art,illustration


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if '--shot' not in args or args[args.index('--shot')+1]!='rise':
        raise ValueError('Isolated R12 entry is RISE only')
    if '--art-profile' not in args or args[args.index('--art-profile')+1]!='hybrid_rise':
        raise ValueError('R12 requires retained native hybrid RISE art')
    driver,art,illustration=load()
    driver.main()
