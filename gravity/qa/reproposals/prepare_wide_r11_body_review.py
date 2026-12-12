"""Exact R11/source crop sheets; preparation is not visual review."""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib
import json

B = Path(__file__).resolve().parents[2]
OUT = B/'private_reference/qa/r11_body_motion'
EXPECTED_COMMIT = 'a1adb472145b183bcd09d53e55674460f772e8d0'
EXPECTED_SOURCE = 'b1947dd45b1cce4630e62ef5575a32a6948f73d1a2fa1d57cbaa9d87cba0f4d3'
EXPECTED_RUN = '49035705925'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    techpath=B/'outputs/github-r11/TECHNICAL_VERIFICATION.json'
    tech=json.loads(techpath.read_text())
    assert tech['source_commit']==EXPECTED_COMMIT
    assert tech['source_sha256']==EXPECTED_SOURCE and str(tech['run_id'])==EXPECTED_RUN
    shpath=B/'private_reference/qa/r08_motion_independent/manifest.json'
    original=json.loads(shpath.read_text())
    records=[]
    for f in range(8058,8118):
        s=B/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png'
        n=B/f'outputs/github-r11/frames/frame_{f:06}.png'
        sh,nh=sha(s),sha(n)
        assert sh==original['source_frame_sha256'][str(f)]
        assert nh==tech['frame_png_sha256'][str(f)]
        with Image.open(s) as a,Image.open(n) as b:
            assert a.size==b.size==(1920,1080)
        records.append({'frame':f,'source_png_sha256':sh,'native_png_sha256':nh})
    OUT.mkdir(parents=True,exist_ok=True)
    assert not (OUT/'manifest.json').exists(),'Preserve existing review inputs; do not overwrite.'
    pages=[]
    def sheet(kind,frames,box,scale=1):
        w,h=(box[2]-box[0])*scale,(box[3]-box[1])*scale
        board=Image.new('RGB',(2*w,(h+25)*len(frames)),(15,20,30));draw=ImageDraw.Draw(board)
        for i,f in enumerate(frames):
            y=i*(h+25)
            draw.text((5,y+5),f'F{f:06} SOURCE | exact index',fill='white')
            draw.text((w+5,y+5),f'F{f:06} NATIVE R11 | a1adb47',fill='white')
            paths=(B/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png',
                   B/f'outputs/github-r11/frames/frame_{f:06}.png')
            for j,p in enumerate(paths):
                with Image.open(p) as im:
                    crop=im.convert('RGB').crop(box)
                board.paste(crop.resize((w,h),Image.Resampling.NEAREST),(j*w,y+25))
        path=OUT/f'{kind}_{frames[0]:06}_{frames[-1]:06}.png';board.save(path)
        pages.append({'kind':kind,'frames':frames,'path':str(path.relative_to(B)),
            'crop_native_xyxy':box,'scale':scale,'sha256':sha(path)})
    for first in range(8058,8118,4):sheet('BODY',list(range(first,first+4)),[748,430,1218,735])
    for first in range(8058,8118,6):sheet('FEET',list(range(first,first+6)),[772,606,1054,729],2)
    for frames in (list(range(8077,8082)),list(range(8082,8087))):
        sheet('HAND_TRANSITION',frames,[760,470,940,620],2)
    sheet('HAND_KEYS',[8058,8070,8098,8117],[760,460,940,620],2)
    manifest={'status':'INPUTS_VERIFIED_AWAIT_VISUAL_REVIEW','scope':[8058,8117],
        'source_commit':EXPECTED_COMMIT,'native_source_sha256':EXPECTED_SOURCE,'run_id':EXPECTED_RUN,
        'source_mp4_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
        'technical_verification_sha256':sha(techpath),
        'source_hash_baseline':str(shpath.relative_to(B)),'source_hash_baseline_sha256':sha(shpath),
        'spatial_registration':'none; identical original-pixel crops','temporal_shift_frames':0,
        'pages':pages,'frames':records,'normal_speed_playback_review':False,'audio_review':False}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Verified60 source/native SHA and dimensions; generated',len(pages),'unreviewed pages.')
    print('manifest',sha(OUT/'manifest.json'))


if __name__=='__main__':main()
