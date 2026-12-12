"""Source/G/G2 exact-frame boards, reusing already verified source PNGs."""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib
import json
import shutil
import sys
import numpy as np

B = Path(__file__).resolve().parents[2]
F = int(sys.argv[1])
OUT = B / 'outputs/compare-r11-cloth-g2'
OUT.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
src = B / f'private_reference/qa/r08_motion/SOURCE_F{F:06}.png'
sm = json.loads((B/'private_reference/qa/r08_motion_independent/manifest.json').read_text())
assert sha(src) == sm['source_frame_sha256'][str(F)]
snapshot = B/'outputs/source-snapshots/wide-r11-cloth-g2'
snap = json.loads((snapshot/'SNAPSHOT_MANIFEST.json').read_text())
sid = snap['source_sha256']
actual = B/f'outputs/local-r11-cloth-g2/frame_{F:06}.png'
receipt = snapshot/f'outputs/native-{sid[:16]}/F{F:06}.json'
r = json.loads(receipt.read_text())
assert r['source_sha256'] == sid and r['png_sha256'] == sha(actual)
assert r['external_reference_images'] == 0 and r['native_cache_identity'] == snap['cache_identity']
for name, h in snap['files'].items():
    assert sha(snapshot/name) == h
if F == 8058:
    baseline = B/f'outputs/local-r11-cloth-g/frame_{F:06}.png'
    br = B/f'outputs/source-snapshots/wide-r11-cloth-g/outputs/native-b085c6b6146d2b11/F{F:06}.json'
    baseline_label = 'G frozen'
else:
    baseline = B/f'outputs/local-r11-integrated/frame_{F:06}.png'
    br = B/f'outputs/source-snapshots/wide-r11-integrated-a/outputs/native-b1947dd45b1cce46/F{F:06}.json'
    baseline_label = 'R11 frozen'
assert json.loads(br.read_text())['png_sha256'] == sha(baseline)
imgs = [Image.open(p).convert('RGB') for p in (src, baseline, actual)]
assert all(im.size == (1920,1080) for im in imgs)
shutil.copy2(src, OUT/f'REFERENCE_F{F:06}.png')
made = []
for name, box, scale in (
    ('BODY',(748,430,1218,735),1),
    ('FEET',(772,630,1054,729),2),
    ('FRONT',(810,472,1110,690),2),
    ('FRONT_DETAIL',(824,520,1000,650),3),
):
    w,h = (box[2]-box[0])*scale,(box[3]-box[1])*scale
    board=Image.new('RGB',(3*w,h+28),(15,20,30));draw=ImageDraw.Draw(board)
    for j,(im,label) in enumerate(zip(imgs,('SOURCE',baseline_label,'G2 | shade/crease only'))):
        draw.text((j*w+4,6),f'F{F:06} {label}',fill='white')
        board.paste(im.crop(box).resize((w,h),Image.Resampling.NEAREST),(j*w,28))
    p=OUT/f'{name}_F{F:06}.png';board.save(p)
    made.append({'path':str(p.relative_to(B)),'sha256':sha(p),'crop_native_xyxy':box,'scale':scale})
full=Image.new('RGB',(1920,568),(15,20,30));draw=ImageDraw.Draw(full)
for j,(im,label) in enumerate(zip((imgs[0],imgs[2]),('SOURCE','BLENDER G2'))):
    draw.text((j*960+4,6),f'F{F:06} {label} | exact time {F/30:.6f}s',fill='white')
    full.paste(im.resize((960,540),Image.Resampling.LANCZOS),(j*960,28))
full.save(OUT/f'COMPARE_F{F:06}.png')
delta=np.abs(np.array(imgs[1]).astype(int)-np.array(imgs[2]).astype(int))
mask=np.ones(delta.shape[:2],bool);mask[472:690,810:1110]=False
locality={'excluded_native_roi':[810,472,1110,690],
    'outside_max_RGB_delta':int(delta[mask].max()),
    'outside_nonzero_rgb_values':int(np.count_nonzero(delta[mask])),
    'outside_mae':float(delta[mask].mean())}
mp=OUT/'manifest.json'
m=json.loads(mp.read_text()) if mp.exists() else {
    'source_sha256':sid,'character_G2_sha256':snap['character_G2_sha256'],
    'cache_identity':snap['cache_identity'],'frames':[],
    'note':'Exact source/global frame, no alignment/retiming. Cached source SHA verified.8058 compares frozenG; late keys compare frozenR11 because known G defect was not rendered again. All share W5 native cache.'}
assert m['source_sha256']==sid and not any(z['frame']==F for z in m['frames'])
m['frames'].append({'frame':F,'source_png_sha256':sha(src),'baseline':baseline_label,
    'baseline_png_sha256':sha(baseline),'native_G2_png_sha256':sha(actual),
    'native_receipt':str(receipt.relative_to(B)),'native_receipt_sha256':sha(receipt),
    'comparisons':made,'actual_pixel_locality':locality,'reviewed':False})
mp.write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps({'receipt':{k:r[k] for k in ('frame','samples','build_seconds','render_seconds','mesh_objects','external_reference_images','source_sha256','png_sha256')},'locality':locality}))
