"""One authorized native K8093 local control for L's outside-window delta.
Both renders use the same frozen room EXR, render config and Blender runtime.
No render or source raster generation is performed here.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[2];OUT=R/'outputs/compare-r11l-fx'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
f=8093
freeze=json.loads((R/'outputs/source-snapshots/wide-r11l-fx/SOURCE_FREEZE.json').read_text())
source=R/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png'
cloud=R/f'outputs/github-r11/frames/frame_{f:06}.png'
kp=R/f'outputs/local-r11-k-control/frame_{f:06}.png'
lp=R/f'outputs/local-r11l-fx/frame_{f:06}.png'
kr=R/f'outputs/source-snapshots/wide-r11-integrated-a/outputs/native-b1947dd45b1cce46/F{f:06}.json'
lr=R/f'outputs/source-snapshots/wide-r11l-fx/outputs/native-{freeze["source_sha256"][:16]}/F{f:06}.json'
k=json.loads(kr.read_text());l=json.loads(lr.read_text())
assert sha(kp)==k['png_sha256'] and sha(lp)==l['png_sha256']
assert k['source_sha256']=='b1947dd45b1cce4630e62ef5575a32a6948f73d1a2fa1d57cbaa9d87cba0f4d3'
assert l['source_sha256']==freeze['source_sha256']
for field in ['native_cache_identity','native_cache_sha256','renderer','blender_version','samples']:
 assert k[field]==l[field],field
assert k['external_reference_images']==l['external_reference_images']==0
ims=[Image.open(p).convert('RGBA') for p in (source,kp,lp)]
boards=[]
for name,box,scale in [('WINDOW_LOCAL_CONTROL',(848,340,1010,455),4),('UPPER_LOCAL_CONTROL',(760,320,1040,580),2)]:
 views=[im.convert('RGB').crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale),Image.Resampling.NEAREST) for im in ims]
 w,h=views[0].size;board=Image.new('RGB',(w*3,h+28),(15,19,29));draw=ImageDraw.Draw(board)
 for i,(im,label) in enumerate(zip(views,['SOURCE','K LOCAL SAME CACHE','L LOCAL SAME CACHE'])):
  board.paste(im,(w*i,28));draw.text((w*i+6,8),f'F{f:06} {label} / zero offset',fill='white')
 p=OUT/f'{name}_F{f:06}.png';board.save(p);boards.append({'path':str(p.relative_to(R)),'sha256':sha(p),'crop_original_xyxy':box,'scale':scale,'interpolation':'NEAREST'})
roi=(866,346,994,428)
def compare(a,b):
 a=np.asarray(Image.open(a).convert('RGBA'),dtype=np.int16);b=np.asarray(Image.open(b).convert('RGBA'),dtype=np.int16)
 delta=np.abs(a-b);rgb=delta[:,:,:3];changed=np.any(rgb>0,axis=2)
 mask=np.zeros(changed.shape,bool);mask[roi[1]:roi[3],roi[0]:roi[2]]=True
 yy,xx=np.nonzero(changed&~mask);strong=np.any(rgb>8,axis=2)&~mask;ys,xs=np.nonzero(strong)
 order=np.argsort(rgb[ys,xs].max(axis=1))[::-1] if len(xs) else []
 return {'changed_RGB_pixels':int(changed.sum()),'changed_RGB_pixels_inside_window':int((changed&mask).sum()),'changed_RGB_pixels_outside_window':len(xx),'outside_max_RGB_delta':int(rgb[~mask].max()),'outside_pixels_delta_gt8':len(xs),'changed_alpha_pixels':int(np.count_nonzero(delta[:,:,3])), 'outside_bbox_xyxy':[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)] if len(xx) else None,'outside_gt8_pixels_xy_deltaRGB':[{'xy':[int(xs[j]),int(ys[j])],'delta_RGB':rgb[ys[j],xs[j]].tolist()} for j in order[:40]]}
report={'status':'LOCAL_CONTROL_MEASURED_NOT_VISUAL_PASS','frame':f,'declared_window_roi_original_xyxy':roi,
 'K_local':{'png':str(kp.relative_to(R)),'png_sha256':sha(kp),'receipt':str(kr.relative_to(R)),'receipt_sha256':sha(kr),'blend':str(kr.with_suffix('.blend').relative_to(R)),'blend_sha256':sha(kr.with_suffix('.blend')),'build_seconds':k['build_seconds'],'render_seconds':k['render_seconds'],'source_sha256':k['source_sha256']},
 'L_local':{'png':str(lp.relative_to(R)),'png_sha256':sha(lp),'receipt':str(lr.relative_to(R)),'receipt_sha256':sha(lr),'source_sha256':l['source_sha256']},
 'same_native_cache_identity':k['native_cache_identity'],'same_native_cache_sha256':k['native_cache_sha256'],
 'renderer':k['renderer'],'blender_version':k['blender_version'],'samples':k['samples'],'threads':3,
 'K_cloud_vs_K_local':compare(cloud,kp),'K_local_vs_L_local':compare(kp,lp),'boards':boards,
 'limits':['This control isolates the candidate from cloud/local cache variation at8093 only.','Any remaining outside-window delta is retained as evidence; it is not automatically called noise or approved.','No other K baseline or new background render was made.']}
p=OUT/'LOCAL_CONTROL_F008093.json';p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(p.relative_to(R)),'sha256':sha(p),'K_local':report['K_local'],'K_cloud_vs_K_local':report['K_cloud_vs_K_local'],'K_local_vs_L_local':report['K_local_vs_L_local']},indent=2))
