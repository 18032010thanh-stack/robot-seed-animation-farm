"""Private observation only. Does not emit production geometry or use pixels in render."""
from pathlib import Path
import json
from PIL import Image
import numpy as np
from scipy.signal import correlate
ROOT=Path(__file__).resolve().parent
frames=[np.asarray(Image.open(ROOT/'inspection_frames'/f'F{f:06d}.png').convert('L').resize((960,540)),float)/255 for f in range(8266,8316)]
seeds={'window_left_bolt':[780,488], 'tally_top_left':[468,642], 'tally_low_left':[472,906], 'vault_bolt_low':[278,789], 'pipe_band':[1660,704], 'right_wall_panel_joint':[1580,305], 'shelf_left':[1455,881]}
tracks={}
for name,seed in seeds.items():
 x,y=np.array(seed,float)/2;points=[]
 for i,im in enumerate(frames):
  if i:
   half=10; rx,ry=10,24
   if not half+ry<=y<540-half or not half+rx<=x<960-half:break
   patch=frames[i-1][int(y)-half:int(y)+half+1,int(x)-half:int(x)+half+1];patch=patch-patch.mean()
   xa,ya=int(x)-half-rx,int(y)-half-ry
   region=im[ya:int(y)+half+ry+1,xa:int(x)+half+rx+1]
   numerator=correlate(region,patch,mode='valid',method='fft')
   ones=np.ones(patch.shape);s=correlate(region,ones,mode='valid',method='fft');s2=correlate(region**2,ones,mode='valid',method='fft')
   den=np.sqrt(np.maximum(s2-s*s/patch.size,1e-12)*(patch**2).sum())
   corr=numerator/den
   yy,xx=np.unravel_index(np.argmax(corr),corr.shape)
   score=float(corr[yy,xx]); x=xa+xx+half;y=ya+yy+half
  else:score=1.
  points.append({'frame':8266+i,'pixel':[float(2*x),float(2*y)],'patch_ncc':score})
 tracks[name]={'seed_source_pixel_estimated':seed,'points':points}
rows=[]
for i in range(50):
 src=[];dst=[];names=[]
 for name,t in tracks.items():
  if i<len(t['points']) and t['points'][i]['patch_ncc']>.65:
   src.append(t['points'][0]['pixel']);dst.append(t['points'][i]['pixel']);names.append(name)
 a=np.array(src);b=np.array(dst);da=a-a.mean(0);db=b-b.mean(0)
 scale=float((da*db).sum()/(da*da).sum());translate=b.mean(0)-scale*a.mean(0)
 residual=np.linalg.norm(b-(a*scale+translate),axis=1)
 rows.append({'frame':8266+i,'similarity_scale_no_roll':scale,'translation_pixels':translate.tolist(),'max_point_residual_px':float(residual.max()),'rms_point_residual_px':float(np.sqrt(np.mean(residual**2))),'landmarks':names})
result={'scope':[8266,8315],'pixel_space':[1920,1080], 'method':'manual approximate source seeds; 21x21 grayscale previous-frame normalized patch correlation at half resolution; per-frame similarity fit; reference observation only', 'limitations':['Tracking quantized to 2px; compression and occlusion can affect matches.','Seed identity is manually selected visible landmark, not a recovered original camera.','No source pixels are included in production code.'],'tracks':tracks,'similarity':rows}
(ROOT/'background_observation.json').write_text(json.dumps(result,indent=2))
for i in (0,6,14,20,30,36,39,49):print(rows[i])
