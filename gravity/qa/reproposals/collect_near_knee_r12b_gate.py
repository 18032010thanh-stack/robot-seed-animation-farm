"""Collect exact R12b keys with existing compare.still and bounded detail crops."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw
import numpy as np
from check_character_r11_cloth_g import load,record,flatten

R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tools'))
from compare import still
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=int(sys.argv[1]);assert f in (8058,8070,8098,8117)
snap=R/'outputs/source-snapshots/wide-r12b-knee';frozen=json.loads((snap/'SNAPSHOT_MANIFEST.json').read_text());sid=frozen['source_sha256']
native=R/f'outputs/local-r12b-knee/frame_{f:06d}.png';ref=R/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png'
rp=snap/f'outputs/native-{sid[:16]}/F{f:06d}.json';rec=json.loads(rp.read_text())
assert rec['source_sha256']==sid and rec['png_sha256']==sha(native) and rec['external_reference_images']==0
assert rec['native_cache_identity']==frozen['cache_identity'] and rec['native_cache_sha256']==frozen['cache_sha256']
sm=json.loads((R/'private_reference/qa/r08_motion_independent/manifest.json').read_text())
assert sha(ref)==sm['source_frame_sha256'][str(f)]
for name,h in frozen['files'].items():assert sha(snap/name)==h
out=R/'outputs/compare-r12b-knee';out.mkdir(parents=True,exist_ok=True)
reference=out/f'REFERENCE_F{f:06d}.png'
if not reference.exists():reference.symlink_to(ref)
still(Path('already_extracted'),native,f,out)

body=R/f'outputs/github-r11/frames/frame_{f:06d}.png'
near=R/f'outputs/local-r11-trouser-i3/frame_{f:06d}.png';near_label='I3 isolated'
if not near.exists():
    near=R/f'outputs/local-r11-trouser-i2/frame_{f:06d}.png';near_label='I2 isolated (hem differs)'
if not near.exists():near=body;near_label='R11 before G2/H4/I3'
sleeve=R/f'outputs/local-r11-sleeve-h4/frame_{f:06d}.png';sleeve_label='H4 isolated'
if not sleeve.exists():sleeve=body;sleeve_label='R11 before H4'
cases=[('KNEE',(765,520,890,650),4,near,near_label),
       ('BODY',(748,430,1218,735),1,body,'R11 before combined cloth'),
       ('ANKLES',(820,646,1054,729),3,near,near_label),
       ('SLEEVE',(1040,470 if f==8058 else 520,1230,620 if f==8058 else 680),3,sleeve,sleeve_label)]
boards=[]
for name,box,scale,base,label in cases:
    images=[Image.open(p).convert('RGB') for p in (ref,base,native)]
    assert all(im.size==(1920,1080) for im in images)
    w=(box[2]-box[0])*scale;h=(box[3]-box[1])*scale
    board=Image.new('RGB',(3*w,h+28),'#111624');d=ImageDraw.Draw(board)
    for i,(im,title) in enumerate(zip(images,('SOURCE',label,'R12b combined cloth / NOT FINAL'))):
        board.paste(im.crop(box).resize((w,h),Image.Resampling.NEAREST),(i*w,28))
        d.text((i*w+5,7),f'F{f:06d} {title}',fill='white')
    p=out/f'{name}_F{f:06d}.png';board.save(p)
    boards.append({'name':name,'path':str(p.relative_to(R)),'sha256':sha(p),'native_crop':box,'scale':scale,
                   'baseline':str(base.relative_to(R)),'baseline_sha256':sha(base),'baseline_label':label})

protection={}
if near_label=='I3 isolated':
    old=load(R/'qa/reproposals/character_r10_ankle_f.py');p=record(old,f);cx,cy,width,*_=old['wide_camera'](f);sc=960/width
    project=lambda q:[((480+(x-cx)*sc)*2,(270+(y-cy)*sc)*2) for x,y in flatten(q)]
    a=np.asarray(Image.open(near).convert('RGB')).astype(int);b=np.asarray(Image.open(native).convert('RGB')).astype(int);delta=np.abs(a-b)
    foots=[('near_bare',next(z[1][0] for z in p.records if z[0]=='path' and '24212e' in str(z[1][1]))),('far_bare',p.records[0][1][0])]
    for name,q in foots:
        mask=Image.new('L',(1920,1080));ImageDraw.Draw(mask).polygon(project(q),fill=255);m=np.asarray(mask)>0
        changed=m&(delta.max(axis=2)>0);yy,xx=np.where(changed)
        protection[name]={'I3_to_R12b_pixels_changed':int(changed.sum()),'max_RGB_delta':int(delta[changed].max()) if changed.any() else 0,
             'bbox_native':None if not len(xx) else [int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]}

item={'frame':f,'source_png_sha256':sha(ref),'native_png_sha256':sha(native),'receipt':str(rp.relative_to(R)),
 'receipt_sha256':sha(rp),'blend_sha256':sha(rp.with_suffix('.blend')),
 'build_seconds':rec['build_seconds'],'render_seconds':rec['render_seconds'],'mesh_objects':rec['mesh_objects'],
 'cache_identity':rec['native_cache_identity'],'cache_sha256':rec['native_cache_sha256'],
 'external_reference_images':rec['external_reference_images'],'comparisons':boards,'foot_protection':protection,
 'visual_reviewed':False}
mp=out/'ARTIFACT_MANIFEST.json'
j=json.loads(mp.read_text()) if mp.exists() else {'status':'ACTUAL_KEYS_REQUIRE_VISUAL_REVIEW','native_source_sha256':sid,
 'candidate_sha256':frozen['candidate_sha256'],'frames':[],'temporal_shift_frames':0,
 'note':'No R12a actual exists. Prior isolated component columns are labelled explicitly; no claim of full-composite pixel equivalence.',
 'quality_pass':False}
assert j['native_source_sha256']==sid and not any(r['frame']==f for r in j['frames'])
j['frames'].append(item);mp.write_text(json.dumps(j,indent=2)+'\n')
print(json.dumps({'frame':f,'source':sid,'png_sha256':sha(native),'foot_protection':protection}))
