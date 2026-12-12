"""Actual L2 frame8093 collection, using source/Klocal/L/L2 without retiming."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[2];OUT=R/'outputs/compare-r11l2-fx';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
f=8093;freeze=json.loads((R/'outputs/source-snapshots/wide-r11l2-fx/SOURCE_FREEZE.json').read_text())
paths=[R/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png',R/f'outputs/local-r11-k-control/frame_{f:06}.png',R/f'outputs/local-r11l-fx/frame_{f:06}.png',R/f'outputs/local-r11l2-fx/frame_{f:06}.png']
receipts=[R/f'outputs/source-snapshots/wide-r11-integrated-a/outputs/native-b1947dd45b1cce46/F{f:06}.json',R/f'outputs/source-snapshots/wide-r11l-fx/outputs/native-bfbfc44046f0c1d8/F{f:06}.json',R/f'outputs/source-snapshots/wide-r11l2-fx/outputs/native-{freeze["source_sha256"][:16]}/F{f:06}.json']
docs=[json.loads(p.read_text()) for p in receipts]
for im,doc in zip(paths[1:],docs):
 assert sha(im)==doc['png_sha256']
 assert doc['external_reference_images']==0 and doc['native_cache_sha256']==freeze['cache_sha256']
 assert doc['samples']==16 and doc['blender_version']=='4.3.2'
assert docs[-1]['source_sha256']==freeze['source_sha256']
expected=json.loads((R/'qa/rise_r11_motion_actual_review.json').read_text())['integrity']['per_frame_source_and_native_sha256']
assert sha(paths[0])==next(x['source_png_sha256'] for x in expected if x['frame']==f)
ims=[Image.open(p).convert('RGBA') for p in paths];assert all(im.size==(1920,1080) for im in ims)
boards=[]
for name,box,scale in [('COMPARE',None,1),('UPPER',(760,320,1040,580),2),('WINDOW',(848,340,1010,455),4),('PLUME_OVERLAP',(816,460,850,520),8)]:
 views=[im.convert('RGB').crop(box) if box else im.convert('RGB') for im in ims]
 views=[im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST) for im in views]
 w,h=views[0].size;board=Image.new('RGB',(w*4,h+28),(15,19,29));draw=ImageDraw.Draw(board)
 for i,(im,label) in enumerate(zip(views,['SOURCE','K LOCAL','L LOCAL','L2 LOCAL / NOT FINAL'])):
  board.paste(im,(i*w,28));draw.text((i*w+4,8),f'F{f:06} {label} / zero offset',fill='white')
 p=OUT/f'{name}_F{f:06}.png';board.save(p);boards.append({'path':str(p.relative_to(R)),'sha256':sha(p),'crop_original_xyxy':box,'scale':scale,'interpolation':'NEAREST' if scale!=1 else 'none'})
a,b=np.asarray(ims[2],dtype=np.int16),np.asarray(ims[3],dtype=np.int16);delta=np.abs(a-b);rgb=delta[:,:,:3];changed=np.any(rgb>0,axis=2)
roi=(820,458,844,516);mask=np.zeros(changed.shape,bool);mask[roi[1]:roi[3],roi[0]:roi[2]]=True
yy,xx=np.nonzero(changed);oy,ox=np.nonzero(changed&~mask)
metrics={'L_to_L2_changed_RGB_pixels':int(changed.sum()),'max_RGB_delta':int(rgb.max()),'changed_alpha_pixels':int(np.count_nonzero(delta[:,:,3])),
 'changed_bbox_original_xyxy':[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)] if len(xx) else None,
 'diagnosed_plume_roi_xyxy':roi,'outside_diagnosed_roi_changed_RGB_pixels':len(ox),
 'outside_diagnosed_roi_max_RGB_delta':int(rgb[~mask].max()),
 'outside_diagnosed_roi_bbox':[int(ox.min()),int(oy.min()),int(ox.max()+1),int(oy.max()+1)] if len(ox) else None,
 'window_848_340_1010_455_changed_RGB_pixels':int(changed[340:455,848:1010].sum()),
 'limit':'Old ambiguous coplanar pixels can change under valid alpha compositing. Metrics do not replace source/native visual judgement.'}
manifest={'status':'ACTUAL_NATIVE_4WAY_COMPARISON_NOT_VISUAL_PASS','frame':f,'proposal':freeze['proposal'],'proposal_sha256':freeze['proposal_sha256'],'source_sha256':freeze['source_sha256'],
 'source_time_shift_frames':0,'input_paths':[str(p.relative_to(R)) for p in paths],'input_sha256':list(map(sha,paths)),
 'same_cache_identity':freeze['cache_identity'],'same_cache_sha256':freeze['cache_sha256'],
 'boards':boards,'L_to_L2_metrics':metrics,
 'native_artifacts':[{'variant':name,'png':str(ip.relative_to(R)),'png_sha256':sha(ip),'receipt':str(rp.relative_to(R)),'receipt_sha256':sha(rp),'blend':str(rp.with_suffix('.blend').relative_to(R)),'blend_sha256':sha(rp.with_suffix('.blend')),'source_sha256':doc['source_sha256'],'build_seconds':doc['build_seconds'],'render_seconds':doc['render_seconds'],'mesh_objects':doc['mesh_objects'],'triangles':doc['triangles']} for name,ip,rp,doc in zip(['K','L','L2'],paths[1:],receipts,docs)]}
p=OUT/'ARTIFACT_MANIFEST.json';p.write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'manifest':str(p.relative_to(R)),'sha256':sha(p),'L2':manifest['native_artifacts'][-1],'metrics':metrics},indent=2))
