"""Review real head-D frames; all raster operations below are QA-only."""
import hashlib
import json
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from compare import still


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    snapshot=ROOT/'outputs/source-snapshots/head-r11d'
    frozen=json.loads((snapshot/'SOURCE_FREEZE.json').read_text())
    output=ROOT/'outputs/compare-head-r11d'
    output.mkdir(parents=True,exist_ok=True)
    records=[]
    for frame in (8058,8098,8112,8117):
        native=ROOT/f'outputs/local-head-r11d/frame_{frame:06d}.png'
        if not native.exists():continue
        ref=ROOT/f'private_reference/qa/r08_motion/SOURCE_F{frame:06d}.png'
        prior=ROOT/f'outputs/local-head-r11b/frame_{frame:06d}.png'
        baseline_label='HEAD B'
        if frame==8112:
            prior=ROOT/f'outputs/github-r11/frames/frame_{frame:06d}.png'
            baseline_label='R11 CLOUD / OLD FIELD'
        receipt=snapshot/f"outputs/native-{frozen['source_sha256'][:16]}/F{frame:06d}.json"
        rec=json.loads(receipt.read_text())
        assert rec['source_sha256']==frozen['source_sha256'] and rec['png_sha256']==sha(native)
        assert rec['image_backed_inputs']==0 and rec['external_reference_images']==0
        shutil.copyfile(ref,output/f'REFERENCE_F{frame:06d}.png')
        still(Path('reference_already_extracted'),native,frame,output)
        images=[Image.open(p).convert('RGB') for p in (ref,prior,native)]
        cx,cy,rr={8058:(526.5,181.5,57),8098:(539.5,217.5,57.5),8112:(542.8147689167517, 221.2719419740487, 58.01378918209652),8117:(543.5,221.75,58.12)}[frame]
        curlbox=(round(2*(cx-8)),round(2*(cy-85)),round(2*(cx+30)),round(2*(cy-50)))
        for label,box in [('CURL',curlbox),('HEAD',(920,240,1230,650)),('LOWER_FACE',(960,430 if frame==8058 else 485,1180,545 if frame==8058 else 570))]:
            crops=[im.crop(box) for im in images];w,h=crops[0].size
            board=Image.new('RGB',(w*6,h*2+28),'#111624');draw=ImageDraw.Draw(board)
            for i,crop in enumerate(crops):
                board.paste(crop.resize((w*2,h*2),Image.Resampling.NEAREST),(i*w*2,28))
                draw.text((i*w*2+6,8),f'{["SOURCE",baseline_label,"HEAD D / NOT FINAL"][i]} F{frame:06d}',fill='white')
            board.save(output/f'{label}_F{frame:06d}.png')
        records.append({'frame':frame,'png_sha256':sha(native),'receipt':str(receipt.relative_to(ROOT)),
                        'receipt_sha256':sha(receipt),'blend_sha256':sha(receipt.with_suffix('.blend')),
                        'build_seconds':rec['build_seconds'],'render_seconds':rec['render_seconds'],
                        'mesh_objects':rec['mesh_objects'],'image_backed_inputs':0,'baseline_label':baseline_label})
    report={'status':'ACTUAL_EVIDENCE_COLLECTED_VISUAL_REVIEW_REQUIRED','source_sha256':frozen['source_sha256'],
            'actuals':records,'temporal_shift_frames':0,
            'limits':'HeadB baseline is direct at8058/8098/8117;8112 baseline is prior R11 cloud with the old head field/native background cache, not an isolated face-only comparison. Native curl and the recorded grit features are the only source changes. Metrics do not assign graphics or motion PASS.'}
    (output/'ARTIFACT_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'frames':[p['frame'] for p in records],'source_sha256':frozen['source_sha256']}))


if __name__=='__main__':
    main()
