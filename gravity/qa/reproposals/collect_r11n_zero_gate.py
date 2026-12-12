"""Collect direct-native zero-reveal N actuals against source and existing M/K.
QA extraction only; no rendering and no source raster enters Blender.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys
import numpy as np
R=Path(__file__).resolve().parents[2]
OUT=R/'outputs/compare-r11n-zero';OUT.mkdir(parents=True,exist_ok=True)
SNAP=R/'outputs/source-snapshots/wide-r11n-zero'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
freeze=json.loads((SNAP/'SOURCE_FREEZE.json').read_text())
tech=json.loads((R/'outputs/github-r11/TECHNICAL_VERIFICATION.json').read_text())
source_manifest=json.loads((R/'qa/rise_r11_motion_actual_review.json').read_text())
expected={v['frame']:v for v in source_manifest['integrity']['per_frame_source_and_native_sha256']}
mp=OUT/'ARTIFACT_MANIFEST.json'
manifest=json.loads(mp.read_text()) if mp.exists() else {
 'status':'ACTUAL_NATIVE_COMPARISON_NOT_VISUAL_PASS',
 'source_sha256':freeze['source_sha256'],
 'base_source_sha256':tech['source_sha256'],
 'proposal_sha256':freeze['proposal_sha256'],
 'frames':[],
 'baseline_limit':'N is DIRECT native0image because its head dependency invalidates strict W5 producercache.8095 baseline is M localcached;8096 baseline is K cloudcached. Background edge filtering/runtime differences and laterMparticle changes prevent outside-pixel-identity/causal claims.',
 'source_time_shift_frames':0,'pair_order':['SOURCE','M LOCAL8095 / K CLOUD8096','N DIRECT NATIVE']}
assert manifest['source_sha256']==freeze['source_sha256']
for f in map(int,sys.argv[1:]):
 assert f in (8095,8096)
 baseline=R/f'outputs/local-r11m-fx/frame_{f:06}.png' if f==8095 else R/f'outputs/github-r11/frames/frame_{f:06}.png'
 paths=[R/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png',baseline,R/f'outputs/local-r11n-zero/frame_{f:06}.png']
 receipt=SNAP/f'outputs/native-{freeze["source_sha256"][:16]}/F{f:06}.json'
 blend=receipt.with_suffix('.blend');d=json.loads(receipt.read_text())
 hashes=list(map(sha,paths))
 assert hashes[0]==expected[f]['source_png_sha256']
 if f==8095:
  old=R/'outputs/source-snapshots/wide-r11m-fx/outputs/native-3b0df1304aa3f072/F008095.json'
  assert hashes[1]==json.loads(old.read_text())['png_sha256']
 else:assert hashes[1]==expected[f]['native_png_sha256']
 assert hashes[2]==d['png_sha256'] and d['source_sha256']==freeze['source_sha256']
 assert d['external_reference_images']==0 and d['image_backed_inputs']==0 and not d['native_cached_background']
 ims=[Image.open(p).convert('RGBA') for p in paths]
 assert all(im.size==(1920,1080) for im in ims)
 labels=['SOURCE','M LOCAL CACHED' if f==8095 else 'K CLOUD CACHED','N DIRECT / NOT FINAL'];boards=[]
 for name,box,scale in [('COMPARE',None,1),('UPPER',(760,320,1040,580),2),('WINDOW',(848,340,1010,455),4),('ZERO',(920,340,1006,432),5)]:
  views=[im.convert('RGB').crop(box) if box else im.convert('RGB') for im in ims]
  views=[im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST) for im in views]
  w,h=views[0].size;board=Image.new('RGB',(w*3,h+28),(15,19,29));draw=ImageDraw.Draw(board)
  for i,(im,label) in enumerate(zip(views,labels)):
   board.paste(im,(i*w,28));draw.text((i*w+6,8),f'F{f:06} {label} / zero offset',fill='white')
  p=OUT/f'{name}_F{f:06}.png';board.save(p)
  boards.append({'path':str(p.relative_to(R)),'sha256':sha(p),'kind':name,'crop_original_xyxy':box,'scale':scale,'interpolation':'NEAREST' if scale!=1 else 'none'})
 a,b=np.asarray(ims[1],dtype=np.int16),np.asarray(ims[2],dtype=np.int16)
 delta=np.abs(a-b);rgb=delta[:,:,:3];changed=np.any(rgb>0,axis=2)
 roi=(926,340,998,434);mask=np.zeros(changed.shape,bool);mask[roi[1]:roi[3],roi[0]:roi[2]]=True
 diff={'declared_zero_roi_original_xyxy':roi,'changed_RGB_pixels':int(changed.sum()),
       'changed_RGB_pixels_inside_window':int((changed&mask).sum()),
       'changed_RGB_pixels_outside_window':int((changed&~mask).sum()),
       'outside_max_RGB_delta':int(rgb[~mask].max()),
       'outside_pixels_delta_gt8':int((np.any(rgb>8,axis=2)&~mask).sum()),
       'changed_alpha_pixels':int(np.count_nonzero(delta[:,:,3])),
       'limit':'Direct native N versus cached baseline: background edge filtering and render runtime differ. No outside-pixel-identity or pixelwise causal attribution is asserted.'}
 entry={'frame':f,'input_paths':[str(p.relative_to(R)) for p in paths],'input_sha256':hashes,
        'receipt':str(receipt.relative_to(R)),'receipt_sha256':sha(receipt),
        'blend':str(blend.relative_to(R)),'blend_sha256':sha(blend),
        'build_seconds':d['build_seconds'],'render_seconds':d['render_seconds'],
        'mesh_objects':d['mesh_objects'],'triangles':d['triangles'],
        'cache_identity':d.get('native_cache_identity'),'cache_sha256':d.get('native_cache_sha256'),'native_cached_background':d['native_cached_background'],'image_backed_inputs':d['image_backed_inputs'],'external_reference_images':d['external_reference_images'],
        'boards':boards,'actual_difference':diff}
 manifest['frames']=[v for v in manifest['frames'] if v['frame']!=f]+[entry]
 print(json.dumps({'frame':f,'png_sha256':hashes[2],'build_seconds':d['build_seconds'],'render_seconds':d['render_seconds'],'boards':[v['path'] for v in boards],'actual_difference':diff},indent=2))
manifest['frames'].sort(key=lambda v:v['frame'])
mp.write_text(json.dumps(manifest,indent=2)+'\n')
