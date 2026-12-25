"""Put finished stills on one numbered sheet, so the user can say "change number 3".
  python3 scripts/sheet.py WORK/stills_done sheet.jpg [columns]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 2
files = sorted(glob.glob(os.path.join(src, 'still*.png')))
if not files: sys.exit('no still*.png in ' + src)
w, h = Image.open(files[0]).size; rows = (len(files) + cols - 1) // cols; sheet = Image.new('RGB', (cols * w, rows * h), (20, 20, 24))
font = None
for name in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial.ttf'):
    try: font = ImageFont.truetype(name, max(18, h // 14)); break
    except OSError: pass
if font is None:
    try: font = ImageFont.load_default(size=max(18, h // 14))
    except TypeError: font = ImageFont.load_default()
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im); s = h // 9; d.rectangle((0, 0, s, s), fill=(0, 0, 0)); d.text((s // 4, s // 8), str(i + 1), font=font, fill=(255, 230, 80))
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out, quality=88); print(out, len(files), 'pictures')
