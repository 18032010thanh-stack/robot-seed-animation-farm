"""Deterministic CPU fixture. Not a Blender performance benchmark."""
import argparse, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
p=argparse.ArgumentParser(); p.add_argument('--start',type=int,required=True); p.add_argument('--end',type=int,required=True); p.add_argument('--out',type=Path,required=True); p.add_argument('--palette',type=Path,required=True); p.add_argument('--fail-after',type=int); a=p.parse_args()
color=tuple(hashlib.sha256(a.palette.read_bytes()).digest()[:3]); a.out.mkdir(parents=True,exist_ok=True)
for f in range(a.start,a.end+1):
    if a.fail_after is not None and f>a.fail_after: raise SystemExit(4)
    im=Image.new('RGB',(320,180),color); d=ImageDraw.Draw(im); x=20+(f*7)%240
    d.rectangle((x,38,x+42,126),fill=(235,220,170)); d.ellipse((x+5,10,x+36,41),fill=(30,35,40)); d.text((7,155),str(f),fill='white')
    im.save(a.out/f'frame_{f:06d}.png')
