"""Private same-frame R10D/source/R10M crops; no render or image shader input."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

GRAVITY=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GRAVITY/'tools'))
import compare

CROPS={'HEAD':(890,190,1240,580),'CLOTH':(740,425,1220,720),
       'CONTACT':(650,620,1200,825),'BACK_BANK':(700,620,1090,725)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True)
    ap.add_argument('--frame',type=int);args=ap.parse_args();w=args.workspace
    out=w/'private_qa/r10d_pairs';inputs=json.loads((out/'INPUTS.json').read_text())
    verified=json.loads((GRAVITY/'qa/r10d_native_outputs_verified.json').read_text())
    native_rows={row['frame']:row for row in verified['frames']}
    font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:font=ImageFont.truetype(font_path,17)
    except OSError:font=ImageFont.load_default()
    results=[]
    for row in inputs['rows']:
        frame=row['frame']
        if frame not in native_rows or (args.frame is not None and frame!=args.frame):continue
        source=Path(row['source_path']);baseline=Path(row['baseline_path'])
        actual=w/native_rows[frame]['path']
        assert compare.digest(source)==row['source_sha256']
        assert compare.digest(baseline)==row['baseline_sha256']
        assert compare.digest(actual)==native_rows[frame]['sha256']
        ref=out/f'REFERENCE_F{frame:06d}.png'
        if not ref.exists():os.link(source,ref)
        else:assert compare.digest(ref)==row['source_sha256']
        compare.still(w/'inputs/YTSave.to_YouTube_Media_JjM6StimdM4_What-If-You-Grew-Up-in-100x-Gravity_001_1080p.mp4',actual,frame,out)
        images=[Image.open(p).convert('RGB') for p in (source,baseline,actual)]
        assert all(im.size==(1920,1080) for im in images)
        for label,box in CROPS.items():
            parts=[im.crop(box) for im in images];width,height=parts[0].size
            board=Image.new('RGB',(width*3,height+46),'#111624');draw=ImageDraw.Draw(board)
            for index,(name,part) in enumerate(zip(('PRIVATE SOURCE','R10M BASELINE','R10D ACTUAL'),parts)):
                draw.text((index*width+8,7),f'{name} F{frame}',font=font,fill='white')
                board.paste(part,(index*width,46))
            target=out/f'{label}_TRIPLE_F{frame:06d}.png';board.save(target)
            results.append({'frame':frame,'region':label,'native_pixel_crop':list(box),
                           'path':str(target.relative_to(w)),'sha256':compare.digest(target)})
    manifest={'schema':'gravity.r10d-private-key-comparison.v1',
       'status':'PRIVATE_ANALYTICAL_COMPARISONS_NOT_RENDER_OUTPUTS',
       'temporal_shift_frames':0,'resize':False,'source_run':verified['run'],
       'source_commit':verified['commit'],'source_sha256':verified['source_sha256'],
       'input_manifest_sha256':compare.digest(out/'INPUTS.json'),'crops':results,
       'comparison_method':'Reused tools/compare.py same-frame still, plus raw-pixel region crops with source/R10M/R10D labels.',
       'reference_pixels_in_runtime':0,'render_calls':0,'G1':False,'G2':False,'G3':False}
    (out/'COMPARISONS.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'frames':sorted({r['frame'] for r in results}),'crop_count':len(results),'private_path':str(out)},indent=2))


if __name__=='__main__':main()
