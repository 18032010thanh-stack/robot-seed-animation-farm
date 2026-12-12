"""Collect actual far-sleeve H3 frames using the existing comparison tool."""
import hashlib,json,shutil,sys
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from compare import still

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    out=ROOT/'outputs/compare-r11-sleeve-h3';out.mkdir(parents=True,exist_ok=True)
    snap=ROOT/'outputs/source-snapshots/wide-r11-sleeve-h3'
    frozen=json.loads((snap/'SOURCE_FREEZE.json').read_text());sid=frozen['source_sha256'];records=[]
    for f in (8058,8098,8117):
        native=ROOT/f'outputs/local-r11-sleeve-h3/frame_{f:06d}.png'
        if not native.exists():continue
        ref=ROOT/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png'
        baseline=ROOT/f'outputs/local-r11-integrated/frame_{f:06d}.png'
        rp=snap/f'outputs/native-{sid[:16]}/F{f:06d}.json';r=json.loads(rp.read_text())
        assert r['source_sha256']==sid and r['png_sha256']==sha(native) and r['external_reference_images']==0
        shutil.copyfile(ref,out/f'REFERENCE_F{f:06d}.png');still(Path('already_extracted'),native,f,out)
        ims=[Image.open(p).convert('RGB') for p in (ref,baseline,native)]
        box=(1040,470 if f==8058 else 520,1230,620 if f==8058 else 680)
        w,h=box[2]-box[0],box[3]-box[1]
        board=Image.new('RGB',(w*12,h*4+30),'#111624');d=ImageDraw.Draw(board)
        for i,im in enumerate(ims):
            board.paste(im.crop(box).resize((w*4,h*4),Image.Resampling.NEAREST),(i*w*4,30))
            d.text((i*w*4+5,8),f'{["SOURCE","R11 BASELINE","SLEEVE H3 / NOT FINAL"][i]} F{f:06d}',fill='white')
        bp=out/f'SLEEVE_F{f:06d}.png';board.save(bp)
        a,b=np.asarray(ims[1]).astype(int),np.asarray(ims[2]).astype(int);delta=np.abs(a-b);outside=np.ones(a.shape[:2],bool);outside[box[1]:box[3],box[0]:box[2]]=False
        yy,xx=np.where((delta.max(axis=2)>0)&outside)
        records.append({'frame':f,'png_sha256':sha(native),'receipt':str(rp.relative_to(ROOT)),'receipt_sha256':sha(rp),'blend_sha256':sha(rp.with_suffix('.blend')),'build_seconds':r['build_seconds'],'render_seconds':r['render_seconds'],'mesh_objects':r['mesh_objects'],'external_reference_images':r['external_reference_images'],'native_cache_identity':r['native_cache_identity'],'native_cache_sha256':r['native_cache_sha256'],'comparison':str(bp.relative_to(ROOT)),'comparison_sha256':sha(bp),'roi':box,'outside_changed_rgb_pixels':len(xx),'outside_max_rgb':delta[outside].max(axis=0).tolist(),'outside_changed_bbox':None if len(xx)==0 else [int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]})
    manifest={'status':'ACTUAL_COLLECTED_VISUAL_REVIEW_REQUIRED','source_sha256':sid,'source_commit_baseline':'a1adb472145b183bcd09d53e55674460f772e8d0','candidate':'qa/reproposals/character_r11_sleeve_h3.py','candidate_sha256':sha(ROOT/'qa/reproposals/character_r11_sleeve_h3.py'),'records':records,'temporal_shift_frames':0,'reference_scene_inputs':0,'visual_pass':False}
    (out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'frames':[x['frame'] for x in records],'source':sid}))
if __name__=='__main__':main()
