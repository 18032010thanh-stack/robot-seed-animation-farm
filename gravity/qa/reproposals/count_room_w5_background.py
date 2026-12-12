"""Reproduce the frozen W5 canonical background count, without rendering.

blender -b -t 3 --python-exit-code 1 --python qa/reproposals/count_room_w5_background.py -- --project-root . --snapshot outputs/source-snapshots/room-r10w5
The optional report path must not already exist. build_scene.main is never run.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[2])
parser.add_argument('--snapshot',type=Path,default=Path('outputs/source-snapshots/room-r10w5'))
parser.add_argument('--report',type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
root=args.project_root.resolve()
p=args.snapshot if args.snapshot.is_absolute() else root/args.snapshot
if args.report and args.report.exists():raise FileExistsError('Refuse to overwrite report')
assert hashlib.sha256((p/'room_native.py').read_bytes()).hexdigest()=='e7a39c2db74f016ad84cd14f5e91f369f5215efa63d8aaeaa487bc83abfb687e'
sys.path.insert(0,str(p))
import build_scene
import bpy
cfg=json.loads((p/'render_config.json').read_text())
s,stats=build_scene.build(8098,cfg,background_only=True)
meshes=[o for o in s.objects if o.type=='MESH']
order=sorted(int(o.get('canvas_order',-1)) for o in meshes)
assert order==list(range(1,len(meshes)+1))
assert stats['external_reference_images']==0 and stats['image_backed_inputs']==0
record={'frame':8098,'render_called':False,'background_meshes':len(meshes),'canvas_order_consecutive':True,'stats':stats,'source_sha256_no_cache':build_scene.source_id(False),'source_files':{name:hashlib.sha256((p/name).read_bytes()).hexdigest() for name in ('room_native.py','native_canvas.py','build_scene.py','render_config.json','head_native.py','legacy_contours/tools2.py')},'scope':'Frozen W5 canonical room producer; build-only structural count for strict cache guard, not graphics PASS.'}
if args.report:
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(record,indent=2)+'\n')
print('BACKGROUND_GEOMETRY '+json.dumps(record))
