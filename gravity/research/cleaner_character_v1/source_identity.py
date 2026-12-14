"""Complete source identity, usable without Blender."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]

def source_identity():
    paths={'native_canvas.py','volumetric/__init__.py','volumetric/materials.py',
           'volumetric/character.py','rise_head_track.py'}
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    digest=hashlib.sha256();files={}
    for relative in sorted(paths):
        raw=(GRAVITY/relative).read_bytes();digest.update(relative.encode());digest.update(b'\0');digest.update(raw)
        files[relative]=hashlib.sha256(raw).hexdigest()
    return digest.hexdigest(),files

if __name__=='__main__':print(source_identity()[0])
