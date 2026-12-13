"""Reproduce the isolated candidate from the preserved R10E room + helper."""
from pathlib import Path
import hashlib,re

HERE=Path(__file__).resolve().parent
baseline=HERE.parent/'room_r10e/room_native.py'
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='1a014e2a153cbb2c3538ba74c4e5f0f1f3309e31e8c708b687667178d9f5a4d6'
source=baseline.read_text();helpers=(HERE/'pigment.py').read_text()
for name in ['VERSION','DIAGONAL','FRONT_ARC','LONG_DIAGONAL','UNDERLAY_DIVISIONS','polyline','make_group','apply','_point','_linear']:
    helpers=re.sub(r'\b'+re.escape(name)+r'\b','_floor_mark_'+name.lower().lstrip('_'),helpers)
anchor='def draw_room(p):';assert source.count(anchor)==1
source=source.replace(anchor,helpers+'\n\n'+anchor)
anchor='    diagonal=[626,337,(614,357,604,372,596,389),';assert source.count(anchor)==1
source=source.replace(anchor,"    floor_marks_first=p._draw_count if hasattr(p,'_draw_count') else 0\n"+anchor)
anchor='    # The feet sit in a real irregular, shallow depression.';assert source.count(anchor)==1
source=source.replace(anchor,"    if hasattr(p,'_materials'):\n        _floor_mark_apply(p,floor_fill,floor_marks_first,p._draw_count)\n\n"+anchor)
(HERE/'room_native.py').write_text(source)
print('candidate',hashlib.sha256(source.encode()).hexdigest())
