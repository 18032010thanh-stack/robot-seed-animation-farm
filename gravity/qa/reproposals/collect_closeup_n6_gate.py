"""Collect the authorized actual N6 frame8137 and8126 gates using existing compare.still."""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.compare import still

frame=int(sys.argv[1])
if frame not in (8126,8137):raise ValueError('Only actual8137 and8126 are authorized N6 gates')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
snap=ROOT/'outputs/source-snapshots/insert-r06n6'
spec=json.loads((snap/'SNAPSHOT_MANIFEST.json').read_text())
for name,digest in spec['files'].items():assert sha(snap/name)==digest,name
source=spec['source_sha256'];producer=snap/'outputs'/('native-insert-'+source[:16])
receipt=producer/f'F{frame:06d}.json';blend=producer/f'F{frame:06d}.blend'
rec=json.loads(receipt.read_text());assert rec['source_sha256']==source
native=ROOT/f'outputs/local-closeup-r06n6/frame_{frame:06d}.png'
assert rec['png_sha256']==sha(native)
assert rec['frame']==frame and rec['samples']==16 and rec['image_backed_inputs']==0
assert blend.is_file()
out=ROOT/'outputs/compare-closeup-r06n6';ref=out/f'REFERENCE_F{frame:06d}.png'
baseline='n3' if frame==8126 else 'n5'
old=ROOT/f'outputs/local-closeup-r06{baseline}/frame_{frame:06d}.png'
images=[Image.open(p).convert('RGB') for p in (ref,old,native)]
assert all(im.size==(1920,1080) for im in images)
still(ROOT/'private_reference/qa/source_8118_8143.mkv',native,frame,out)
try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except OSError:font=ImageFont.load_default()
crops={}
for name,box in {'HAND':(90,40,285,225),'FOREARM':(90,0,445,230),'RIGHT_PRESERVED':(625,0,865,250)}.items():
    parts=[im.crop(tuple(2*v for v in box)) for im in images]
    w,h=parts[0].size;board=Image.new('RGB',(w*3,h+28),(16,20,32));d=ImageDraw.Draw(board)
    for i,(label,part) in enumerate(zip(('SOURCE','ACTUAL '+baseline.upper(),'ACTUAL N6 | NOT FINAL'),parts)):
        board.paste(part,(w*i,28));d.text((w*i+6,6),f'{label} F{frame:06d}',font=font,fill='white')
    target=out/f'{name}_F{frame:06d}.png';board.save(target)
    crops[name]={'path':str(target.relative_to(ROOT)),'sha256':sha(target),'design_box':box,'rescaled':False}
samples=[]
points=((180,123),(210,110),(240,105),(270,95),(250,130),(350,80),(380,70),(252,208),(260,212)) if frame==8126 else ((160,30),(180,40),(180,60),(170,90),(180,110),(180,120),(250,195),(260,212))
for x,y in points:
    values=[list(im.getpixel((x*2,y*2))) for im in images]
    samples.append({'design_point':[x,y],'source_rgb':values[0],'baseline_name':baseline.upper(),'baseline_rgb':values[1],'N6_rgb':values[2]})
probe=out/f'POINTS_F{frame:06d}.json';probe.write_text(json.dumps({'diagnostic_not_quality_pass':True,'samples':samples},indent=2)+'\n')
def entry(p):return {'path':str(p.relative_to(ROOT)),'sha256':sha(p)}
record={'frame':frame,'source_sha256':source,'reference':entry(ref),'native':entry(native),
        'receipt':entry(receipt),'blend':entry(blend),
        'log':entry(ROOT/f'outputs/logs/insert-r06n6/F{frame:06d}.log'),
        'comparison':entry(out/f'COMPARE_F{frame:06d}.png'),'native_pixel_crops':crops,
        'diagnostic_points':entry(probe),'render_seconds':rec['render_seconds'],
        'mesh_objects':rec['mesh_objects'],'image_backed_inputs':0,'status':'NOT_REVIEWED'}
target=out/'ARTIFACT_MANIFEST.json'
manifest=json.loads(target.read_text()) if target.exists() else {'status':'N6_GATES_IN_PROGRESS_NOT_PASS','source_sha256':source,'frames':[]}
assert frame not in [v['frame'] for v in manifest['frames']]
manifest['frames'].append(record);target.write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'frame':frame,'png_sha256':sha(native),'blend_sha256':sha(blend),
                 'render_seconds':rec['render_seconds'],'mesh_objects':rec['mesh_objects'],
                 'image_inputs':0,'samples':samples},indent=2))
