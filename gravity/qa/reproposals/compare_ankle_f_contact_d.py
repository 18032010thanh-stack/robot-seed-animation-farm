from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,importlib.util,sys,shutil,numpy as np
b=Path(__file__).resolve().parents[2];f=int(sys.argv[1]);out=b/'outputs/compare-r10-ankle-f-contact-d';out.mkdir(parents=True,exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=b/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png';baseline=b/f'outputs/local-r10-ankle-e-contact-d/frame_{f:06}.png';a=b/f'outputs/local-r10-ankle-f-contact-d/frame_{f:06}.png';sm=json.loads((b/'private_reference/qa/r08_motion_independent/manifest.json').read_text());assert sha(s)==sm['source_frame_sha256'][str(f)]
snapshot=b/'outputs/source-snapshots/wide-r10-ankle-f-contact-d';snap=json.loads((snapshot/'SNAPSHOT_MANIFEST.json').read_text());sid=snap['source_sha256'];rp=snapshot/f'outputs/native-{sid[:16]}/F{f:06}.json';r=json.loads(rp.read_text());assert r['source_sha256']==sid and r['png_sha256']==sha(a) and r['native_cache_identity']==snap['cache_identity'] and r['external_reference_images']==0
for name,h in snap['files'].items():assert sha(snapshot/name)==h
br=b/f'outputs/source-snapshots/wide-r10-ankle-e-contact-d/outputs/native-553696d441cc88e6/F{f:06}.json';assert json.loads(br.read_text())['png_sha256']==sha(baseline);label='E + D | same cache'
shutil.copy2(s,out/f'REFERENCE_F{f:06}.png');spec=importlib.util.spec_from_file_location('compare',b/'tools/compare.py');comp=importlib.util.module_from_spec(spec);spec.loader.exec_module(comp);comp.still(b.parents[1]/'upload/YTSave.to_YouTube_Media_JjM6StimdM4_What-If-You-Grew-Up-in-100x-Gravity_001_1080p(5).mp4',a,f,out)
imgs=[Image.open(p).convert('RGB') for p in [s,baseline,a]];made=[]
for name,box,scale in [('BODY',(748,430,1218,735),1),('FEET',(772,630,1054,729),2),('NEAR_ANKLE',(790,640,874,720),4),('UPPER_CUFF',(808,606,874,704),4)]:
 w=(box[2]-box[0])*scale;h=(box[3]-box[1])*scale;im=Image.new('RGB',(3*w,h+28),(15,20,30));d=ImageDraw.Draw(im)
 for j,(im0,lab) in enumerate(zip(imgs,['SOURCE',label,'F + CONTACT D | actual'])):
  d.text((j*w+4,6),f'F{f:06} {lab}',fill='white');c=im0.crop(box)
  if scale!=1:c=c.resize((w,h),Image.Resampling.NEAREST)
  im.paste(c,(j*w,28))
 p=out/f'{name}_F{f:06}.png';im.save(p);made.append({'path':str(p.relative_to(b)),'sha256':sha(p),'crop_native_xyxy':box,'scale':scale})
locality=None
if True:
 x=np.array(imgs[1]).astype(int);y=np.array(imgs[2]).astype(int);mask=np.ones(x.shape[:2],bool);mask[590:725,775:880]=False;delta=np.abs(x-y);locality={'excluded_native_roi':[775,590,880,725],'outside_max_RGB_delta':int(delta[mask].max()),'outside_nonzero_rgb_values':int(np.count_nonzero(delta[mask])),'outside_mae':float(delta[mask].mean())}
manifest=out/'manifest.json';m=json.loads(manifest.read_text()) if manifest.exists() else {'source_sha256':sid,'character_F_sha256':snap['character_F_sha256'],'contact_D_sha256':snap['contact_D_sha256'],'cache_identity':r['native_cache_identity'],'frames':[],'note':'Exact source/global frame, no alignment. All four keys compare frozen E+D under the identical M cache. Only the three cuff ridge paint calls differ. No extra render solely for reporting.'};assert not any(z['frame']==f for z in m['frames']);m['frames'].append({'frame':f,'source_png_sha256':sha(s),'baseline':label,'baseline_png_sha256':sha(baseline),'native_F_png_sha256':sha(a),'native_receipt':str(rp.relative_to(b)),'native_receipt_sha256':sha(rp),'comparisons':made,'actual_pixel_locality':locality,'reviewed':False});manifest.write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps({'receipt':{k:r[k] for k in ['frame','samples','build_seconds','render_seconds','mesh_objects','external_reference_images','source_sha256','png_sha256']},'locality':locality}))
