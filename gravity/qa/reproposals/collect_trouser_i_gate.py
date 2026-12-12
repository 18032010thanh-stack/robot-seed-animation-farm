"""Exact-frame source/R11/trouser-I comparison and predeclared contour mask."""
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,sys
import numpy as np
from check_character_r11_cloth_g import load,record,flatten

R=Path(__file__).resolve().parents[2]
f=int(sys.argv[1]);tag=sys.argv[2] if len(sys.argv)>2 else 'i'
assert tag in ('i','i2','i3')
out=R/f'outputs/compare-r11-trouser-{tag}';out.mkdir(parents=True,exist_ok=True)
snap=R/f'outputs/source-snapshots/wide-r11-trouser-{tag}'
s=json.loads((snap/'SNAPSHOT_MANIFEST.json').read_text());sid=s['source_sha256']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=R/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png'
source_manifest=json.loads((R/'private_reference/qa/r08_motion_independent/manifest.json').read_text())
assert sha(source)==source_manifest['source_frame_sha256'][str(f)]
baseline=R/f'outputs/local-r11-integrated/frame_{f:06d}.png'
base_receipt=R/f'outputs/source-snapshots/wide-r11-integrated-a/outputs/native-b1947dd45b1cce46/F{f:06d}.json'
baseline_label='R11 frozen'
if tag=='i2' and f==8058:
    baseline=R/f'outputs/local-r11-trouser-i/frame_{f:06d}.png'
    base_receipt=R/f'outputs/source-snapshots/wide-r11-trouser-i/outputs/native-e3de03274661598a/F{f:06d}.json'
    baseline_label='I frozen'
if tag=='i3':
    baseline=R/f'outputs/local-r11-trouser-i2/frame_{f:06d}.png'
    base_receipt=R/f'outputs/source-snapshots/wide-r11-trouser-i2/outputs/native-bf53235ee4c9752e/F{f:06d}.json'
    baseline_label='I2 frozen'
br=json.loads(base_receipt.read_text());assert br['png_sha256']==sha(baseline)
actual=R/f'outputs/local-r11-trouser-{tag}/frame_{f:06d}.png'
receipt=snap/f'outputs/native-{sid[:16]}/F{f:06d}.json';rec=json.loads(receipt.read_text())
assert rec['png_sha256']==sha(actual) and rec['source_sha256']==sid
assert rec['native_cache_identity']==br['native_cache_identity']==s['cache_identity']
assert rec['external_reference_images']==0
for n,h in s['files'].items():assert sha(snap/n)==h
imgs=[Image.open(p).convert('RGB') for p in (source,baseline,actual)]
assert all(i.size==(1920,1080) for i in imgs)
made=[]
for name,box,scale in [('NEAR',(766,550,870,719),3),('FAR',(943,566,1098,727),3),('BODY',(748,430,1218,735),1),('ANKLES',(820,646,1054,729),3)]:
    w=(box[2]-box[0])*scale;h=(box[3]-box[1])*scale
    board=Image.new('RGB',(3*w,h+28),(15,20,30));d=ImageDraw.Draw(board)
    for j,(im,label) in enumerate(zip(imgs,('SOURCE',baseline_label,tag.upper()+' trousers only'))):
        d.text((j*w+4,6),f'F{f:06d} {label}',fill='white')
        board.paste(im.crop(box).resize((w,h),Image.Resampling.NEAREST),(j*w,28))
    p=out/f'{name}_F{f:06d}.png';board.save(p)
    made.append({'path':str(p.relative_to(R)),'sha256':sha(p),'crop_native_xyxy':box,'scale':scale})
full=Image.new('RGB',(1920,568),(15,20,30));d=ImageDraw.Draw(full)
for j,(im,label) in enumerate(zip((imgs[0],imgs[2]),('SOURCE','BLENDER '+tag.upper()))):
    d.text((j*960+4,6),f'F{f:06d} {label} | exact time {f/30:.6f}s',fill='white')
    full.paste(im.resize((960,540),Image.Resampling.LANCZOS),(j*960,28))
full.save(out/f'COMPARE_F{f:06d}.png')
# Expected support derives from original/new closed trouser contours,
# authored stroke width and3 native pixels antialias margin, before viewing deltas.
old=load(R/'qa/reproposals/character_r10_ankle_f.py');new=load(R/f'qa/reproposals/character_r11_trouser_{tag}.py')
mask=Image.new('L',(1920,1080),0);md=ImageDraw.Draw(mask)
cam=old['wide_camera'](f);cx,cy,width,*_=cam;sc=960/width
project=lambda q:[((480+(x-cx)*sc)*2,(270+(y-cy)*sc)*2) for x,y in flatten(q)]
rs=[]
for env in (old,new):
    records=record(env,f).records;rs.append(records)
    near=next(z[1][0] for z in records if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][1]=='151321')
    far=next(z[1][0] for z in records if z[0]=='path' and ('434252' in str(z[1][1]) or '343443' in str(z[1][1])))
    for q,w in ((near,4.0),(far,3.5)):
        pts=project(q);md.polygon(pts,fill=255);md.line(pts,fill=255,width=round(w*sc*2)+6,joint='curve')
mask_arr=np.array(mask)>0
arr=[np.array(i).astype(int) for i in imgs];delta=np.abs(arr[1]-arr[2]);changed=np.max(delta,axis=2)>0
outside=changed & ~mask_arr
ys,xs=np.where(outside)
loc={'expected_mask':'union of original/new trouser filled polygons and authored ink plus3 native pixel AA margin; no post-render widening',
     'outside_changed_pixels':int(outside.sum()),'outside_max_RGB_delta':int(delta[outside].max()) if outside.any() else 0,
     'outside_bbox_native_xyxy':[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1] if len(xs) else None,
     'inside_changed_pixels':int((changed&mask_arr).sum())}
# Protection is reported separately even where it lies inside trousers' bounding regions.
for name,q in [('near_bare_ankle',next(z[1][0] for z in rs[0] if z[0]=='path' and '24212e' in str(z[1][1]))),('far_bare_foot',rs[0][0][1][0])]:
    prot=Image.new('L',(1920,1080));pd=ImageDraw.Draw(prot);pd.polygon(project(q),fill=255);pm=np.array(prot)>0
    ch=pm&changed
    loc[name]={'changed_pixels_in_original_foot_polygon':int(ch.sum()),'max_RGB_delta':int(delta[ch].max()) if ch.any() else 0,
      'note':'Foot geometry/draw records are exact; any changes here still require inspection for overlying cloth occlusion/depth effects, not automatic approval.'}
mask.save(out/f'EXPECTED_TROUSER_MASK_F{f:06d}.png')
heat=np.array(imgs[2]);heat[outside]=[255,220,20];Image.fromarray(heat).save(out/f'OFF_MASK_DELTA_F{f:06d}.png')
mp=out/'manifest.json';m=json.loads(mp.read_text()) if mp.exists() else {'variant':tag,'source_sha256':sid,'character_I_sha256':s['character_I_sha256'],'cache_identity':s['cache_identity'],'frames':[],'note':'Exact timestamp/index. All source PNGs are private QA only; no texture/scene use. Baseline and I share local W5 cache and renderer.'}
assert m['source_sha256']==sid and not any(z['frame']==f for z in m['frames'])
m['frames'].append({'frame':f,'baseline_label':baseline_label,'source_png_sha256':sha(source),'baseline_png_sha256':sha(baseline),'native_I_png_sha256':sha(actual),'native_receipt':str(receipt.relative_to(R)),'native_receipt_sha256':sha(receipt),'comparisons':made,'pixel_scope':loc,'visually_reviewed':False})
mp.write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps({'frame':f,'source_sha256':sid,'png_sha256':sha(actual),'pixel_scope':loc,'render_seconds':rec['render_seconds'],'build_seconds':rec['build_seconds']}))
