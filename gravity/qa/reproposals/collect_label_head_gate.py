"""Collect actual N2 label frames; raster work is only QA comparison."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw

R=Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--variant',choices=('n2','n3'),default='n2');variant=parser.parse_args().variant
    snapshot=R/f'outputs/source-snapshots/head-r11{variant}'
    frozen=json.loads((snapshot/'SOURCE_FREEZE.json').read_text())
    out=R/f'outputs/compare-head-r11{variant}';out.mkdir(parents=True,exist_ok=True)
    records=[]
    for frame in (8098,8096,8117):
        native=R/f'outputs/local-head-r11{variant}/frame_{frame:06d}.png'
        if not native.exists():continue
        ref=R/f'private_reference/qa/r08_motion/SOURCE_F{frame:06d}.png'
        prior=R/f'outputs/local-head-r11d/frame_{frame:06d}.png'
        label='D / OLD LABEL'
        if variant=='n3':
            prior=R/f'outputs/local-head-r11n2/frame_{frame:06d}.png';label='N2 / PRIOR LABEL'
        elif frame==8096:
            prior=R/f'outputs/local-r11n-zero/frame_{frame:06d}.png';label='N / OLD GEOMETRY'
        receipt=snapshot/f"outputs/native-{frozen['source_sha256'][:16]}/F{frame:06d}.json"
        record=json.loads(receipt.read_text())
        assert record['source_sha256']==frozen['source_sha256']
        assert record['png_sha256']==sha(native)
        assert record['image_backed_inputs']==0 and record['external_reference_images']==0
        images=[Image.open(p).convert('RGB') for p in (ref,prior,native)]
        for name,box,scale in [('LABEL',(850,335,997,430),3),('CONTEXT',(810,260,1250,620),1)]:
            crops=[im.crop(box) for im in images];w,h=crops[0].size
            board=Image.new('RGB',(w*scale*3,h*scale+28),'#111624');draw=ImageDraw.Draw(board)
            for i,crop in enumerate(crops):
                board.paste(crop.resize((w*scale,h*scale),Image.Resampling.NEAREST),(i*w*scale,28))
                draw.text((i*w*scale+6,8),f'{["SOURCE",label,variant.upper()+" / NOT FINAL"][i]} F{frame:06d}',fill='white')
            board.save(out/f'{name}_F{frame:06d}.png')
        records.append({'frame':frame,'png_sha256':sha(native),'receipt':str(receipt.relative_to(R)),
                        'receipt_sha256':sha(receipt),'blend_sha256':sha(receipt.with_suffix('.blend')),
                        'build_seconds':record['build_seconds'],'render_seconds':record['render_seconds'],
                        'mesh_objects':record['mesh_objects'],'image_backed_inputs':0,'baseline':label})
    report={'status':'ACTUAL_EVIDENCE_COLLECTED_REQUIRES_VISUAL_REVIEW','source_sha256':frozen['source_sha256'],
            'actuals':records,'temporal_shift_frames':0,'crop_rescale':'Uniform nearest-neighbor for inspection; no spatial realignment.',
            'limit':('8096 N baseline uses old head field and FXM, whereas N2 retains D and FXK. Label ROI comparison is useful; outside whole-frame identity is not claimed.' if variant=='n2' else 'N2 baseline and N3 differ only in source-timed label functions. Pixel support still requires actual verification.')}
    (out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'frames':[v['frame'] for v in records],'source_sha256':frozen['source_sha256']}))


if __name__=='__main__':main()
